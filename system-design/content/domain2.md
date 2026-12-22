# Domain 2: 분산 데이터 · 샤딩 · 합의 (25%)

**Domain 2 (25%, 500문항)**은 페타바이트(PB)급 데이터와 초당 수십만 건의 읽기/쓰기 트래픽을 여러 물리 머신과 리전으로 분산할 때 직면하는 **분산 스토리지의 근본 한계(CAP/PACELC), 복제 토폴로지, 샤딩·리샤딩 전략, 디스크 스토리지 엔진(B-Tree vs LSM-Tree), 그리고 분산 합의(Raft)와 Fencing Token**을 다룹니다.

> **핵심 원칙:** 단일 데이터베이스의 수직 확장(Scale-up) 한계를 넘어 수평 확장(Scale-out)하는 순간, 네트워크 지연·패킷 유실·노드 크래시·시계 오차(Clock Skew)·GC Stop-the-World가 일상이 됩니다. Staff Architect는 "평상시에 빠른 설계"가 아니라 **"노드가 죽고 네트워크가 쪼개져도 데이터가 오염되지 않는 설계"**를 검증할 수 있어야 합니다.

---

## 1. CAP 정리, PACELC, 그리고 일관성 스펙트럼

### 1.1 CAP 정리의 정확한 해석과 흔한 오해

분산 데이터 저장소는 다음 세 가지 속성 중 네트워크 분할(Partition) 상황에서 **최대 두 가지**만 동시에 보장할 수 있습니다.
- **Consistency (C, 선형 일관성 · Linearizability):** 모든 노드가 항상 동일한 최신 데이터를 봅니다. 쓰기가 완료된 이후의 모든 읽기는 반드시 그 쓰기 값(또는 더 최신 값)을 반환합니다.
- **Availability (A, 가용성):** 장애가 나지 않은 모든 노드는 타임아웃이나 에러 없이 **반드시 비오류 응답**을 반환해야 합니다(단, 최신 데이터가 아닐 수는 있음).
- **Partition Tolerance (P, 분할 내성):** 노드 간 네트워크 링크가 끊어져 메시지가 유실되거나 지연되어도 시스템이 계속 동작합니다.

> **실전 함정 (Architect Trap):** "우리는 단일 클라우드 리전 내 안정적인 VPC를 쓰므로 CA(일관성+가용성) 시스템을 선택할 수 있다"는 주장은 분산 환경에서 **불가능**합니다. 물리적 네트워크 스위치 장애, NIC 드롭, GC Pause로 인한 타임아웃은 언제든 발생하므로 **P(분할 내성)는 선택 사항이 아니라 물리적 전제**입니다. 따라서 현실의 선택지는 네트워크 분할 발생 시 **CP(일관성 우선, 소수 파티션 쓰기 거절)**냐 **AP(가용성 우선, 충돌 허용 후 사후 수렴)**냐의 문제입니다.

### 1.2 PACELC 정리: 평상시(Else)에도 존재하는 트레이드오프

CAP 정리는 "네트워크 분할이 발생했을 때"만 설명할 뿐, 평상시(네트워크가 정상일 때) 왜 분산 DB마다 지연 시간이 다른지 설명하지 못합니다. Daniel Abadi의 **PACELC**는 이를 완성합니다.

> **If `P` (Partition 발생 시) choose `A` or `C`; `E`lse (평상시 정상 동작 시) choose `L`(Latency) or `C`(Consistency).**

| 분류 | 의미 | 대표 시스템 | 아키텍처 적합 사례 |
| :--- | :--- | :--- | :--- |
| **PC / EC** | 분할 시 일관성(C), 평상시에도 일관성(C) 우선 (복제 동기화 대기 수용) | Google Spanner, CockroachDB, etcd, ZooKeeper, HBase | 계좌 원장, 좌석/재고 예약, 분산 락, 메타데이터 코디네이터 |
| **PA / EL** | 분할 시 가용성(A), 평상시에도 초저지연(L) 우선 (비동기 복제) | DynamoDB (기본 최종 일관성), Cassandra (ONE/LOCAL), Riak | SNS 좋아요/조회수, 장바구니, IoT 시계열 적재, 세션 캐시 |
| **PA / EC** | 분할 시엔 가용성(A)을 살리되 평상시엔 정족수 일관성(C) 추구 | MongoDB (설정에 따라), Cosmos DB (Bounded Staleness) | 지역 장애 시 쓰기 수용이 필요하지만 평시 정합성도 중시하는 카탈로그 |
| **PC / EL** | 분할 시엔 소수 쪽 쓰기를 막아 일관성(C)을 지키고, 평시엔 비동기 응답으로 저지연(L) 추구 | PNUTS (Yahoo), 일부 Semi-Sync RDBMS 구성 | 사용자 프로필 등 평시 속도가 중요하나 스플릿 브레인은 막아야 할 때 |

### 1.3 일관성 모델 스펙트럼 (강한 순서 → 약한 순서)

1. **Linearizability (선형성 · External Consistency):** 단일 복사본이 존재하는 것처럼 보이게 하며, 실시간 물리 시간(Wall-Clock) 순서대로 모든 읽기가 최신 쓰기를 반영합니다. 비용이 가장 비싸므로 분산 락이나 유니크 제약처럼 꼭 필요한 지점에만 씁니다.
2. **Sequential Consistency:** 모든 노드가 연산의 순서를 동일하게 관찰하지만, 반드시 실시간 물리 시각과 일치할 필요는 없습니다.
3. **Causal Consistency (인과적 일관성):** 서로 인과 관계가 있는 연산("질문 작성" → "답글 작성")의 순서는 모든 노드에서 반드시 보존되지만, 인과 관계가 없는 동시 연산은 순서가 달라도 허용합니다. (Lamport Clock / Vector Clock 활용)
4. **Session Consistency (Read-Your-Writes / Monotonic Reads):**
   - **Read-Your-Writes:** 사용자가 방금 수정한 프로필을 새로고침했을 때 비동기 Read Replica 지연 때문에 구버전이 보이지 않도록, 작성 후 N초간은 Primary에서 읽거나 클라이언트 LSN을 비교해 최신 Replica를 선택합니다.
   - **Monotonic Reads:** 사용자가 시간 t2의 최신 데이터를 본 뒤 다음 새로고침에서 복제 지연이 큰 다른 Replica로 붙어 과거 t1 데이터로 되돌아가는(Time-travel) 현상을 막기 위해 동일 세션은 Sticky Replica로 라우팅합니다.
5. **Eventual Consistency & CRDT:** 추가 쓰기가 멈추면 결국 모든 노드가 같은 값으로 수렴합니다. **CRDT(Conflict-Free Replicated Data Types)**는 교환·결합·멱등 법칙을 만족하는 자료구조(G-Counter, PN-Counter, OR-Set, LWW-Register)를 써서 중앙 락 없이도 멀티 마스터 동시 쓰기를 자동 병합합니다. 단, `잔고 >= 0` 같은 **전역 불변식(Invariant)**을 지켜야 하는 금융 계좌에는 CRDT를 쓰면 이중 인출이 발생합니다.

---

## 2. 복제 토폴로지와 정족수(Quorum) 역학

### 2.1 3대 복제 토폴로지 비교

| 토폴로지 | 쓰기 경로 | 읽기 확장성 | 주요 장애·정합성 리스크 | 최적 사용처 |
| :--- | :--- | :--- | :--- | :--- |
| **Single-Leader (Master-Slave)** | 모든 쓰기가 단일 리더 통과 | Read Replica 추가로 수평 확장 용이 | 리더 SPOF(페일오버 지연), 복제 지연(Replication Lag) | 전통 RDBMS(PostgreSQL, MySQL), 대부분의 웹/OLTP 앱 |
| **Multi-Leader (Active-Active)** | 여러 리전 리더가 각자 쓰기 수락 후 비동기 상호 복제 | 각 리전 로컬 읽기 초저지연 | **쓰기 충돌(Write Conflict)** 해결 복잡, Auto-Inc 충돌 | 글로벌 협업 문서(Notion/Figma 스타일), 오프라인 앱 |
| **Leaderless (Dynamo 스타일)** | 클라이언트가 여러 복제본에 직접 병렬 쓰기/읽기 | N개 중 R개 병렬 조회 | 동시 쓰기 경합 시 Version Vector 병합, Sloppy Quorum 약화 | 초고가용성 키-밸류/컬럼 저장소(Cassandra, DynamoDB) |

#### Single-Leader 동기 방식 세분화: Async vs Semi-Sync vs Full-Sync
- **Asynchronous:** 리더가 로컬 디스크에만 기록하고 즉시 ACK. 지연 최소, 하지만 리더 크래시 시 최근 수초 트랜잭션 영구 유실(`RPO > 0`).
- **Semi-Synchronous (반동기):** 리더가 **최소 1개의 팔로워**로부터 WAL 수신 확인을 받은 뒤 성공 반환. 나머지 팔로워는 비동기. **단일 노드 장애 시에도 `RPO = 0`을 보장**하면서 전체 지연은 가장 빠른 팔로워 속도로 억제하는 프로덕션 표준.
- **Full-Synchronous:** 모든 팔로워 ACK 대기. 1대만 네트워크 지연/디스크 장애가 나도 전체 클러스터 쓰기가 멈추므로 대규모 환경에서 비실용적.

### 2.2 Leaderless Quorum 공식 (`R + W > N`)과 자가 치유 메커니즘

복제 계수(Replication Factor)가 $N$일 때, 쓰기 성공 최소 노드 수를 $W$, 읽기 질의 최소 노드 수를 $R$이라 합시다.
$$R + W > N$$
이 부등식을 만족하면 **쓰기 집합($W$)과 읽기 집합($R$) 사이에 최소 1개 이상의 노드가 반드시 교집합으로 겹치므로**, 읽은 $R$개 중 가장 최신 버전(타임스탬프/버전 벡터)을 반환해 최신 쓰기를 보장할 수 있습니다.

| $N$ (복제 수) | $W$ (쓰기 정족수) | $R$ (읽기 정족수) | 특성 및 워크로드 적합성 |
| :---: | :---: | :---: | :--- |
| 3 | 2 | 2 | **균형 잡힌 표준 Quorum:** 1대 장애 허용하면서 강한 읽기/쓰기 일관성 유지 |
| 3 | 3 | 1 | **Read-Heavy 최적화:** 읽기는 1대만 찔러 매우 빠르지만, 1대만 죽어도 전체 쓰기 실패 |
| 3 | 1 | 3 | **Write-Heavy 최적화:** 쓰기 가용성 극대화, 읽기는 3대 모두 질의해야 하므로 느림 |
| 5 | 3 | 3 | **고내구성(2대 동시 장애 허용):** 멀티 AZ/리전 중요 메타데이터 |

```
[Dynamo Leaderless 복구 3종 세트]
1. Read Repair (읽기 시점 복구):
   Client가 R=3 노드에 조회 → Node1(v5), Node2(v5), Node3(v3) 응답
   → Client(또는 Coordinator)는 v5를 반환하면서, 백그라운드에서 Node3에 v5를 비동기 푸시!
2. Hinted Handoff (임시 대리 저장):
   Node3가 일시 다운되어 W 정족수 부족 시, 다른 정상 노드(Node4)가 "Node3용 힌트"를 임시 보관했다가
   Node3 복구 즉시 전달. (주의: Sloppy Quorum 상태에서는 R+W>N 강일관성이 깨질 수 있음!)
3. Anti-Entropy (Merkle Tree):
   거의 안 읽히는 콜드 데이터는 Read Repair가 안 돌므로, 백그라운드에서 키 범위 해시 트리(Merkle Tree)를
   비교해 해시가 다른 리프 범위만 최소 대역폭으로 재동기화!
```

> **실전 함정 (Architect Trap):** "$N=3, W=2, R=2$ 설정이므로 어떤 상황에서도 Linearizability(선형성)가 100% 보장된다"는 말은 **거짓**입니다. 예컨대 두 클라이언트가 동시에 같은 키에 값을 쓰거나, 이전 쓰기가 1개 노드에만 성공하고 실패(Partial Write)한 직후, 두 읽기가 겹치면 한 번은 새 값을 보고 다음 번엔 옛날 값을 볼 수 있습니다. Leaderless Quorum에서 선형성을 내려면 **Read Repair를 동기 완료한 후 응답**하거나 Raft/Paxos 같은 합의 기반 리더를 써야 합니다.

---

## 3. 수평 샤딩(Sharding), 무중단 리샤딩 및 스토리지 엔진

### 3.1 Hash Sharding vs Range Sharding & Hot Key 대책

| 전략 | 샤드 배치 방식 | 장점 | 치명적 약점 |
| :--- | :--- | :--- | :--- |
| **Range Sharding** | `A~F → Shard1`, `G~M → Shard2` 또는 `날짜/ID 범위`로 분할 | 범위 쿼리(`WHERE created_at BETWEEN ...`)를 단일/소수 샤드에서만 효율적 스캔 | **Sequential Write Hot Spot:** 단조 증가하는 시간/ID 키를 쓰면 100% 신규 쓰기가 마지막 1개 샤드에만 집중됨 |
| **Hash Sharding** | `hash(shard_key)` 결과로 파티션 배정 | 쓰기 트래픽이 모든 샤드에 **균등 분산**됨 | 범위 검색 불가 → `ORDER BY`나 범위 필터 시 모든 샤드에 **Scatter-Gather** 질의 필수 |
| **Compound Key (Salting)** | `hash(user_id + "_" + (rand % K))` 또는 `tenant_id#bucket` | **Celebrity/Hot Key Skew 해결:** 단일 인기 키를 K개 샤드로 강제 분산 | 일반 키 조회 시 K개 버킷을 병렬로 읽어야 하는 K배 Read Amplification 발생 (Hot Key에만 선별 적용 권장) |

### 3.2 온라인 무중단 리샤딩 (Zero-Downtime Resharding)

트래픽이 10배 늘어 4개 샤드를 16개 샤드로 늘려야 할 때 서비스를 중단할 수 없습니다. 절대 `id % num_physical_nodes`를 쓰면 안 되는 이유는 노드 수 변경 시 거의 모든 행을 이동해야 하기 때문입니다.

**실전 무중단 리샤딩 아키텍처 (Logical Virtual Shards + CDC):**
1. **논리 버킷 고정:** 처음부터 물리 DB는 4대뿐이더라도 논리적 가상 샤드(Virtual Shards/Tablets)를 **1,024개 또는 4,096개**로 쪼개어 라우팅 테이블(`vshard 0..255 → DB1`)로 매핑합니다.
2. **스플릿 & 복제 (Backfill + CDC):** `vshard 128..255`를 새 DB5로 옮길 때, 먼저 스냅샷 복사(Backfill)를 뜨고 그 사이 발생한 변경분은 **CDC(WAL/Binlog)**로 DB5에 실시간 따라잡기(Catch-up)합니다.
3. **Shadow Read 검증:** 두 DB의 체크섬/행 수가 일치하는지 비동기 검증합니다.
4. **원자적 라우팅 전환 (Atomic Cutover):** 짧은 쓰기 일시 정지(수십 ms) 또는 트랜잭션 펜싱 하에 코디네이터(etcd/ZooKeeper)의 매핑을 `vshard 128..255 → DB5`로 전환한 뒤, 기존 DB1의 이동된 버킷 데이터를 비동기 삭제합니다.

### 3.3 디스크 스토리지 엔진: B-Tree vs LSM-Tree

```
[B-Tree (MySQL InnoDB, PostgreSQL)]           [LSM-Tree (RocksDB, Cassandra, LevelDB)]
   Page 단위로 디스크에서 In-Place 덮어쓰기          쓰기는 항상 메모리(MemTable) + 순차 WAL Append!
   ┌───────────────────────────┐                  Write ──▶ [WAL (Sequential Disk)] + [MemTable (RAM)]
   │     Root Page (4~16KB)    │                                  │ MemTable 가득 차면 Flush
   └──────┬───────────┬────────┘                                  ▼
     ┌────▼────┐ ┌────▼────┐                     [SSTable L0] ─▶ [SSTable L1] ─▶ [SSTable L2]
     │ Leaf P1 │ │ Leaf P2 │ (Random I/O!)         (Immutable 파일들, 백그라운드 Compaction 병합)
     └─────────┘ └─────────┘                       * 읽기 시 Bloom Filter로 불필요 SSTable 스킵!
```

| 비교 지표 | B-Tree (In-Place Update) | LSM-Tree (Append-Only + Compaction) |
| :--- | :--- | :--- |
| **쓰기 패턴** | **Random I/O** (인덱스 리프 페이지 찾아가 덮어쓰기 + Page Split) | **Sequential I/O** (WAL 순차 추가 + 메모리 적재 → 극한의 쓰기 처리량) |
| **읽기 패턴** | **예측 가능하고 빠름** (항상 트리 깊이 3~4홉, 키당 1곳만 존재) | 여러 레벨 SSTable 확인 필요 (**Bloom Filter** + Block Cache로 보완) |
| **Write Amplification** | 높음 (페이지 내 몇 바이트 수정에도 16KB 페이지 + WAL 이중 기록) | 낮음~중간 (단, 백그라운드 Compaction 시 디스크 대역폭 소모) |
| **Space Amplification** | 내부 페이지 단편화(Fragmentation ~30~50%) 발생 가능 | **높은 압축률** (불변 SSTable 블록 압축으로 스토리지 비용 크게 절감) |
| **운영 함정** | Write-heavy 테이블에 보조 인덱스 10개 걸면 쓰기 IOPS 급락 | **Compaction Storm:** 백그라운드 병합이 폭주할 때 읽기 p99 지연이 수십 배 튐 |
| **최적 워크로드** | 읽기 위주 OLTP, 범위 스캔, 예측 가능한 p99 응답이 필수인 RDBMS | 초당 수십만 건 쓰기(IoT 로그, 채팅 메시지, 시계열 메트릭, 키-밸류) |

---

## 4. 분산 합의(Raft), 분산 락, 그리고 Split-Brain 방어

### 4.1 Raft 합의 알고리즘 핵심 메커니즘

Paxos의 난해함을 극복하기 위해 설계된 **Raft**는 etcd(Kubernetes 상태 저장소), Consul, CockroachDB의 합의 엔진입니다.

1. **Leader Election (리더 선출):**
   - 클러스터는 반드시 **$2F + 1$개(홀수: 3, 5, 7대)**로 구성해 $F$대 장애까지 과반수($F+1$)를 유지합니다. (예: 3대면 1대 장애 허용, 5대면 2대 장애 허용. 4대는 3대와 마찬가지로 1대 장애만 허용하면서 합의 비용만 늘어나므로 비효율적!)
   - 모든 노드는 **Randomized Election Timeout(예: 150~300ms)**을 가지며, 리더의 Heartbeat가 끊겨 타임아웃이 먼저 만료된 노드가 임기 번호(`Term`)를 1 올려 Candidate가 되고 과반수 투표로 리더가 됩니다.
2. **Log Replication (로그 복제 & 커밋):**
   - 클라이언트의 모든 쓰기는 리더로 갑니다. 리더는 로컬 로그에 Append하고 팔로워들에게 `AppendEntries` RPC를 보냅니다.
   - **과반수($F+1$) 노드가 로그를 디스크에 기록한 순간** 그 엔트리는 **Committed** 상태가 되며, 리더는 상태 머신에 적용하고 클라이언트에 성공을 응답합니다.
3. **선형성 읽기(Linearizable Read) 주의:** 네트워크 분할로 소수 파티션에 고립된 구 리더가 자신의 로컬 메모리만 읽고 응답하면 Stale Read가 발생합니다. 따라서 리더는 읽기 요청 시에도 과반수 노드에 자신이 여전히 리더인지 확인하는 **Heartbeat(ReadIndex)**를 확인하거나 **Clock-Bounded Lease**를 사용해야 합니다.

### 4.2 분산 락(Distributed Lock)의 GC Stop-the-World 함정 & Fencing Token

Redis `SET lock_key token NX PX 10000` (또는 Redlock)으로 분산 락을 구현할 때 시니어 엔지니어조차 놓치는 치명적 경쟁 조건이 있습니다.

```
[GC Pause로 인한 분산 락 붕괴 시나리오]
Client 1 ──(1) Acquire Lock (TTL 10s)──▶ [Lock Service]
Client 1: (2) JVM GC Stop-the-World 발생! 15초간 프로세스 완전 정지...
[Lock Service]: 10초 경과 → Lock TTL 자동 만료 해제!
Client 2 ──(3) Acquire Lock 성공!──────▶ [Lock Service]
Client 2 ──(4) Write Data (최신 상태)──▶ [Storage / DB]
Client 1: (5) 15초 만에 GC에서 깨어남! 자신이 아직 락을 가졌다고 착각하고:
Client 1 ──(6) Write Stale Data! ──────▶ [Storage / DB]  💥 Client 2의 데이터를 조용히 덮어씀!
```

**완전한 해법 — Fencing Token (펜싱 토큰):**
- 락 서비스(ZooKeeper `zxid`/Sequential Node 또는 etcd `revision`)는 락을 발급할 때마다 **단조 증가하는 정수 토큰(예: `33`, `34`)**을 함께 발급합니다.
- Client 1은 토큰 `33`을, Client 2는 토큰 `34`를 받습니다.
- Client 2가 먼저 스토리지에 토큰 `34`로 쓰기를 완료하면, 스토리지는 해당 리소스의 `last_fencing_token = 34`를 기록합니다.
- 뒤늦게 깨어난 Client 1이 토큰 `33`을 들고 쓰기를 시도하면, 스토리지(DB)가 `33 < 34`임을 검증해 **즉각 거부(`409/412 Reject`)**합니다.
- **교훈:** 분산 락은 **"동시성 최적화(Efficiency: 중복 연산 줄이기)"** 용도일 뿐이며, **"데이터 정합성 보장(Correctness)"**을 위해서는 최종 스토리지 계층의 Fencing Token 검증(또는 DB Optimistic Version Check)이 반드시 결합되어야 합니다. (단순 Redis Redlock이 Martin Kleppmann에게 비판받은 핵심 이유가 바로 이 단조 증가 Fencing Token 보장이 없기 때문입니다.)

### 4.3 Split-Brain (스플릿 브레인) 방지 원칙

네트워크가 두 영역으로 끊겼을 때 양쪽 파티션 모두 상대가 죽었다고 오판해 스스로 Primary로 승격하면 데이터가 양쪽에서 갈라지는 **Split-Brain**이 발생합니다.
- **2노드 자동 페일오버 금지:** 2대의 DB 노드가 서로 Heartbeat만 체크해 자동 승격하면 네트워크 단절 순간 두 노드가 모두 Primary가 됩니다. 반드시 **제3의 독립 가용영역(AZ)에 Witness(Tie-breaker) 노드**를 두어 홀수 정족수(2/3)를 구성해야 합니다.
- **STONITH (Shoot The Other Node In The Head):** 소수 파티션에 속해 정족수를 잃은 구 리더는 즉시 자신의 쓰기 포트를 내리거나 전원/스토리지 접근 권한을 강제 회수당해야(Storage-level SCSI/Cloud IAM Fencing) 좀비 쓰기를 원천 차단할 수 있습니다.

---

## 5. Domain 2 핵심 의사결정 요약표

| 직면한 문제 / 시나리오 | 오답(피해야 할 선택) | Staff Architect 정답 |
| :--- | :--- | :--- |
| 사용자 글 작성 직후 새로고침 시 방금 쓴 글이 안 보임 | 전체 시스템에 Linearizability 강제 | **Read-Your-Writes (작성 직후 N초간 Primary 또는 LSN 비교 라우팅)** |
| $N=3$ Leaderless DB에서 최신 데이터 보장과 1대 장애 허용 | $W=1, R=1$ (최종 일관성만 허용) | **Quorum $W=2, R=2$ ($R+W>N$) + Read Repair + Merkle Tree** |
| 단조 증가 Timestamp 샤딩으로 마지막 샤드만 CPU 100% | 물리 DB 스펙 업그레이드 반복 | **Hash Sharding** 또는 **Compound Salted Key**로 쓰기 분산 |
| 10억 행 규모 IoT 로그 쓰기 폭주로 B-Tree IOPS 포화 | 보조 인덱스 추가 또는 Read Replica 증설 | **LSM-Tree 기반 스토리지 엔진**으로 전환 (Sequential WAL + SSTable) |
| JVM GC 멈춤 후 깨어난 워커가 분산 락 만료 데이터를 덮어씀 | 락 TTL을 10초에서 5분으로 늘림 | **단조 증가 Fencing Token 발급 + 스토리지 계층 토큰 검증** |
| 2대 DB 클러스터 네트워크 단절 시 양쪽 모두 Primary 승격 | Ping 타임아웃 재시도 횟수 증가 | **3대 홀수 구성(Witness 포함) Quorum + STONITH 펜싱** |


---

## 6. 심화 아키텍처 Deep Dive: 분산 시간, 격리 수준, 커넥션 풀링 & 해시 변형

### 6.1 물리적 시계 오차(Clock Skew)와 Spanner TrueTime vs Hybrid Logical Clock (HLC)

분산 DB에서 이벤트의 선후 관계를 타임스탬프로 판별할 때 가장 위험한 가정은 **"모든 서버의 시계가 정확히 일치한다"**는 믿음입니다.
- **NTP의 한계:** 일반 NTP(Network Time Protocol) 동기화 환경에서도 네트워크 비대칭 지연과 크리스탈 발진기 드리프트 때문에 서버 간 **수십~수백 밀리초(10~250ms)의 Clock Skew**가 흔히 발생하며, 심지어 윤초(Leap Second)나 NTP 보정 시 시간이 **거꾸로 점프(Backward Jump)**할 수도 있습니다.
- **LWW (Last-Write-Wins) 데이터 소실 함정:** Node A(시계가 50ms 빠름)가 `t=100.050`에 쓴 값을 Node B(시계가 정상)가 그보다 늦은 실제 시점에 `t=100.020`으로 덮어쓰면, 타임스탬프 비교상 `100.020 < 100.050`이므로 **더 나중에 발생한 쓰기가 조용히 무시(Silent Data Loss)**됩니다.
- **Google Spanner TrueTime (원자 시계 + GPS):** 각 데이터센터에 GPS 수신기와 루비듐 원자 시계를 배치해 시계 불확실성 구간 $[t_{\text{earliest}}, t_{\text{latest}}]$의 반경 $\epsilon$을 **7ms 미만(보통 1~7ms)**으로 묶습니다. Spanner는 커밋 시 불확실성 구간이 겹치지 않도록 **`Commit Wait`($2\epsilon$ 대기)**를 강제해 외부 일관성(External Consistency · Linearizability)을 물리 하드웨어 없이가 아니라 하드웨어로 달성합니다.
- **CockroachDB / YugabyteDB Hybrid Logical Clock (HLC):** 전용 GPS/원자 시계 없이 일반 클라우드 VM에서 동작해야 하므로, 물리 시간(`pt`)과 논리 카운터(`lc`)를 결합한 HLC를 사용합니다. 만약 수신한 메시지의 물리 시간이 내 시계보다 앞서면 내 물리 시간을 전진시키거나 논리 카운터를 증가시켜 **인과 순서(Causal Order)**를 깨지 않고, 시계 오차가 허용 상한(예: 500ms)을 넘으면 노드가 스스로 클러스터에서 탈퇴(Self-Shutdown)해 정합성을 보호합니다.

### 6.2 분산 트랜잭션 격리 수준: Read Committed vs Snapshot Isolation vs Serializable

| 격리 수준 | 해결하는 이상 현상 | 남는 이상 현상 | 구현 비용 및 대규모 DB 적용 |
| :--- | :--- | :--- | :--- |
| **Read Committed** | Dirty Read, Dirty Write 방지 | Non-repeatable Read, Phantom Read, **Write Skew** | 락 보유 최소화로 빠름 (PostgreSQL 기본값) |
| **Snapshot Isolation (MVCC / Repeatable Read)** | 트랜잭션 시작 시점 스냅샷 읽기로 Non-repeatable Read 방지 | **Write Skew (쓰기 편향)** 발생! (예: 당직 의사 2명이 동시에 "상대방이 남았으니 나만 빠지자"고 각자 다른 행을 UPDATE하면 0명 남음) | 읽기/쓰기 상호 블로킹 없음 (MVCC 버전 체인 유지). 단, Write Skew는 `SELECT FOR UPDATE`나 Serializable로 막아야 함 |
| **Serializable (SSI / 2PL)** | **Write Skew 포함 모든 동시성 이상 현상 차단** | 경합 시 트랜잭션 Abort(Serialization Failure `40001`) 재시도 필요 | CockroachDB / Spanner 기본 목표. 2PL은 락 대기가 길고, SSI(Serializable Snapshot Isolation)는 충돌 시 앱의 재시도 루프 필수 |

> **실전 Write Skew 사례:** 병원 당직 시스템에서 "최소 1명의 의사는 당직(on_call = true)이어야 한다"는 불변식이 있을 때, Alice와 Bob이 동시에 Snapshot Isolation 트랜잭션을 시작해 `SELECT COUNT(*) WHERE on_call = true`를 실행하면 둘 다 `2`를 읽습니다. 이어서 Alice는 자신의 행을 `false`로, Bob은 자신의 행을 `false`로 갱신하면 **서로 다른 행(Row)을 수정했기 때문에 Row-level Lock 충돌 없이 둘 다 커밋**되어 당직 의사가 0명이 됩니다! 이런 다중 행 불변식에는 반드시 **`SERIALIZABLE` 격리 수준**이나 상위 부모 행에 대한 **`SELECT ... FOR UPDATE`**를 사용해야 합니다.

### 6.3 RDBMS 커넥션 풀링(PgBouncer)과 Transaction Pooling 함정

PostgreSQL은 클라이언트 연결 1개당 독립 OS 프로세스를 포크(`fork`)하므로 동시 연결이 2,000~5,000개를 넘어가면 컨텍스트 스위칭과 메모리(`work_mem`)로 DB CPU가 붕괴합니다. 반면 서버리스(Lambda)나 마이크로서비스 파드 500대가 각각 커넥션 풀 20개씩만 열어도 `500 × 20 = 10,000`개 연결이 DB로 들이닥칩니다.

| PgBouncer 풀링 모드 | 작동 원리 | 장점 | 치명적 함정 (주의사항) |
| :--- | :--- | :--- | :--- |
| **Session Pooling** | 클라이언트 연결이 끊어질 때까지 백엔드 DB 커넥션 1개를 점유 | 모든 PostgreSQL 기능 호환 | 유휴 연결도 DB 슬롯을 계속 차지하므로 서버리스/대규모 MSA에서 커넥션 절감 효과 미미 |
| **Transaction Pooling** | **트랜잭션(`BEGIN..COMMIT`) 동안만** 백엔드 DB 커넥션을 할당하고 커밋 즉시 반환 | 수만 개 앱 연결을 **50~100개의 DB 커넥션**으로 다중화 (메모리·CPU 극적 절감) | **Prepared Statements, Session `SET` 변수, `LISTEN/NOTIFY`, Advisory Lock 사용 시 다른 세션 상태 오염/오류 발생!** (Prepared Statement는 PgBouncer 1.21+ 프로토콜 지원 또는 앱에서 비활성화 필요) |
| **Statement Pooling** | 단일 SQL 문장 단위로 반납 | 극단적 다중화 | 다중 문장 트랜잭션(`BEGIN..COMMIT`) 자체를 쓸 수 없어 OLTP에 부적합 |

### 6.4 Consistent Hashing vs Rendezvous Hashing (HRW) vs Maglev Hashing

해시 기반 라우팅/샤딩에는 Ring 기반 Consistent Hashing 외에 실무에서 자주 쓰이는 두 가지 대안이 있습니다.

| 알고리즘 | 핵심 아이디어 | 메모리·룩업 속도 | 노드 변경 시 재매핑 | 최적 사용처 |
| :--- | :--- | :---: | :---: | :--- |
| **Consistent Hashing + vnodes** | 해시 링에 서버당 $V$개 가상 노드 배치 후 이진 탐색 | 링 크기 $O(N \cdot V)$, 조회 $O(\log(NV))$ | 최소($1/N$) | Memcached, DynamoDB 파티셔닝 |
| **Rendezvous Hashing (HRW)** | 모든 서버 $i$에 대해 `hash(key, node_i)`를 계산해 **가장 큰 해시값**을 가진 노드 선택 | 가상 노드 불필요 $O(1)$ 메모리, 조회 $O(N)$ | 최소($1/N$), 링보다 완벽히 균등 | 노드 수 $N \le 100$인 소~중규모 서비스 디스커버리·샤드 라우터 |
| **Maglev Hashing (Google)** | 65,537 크기 고정 룩업 테이블을 순열(Permutation)로 채움 | 조회 **$O(1)$ 배열 인덱스**, 패킷당 수 나노초 | 거의 최소(~$1/N$) | **초고속 L4 로드밸런서** (패킷당 수천만 PPS 처리 시 이진 탐색조차 아낄 때) |

### 6.5 Read Replica Lag(복제 지연) 측정과 Circuit Breaker 연동

비동기 Read Replica를 여러 대 운영할 때 특정 Replica에 백업 작업이나 무거운 분석 쿼리가 돌아 **Replication Lag이 30초 이상** 벌어지면, 사용자들이 오래된 데이터를 보며 장애로 오인합니다.
- **자동 격리 메커니즘:** 앱 또는 프록시(ProxySQL/Vitess)가 각 Replica의 `pg_last_wal_replay_lsn()`(또는 `Seconds_Behind_Master`)을 1초 주기로 폴링해 Lag이 임계치(예: 2초)를 넘으면 해당 Replica를 읽기 로드밸런서 풀에서 일시 제외(Health Check Fail)합니다.
- **전부 지연 시 폴백 전략:** 모든 Replica가 지연되는 상황에서는 Read 트래픽까지 Primary로 전부 넘기면 Primary가 함께 사망하므로, **Read-Your-Writes가 필수인 핵심 조회만 Primary로 보내고**, 일반 목록/피드 조회는 지연된 Replica에서 서빙하거나 캐시 폴백으로 버텨야 전체 DB 연쇄 붕괴를 막습니다.


### 6.6 Lamport Clock vs. Vector Clock (버전 벡터) & Multi-Paxos vs. Raft

분산 Leaderless 스토리지에서 동시 쓰기가 발생했을 때 단순 물리 시계(NTP)에 의존하지 않고 인과 관계를 추적하는 핵심 도구입니다.

| 비교 항목 | Lamport Timestamp | Vector Clock / Version Vector |
| :--- | :--- | :--- |
| **구조** | 단일 정수 카운터 `C` (메시지 교환마다 `max(local, msg) + 1`) | 노드별 카운터 벡터 `[N1: 2, N2: 1, N3: 0]` |
| **핵심 성질** | `A → B` (인과 관계)이면 `C(A) < C(B)` 성립 | 벡터 비교로 **인과 순서(`A < B`)**와 **동시 충돌(`A || B`)**을 모두 정확히 판별 |
| **역방향 판별 한계** | `C(A) < C(B)`라고 해서 반드시 `A`가 `B`의 원인이라는 보장은 없음 (동시 이벤트 구분 불가) | 두 벡터가 어느 한쪽도 지배(Dominate)하지 못하면 **동시 수정(Sibling)임을 100% 탐지** |
| **실무 적용** | CockroachDB HLC 인과 보정, 분산 로그 부분 정렬 | Dynamo, Riak의 동시 쓰기 Sibling 감지 및 클라이언트 측 병합(예: 장바구니 합집합) |

- **Multi-Paxos vs. Raft 실무 비교:** 이론적으로 두 프로토콜 모두 과반수 정족수($F+1$ / $2F+1$) 기반 상태 머신 복제(SMR)로 안전성(Safety)이 동등합니다. 다만 Classic Paxos는 임의의 로그 슬롯을 비순차적으로 합의할 수 있어 구현과 리더 선출 규칙이 모호했던 반면, **Raft**는 **1) 엄격한 순차 로그 커밋**, **2) 가장 최신 로그를 가진 노드만 리더로 당선되는 선출 제약**, **3) 명확한 리더십 전환**으로 분해(Decomposition)해 엔지니어링 구현 복잡도와 버그 가능성을 대폭 낮췄습니다.


### 6.7 분산 DB 장애 복구 지표 (RPO / RTO) & Multi-Region Active-Passive vs Active-Active

글로벌 프로덕션 스토리지 아키텍처 설계 시 "고가용성"이라는 모호한 말 대신 반드시 **RPO(Recovery Point Objective: 허용 가능한 최대 데이터 손실 시간)**와 **RTO(Recovery Time Objective: 장애 감지 후 서비스 복구까지 최대 허용 시간)**를 정량화해야 합니다.

| DR 토폴로지 | 목표 RPO / RTO | 비용 & 쓰기 지연 | Staff Architect 주의사항 |
| :--- | :---: | :--- | :--- |
| **Backup & Restore (S3 스냅샷)** | RPO ~수시간 / RTO ~수시간 | 최저 비용, 평시 지연 0 | 대규모 테라바이트 DB 스냅샷 복원 후 디스크 Lazy-Loading(EBS Warm-up)으로 초기 읽기 지연이 급증함 |
| **Warm Standby + Cross-Region Read Replica** | RPO 수초(Async) / RTO 1~5분 | 중간 비용, 평시 로컬 쓰기 빠름 | 승격(Promote) 시 비동기 복제 지연분(최근 수초 쓰기)이 유실될 수 있으며, DNS TTL로 클라이언트 재접속 지연 발생 |
| **Multi-Region Active-Active (Spanner / CockroachDB)** | **RPO = 0 / RTO < 10초** | 최고 비용(2~3배), **대륙 간 합의 RTT(130ms+) 감수** | 사용자 홈 리전 어피니티(Geo-Partitioning)로 각 대륙 유저 데이터를 해당 대륙 리더에 배치하지 않으면 모든 쓰기가 130ms 이상 걸림 |
