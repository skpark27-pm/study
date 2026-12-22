# Domain 1: Kafka 아키텍처 · KRaft · 저장소 (25%)

**Domain 1 (25%)**은 Apache Kafka 클러스터의 중추인 **브로커와 KRaft 메타데이터 쿼럼 아키텍처, 토픽·파티션·세그먼트의 디스크 물리 저장 구조, Zero-Copy 기반 I/O 최적화, Leader-Follower 복제 및 ISR 내구성 메커니즘, 그리고 Log Compaction 및 Tiered Storage**를 다룹니다. 이 영역은 뒤이어 배울 Producer/Consumer 내구성(Domain 2)과 운영 안정성(Domain 4)의 근간이 됩니다.

> **핵심 포인트:** Kafka가 초당 수백만 건의 이벤트를 밀리초 단위 지연으로 처리하면서도 디스크에 테라바이트급 데이터를 안전하게 저장하는 비결은 **"파티션 기반 수평 분할 + 순차 디스크 쓰기 + OS Page Cache & Zero-Copy + ISR 기반 과반 복제"**의 조화에 있습니다.

---

## 1. 브로커 · KRaft 쿼럼 · 컨트롤러 아키텍처

### 1.1 ZooKeeper 제거와 KRaft (Kafka Raft Metadata Mode)의 등장

초기 Apache Kafka는 브로커 목록, 컨트롤러 선출, 토픽/파티션 메타데이터, ACL, 쿼터 정보를 **Apache ZooKeeper**에 저장했습니다. 그러나 클러스터 규모가 커지면서 ZooKeeper 기반 구조는 치명적인 병목에 부딪혔습니다.

- **이중 시스템 운영 부담:** Kafka 외에 별도의 ZooKeeper 앙상블(보안, 모니터링, 업그레이드, JVM 튜닝)을 함께 관리해야 했습니다.
- **메타데이터 동기화 불일치(Split-Brain 위험):** 컨트롤러가 ZooKeeper에서 변경 이벤트를 읽고 다시 각 브로커에 푸시하는 비동기 경로 때문에 컨트롤러 메모리와 ZooKeeper 상태가 일시적으로 어긋나는 현상이 발생했습니다.
- **컨트롤러 페일오버 병목:** 수십만 개 파티션을 가진 클러스터에서 Active Controller가 장애 나면 새 컨트롤러가 ZooKeeper에서 모든 파티션 상태를 다시 읽어 들이는 데 수 분이 소요되어 장애 복구가 늦어졌습니다.

Kafka 3.3에서 프로덕션 레디가 되고 Kafka 4.0에서 유일한 모드가 된 **KRaft(Kafka Raft)**는 메타데이터를 외부 ZooKeeper 대신 **Kafka 자체 내부 단일 파티션 토픽인 `__cluster_metadata`**에 이벤트 로그 형태로 저장하고, 컨트롤러 노드들이 Raft 합의 알고리즘으로 직접 복제·합의합니다.

| 비교 항목 | ZooKeeper 기반 레거시 모드 (Kafka < 4.0) | KRaft 모드 (Kafka 3.3+ 표준 / 4.0 유일) |
| :--- | :--- | :--- |
| **메타데이터 저장소** | 외부 Apache ZooKeeper 앙상블 | 내부 `__cluster_metadata` 토픽 (Event-Sourced Raft Log) |
| **메타데이터 동기화 방식** | Controller가 ZK Watch 후 브로커에 푸시 | 브로커가 Active Controller로부터 **Pull(Fetch) 방식**으로 스냅샷+델타 로그 복제 |
| **지원 가능 파티션 수** | 클러스터당 수십만 개 수준에서 페일오버 지연 급증 | **수백만 개 파티션** 확장 가능 |
| **컨트롤러 페일오버 속도** | 수십 초 ~ 수 분 (ZK 전체 상태 재로딩) | **밀리초 ~ 수 초 이내** (Standby Controller가 이미 메모리에 인메모리 캐시 보유) |
| **보안 및 운영 복잡도** | Kafka + ZooKeeper 별도 인증/TLS/모니터링 | 단일 Kafka 프로세스, 단일 보안·설정 모델 |

### 1.2 KRaft 노드 역할: Combined Mode vs Isolated Mode

KRaft 클러스터에서는 `process.roles` 설정을 통해 각 노드의 역할을 지정합니다.

- **Combined Mode (`process.roles=broker,controller`):** 하나의 JVM 프로세스가 클라이언트 요청을 처리하는 Broker 역할과 메타데이터 쿼럼에 참여하는 Controller 역할을 동시에 수행합니다. 개발 환경, 테스트, 리소스가 제한된 소규모 클러스터(3노드 구성 등)에 적합합니다.
- **Isolated Mode (Dedicated Controllers + Brokers):** 메타데이터 합의를 담당하는 **전용 Controller 노드(`process.roles=controller`) 3대 또는 5대**와 실제 데이터 읽기/쓰기를 담당하는 **Broker 노드(`process.roles=broker`) N대**를 물리적으로 분리합니다.

> **시험 함정:** 프로덕션 대규모 클러스터에서 Combined 모드를 쓰면 어떤 문제가 생길까요? 대용량 Produce/Fetch 트래픽으로 Broker의 디스크 I/O, 네트워크 대역폭, 또는 JVM GC Pause가 발생할 때 같은 프로세스의 Controller 스레드까지 지연되어 Raft 리더 선출 타임아웃이나 클러스터 전체 메타데이터 지연으로 번집니다. 따라서 **프로덕션 고가용성은 Isolated Mode(전용 Controller 3대/5대 분리)**가 정답입니다.

#### KRaft 쿼럼 정족수(Quorum) 공식

Raft 합의는 과반수(Majority) 동의를 요구하므로 컨트롤러 노드 수 `N`은 반드시 **홀수(3 또는 5)**로 구성해야 장애 허용 대비 비용 효율이 극대화됩니다.
- `N = 3`: 과반수 2대 필요 → **최대 1대 장애 허용**
- `N = 5`: 과반수 3대 필요 → **최대 2대 장애 허용**
- `N = 4`: 과반수 3대 필요 → 최대 1대 장애 허용 (3대와 장애 허용력이 동일하므로 4대는 비효율)

```properties
# KRaft 전용 Controller 설정 예시 (server.properties)
process.roles=controller
node.id=1
controller.quorum.voters=1@ctrl1:9093,2@ctrl2:9093,3@ctrl3:9093
listeners=CONTROLLER://:9093
controller.listener.names=CONTROLLER
metadata.log.dir=/var/lib/kafka/metadata

# KRaft 전용 Broker 설정 예시 (server.properties)
process.roles=broker
node.id=101
controller.quorum.voters=1@ctrl1:9093,2@ctrl2:9093,3@ctrl3:9093
listeners=PLAINTEXT://:9092
advertised.listeners=PLAINTEXT://broker101.internal:9092
controller.listener.names=CONTROLLER
log.dirs=/var/lib/kafka/data
```

### 1.3 Active Controller 선출과 Unclean Leader Election

클러스터 전체에는 단 하나의 **Active Controller**가 존재하며, 파티션 리더 선출, 브로커 장애 감지, 토픽 생성/삭제, ISR 변경 기록을 총괄합니다. 만약 클러스터 모니터링 지표 `ActiveControllerCount`의 전체 브로커/컨트롤러 합계가 0이거나 2 이상이면 심각한 장애 상태입니다.

파티션의 기존 Leader 브로커가 다운되었을 때, Active Controller는 해당 파티션의 **ISR(In-Sync Replicas)** 목록에서 다음 Leader를 선출합니다. 만약 모든 ISR 멤버가 동시에 다운되었다면 어떻게 될까요? 이때 `unclean.leader.election.enable` 설정이 운명을 가릅니다.

| 설정값 | 동작 방식 | CAP 트레이드오프 | 적합한 워크로드 |
| :--- | :--- | :--- | :--- |
| `unclean.leader.election.enable=false` (기본값, 프로덕션 권장) | ISR 중 최소 1대가 살아 돌아올 때까지 파티션을 오프라인(`OfflinePartitionsCount > 0`)으로 대기 | **일관성(Consistency) / 무유실 우선**, 가용성 희생 | 주문, 결제, 원장, CDC, 핵심 비즈니스 이벤트 |
| `unclean.leader.election.enable=true` | ISR 밖의 뒤처진 Follower라도 먼저 살아나면 즉시 Leader로 승격 | **가용성(Availability) 우선**, **데이터 유실 및 오프셋 역전 발생** | 실시간 텔레메트리, 유실 허용 메트릭 수집 |

### 1.4 Bootstrap Servers · Metadata Discovery & Rack Awareness

클라이언트(Producer/Consumer)는 브로커와 통신할 때 `bootstrap.servers`에 2~3개 이상의 브로커 주소를 지정합니다.
1. 클라이언트는 목록 중 연결 가능한 임의의 브로커에 `MetadataRequest`를 보냅니다.
2. 해당 브로커는 클러스터 내 모든 브로커 주소와 요청 토픽의 각 **파티션 Leader 위치**가 담긴 `MetadataResponse`를 반환합니다.
3. 이후 클라이언트는 중간 프록시 없이 **해당 파티션의 Leader 브로커에 직접** Produce/Fetch 소켓 연결을 맺습니다. (단, `advertised.listeners`가 클라이언트가 실제 접근 가능한 호스트명/IP로 설정되어 있어야 합니다.)

**Rack Awareness (`broker.rack`):** 클라우드 환경에서 3개의 브로커가 모두 같은 가용 영역(AZ-a)에 있고 `replication.factor=3`으로 복제하면 AZ-a 전체 정전 시 3개 레플리카가 한꺼번에 죽습니다. 각 브로커에 `broker.rack=ap-northeast-2a`, `2b`, `2c`를 설정하면 컨트롤러가 파티션의 레플리카들을 서로 다른 랙(AZ)에 자동 분산 배치해 단일 AZ 장애에도 무중단 가용성을 보장합니다.

---

## 2. 토픽 · 파티션 · 세그먼트 물리 저장 구조

### 2.1 토픽과 파티션의 Append-Only 불변 로그 모델

**토픽(Topic)**은 논리적 이벤트 카테고리이며, 실제 저장과 병렬 처리의 물리 단위는 **파티션(Partition)**입니다. 각 파티션은 0부터 단조 증가하는 정수 **오프셋(Offset)**을 부여받는 불변(Immutable)의 Append-Only 로그 시퀀스입니다.

```
Topic: orders.events (3 Partitions)
Partition 0: [0] [1] [2] [3] [4] ... -> (순서 엄격 보장, 불변)
Partition 1: [0] [1] [2] ...
Partition 2: [0] [1] [2] [3] ...
```

**순서 보장의 정확한 범위:**
- Kafka는 **단일 파티션 내부에서만** 메시지가 기록된 순서를 엄격히 보장합니다. 토픽 전체(파티션 0, 1, 2 간)의 전역 순서는 보장되지 않습니다.
- 동일 비즈니스 엔티티(예: `customer_id=C100`의 주문 생성→결제→취소)의 순서를 지키려면 반드시 메시지 **Key**를 지정해야 합니다. 기본 파티셔너는 `murmur2(key) % numPartitions` 해시 연산으로 동일 키를 항상 동일 파티션으로 보냅니다.

> **시험 함정:** 운영 중 트래픽이 증가해 토픽의 파티션 수를 6개에서 12개로 증설했습니다(`kafka-topics.sh --alter --partitions 12`). 이때 두 가지 치명적 주의점이 있습니다.
> 1. **키 해시 매핑 변경:** `murmur2(key) % 6`과 `murmur2(key) % 12`의 결과가 달라지므로 증설 이후 발행된 동일 키 메시지가 다른 파티션으로 들어가 기존 메시지와 소비 순서가 뒤섞일 수 있습니다.
> 2. **파티션 축소 불가:** Kafka는 파티션 수를 늘릴 수는 있어도 **기존 토픽의 파티션 수를 줄이는 것은 불가능**합니다. 줄이려면 새 토픽을 만들어 마이그레이션해야 합니다.

### 2.2 물리 디스크 구조: 세그먼트(Log Segment) 롤링

브로커의 `log.dirs` 아래에는 `<topic>-<partition>` 디렉토리가 생성되며, 파티션 데이터를 하나의 거대한 파일에 쓰지 않고 **세그먼트(Segment)**라는 여러 파일 조각으로 나누어 저장합니다.

```text
/var/lib/kafka/data/orders.events-0/
├── 00000000000000000000.log        # 실제 메시지 배치와 페이로드 데이터
├── 00000000000000000000.index      # 오프셋 -> .log 파일 내 물리 바이트 위치 매핑 (희소 인덱스)
├── 00000000000000000000.timeindex  # 타임스탬프 -> 오프셋 매핑 (시간 기반 시크용)
├── 00000000000001048576.log        # 오프셋 1048576부터 시작하는 두 번째 세그먼트
├── 00000000000001048576.index
├── 00000000000001048576.timeindex
└── leader-epoch-checkpoint         # Leader Epoch별 시작 오프셋 기록
```

**세그먼트 핵심 규칙:**
1. **Active Segment:** 현재 새로운 메시지가 추가(Append)되고 있는 가장 마지막 세그먼트 1개만이 Active 상태입니다.
2. **세그먼트 롤링 조건:** Active Segment의 크기가 `segment.bytes`(기본 **1GB**)에 도달하거나, 첫 메시지 기록 후 `segment.ms`(기본 **7일**)가 경과하면 현재 세그먼트를 닫고 새 세그먼트를 엽니다. (또는 인덱스 파일 크기 `segment.index.bytes` 10MB 도달 시에도 롤링됩니다.)
3. **삭제 및 컴팩션 대상 제약:** 보존 기간(`retention.ms`) 만료 삭제나 Log Compaction은 **오직 닫힌(Inactive) 세그먼트에만** 적용됩니다. **Active Segment는 보존 기간이 지났더라도 롤링되기 전까지는 절대 삭제되거나 압축되지 않습니다.**
4. **희소 인덱스(Sparse Index):** `.index` 파일은 모든 오프셋이 아니라 `index.interval.bytes`(기본 4KB)마다 한 번씩 기록하므로 메모리(OS Page Cache) 점유가 작으면서도 이진 탐색 + 순차 스캔으로 O(log N) 수준의 빠른 오프셋 탐색이 가능합니다.

### 2.3 파티션 수 산정(Sizing) 트레이드오프

파티션 수는 많을수록 컨슈머 병렬 처리량이 높아지지만 무조건 늘리면 역효과가 납니다.

- **목표 처리량 기반 계산:** `Partitions >= max(Target_Throughput / Producer_Partition_Throughput, Target_Throughput / Consumer_Partition_Throughput)`
- **과다 파티션의 비용:**
  - **파일 디스크립터(FD) 고갈:** 파티션마다 최소 `.log`, `.index`, `.timeindex` 3개 이상의 파일 핸들을 열므로 브로커 `ulimit -n` 설정이 중요합니다.
  - **Producer 메모리 단편화:** Producer는 파티션별로 `batch.size` 버퍼를 유지하므로 파티션이 너무 많으면 배치가 다 차기 전에 조기 플러시되거나 `buffer.memory` 압박을 받습니다.
  - **종단 간 지연(E2E Latency) 및 장애 복구:** 브로커당 파티션이 수만 개를 넘기면 복제 스레드 부하와 장애 시 리더 전환 시간이 증가합니다.

### 2.4 순차 디스크 I/O · OS Page Cache · Zero-Copy (`sendfile`)

"디스크는 느리고 메모리는 빠르다"는 통념과 달리, 최신 OS에서 **순차 디스크 쓰기/읽기(Sequential I/O)**는 랜덤 메모리 접근에 버금가는 높은 처리량을 냅니다. Kafka는 이를 극대화하기 위해 두 가지 커널 기술을 적극 활용합니다.

1. **OS Page Cache 우선 전략:** Kafka 브로커는 JVM Heap에 메시지 데이터를 캐싱하지 않습니다. JVM GC(Garbage Collection) Stop-the-World 현상을 피하기 위해 **브로커 JVM Heap은 4~6GB 정도로 작게 유지**하고, 서버 물리 메모리(예: 64GB RAM)의 대부분을 **OS 커널의 Page Cache**로 비워 둡니다. Producer가 쓴 최신 메시지는 Page Cache에 즉시 기록되며(지연 없는 읽기 가능), OS 백그라운드 플러시가 순차적으로 디스크에 내려씁니다.
2. **Zero-Copy (`sendfile()` 시스템 콜):**
   - **일반 전송(4번 복사, 4번 컨텍스트 스위칭):** `Disk → OS Page Cache → JVM User Space Buffer → Kernel Socket Buffer → NIC`
   - **Kafka Zero-Copy(2번 복사, 유저 공간 복사 0번):** `Disk → OS Page Cache → (DMA로 직접) NIC Buffer`
   - 이를 통해 Consumer가 수백 MB/s 속도로 읽더라도 브로커 JVM CPU와 메모리 복사 비용이 거의 들지 않습니다.

> **시험 함정:** SSL/TLS 암호화(`SSL` 또는 `SASL_SSL` 리스너)를 활성화하면 브로커가 유저 공간 JVM(또는 OpenSSL 엔진)으로 바이트를 올려 암호화해야 하므로 **Zero-Copy(`sendfile`)가 비활성화**됩니다. 따라서 보안 클러스터 사이징 시에는 브로커 CPU 여유분을 반드시 추가 확보해야 합니다.

---

## 3. 복제(Replication) · ISR · `min.insync.replicas` 내구성

### 3.1 Leader-Follower 모델과 ISR (In-Sync Replicas)

Kafka는 토픽 생성 시 `replication.factor`(RF)만큼 각 파티션의 레플리카를 서로 다른 브로커에 배치합니다. 그중 1개가 **Leader**, 나머지가 **Follower**입니다.

- **쓰기와 읽기 경로:** 모든 Producer 쓰기는 **Leader**로만 전송됩니다. 기본 Consumer 읽기 역시 **Leader**에서 수행됩니다(단, KIP-392 Follower Fetching 예외).
- **Follower 복제:** 각 Follower는 마치 일반 Consumer처럼 Leader에게 주기적으로 `FetchRequest`를 보내 새 메시지를 당겨와(Pull) 자신의 로컬 로그에 기록합니다.
- **ISR(In-Sync Replicas):** Leader 자신을 포함해 Leader의 최신 로그를 일정 시간 이내에 따라잡고 있는(동기화된) 레플리카들의 집합입니다. 판단 기준은 `replica.lag.time.max.ms`(기본 **30초**)입니다. Follower가 네트워크 단절, 디스크 정체, 긴 GC Pause 등으로 30초 이상 Leader에게 Fetch 요청을 못 보내거나 최신 오프셋을 따라잡지 못하면 Leader가 해당 Follower를 **ISR에서 제외(Shrink)**하고 컨트롤러에 보고합니다. 이후 Follower가 따라잡으면 다시 ISR에 합류(Expand)합니다.

### 3.2 `acks=all` + `min.insync.replicas` + `replication.factor` 내구성 공식

데이터 무유실(Zero Data Loss)을 보장하기 위해 시험과 실무에서 가장 중요하게 출제되는 3요소 조합입니다.

| `replication.factor` | `min.insync.replicas` | Producer `acks` | 최대 허용 브로커 장애 | 장애 시 동작 및 평가 |
| :---: | :---: | :---: | :---: | :--- |
| **3** | **2** | **`all` (-1)** | **1대 장애 허용** | **프로덕션 황금 표준:** 1대 죽어도 ISR=2이므로 정상 쓰기 계속 & 무유실 보장. 2대 죽으면 `NotEnoughReplicasException`으로 쓰기 차단(유실 방지). |
| **3** | **1** (기본값!) | **`all` (-1)** | 2대 장애 허용 | **함정 구성:** 2대가 죽어 Leader 혼자 남았을 때도 `acks=all` 쓰기가 성공함! 그 직후 마지막 Leader마저 영구 파손되면 방금 성공 응답을 준 메시지가 유실됨. |
| **3** | **3** | **`all` (-1)** | **0대 (장애 불가!)** | **가용성 붕괴 함정:** 브로커 1대만 롤링 재시작해도 ISR=2 < 3 이 되어 모든 `acks=all` 쓰기가 중단됨. |
| **3** | **2** | **`1`** | 1대 장애 허용(유실 위험) | **Producer 함정:** `min.insync.replicas`는 오직 `acks=all`일 때만 검사됨! `acks=1`이면 Leader 단독 기록 후 즉시 성공을 반환하므로 팔로워 복제 전 Leader 장애 시 유실됨. |

> **핵심 포인트:** `min.insync.replicas`는 브로커/토픽 수준 설정이고 `acks`는 Producer 수준 설정입니다. 둘은 반드시 함께 맞춰야 하며, 공식처럼 **`replication.factor = 3`, `min.insync.replicas = 2`, `acks = all`, `unclean.leader.election.enable = false`** 네 가지를 세트로 기억하세요.

### 3.3 High Watermark (HW) · Log End Offset (LEO) & Leader Epoch

복제 과정에서 각 레플리카가 가진 로그의 끝과 소비자가 안전하게 읽을 수 있는 경계는 다릅니다.

- **LEO (Log End Offset):** 각 레플리카(Leader 및 각 Follower)의 로컬 로그에 물리적으로 기록된 다음 쓰기 오프셋(마지막 오프셋 + 1)입니다.
- **High Watermark (HW):** **현재 ISR에 속한 모든 레플리카가 공통으로 복제를 완료한 최대 오프셋 경계**입니다. 즉 `HW = min(LEO of all ISR replicas)`입니다.
- **Consumer 가시성 규칙:** Consumer는 오직 **HW 미만(`offset < HW`)의 메시지(Committed Messages)**만 읽을 수 있습니다. 아직 Follower들에게 복제되지 않은 Leader의 최신 메시지(`HW <= offset < LEO`)는 읽을 수 없으므로 Leader가 갑자기 죽어도 Consumer가 이미 읽은 메시지가 사라지는 현상(Dirty Read)을 막습니다.
- **Leader Epoch (KIP-101):** 과거 Kafka는 리더 전환 시 새 리더의 HW를 기준으로 Follower 로그를 잘라냈기(Truncate) 때문에, 네트워크 순단 후 두 레플리카가 동시에 재시작하는 특수 상황에서 데이터 유실이나 서로 다른 내용이 같은 오프셋에 들어가는 **Log Divergence(로그 분기)**가 발생할 수 있었습니다. 이를 해결하기 위해 각 리더 세대 번호(`Leader Epoch`)와 시작 오프셋을 `leader-epoch-checkpoint`에 기록해 정확히 분기점을 찾아 안전하게 절단하도록 개선되었습니다.

### 3.4 Follower Fetching (KIP-392 Rack-Aware Consumer Fetch)

멀티 AZ 클라우드 환경(예: AWS 3개 AZ에 브로커 분산)에서는 Consumer가 다른 AZ에 있는 Partition Leader로부터 데이터를 읽을 때마다 **Cross-AZ 네트워크 전송 비용($0.01~$0.02/GB)**이 발생합니다.

Kafka 2.4(KIP-392)부터는 브로커와 컨슈머 설정을 통해 **같은 랙(AZ)에 위치한 최신 Follower로부터 직접 소비**할 수 있습니다.

```properties
# 브로커 설정 (server.properties)
broker.rack=us-east-1a
replica.selector.class=org.apache.kafka.common.replica.RackAwareReplicaSelector

# 컨슈머 설정 (consumer.properties)
client.rack=us-east-1a
```

- **제약사항:** Follower Fetching은 **Consumer 읽기 전용** 최적화입니다(Producer는 여전히 무조건 Leader에 씁니다). 또한 데이터 정합성(HW 이하만 소비)은 그대로 유지되지만 Follower 복제 주기만큼 수 밀리초의 미세한 읽기 지연이 추가될 수 있습니다.

---

## 4. 보존 정책 · Log Compaction · Tiered Storage

Kafka는 큐가 아니라 로그이므로 데이터가 얼마나 오래, 어떤 형태로 남을지 토픽의 `cleanup.policy`로 결정합니다.

### 4.1 Time/Size 기반 삭제 정책 (`cleanup.policy=delete`)

이벤트 스트림의 기본 정책으로, 지정된 시간이나 크기 한도를 초과한 비활성 세그먼트를 백그라운드 스레드(`log.retention.check.interval.ms`, 기본 5분)가 삭제합니다.

| 설정 키 | 기본값 | 의미 및 주의사항 |
| :--- | :--- | :--- |
| `retention.ms` (브로커 `log.retention.hours`) | 7일 (`604800000` ms) | 세그먼트 내 **가장 마지막 메시지의 타임스탬프** 기준으로 만료 판정. `-1`이면 무제한 보존. |
| `retention.bytes` (브로커 `log.retention.bytes`) | `-1` (무제한) | **토픽 전체가 아니라 파티션당(Per-Partition) 최대 바이트 한도!** 파티션 10개에 10GB면 레플리카 제외 100GB 사용. |

### 4.2 Log Compaction (`cleanup.policy=compact`) 및 Tombstone

사용자 프로필 변경, 상품 가격표, 계좌 잔고 스냅샷, Kafka Connect 오프셋(`offset.storage.topic`), Schema Registry(`_schemas`), Consumer 오프셋(`__consumer_offsets`)처럼 **"과거 전체 변경 이력이 아니라 각 Key의 가장 최신 상태만 영구 보존"**해야 하는 토픽에는 `cleanup.policy=compact`를 사용합니다.

```text
Compaction 전 파티션 로그:
[Offset 0: K1=v1] [Offset 1: K2=v1] [Offset 2: K1=v2] [Offset 3: K3=v1] [Offset 4: K2=null]

Compaction 후 (비활성 세그먼트 정리 시):
[Offset 2: K1=v2] [Offset 3: K3=v1] [Offset 4: K2=null (Tombstone)]
  -> K1의 옛 값(v1)은 제거되고 최신 값(v2)만 남음!
  -> K2는 Tombstone(Value=null)으로 마킹되어 delete.retention.ms(기본 24h) 후 완전 소멸!
```

**Log Compaction 핵심 규칙 (시험 단골):**
1. **Non-Null Key 필수:** 컴팩션 대상 토픽의 모든 메시지는 Key를 가져야 합니다. Key가 `null`인 메시지가 들어오면 Log Cleaner 스레드가 예외로 중단될 수 있습니다.
2. **오프셋 불변 및 단조 증가:** 컴팩션은 중간의 낡은 오프셋만 건너뛰고 새 오프셋을 재부여하지 않습니다(오프셋 `0, 1`이 지워져도 `2, 3, 4`는 그대로 유지).
3. **Tombstone과 `delete.retention.ms`:** 특정 Key를 논리적/물리적으로 삭제하려면 Value가 `null`인 **Tombstone** 메시지를 발행합니다. Consumer들이 삭제 사실을 인지할 수 있도록 Tombstone은 즉시 지워지지 않고 `delete.retention.ms`(기본 **24시간**) 동안 유지된 후 다음 컴팩션 사이클에서 완전히 사라집니다.
4. **비동기 백그라운드 실행:** 컴팩션은 매 쓰기마다 즉시 일어나지 않습니다. Active Segment는 건드리지 않으며, 비활성 세그먼트에서 미압축(Dirty) 비율이 `min.cleanable.dirty.ratio`(기본 `0.5`, 즉 50% 이상이 중복/더티 상태)를 넘고 `min.compaction.lag.ms`가 지났을 때 `log.cleaner` 스레드가 실행합니다. 따라서 컴팩션 토픽을 읽는 Consumer도 같은 Key의 옛날 값을 중복해서 받을 수 있으므로 멱등적 Upsert로 처리해야 합니다.

### 4.3 Hybrid Retention (`cleanup.policy=compact,delete`)

두 정책을 콤마로 결합해 `cleanup.policy=compact,delete`를 설정할 수 있습니다. 이 경우 동일 키의 중복 값은 컴팩션으로 줄이되, `retention.ms`(예: 90일)가 지난 세그먼트는 아예 삭제되어 디스크가 무한정 커지는 것을 막습니다. 단, 마스터 상태 토픽(`__consumer_offsets`, `_schemas`, KTable Changelog 등)에는 절대 `delete`를 섞으면 안 됩니다.

### 4.4 Tiered Storage (KIP-405: Remote Storage 오프로딩)

전통적인 Kafka는 컴퓨팅(브로커 CPU/RAM)과 스토리지(브로커 로컬 EBS/NVMe SSD)가 강결합되어 있어, 데이터 보존 기간을 7일에서 1년으로 늘리려면 브로커 디스크와 브로커 대수를 함께 증설해야 했고 브로커 장애 복구·리밸런스 시 수 TB 복제 부담이 컸습니다.

**Tiered Storage(Kafka 3.6+ Early Access / 3.9+ Production Ready)**는 롤링이 완료된 비활성 세그먼트를 AWS S3, GCS, Azure Blob 같은 **원격 객체 스토리지(Remote Tier)**로 자동 오프로드합니다.

| 보존 설정 | 역할 및 특징 |
| :--- | :--- |
| `remote.storage.enable=true` | 해당 토픽에 Tiered Storage 활성화 |
| `local.retention.ms` / `local.retention.bytes` | 브로커 로컬 디스크(Hot Tier)에 유지할 기간/크기 (예: 24시간 또는 10GB). 이 한도를 넘은 비활성 세그먼트는 로컬에서 지워지고 원격 스토리지에서만 읽힘. |
| `retention.ms` / `retention.bytes` | 로컬 + 원격을 합산한 **전체 논리 보존 기간/크기** (예: 365일). 반드시 `local.retention.* <= retention.*` 여야 함. |

- **아키텍처 이점:** 실시간 트래픽(Tail Read)은 여전히 OS Page Cache와 로컬 SSD에서 초저지연으로 처리되고, 과거 배치 리플레이(Catch-up Read)는 원격 S3에서 직접 읽어 실시간 프로듀서/컨슈머 성능에 미치는 영향을 최소화하며 브로커 재시작/파티션 이동 시 복사량도 로컬 티어 분량으로 대폭 축소됩니다.

---

## 5. 실전 토픽·세그먼트 CLI & 브로커 동적 튜닝 가이드

CCDAK 시험과 실무 장애 대응에서는 `kafka-topics.sh`, `kafka-configs.sh`, `kafka-log-dirs.sh`, `kafka-dump-log.sh` 등 코어 CLI 도구의 역할과 주요 토픽 파라미터를 정확히 구분해 사용할 수 있어야 합니다.

### 5.1 핵심 토픽·로그 점검 CLI 치트시트

```bash
# 1. Log Compaction + Hybrid Retention 토픽 생성 예시
kafka-topics.sh --bootstrap-server broker1:9092 \
  --create --topic customer.profiles \
  --partitions 12 --replication-factor 3 \
  --config cleanup.policy=compact \
  --config min.insync.replicas=2 \
  --config delete.retention.ms=86400000 \
  --config min.cleanable.dirty.ratio=0.5

# 2. 토픽 동적 설정 변경 (브로커 재시작 없이 즉시 반영)
kafka-configs.sh --bootstrap-server broker1:9092 \
  --entity-type topics --entity-name orders.events \
  --alter --add-config retention.ms=259200000,max.message.bytes=5242880

# 3. 언더-레플리케이트 또는 오프라인 파티션 신속 진단
kafka-topics.sh --bootstrap-server broker1:9092 --describe --under-replicated-partitions
kafka-topics.sh --bootstrap-server broker1:9092 --describe --unavailable-partitions

# 4. 브로커별 디스크 세그먼트 물리 용량 및 Skew 확인
kafka-log-dirs.sh --bootstrap-server broker1:9092 \
  --describe --topic-list orders.events

# 5. 특정 세그먼트 .log 파일 내부 레코드/헤더/오프셋 직접 덤프 검사
kafka-dump-log.sh --files /var/lib/kafka/data/orders.events-0/00000000000000000000.log \
  --print-data-log --verify-index-only
```

### 5.2 시험 빈출 브로커/토픽 주요 파라미터 정리

| 토픽 설정 (`--config`) | 브로커 기본 설정 | 기본값 | 핵심 역할 및 시험 포인트 |
| :--- | :--- | :---: | :--- |
| `max.message.bytes` | `message.max.bytes` | `1,048,588` (약 1MB) | 브로커가 허용하는 단일 배치 최대 크기. Producer `max.request.size`와 Consumer `max.partition.fetch.bytes`를 함께 올려야 대용량 메시지 송수신 가능(단, 대용량 파일은 S3에 두고 Claim-Check 패턴 권장). |
| `message.timestamp.type` | `log.message.timestamp.type` | `CreateTime` | `CreateTime`(Producer 생성 시각) vs `LogAppendTime`(Leader 브로커 적재 시각). `LogAppendTime` 사용 시 지연 도착 이벤트 타임스탬프가 브로커 기록 시각으로 덮어써짐. |
| `segment.bytes` | `log.segment.bytes` | `1GB` | 단일 세그먼트 최대 크기. Log Compaction 토픽은 세그먼트가 너무 크면 롤링이 늦어 컴팩션이 지연되므로 100MB~256MB로 줄이기도 함. |
| `auto.leader.rebalance.enable` | (브로커 전용) | `true` | Preferred Leader가 복구되었을 때 자동으로 리더십을 되돌려 클러스터 부하 불균형(`leader.imbalance.per.broker.percentage` 10% 초과 시)을 해소. |
| `auto.create.topics.enable` | (브로커 전용) | `true` (**프로덕션 `false` 권장**) | 존재하지 않는 토픽에 쓰기 시 기본 1파티션/1레플리카로 자동 생성되는 사고 방지. 프로덕션에서는 반드시 `false`로 꺼두고 명시적 생성만 허용. |

---

## 6. Domain 1 핵심 자가 점검 요약

- **KRaft 쿼럼:** `__cluster_metadata` 단일 파티션 토픽 + Raft 합의(3 또는 5 홀수 노드), 프로덕션은 `process.roles`를 분리하는 **Isolated Mode** 사용 (`controller` 3/5대 + `broker` N대).
- **무유실 4종 세트:** `replication.factor=3` + `min.insync.replicas=2` + `acks=all` + `unclean.leader.election.enable=false`. (`min.insync.replicas == RF`이면 1대 장애 시 쓰기 마비!)
- **세그먼트 & I/O:** `.log`, `.index`, `.timeindex` 물리 구조. **Active Segment는 삭제·컴팩션 불가**. JVM Heap은 4~6GB로 작게 두고 OS Page Cache + `sendfile()` Zero-Copy 활용(단, TLS 사용 시 Zero-Copy 우회).
- **파티션 & 순서:** 단일 파티션 내부만 순서 보장. 운영 중 파티션 증설 시 키 해시 재분배 주의, **파티션 축소는 불가**.
- **Log Compaction & Tiered Storage:** 키별 최신 값 유지, 삭제는 `Value=null` Tombstone(`delete.retention.ms=24h`). Tiered Storage는 `local.retention.ms <= retention.ms`로 비활성 세그먼트를 S3/GCS에 오프로드.
- **디스크 용량 산정 주의:** `retention.bytes`는 **파티션당(Per-Partition)** 기준이므로 `(파티션 수 × RF)`를 곱해 총 디스크를 계산해야 함.
