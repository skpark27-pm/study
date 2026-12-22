# 📖 Apache Kafka & Event Streaming (Confluent CCDAK) 대백과 용어사전

> **💡 검색 팁:** 상단 검색창에 영문 키워드(`KRaft`, `ISR`, `acks=all`, `EOS`, `CooperativeSticky`, `Debezium`, `SMT`, `BACKWARD`, `KTable`, `RocksDB`, `SCRAM`, `MirrorMaker`)나 한글 키워드(`오프셋`, `컴팩션`, `리밸런싱`, `역직렬화`, `파티션`)를 입력하면 92개 핵심 CCDAK 용어를 즉시 필터링할 수 있습니다.

---

## 1. 아키텍처 · KRaft · 저장소 · 복제 (Domain 1)

### Broker (브로커)
- **정의:** 클라이언트(Producer/Consumer)의 읽기·쓰기 요청을 수신하고, 토픽 파티션 데이터를 로컬 디스크 세그먼트에 저장하며, 레플리카 간 데이터 복제를 수행하는 Kafka 서버 노드입니다.
- **아키텍처 맥락:** 클러스터 내 각 브로커는 고유한 정수 `node.id`(구 `broker.id`)를 가지며, 클라이언트는 `bootstrap.servers`를 통해 메타데이터를 받은 뒤 파티션 Leader가 위치한 브로커와 직접 통신합니다.
- **시험 포인트:** 브로커는 상태를 JVM Heap이 아닌 OS Page Cache와 디스크 로그에 유지하며, KRaft 프로덕션에서는 컨트롤러와 역할을 분리(`process.roles=broker`)해 운영합니다.

### KRaft (Kafka Raft Metadata Mode)
- **정의:** 외부 Apache ZooKeeper 의존성을 완전히 제거하고, Kafka 자체 내부 단일 파티션 토픽(`__cluster_metadata`)과 Raft 합의 알고리즘으로 클러스터 메타데이터를 관리하는 아키텍처입니다.
- **아키텍처 맥락:** Kafka 3.3에서 프로덕션 지원이 시작되고 Kafka 4.0부터 유일한 메타데이터 모드가 되었으며, 수백만 개 파티션 지원과 밀리초 단위의 빠른 컨트롤러 장애 복구를 가능하게 합니다.
- **시험 포인트:** 메타데이터가 Standby Controller 메모리에 이미 캐싱되어 있으므로 ZooKeeper 재로딩 병목 없이 즉각 페일오버되며, 보안·운영 모델이 단일 프로세스로 통합됩니다.

### __cluster_metadata (KRaft 메타데이터 내부 토픽)
- **정의:** KRaft 모드에서 토픽 생성/삭제, 파티션 할당, ISR 변경, ACL, 설정 변경 등 클러스터의 모든 메타데이터 이벤트를 Event-Sourced 로그 형태로 기록하는 단일 파티션 내부 토픽입니다.
- **아키텍처 맥락:** Active Controller가 Raft 리더로서 변경 사항을 기록하면 Standby Controller들이 Raft 합의(`(N/2)+1` 정족수)로 복제하고, 일반 브로커들은 이를 비동기 Fetch하여 로컬 캐시를 최신화합니다.
- **시험 포인트:** 스냅샷과 델타 로그 조합으로 무한 성장을 방지하며 `metadata.log.dir` 경로에 별도 디스크로 격리 배치하는 것이 권장됩니다.

### Combined Mode vs. Isolated Mode (KRaft 역할 배치)
- **정의:** Combined Mode(`process.roles=broker,controller`)는 한 노드가 브로커와 컨트롤러를 겸하는 구성이고, Isolated Mode는 `controller` 전용 노드와 `broker` 전용 노드를 물리적으로 분리한 구성입니다.
- **아키텍처 맥락:** 개발·테스트·소규모 클러스터는 Combined Mode로 리소스를 아낄 수 있으나, 프로덕션에서는 브로커의 디스크/네트워크/GC 부하가 컨트롤러 쿼럼 하트비트를 지연시키지 않도록 Isolated Mode가 필수입니다.
- **시험 포인트:** 전용 컨트롤러 노드는 과반수 쿼럼 유지를 위해 3대(1대 장애 허용) 또는 5대(2대 장애 허용) 홀수로 구성해야 합니다.

### Active Controller (활성 컨트롤러)
- **정의:** 클러스터 내에서 단 1대만 선출되어 파티션 리더십 할당, 브로커 장애 감지, 토픽 생성/삭제, ISR 상태 전이를 총괄하는 제어 주체입니다.
- **아키텍처 맥락:** JMX 메트릭 `ActiveControllerCount`의 전체 클러스터 합계는 정상 상태에서 반드시 `1`이어야 합니다.
- **시험 포인트:** 합계가 `0`이면 클러스터 메타데이터 관리가 마비된 상태이고, `2` 이상이면 Split-Brain 징후를 의미하는 긴급 장애입니다.

### Topic (토픽)
- **정의:** Kafka에서 관련 이벤트들을 분류해 저장하는 논리적 스트림 이름이자 발행-구독의 기본 주소 단위입니다.
- **아키텍처 맥락:** 물리적으로는 1개 이상의 파티션(Partition)으로 분할되어 여러 브로커에 분산 저장되며, 보존 정책(`cleanup.policy`)과 복제 설정(`min.insync.replicas`)을 토픽 단위로 오버라이드할 수 있습니다.
- **시험 포인트:** 전통적 메시지 큐와 달리 토픽 내 메시지는 소비자가 읽었다고 삭제되지 않고 설정된 보존 기간/크기 동안 다수의 컨슈머 그룹이 반복 소비할 수 있습니다.

### Partition (파티션)
- **정의:** 토픽을 물리적으로 분할한 **Append-Only 불변 정렬 로그(Ordered Immutable Log)**로, Kafka의 병렬성(Parallelism)과 순서 보장의 최소 단위입니다.
- **아키텍처 맥락:** 각 메시지는 파티션 내에서 0부터 1씩 증가하는 고유 정수 Offset을 부여받으며, 단일 파티션 내부에서는 기록 순서가 엄격히 보장됩니다.
- **시험 포인트:** 운영 중 파티션 수를 늘릴 수는 있어도 **줄이는 것은 불가능**하며, 파티션 증설 시 `murmur2(key) % numPartitions` 결과가 바뀌어 기존 키의 순서가 뒤섞일 수 있습니다.

### Offset (오프셋)
- **정의:** 특정 파티션 내 각 레코드의 순차적 위치를 고유하게 식별하는 64비트 단조 증가 정수(`0, 1, 2, ...`)입니다.
- **아키텍처 맥락:** 브로커가 삭제하거나 컴팩션을 수행해도 기존 레코드의 오프셋 번호는 절대 재정렬되거나 재사용되지 않습니다.
- **시험 포인트:** 오프셋은 파티션 내에서만 의미를 가지므로, 서로 다른 파티션(또는 MM2로 복제된 다른 클러스터) 간 오프셋 숫자는 일치하지 않습니다.

### Log Segment (.log / .index / .timeindex)
- **정의:** 파티션 로그 디렉토리 내부에서 `segment.bytes`(기본 1GB) 또는 `segment.ms`(기본 7일) 단위로 분할 저장되는 물리 파일 묶음입니다.
- **아키텍처 맥락:** `.log`는 실제 메시지 배치 데이터, `.index`는 오프셋→물리 바이트 위치 희소 인덱스, `.timeindex`는 타임스탬프→오프셋 매핑을 저장해 O(log N) 수준의 빠른 탐색을 지원합니다.
- **시험 포인트:** 가장 마지막에 쓰기가 진행 중인 **Active Segment**는 보존 기간이 만료되어도 롤링되어 닫히기 전까지는 삭제나 Log Compaction 대상이 되지 않습니다.

### OS Page Cache & Sequential I/O
- **정의:** Kafka 브로커가 JVM Heap에 메시지 데이터를 캐싱하지 않고 운영체제 커널의 Page Cache 메모리와 순차 디스크 쓰기/읽기에 의존해 초고속 I/O를 달성하는 설계 원칙입니다.
- **아키텍처 맥락:** JVM Heap은 4~6GB로 작게 유지해 GC Stop-the-World를 예방하고, 나머지 대용량 RAM을 OS Page Cache에 맡겨 실시간 컨슈머가 디스크 I/O 없이 메모리에서 바로 데이터를 읽게 합니다.
- **시험 포인트:** 브로커 JVM Heap을 32GB 이상 거대하게 잡는 것은 Page Cache 공간을 빼앗고 GC 지연을 유발하는 대표적 안티패턴입니다.

### Zero-Copy (`sendfile`)
- **정의:** Consumer에게 데이터를 전송할 때 OS 커널 Page Cache에서 데이터를 JVM 유저 공간으로 복사하지 않고 커널 레벨 DMA(`sendfile()` 시스템 콜)를 통해 NIC 소켓 버퍼로 직접 전송하는 최적화 기법입니다.
- **아키텍처 맥락:** 불필요한 메모리 복사와 컨텍스트 스위칭을 4회에서 2회(유저 공간 복사 0회)로 줄여 네트워크 대역폭 한계까지 읽기 성능을 끌어올립니다.
- **시험 포인트:** 브로커 리스너에서 TLS/SSL 암호화를 활성화하면 브로커가 데이터를 복호화/암호화하기 위해 유저 공간으로 올려야 하므로 **Zero-Copy가 비활성화**되어 CPU 사용량이 증가합니다.

### Rack Awareness (`broker.rack`)
- **정의:** 브로커 설정에 물리적 랙 또는 클라우드 가용 영역(`broker.rack=az-a`)을 지정해 컨트롤러가 파티션 레플리카들을 서로 다른 장애 도메인에 분산 배치하도록 강제하는 기능입니다.
- **아키텍처 맥락:** `replication.factor=3`일 때 모든 레플리카가 동일 AZ에 몰리는 사고를 방지해 단일 AZ 전체 정전 시에도 무중단 가용성을 보장합니다.
- **시험 포인트:** KIP-392 Follower Fetching과 결합하면 컨슈머의 `client.rack`과 일치하는 동일 AZ 팔로워로부터 읽어 Cross-AZ 전송 비용까지 절감할 수 있습니다.

### Replication Factor (RF, 복제 팩터)
- **정의:** 각 파티션의 데이터를 클러스터 내 몇 개의 브로커에 복제 저장할지 결정하는 수(`replication.factor`, 리더 1 + 팔로워 RF-1)입니다.
- **아키텍처 맥락:** 프로덕션 표준은 `RF=3`이며, 1대 브로커 점검 중 1대가 예기치 않게 다운되어도 마지막 1개 레플리카가 데이터를 보존할 수 있습니다.
- **시험 포인트:** `replication.factor`는 클러스터 내 살아있는 브로커 수(또는 랙 분산 환경의 브로커 수)보다 크게 설정해 토픽을 생성할 수 없습니다.

### ISR (In-Sync Replicas)
- **정의:** Partition Leader 자신을 포함해 `replica.lag.time.max.ms`(기본 30초) 이내에 Leader의 최신 로그를 뒤처지지 않고 따라잡고 있는 동기화된 레플리카 집합입니다.
- **아키텍처 맥락:** Follower가 디스크 병목, 네트워크 지연, 긴 GC Pause로 30초 이상 Fetch를 따라잡지 못하면 Leader가 해당 Follower를 ISR에서 제외(Shrink)하고 복귀 시 다시 추가(Expand)합니다.
- **시험 포인트:** `acks=all` 설정 시 브로커는 "전체 RF 개수"가 아니라 "현재 ISR에 속한 모든 레플리카"의 복제 완료를 기준으로 응답합니다.

### `min.insync.replicas`
- **정의:** Producer가 `acks=all`로 쓰기를 요청했을 때 성공을 반환하기 위해 최소한으로 동기화 기록에 참여해야 하는 ISR 레플리카의 하한선(토픽/브로커 설정, 기본값 `1`)입니다.
- **아키텍처 맥락:** `replication.factor=3`, `min.insync.replicas=2`, `acks=all` 조합은 1대 브로커 장애를 견디면서 무유실을 보장하는 Kafka 내구성의 황금 표준입니다.
- **시험 포인트:** `min.insync.replicas`를 `replication.factor`와 같게(3과 3) 두면 1대만 재시작해도 `NotEnoughReplicasException`으로 쓰기가 전면 중단되며, Producer가 `acks=1`이면 이 설정이 무시됩니다.

### High Watermark (HW) & LEO (Log End Offset)
- **정의:** `LEO`는 각 레플리카의 로그 끝에 기록된 다음 오프셋이고, `High Watermark(HW)`는 현재 모든 ISR 레플리카에 복제가 완료되어 Consumer가 안전하게 읽을 수 있는 최대 오프셋 경계(`min(ISR LEO)`)입니다.
- **아키텍처 맥락:** Consumer는 HW 미만의 커밋된 메시지만 읽을 수 있으므로, 아직 팔로워로 복제되지 않은 Leader만의 미확정 메시지를 먼저 읽는 Dirty Read를 원천 차단합니다.
- **시험 포인트:** 리더 장애로 새 리더가 선출되면 팔로워들은 새 리더의 HW/Leader Epoch 기준에 맞춰 미복제 꼬리 로그를 잘라내어(Truncate) 로그 일관성을 맞춥니다.

### Leader Epoch
- **정의:** 파티션의 리더가 바뀔 때마다 1씩 증가하는 세대 번호와 해당 세대가 기록을 시작한 첫 오프셋 쌍을 `leader-epoch-checkpoint` 파일에 저장하는 메타데이터(KIP-101)입니다.
- **아키텍처 맥락:** 과거 HW 기반 로그 절단 방식에서 장애 복구 타이밍에 따라 발생하던 미세한 데이터 유실이나 로그 분기(Log Divergence) 현상을 완전히 제거했습니다.
- **시험 포인트:** 팔로워가 리더와 동기화를 재개할 때 자신의 마지막 Leader Epoch를 질의해 정확한 분기 오프셋까지만 안전하게 절단합니다.

### Unclean Leader Election (`unclean.leader.election.enable`)
- **정의:** 파티션의 기존 Leader와 모든 ISR 레플리카가 동시에 다운되었을 때, ISR 밖에 있던 뒤처진 Follower를 새 Leader로 선출할지 여부를 결정하는 설정(기본값 `false`)입니다.
- **아키텍처 맥락:** `false`는 데이터 유실 없이 ISR 복구까지 대기하는 일관성(Consistency) 우선 모드이고, `true`는 데이터 유실·오프셋 불일치를 감수하고 즉시 쓰기를 재개하는 가용성(Availability) 우선 모드입니다.
- **시험 포인트:** 금융·주문·CDC 등 무유실이 요구되는 프로덕션 환경에서는 반드시 `false`를 유지해야 합니다.

### Follower Fetching (KIP-392 Rack-Aware Fetch)
- **정의:** 기본 '항상 Partition Leader 읽기' 규칙을 확장해, 컨슈머의 `client.rack`과 브로커의 `broker.rack`이 일치하는 동일 가용 영역(AZ) 내 최신 Follower로부터 직접 메시지를 읽는 기능입니다.
- **아키텍처 맥락:** 브로커 설정 `replica.selector.class=RackAwareReplicaSelector`로 활성화하며, 클라우드 멀티 AZ 환경의 Cross-AZ 네트워크 트래픽 비용을 대폭 절감합니다.
- **시험 포인트:** Follower Fetching은 **Consumer 읽기 전용** 최적화이며, Producer 쓰기는 여전히 항상 Partition Leader로만 전송됩니다.

### `retention.ms` & `retention.bytes` (`cleanup.policy=delete`)
- **정의:** `cleanup.policy=delete` 토픽에서 오래된 비활성 세그먼트를 삭제하는 시간(`retention.ms`, 기본 7일) 및 크기(`retention.bytes`, 기본 `-1` 무제한) 기준입니다.
- **아키텍처 맥락:** 세그먼트 삭제 여부는 세그먼트 내 **가장 마지막 메시지의 타임스탬프**를 기준으로 판별하며, 백그라운드 스레드가 주기적(`log.retention.check.interval.ms`, 기본 5분)으로 검사합니다.
- **시험 포인트:** `retention.bytes`는 토픽 전체 용량이 아니라 **파티션당(Per-Partition)** 최대 크기이므로 전체 디스크 산정 시 반드시 `(파티션 수 × RF)`를 곱해야 합니다.

### Log Compaction (`cleanup.policy=compact`)
- **정의:** 파티션 로그에서 시간 경과로 데이터를 지우는 대신, 동일한 **Message Key**에 대해 **가장 최신 오프셋의 Value만 보존**하고 이전 중복 값들을 백그라운드(`log.cleaner`)로 제거하는 보존 정책입니다.
- **아키텍처 맥락:** DB 스냅샷 변경 이력, KTable Changelog, `__consumer_offsets`, `_schemas` 등 키별 최신 상태 복원이 필수인 무한 보존 토픽에 사용됩니다.
- **시험 포인트:** 컴팩션 토픽의 모든 레코드는 반드시 Non-null Key를 가져야 하며, 비활성 세그먼트에서 `min.cleanable.dirty.ratio`(기본 0.5) 조건을 충족할 때 비동기적으로 실행되므로 컨슈머도 일시적 중복 키를 멱등 처리해야 합니다.

### Tombstone Record (`Value=null`) & `delete.retention.ms`
- **정의:** Log Compaction 토픽이나 KTable에서 특정 Key를 영구 삭제하기 위해 **Key는 채우고 Value는 `null`로 발행하는 마커 레코드**이며, `delete.retention.ms`(기본 24시간)는 해당 Tombstone을 로그에 남겨두는 유예 시간입니다.
- **아키텍처 맥락:** 오프라인 상태였다가 뒤늦게 복구된 Consumer나 State Store도 삭제 이벤트를 놓치지 않고 자신의 로컬 캐시에서 해당 키를 지울 수 있도록 24시간 동안 Tombstone을 유지한 뒤 최종 소멸시킵니다.
- **시험 포인트:** KTable에서 키를 삭제하고 싶다면 반드시 Value를 빈 문자열 `""`이 아닌 **`null`**로 보내야 Tombstone으로 인식됩니다.

### Hybrid Retention (`cleanup.policy=compact,delete`)
- **정의:** 토픽의 보존 정책에 `compact`와 `delete`를 콤마로 동시 지정해, 동일 키의 중복 업데이트는 압축하면서 동시에 `retention.ms`가 지난 오래된 미갱신 세그먼트는 완전히 삭제하는 하이브리드 정책입니다.
- **아키텍처 맥락:** 컴팩션의 공간 절감 효과를 누리면서도 법적 보존 연한 만료 파기(예: 90일)나 무한 키 증가로 인한 디스크 고갈을 방지할 때 활용합니다.
- **시험 포인트:** 영구 상태 저장이 필수인 내부 토픽(`__consumer_offsets`, `_schemas`, `connect-configs`)에는 절대 `delete`를 섞으면 안 됩니다.

### Tiered Storage (KIP-405: Remote Storage)
- **정의:** 롤링 완료된 비활성 세그먼트를 브로커 로컬 SSD에서 AWS S3, GCS, Azure Blob 같은 저렴한 원격 객체 스토리지로 자동 오프로드하는 스토리지-컴퓨팅 분리 아키텍처(`remote.storage.enable=true`)입니다.
- **아키텍처 맥락:** 실시간 소비는 로컬 디스크(`local.retention.ms`)와 Page Cache에서 초저지연 처리하고, 수개월~수년 전 과거 백필(Backfill) 소비는 원격 스토리지에서 직접 읽어 브로커 디스크 증설·리밸런싱 비용을 극적으로 줄입니다.
- **시험 포인트:** Active Segment는 항상 로컬에 유지되며, 반드시 `local.retention.ms <= retention.ms` 관계를 만족해야 합니다.

---

## 2. Producer · Consumer · 전달 보장 (Domain 2)

### Delivery Semantics (At-Most-Once / At-Least-Once / Exactly-Once)
- **정의:** 분산 스트리밍 시스템에서 메시지가 Producer에서 Consumer까지 전달·처리되는 신뢰성 수준 3단계(최대 한 번/유실 가능, 최소 한 번/중복 가능, 정확히 한 번/무유실·무중복)입니다.
- **아키텍처 맥락:** Kafka는 `acks=0` 또는 처리 전 오프셋 커밋 시 At-Most-Once, `acks=all` + 처리 후 커밋 시 At-Least-Once(실무 표준), Idempotent/Transactional API + `read_committed` 결합 시 Kafka 내부 Exactly-Once(EOS)를 달성합니다.
- **시험 포인트:** Kafka 외부 DB/API까지 포함하는 종단 간 EOS를 구현하려면 Kafka 트랜잭션만으로는 불가능하며, 멱등성 키(Idempotency Key) 기반 Upsert 또는 Outbox 패턴을 결합해야 합니다.

### `acks=0` / `acks=1` / `acks=all` (-1)
- **정의:** Producer가 `send()` 요청 후 브로커로부터 어느 시점에 성공 ACK를 돌려받을지 결정하는 내구성 파라미터입니다.
- **아키텍처 맥락:** `acks=0`은 응답 대기 없음(최고 속도·유실 위험), `acks=1`은 Leader 로컬 기록만 확인(팔로워 복제 전 리더 급사 시 유실), `acks=all`은 Leader와 모든 ISR 복제 완료 후 응답(Kafka 3.0+ 기본값)합니다.
- **시험 포인트:** `acks=all`을 써도 브로커/토픽의 `min.insync.replicas`가 기본값 `1`이면 Leader 단독 생존 시 성공해 버리므로 반드시 `min.insync.replicas >= 2`와 짝을 이뤄야 합니다.

### Idempotent Producer (`enable.idempotence=true`)
- **정의:** Producer에 64비트 고유 **PID(Producer ID)**와 파티션별 단조 증가 **Sequence Number**를 부여해, 네트워크 타임아웃 재시도 시 브로커가 중복 배치를 감지·무시하도록 보장하는 기능(Kafka 3.0+ 기본 `true`)입니다.
- **아키텍처 맥락:** `acks=all`, `retries > 0`, `max.in.flight.requests.per.connection <= 5`가 필수 전제 조건이며, 단일 Producer 세션 내 단일 파티션 쓰기의 중복과 순서 역전을 동시에 해결합니다.
- **시험 포인트:** Idempotent Producer는 프로세스 재시작(새 PID 발급) 간 중복이나 여러 토픽/파티션에 걸친 원자성은 보장하지 못하므로, 이 영역은 Transactional Producer가 담당합니다.

### `max.in.flight.requests.per.connection`
- **정의:** Producer가 브로커의 응답을 기다리지 않고 단일 TCP 연결 위에 동시에 전송(파이프라이닝)할 수 있는 미확인 요청 배치의 최대 개수(기본 `5`)입니다.
- **아키텍처 맥락:** `enable.idempotence=true` 상태에서는 브로커가 최근 5개 배치의 Sequence Number를 버퍼링·재정렬하므로 최대 `5`까지 허용하면서도 파티션 내 엄격한 순서를 보장합니다.
- **시험 포인트:** `enable.idempotence=false`일 때 이 값을 `2` 이상으로 두면 Batch 1 재시도 중 Batch 2가 먼저 기록되어 순서가 뒤바뀔 수 있으며, Idempotent 모드에서 `6` 이상 설정 시 `ConfigException`이 발생합니다.

### Transactional Producer (`transactional.id` & EOS)
- **정의:** 여러 토픽·파티션에 대한 다수 `send()` 호출과 Consumer 오프셋 커밋(`sendOffsetsToTransaction()`)을 하나의 원자적(Atomic) 단위로 묶어 전부 성공(Commit)하거나 전부 무효화(Abort)하는 API입니다.
- **아키텍처 맥락:** Consume-Transform-Produce 파이프라인에서 입력 오프셋 커밋과 출력 토픽 기록 간 부분 실패를 방지하며, `initTransactions()` 시 `transactional.id`의 Epoch를 올려 과거 좀비 인스턴스를 펜싱(`ProducerFencedException`)합니다.
- **시험 포인트:** Producer가 트랜잭션을 롤백해도 로그에 쓰인 레코드가 지워지는 것은 아니므로, 다운스트림 Consumer가 반드시 `isolation.level=read_committed`를 사용해야 Aborted 메시지를 건너뜁니다.

### Zombie Fencing (좀비 펜싱)
- **정의:** 네트워크 단절이나 긴 GC Pause로 죽은 줄 알았던 구버전 프로듀서(좀비)가 깨어나 중복 트랜잭션을 커밋하는 사고를 막기 위해, 새 인스턴스가 동일 `transactional.id`로 `initTransactions()`를 호출할 때 Producer Epoch를 증가시켜 옛 인스턴스를 영구 차단하는 메커니즘입니다.
- **아키텍처 맥락:** Transaction Coordinator가 `__transaction_state` 토픽에 상향된 Epoch를 기록하며, 이후 구 Epoch로 들어오는 요청은 브로커가 `ProducerFencedException`으로 즉시 거부합니다.
- **시험 포인트:** Kubernetes Pod 재시작 시에도 좀비 펜싱이 올바르게 작동하려면 인스턴스/파티션 할당에 매핑되는 일관되고 결정론적인 `transactional.id`(예: StatefulSet Pod 이름 기반)를 부여해야 합니다.

### `batch.size` & `linger.ms`
- **정의:** `batch.size`(기본 16KB)는 동일 파티션으로 가는 메시지를 묶는 배치 버퍼의 최대 바이트 크기이고, `linger.ms`(기본 0ms)는 배치가 덜 찼을 때 추가 레코드를 기다리는 최대 대기 시간입니다.
- **아키텍처 맥락:** 둘 중 **먼저 도달하는 조건**(`batch.size` 가득 참 OR `linger.ms` 만료)이 배치를 네트워크로 발송하는 트리거가 됩니다.
- **시험 포인트:** `linger.ms`를 5~20ms로 높이면 배치 크기가 커져 네트워크 RPC 횟수가 감소하고 압축률이 극적으로 향상되지만, 단일 메시지 크기가 `batch.size`보다 크면 배칭 없이 즉시 전송됩니다.

### `compression.type` (`none` / `gzip` / `snappy` / `lz4` / `zstd`)
- **정의:** Producer가 RecordBatch 단위로 페이로드를 압축하는 코덱 설정으로, 브로커 기본값(`producer`)에서는 재압축 없이 압축된 그대로 저장·전달(End-to-End Compression)됩니다.
- **아키텍처 맥락:** 실시간 저지연·고처리량 표준은 CPU 부담이 가장 적은 `lz4`(또는 `snappy`), 높은 압축률과 양호한 속도의 균형은 `zstd`, 높은 CPU 부하 대신 레거시 호환이 필요하면 `gzip`을 선택합니다.
- **시험 포인트:** 토픽 레벨에 Producer와 다른 코덱을 강제하면 브로커가 매 배치를 풀고 재압축하느라 CPU가 폭증하므로 토픽 설정은 기본값 `producer`를 유지해야 합니다.

### `StickyPartitioner` (Null-Key 배칭 최적화)
- **정의:** Key가 `null`인 메시지를 보낼 때 Kafka 2.4 이전처럼 매 레코드마다 파티션을 바꾸지 않고, 한 파티션의 배치가 가득 차거나 전송될 때까지 동일 파티션에 묶어서 보내는 기본 파티셔너 전략입니다.
- **아키텍처 맥락:** Round-Robin 방식에서 배치가 파티션 수만큼 조각나던 현상을 해결해 배치 크기 확대, 지연시간 단축, 브로커 CPU 절감 효과를 동시에 얻습니다.
- **시험 포인트:** 특정 키에 트래픽이 몰리는 Hot Key 편향(Data Skew)은 Key가 있는 메시지에서 발생하며, 이때는 복합 키/솔팅 또는 Adaptive Partitioning을 검토해야 합니다.

### `delivery.timeout.ms` & `max.block.ms` & `buffer.memory`
- **정의:** Producer의 총 전송 완료 허용 상한(`delivery.timeout.ms`, 기본 120초), `RecordAccumulator` 버퍼 용량(`buffer.memory`, 기본 32MB), 버퍼 포화·메타데이터 대기 시 `send()` 블로킹 상한(`max.block.ms`, 기본 60초)입니다.
- **아키텍처 맥락:** `delivery.timeout.ms`는 배치 대기(`linger.ms`)와 모든 재시도(`retries=MAX_VALUE`), 요청 타임아웃(`request.timeout.ms`, 기본 30초)을 포함한 전체 수명 타이머입니다.
- **시험 포인트:** 반드시 **`delivery.timeout.ms >= linger.ms + request.timeout.ms`** 부등식을 만족해야 하며, 브로커 다운이 길어져 `buffer.memory`가 꽉 차면 `max.block.ms` 이후 `send()` 호출 스레드에서 `TimeoutException`이 터집니다.

### Consumer Group (`group.id`)
- **정의:** 동일한 `group.id`를 공유하며 토픽의 파티션들을 상호 배타적으로 나누어 병렬 소비하는 논리적 컨슈머 인스턴스 집합입니다.
- **아키텍처 맥락:** 그룹 내에서는 1개의 파티션이 오직 1개의 컨슈머에만 할당되어 Queue처럼 부하를 분산하고, 서로 다른 `group.id` 간에는 동일 토픽을 독립적으로 전체 구독하는 Pub/Sub 모델을 동시에 구현합니다.
- **시험 포인트:** 그룹 내 컨슈머 인스턴스 수가 토픽 파티션 수보다 많아지면 초과분 컨슈머는 아무 파티션도 받지 못하고 유휴(Idle) 상태로 남습니다.

### Rebalancing (리밸런싱) & Group Coordinator
- **정의:** 컨슈머 그룹에 새 멤버가 합류하거나, 기존 멤버가 장애/타임아웃으로 이탈하거나, 구독 토픽의 파티션 수가 변할 때 브로커의 **Group Coordinator** 주도로 파티션 소유권을 재분배하는 과정입니다.
- **아키텍처 맥락:** `__consumer_offsets` 토픽의 해당 그룹 파티션 Leader 브로커가 그 그룹의 Group Coordinator 역할을 맡아 하트비트 감지와 JoinGroup/SyncGroup 프로토콜을 중재합니다.
- **시험 포인트:** 빈번한 리밸런싱(Rebalance Storm)은 중복 소비와 소비 지연(Lag 급증)을 유발하므로 원인(긴 처리 시간, GC Pause, 짧은 타임아웃)을 제거해야 합니다.

### Eager vs. Cooperative Sticky Rebalancing (`CooperativeStickyAssignor`)
- **정의:** `Range`/`RoundRobin` 같은 Eager 할당자는 리밸런스 시작 시 모든 컨슈머가 보유 파티션을 일괄 반납하고 멈추는(Stop-the-World) 반면, `CooperativeStickyAssignor`는 이동이 꼭 필요한 파티션만 점진적(Incremental)으로 회수·재할당하는 무중단 프로토콜입니다.
- **아키텍처 맥락:** 대규모 컨슈머 그룹에서 인스턴스 1대가 배포·재시작될 때 전체 소비 파이프라인이 수십 초간 멈추는 가용성 절벽을 제거합니다.
- **시험 포인트:** 기본 `RangeAssignor`는 여러 토픽을 구독할 때 각 토픽의 `P0` 파티션이 첫 번째 컨슈머에 몰리는 불균형 문제까지 있으므로 프로덕션에서는 `CooperativeStickyAssignor` 사용이 권장됩니다.

### Static Group Membership (`group.instance.id`)
- **정의:** 각 컨슈머에 고유하고 영속적인 `group.instance.id`를 부여해, 일시적 재시작이나 짧은 네트워크 순단 동안 `LeaveGroup`을 보내지 않고 `session.timeout.ms` 내 복귀 시 리밸런스 없이 기존 파티션 할당을 그대로 유지하는 기능입니다.
- **아키텍처 맥락:** Kubernetes Pod 롤링 업데이트나 대용량 RocksDB 상태를 가진 Kafka Streams 앱에서 불필요한 상태 재구축(Rebalance Storm)을 완벽히 억제합니다.
- **시험 포인트:** 실수로 실행 중인 두 인스턴스에 동일한 `group.instance.id`를 부여하면 나중에 뜬 인스턴스가 기존 인스턴스를 펜싱(강제 탈퇴)시킵니다.

### `enable.auto.commit` vs. `commitSync()` vs. `commitAsync()`
- **정의:** 컨슈머가 읽은 오프셋을 `__consumer_offsets`에 저장하는 방식(자동 타이머 vs 수동 동기 블로킹 vs 수동 비동기 논블로킹)입니다.
- **아키텍처 맥락:** `enable.auto.commit=true`는 `auto.commit.interval.ms`(5초) 경과 후 다음 `poll()` 호출 시 일괄 커밋하므로 비동기 워커 스레드에 넘기면 처리 전 커밋(유실) 위험이 있고, 중도 크래시 시 중복 처리됩니다.
- **시험 포인트:** 프로덕션 표준은 `enable.auto.commit=false`로 두고 루프 내 `commitAsync()`로 성능을 내다가 리밸런스(`onPartitionsRevoked`)와 종료(`finally`) 시 `commitSync()`로 안전하게 마무리하는 조합입니다.

### `auto.offset.reset` (`earliest` / `latest` / `none`)
- **정의:** 컨슈머 그룹의 커밋된 오프셋이 `__consumer_offsets`에 아직 없거나, 보존 기간 만료로 유효 범위를 벗어났을 때(`OffsetOutOfRange`) 어느 위치부터 읽을지 결정하는 정책입니다.
- **아키텍처 맥락:** 기본값 `latest`는 기동 이후 신규 메시지만 읽고, `earliest`는 존재하는 가장 처음 오프셋부터 모두 읽으며, `none`은 커밋 오프셋이 없으면 즉시 예외를 던집니다.
- **시험 포인트:** 이미 `__consumer_offsets`에 커밋 기록이 남아있는 기존 그룹을 재시작할 때는 `auto.offset.reset` 설정이 적용되지 않고 마지막 커밋 오프셋 다음부터 읽습니다.

### `max.poll.interval.ms` vs. `session.timeout.ms`
- **정의:** `session.timeout.ms`(기본 45초)는 백그라운드 Heartbeat 스레드(`heartbeat.interval.ms`, 기본 3초) 기반의 네트워크 생존 감시 타이머이고, `max.poll.interval.ms`(기본 5분)는 메인 스레드가 다음 `poll()`을 호출할 때까지 허용되는 비즈니스 처리 시간 상한입니다.
- **아키텍처 맥락:** 하트비트 스레드가 살아있더라도 메인 스레드의 메시지 처리가 `max.poll.interval.ms`를 넘기면 Group Coordinator가 해당 컨슈머를 Livelock/정체 상태로 판정해 그룹에서 추방(리밸런스)합니다.
- **시험 포인트:** 단건 처리 시간이 긴 경우 `max.poll.records`(기본 500)를 줄여 1회 배치 처리 총시간이 `max.poll.interval.ms`를 넘지 않게 조정해야 합니다.

### `isolation.level` (`read_uncommitted` vs. `read_committed`)
- **정의:** Transactional Producer가 기록한 토픽을 소비할 때 미확정·중단(Aborted)된 트랜잭션 레코드를 읽을지 건너뛸지 결정하는 컨슈머 설정입니다.
- **아키텍처 맥락:** 기본값 `read_uncommitted`는 HW 이하 모든 레코드를 읽고, `read_committed`는 커밋 완료된 트랜잭션 및 비트랜잭션 레코드만 반환하며 미종료 트랜잭션 경계인 **LSO(Last Stable Offset)**까지만 읽기를 전진시킵니다.
- **시험 포인트:** Kafka Transactions(EOS)를 구현했는데 다운스트림 컨슈머가 롤백된 데이터를 읽는다면 `isolation.level=read_committed` 설정이 빠졌는지 확인해야 합니다.

### LSO (Last Stable Offset)
- **정의:** 트랜잭션이 섞인 파티션에서 아직 커밋되거나 중단되지 않은(Open) 가장 오래된 트랜잭션의 첫 번째 오프셋 경계입니다.
- **아키텍처 맥락:** `isolation.level=read_committed` 컨슈머는 트랜잭션 순서가 섞여 나중에 롤백될지 여부를 알 수 없으므로 LSO를 넘어 앞선 오프셋을 미리 읽을 수 없습니다.
- **시험 포인트:** Producer가 `transaction.timeout.ms` 내에 트랜잭션을 닫지 않고 방치하면 LSO가 멈춰 해당 파티션의 `read_committed` 컨슈머 소비 전체가 멈출 수 있습니다.

### Non-Blocking Retry Topics & Dead Letter Queue (DLQ)
- **정의:** 일시 장애 시 메인 컨슈머 루프를 블로킹하지 않고 지연 재시도 토픽(`retry-1m`, `retry-5m`)으로 분기하고, 최대 횟수 초과나 영구 오류는 원본 데이터·예외 헤더와 함께 격리 토픽(`dlq`)으로 보내는 에러 핸들링 패턴입니다.
- **아키텍처 맥락:** 단 1건의 불량 메시지(Poison Pill) 때문에 뒤따르는 수만 건의 정상 소비가 마비되는 Head-of-Line Blocking과 `max.poll.interval.ms` 타임아웃 리밸런스를 예방합니다.
- **시험 포인트:** Retry 토픽으로 분기하면 동일 키의 후속 메시지가 먼저 처리될 수 있으므로 엄격한 키별 순서가 필수인 도메인과 트레이드오프를 판단해야 합니다.

### Poison Pill & `ErrorHandlingDeserializer`
- **정의:** Poison Pill은 깨진 포맷이나 스키마 불일치로 인해 Consumer 역직렬화 단계(`poll()`)에서 예외를 유발해 컨슈머가 오프셋을 전진시키지 못하고 무한 크래시 루프에 빠지게 만드는 불량 메시지입니다.
- **아키텍처 맥락:** `ErrorHandlingDeserializer`(Spring Kafka 등)로 기본 역직렬화기를 감싸면 예외를 던지는 대신 실패 메타데이터 헤더를 담아 애플리케이션으로 넘겨 안전하게 DLQ로 보낼 수 있습니다.
- **시험 포인트:** 일반 `try-catch`로 `consumer.poll()`을 감싸더라도 `seek()`나 오프셋 스킵 로직이 없으면 다음 루프에서도 정확히 같은 Poison Pill을 다시 읽어 영구 정체됩니다.

### Consumer Backpressure (`pause()` / `resume()`)
- **정의:** 다운스트림 시스템 부하로 메시지 처리를 잠시 늦춰야 할 때 `poll()` 호출 자체를 멈추는 대신 `consumer.pause(partitions)`를 걸고 계속 `poll()`을 돌리며 하트비트와 폴 타이머를 유지하는 제어 기법입니다.
- **아키텍처 맥락:** `Thread.sleep`으로 `poll()` 루프를 멈추면 `max.poll.interval.ms` 초과로 리밸런스가 일어나지만, `pause()` 중에는 빈 레코드를 반환하며 그룹 멤버십을 안전하게 유지합니다.
- **시험 포인트:** 부하가 해소되면 반드시 `consumer.resume(partitions)`를 호출해 데이터 수신을 재개해야 합니다.

---

## 3. Kafka Connect · Debezium · Schema Registry (Domain 3)

### Kafka Connect (Standalone vs. Distributed Mode)
- **정의:** 별도 코딩 없이 플러그인과 JSON 설정 선언만으로 외부 시스템(DB, S3, Elastic 등)과 Kafka 간 데이터를 양방향으로 통합하는 표준 프레임워크입니다.
- **아키텍처 맥락:** 로컬 테스트용 Standalone 모드는 단일 프로세스·파일 기반 오프셋을 쓰고, 프로덕션 표준인 Distributed 모드는 여러 Worker가 REST API(`8083`)와 내부 토픽을 통해 자동 스케일링·장애 복구합니다.
- **시험 포인트:** Distributed 클러스터는 동일한 `group.id`를 공유하는 Worker들로 묶이며 Worker 장애 시 실행 중이던 Task가 살아있는 다른 Worker로 리밸런싱됩니다.

### Connect 3대 내부 토픽 (`config` / `offset` / `status`)
- **정의:** Kafka Connect Distributed 모드가 클러스터 상태를 Kafka 자체에 영속화하기 위해 사용하는 `config.storage.topic`, `offset.storage.topic`, `status.storage.topic` 세 가지 내부 토픽입니다.
- **아키텍처 맥락:** 세 토픽 모두 반드시 **`cleanup.policy=compact`**로 생성되어야 오래된 설정이나 Source 오프셋이 삭제되지 않습니다.
- **시험 포인트:** 특히 **`config.storage.topic`은 반드시 단일 파티션(`partitions=1`)**이어야 커넥터 설정 변경 순서의 일관성이 깨지지 않습니다.

### Connector vs. Task (`tasks.max`)
- **정의:** Connect 내부에서 `Connector`는 외부 시스템 구조를 파악해 작업을 쪼개는 논리적 조정자이고, `Task`는 실제 데이터를 복사하는 Stateless 실행 스레드입니다.
- **아키텍처 맥락:** `tasks.max`로 최대 병렬 Task 수를 제한할 수 있으나, 실제 기동 수는 소스의 분할 가능 단위나 싱크 토픽 파티션 수에 의해 제한됩니다.
- **시험 포인트:** Sink Connector의 최대 병렬성은 `min(tasks.max, 구독 토픽 총 파티션 수)`를 넘을 수 없으며, Debezium DB 로그 기반 Source는 단일 트랜잭션 로그 순서 때문에 `tasks.max=1`로 동작합니다.

### Source Connector vs. Sink Connector 오프셋 저장소
- **정의:** Source Connector는 외부 시스템 커서(LSN, Binlog 위치, 증분 ID)를 Connect의 `offset.storage.topic`에 저장하고, Sink Connector는 표준 Kafka Consumer Group이므로 브로커의 `__consumer_offsets` 토픽에 오프셋을 저장하는 차이입니다.
- **아키텍처 맥락:** 장애 후 특정 시점부터 재적재하기 위해 Sink Connector 오프셋을 리셋할 때는 Consumer Group 오프셋 리셋 절차(또는 최신 Connect REST API `/offsets`)를 따라야 합니다.
- **시험 포인트:** Sink Connector의 오프셋을 `offset.storage.topic`에서 찾거나 수정하려 하는 것은 대표적인 시험 오답 함정입니다.

### Converter (`AvroConverter` / `JsonConverter` & `schemas.enable`)
- **정의:** Kafka Connect 내부의 표준 추상 데이터 구조(`ConnectRecord: Schema + Struct`)와 Kafka 토픽의 직렬화 바이트(Avro, Protobuf, JSON 등) 사이를 상호 변환하는 Worker/Connector 플러그인입니다.
- **아키텍처 맥락:** 일반 클라이언트 라이브러리의 `Serializer/Deserializer`와 계층이 다르며, `key.converter`와 `value.converter`를 별도로 지정할 수 있습니다.
- **시험 포인트:** `JsonConverter`의 기본값은 `schemas.enable=true`이므로 스키마 래퍼 없는 순수 JSON 토픽을 읽거나 쓸 때는 반드시 `schemas.enable=false`를 명시해야 에러가 나지 않습니다.

### Log-Based CDC (Debezium) vs. Polling JDBC Source
- **정의:** Debezium은 DB의 트랜잭션 로그(PostgreSQL WAL, MySQL Binlog)를 비침습적으로 테일링해 INSERT/UPDATE/DELETE를 실시간 캡처하는 반면, JDBC Source는 주기적 `SELECT` 폴링으로 변경을 조회하는 방식입니다.
- **아키텍처 맥락:** JDBC 폴링은 운영 DB에 쿼리 부하를 주고 물리 `DELETE` 및 폴링 간 중간 상태 변화를 놓치지만, Debezium은 DB 부하 없이 `before/after` 모든 변경과 삭제(Tombstone)를 밀리초 단위로 캡처합니다.
- **시험 포인트:** PostgreSQL에서 Debezium을 쓰려면 `wal_level=logical` 설정과 Replication Slot의 WAL 누적 모니터링이 필수입니다.

### Transactional Outbox Pattern
- **정의:** 마이크로서비스가 DB 상태 변경과 Kafka 발행을 따로 호출하다 한쪽만 실패하는 Dual-Write 불일치를 막기 위해, 비즈니스 테이블 갱신과 이벤트 레코드(`outbox` 테이블 INSERT)를 단일 로컬 ACID DB 트랜잭션으로 묶고 Debezium으로 Kafka에 발행하는 아키텍처입니다.
- **아키텍처 맥락:** 분산 2PC 트랜잭션 없이 원자성을 보장하며, Debezium의 `EventRouter` SMT를 결합하면 `outbox` 행을 원하는 도메인 토픽과 파티션 키로 깔끔하게 변환해 라우팅합니다.
- **시험 포인트:** Debezium 장애 재시작 시 동일 Outbox 이벤트가 최소 한 번(At-Least-Once) 재발행될 수 있으므로 다운스트림 컨슈머는 이벤트 ID 기반 멱등 소비를 구현해야 합니다.

### SMT (Single Message Transforms)
- **정의:** Kafka Connect 파이프라인에서 메시지가 브로커로 들어가기 전(Source)이나 외부로 나가기 전(Sink)에 개별 레코드 단위로 경량 변형(`MaskField`, `ReplaceField`, `ExtractField`, `TimestampRouter`)을 수행하는 무상태 변환기입니다.
- **아키텍처 맥락:** 별도의 스트림 처리 애플리케이션을 띄우지 않고 JSON 설정만으로 PII 마스킹, 불필요 컬럼 제외, 날짜별 토픽 라우팅을 구현할 수 있습니다.
- **시험 포인트:** SMT는 오직 **1-to-1 무상태 단일 레코드 변환**만 가능하며, 여러 레코드 집계(Aggregation), 다른 토픽과의 조인(Join), 상태 유지는 반드시 Kafka Streams나 ksqlDB를 써야 합니다.

### Connect Dead Letter Queue (`errors.deadletterqueue.topic.name`)
- **정의:** Sink Connector 등에서 역직렬화나 타입 변환 오류 레코드 발생 시 Task가 `FAILED`로 멈추지 않게 `errors.tolerance=all`과 함께 실패 레코드를 별도 토픽으로 격리하는 기능입니다.
- **아키텍처 맥락:** `errors.deadletterqueue.context.headers.enable=true`를 함께 켜면 원본 토픽, 파티션, 오프셋, 예외 원인이 Kafka Header에 자동 기록되어 사후 분석과 재처리가 쉬워집니다.
- **시험 포인트:** `errors.tolerance=all`만 설정하고 DLQ 토픽명을 지정하지 않으면 오류 레코드가 조용히 버려져 데이터 유실이 발생합니다.

### Confluent Schema Registry
- **정의:** Producer와 Consumer 사이에서 Avro, Protobuf, JSON Schema의 버전을 중앙 저장·관리하고 호환성 규칙 위반 시 스키마 등록을 거부해 데이터 파이프라인 붕괴를 막는 메타데이터 거버넌스 서비스입니다.
- **아키텍처 맥락:** 스키마 저장소로 외부 DB 대신 Kafka 클러스터 내 단일 파티션 컴팩트 토픽(`_schemas`)을 사용하며 Primary-Secondary 구조로 고가용성을 제공합니다.
- **시험 포인트:** Schema Registry가 일시 중단되어도 이미 ID를 로컬 캐싱한 클라이언트는 기존 스키마 데이터의 송수신을 계속할 수 있으나, 신규 스키마 최초 등록/조회는 실패합니다.

### Schema Registry Wire Format (5-Byte Header)
- **정의:** Schema Registry 직렬화기가 메시지 페이로드 앞에 매번 전체 스키마를 붙이는 대신 붙이는 `1바이트 Magic Byte(0x00) + 4바이트 Big-Endian Schema ID`의 총 5바이트 바이너리 헤더 규격입니다.
- **아키텍처 맥락:** 네트워크 페이로드 오버헤드를 단 5바이트로 줄이면서 모든 메시지가 자신이 어떤 스키마 버전으로 인코딩되었는지 자기 서술적(Self-describing)으로 추적할 수 있게 합니다.
- **시험 포인트:** Schema Registry를 거치지 않고 발행된 일반 JSON/문자열 메시지를 `KafkaAvroDeserializer`로 읽으면 첫 바이트가 `0x00`이 아니므로 `Unknown magic byte!` 예외가 발생합니다.

### Apache Avro
- **정의:** 스키마를 JSON으로 정의하고 데이터는 필드명이나 태그 없이 초경량 바이너리로 인코딩하는 데이터 직렬화 시스템으로, Kafka 생태계의 사실상 표준 포맷입니다.
- **아키텍처 맥락:** 필드 이름 기반 매핑을 사용하며, 선택적(Nullable) 필드는 `["null", "string"]`처럼 **`null`을 첫 번째로 둔 Union + `"default": null`**로 선언해야 스키마 진화 시 안전합니다.
- **시험 포인트:** Avro 바이너리 자체에는 필드 이름 정보가 전혀 없으므로 스키마(Schema ID) 없이는 데이터를 해독할 수 없습니다.

### Protocol Buffers (Protobuf) & JSON Schema
- **정의:** Protobuf는 `.proto` 파일에서 각 필드에 고유 정수 태그 번호(`= 1, 2`)를 부여해 다중 언어 코드 생성과 경량 바이너리 전송을 지원하며, JSON Schema는 사람이 읽을 수 있는 JSON 텍스트 기반 유효성 검증 포맷입니다.
- **아키텍처 맥락:** gRPC 마이크로서비스 생태계는 Protobuf, 웹 프론트엔드/REST API 호환과 가독성 우선 환경은 JSON Schema, 대용량 분석/Connect/Hadoop 연동은 Avro가 강점을 보입니다.
- **시험 포인트:** Protobuf는 필드 이름 변경은 비교적 자유롭지만 한 번 할당한 **필드 번호(Tag)를 다른 의미로 재사용하면 심각한 역직렬화 오류**가 발생합니다.

### Subject Naming Strategy (`TopicName` / `RecordName` / `TopicRecordName`)
- **정의:** Schema Registry에 스키마를 등록하고 호환성을 검사할 때 기준 단위인 `Subject` 이름을 결정하는 3가지 전략입니다.
- **아키텍처 맥락:** 기본값 `TopicNameStrategy`(`<topic>-value`)는 토픽당 단일 이벤트 타입만 허용하고, `RecordNameStrategy`와 `TopicRecordNameStrategy`는 **하나의 토픽에 여러 이벤트 타입(`OrderCreated`, `OrderCancelled`)을 섞어 넣어 키 순서를 보장**할 때 사용합니다.
- **시험 포인트:** Multi-Event 토픽을 쓸 때는 Producer와 Consumer 양쪽 모두에 동일한 `value.subject.name.strategy`를 명시해야 합니다.

### `BACKWARD` & `BACKWARD_TRANSITIVE` Compatibility
- **정의:** **새로운 스키마(V2)를 쓰는 Consumer가 이전 스키마(V1)로 기록된 과거 데이터를 문제없이 읽을 수 있음**을 보장하는 Schema Registry의 기본(`BACKWARD`) 호환성 모드입니다.
- **아키텍처 맥락:** 기본값(`default`)이 지정된 새 필드 추가 및 기존 필드 삭제가 허용되며, `BACKWARD_TRANSITIVE`는 직전 버전뿐 아니라 과거 모든 버전(V1..Vn-1)과의 호환성을 검증합니다.
- **시험 포인트:** `BACKWARD` 모드에서는 새 Consumer가 옛 데이터를 읽을 수 있지만 구 Consumer는 새 데이터를 못 읽을 수 있으므로 **반드시 Consumer를 먼저 업그레이드**해야 합니다.

### `FORWARD` & `FORWARD_TRANSITIVE` Compatibility
- **정의:** **이전 스키마(V1)를 쓰는 구버전 Consumer가 새로운 스키마(V2)로 Producer가 발행한 데이터를 안전하게 읽고 처리(신규 필드 무시)**할 수 있음을 보장하는 호환성 모드입니다.
- **아키텍처 맥락:** 필드 추가(기본값 불필요)와 구 스키마에 기본값이 있던 필드의 삭제가 허용되며, 다수의 다운스트림 Consumer를 한 번에 업그레이드하기 어려울 때 유용합니다.
- **시험 포인트:** `FORWARD` 모드에서는 **Producer를 먼저 업그레이드**하고 이후 순차적으로 Consumer를 업그레이드해야 안전합니다.

### `FULL` & `FULL_TRANSITIVE` Compatibility
- **정의:** `BACKWARD`와 `FORWARD`를 모두 동시에 만족하여 **Producer와 Consumer 중 어느 쪽을 먼저 업그레이드하거나 롤백해도 호환성이 깨지지 않는** 가장 엄격한 양방향 호환성 모드입니다.
- **아키텍처 맥락:** 오직 **기본값(`default`)이 있는 필드 추가**와 **기본값이 있던 필드 삭제**만 허용되므로 마이크로서비스 간 완전한 독립 배포가 가능합니다.
- **시험 포인트:** 토픽에 장기 보존 데이터가 있고 양방향 독립 배포가 필수인 엔터프라이즈 핵심 이벤트에는 `FULL_TRANSITIVE`가 가장 안전합니다.

### Broker-Side Schema Validation (`confluent.value.schema.validation`)
- **정의:** 클라이언트가 Schema Registry 직렬화기를 쓰지 않고 임의의 비정형 바이트를 토픽에 직접 발행하는 것을 막기 위해, 브로커(Confluent Server) 입구에서 5바이트 Schema ID 헤더 유효성을 강제 검증하는 설정입니다.
- **아키텍처 맥락:** 기본 Kafka 브로커는 스키마를 검사하지 않지만 이 옵션을 켜면 미등록·손상 레코드가 브로커 로그에 적재되기 전에 `InvalidRecordException`으로 즉시 차단됩니다.
- **시험 포인트:** 브로커 측 CPU 오버헤드가 소폭 추가되므로 중요 거버넌스 토픽 단위로 선별 적용하는 것이 일반적입니다.

---

## 4. Kafka Streams · ksqlDB · 보안 · 운영 (Domain 4)

### Kafka Streams
- **정의:** 별도의 분산 연산 클러스터(Spark/Flink) 구축 없이 표준 Java/JVM 애플리케이션 내부에 임베디드 라이브러리로 포함되어 Kafka 토픽을 실시간 처리·변환·집계·조인하는 클라이언트 API입니다.
- **아키텍처 맥락:** 내부적으로 Kafka Consumer Group 프로토콜을 이용해 파티션별 `StreamTask`를 인스턴스 간에 자동 분산·리밸런싱하므로 쿠버네티스나 일반 컨테이너 환경에서 탄력적으로 수평 확장됩니다.
- **시험 포인트:** `application.id`는 Consumer Group ID와 내부 Changelog/Repartition 토픽 접두사 두 가지 역할을 모두 수행합니다.

### `KStream` (Event Stream)
- **정의:** 모든 레코드가 이전 레코드를 덮어쓰지 않고 독립된 새로운 사건(Insert-Only)으로 간주되는 불변 이벤트 스트림 추상화입니다.
- **아키텍처 맥락:** 결제 내역, 클릭 로그, 센서 측정치처럼 매 건을 누적 합산하거나 필터링·변환해야 하는 데이터에 적합합니다.
- **시험 포인트:** 동일한 키가 두 번 들어와도 `KStream`에서는 두 레코드 모두 별도 이벤트로 유지됩니다(반면 `KTable`은 마지막 값으로 덮어씀).

### `KTable` (Changelog Table)
- **정의:** 각 레코드가 동일 Key의 기존 상태를 덮어쓰는(Upsert) 변경 이력 스트림(Changelog)을 표현하며, Value가 `null`인 Tombstone 레코드가 들어오면 해당 Key를 삭제하는 상태 테이블 추상화입니다.
- **아키텍처 맥락:** 사용자 프로필, 계좌 잔고, 상품 재고처럼 "특정 시점의 최신 스냅샷 상태"를 표현하며, 내부적으로 로컬 RocksDB State Store와 연동됩니다.
- **시험 포인트:** `KTable`에서 Key가 `null`인 레코드는 식별이 불가능하므로 자동으로 무시(드롭)됩니다.

### `GlobalKTable`
- **정의:** 입력 토픽의 일부 파티션만 할당받는 `KTable`과 달리, **토픽의 모든 파티션 데이터를 모든 Kafka Streams 인스턴스의 로컬 저장소에 100% 복제**하는 전역 참조 테이블입니다.
- **아키텍처 맥락:** 조인할 두 토픽의 파티션 수가 다르거나(`Co-Partitioning` 불가), `KStream`의 키(`order_id`)가 아닌 값 내부의 외래 키(`country_code`)로 조인(Non-Key Join)해야 할 때 사용합니다.
- **시험 포인트:** 모든 인스턴스 메모리에 전체 데이터가 복제되므로 크기가 작고 변경 빈도가 낮은 마스터 참조 데이터에만 사용해야 하며, 별도 Changelog 토픽을 생성하지 않습니다.

### Co-Partitioning (공동 파티셔닝)
- **정의:** `KStream-KStream`, `KStream-KTable`, `KTable-KTable` 기본 키 조인이 네트워크 셔플 없이 로컬 Task에서 수행되도록 양쪽 입력 토픽이 **동일한 파티션 수, 동일한 키, 동일한 파티셔너**를 갖춰야 하는 필수 조건입니다.
- **아키텍처 맥락:** 동일 키가 양쪽 토픽의 같은 파티션 번호(예: P2)에 들어가야 같은 `StreamTask` 내 로컬 RocksDB에서 매칭이 성립합니다.
- **시험 포인트:** 양쪽 토픽 파티션 수가 다르면 실행 시 `TopologyException`이 즉시 발생하며, 키 변경 연산 후에는 Kafka Streams가 내부 `repartition` 토픽을 자동 생성해 Co-Partitioning을 맞춥니다.

### `mapValues()` vs. `map()` / `selectKey()` (Repartition 방지)
- **정의:** `mapValues()`/`flatMapValues()`는 키를 변경하지 않는 값 전용 변환이고, `map()`/`selectKey()`는 키가 바뀔 수 있는 키 변경 연산(Key-Changing Operation)입니다.
- **아키텍처 맥락:** 키 변경 연산 뒤에 `groupByKey()`나 `join()`을 연결하면 Kafka Streams가 데이터를 재분배하기 위해 내부 `<app>-repartition` 토픽에 쓰고 다시 읽는 비용이 발생합니다.
- **시험 포인트:** 키를 바꿀 필요가 없는 단순 변환이라면 무조건 `mapValues()`를 사용해야 불필요한 네트워크/디스크 Repartition 오버헤드를 피할 수 있습니다.

### `processing.guarantee=exactly_once_v2`
- **정의:** Kafka Streams에서 상태 업데이트(RocksDB + Changelog), 리파티션 토픽, 출력 토픽 쓰기, 입력 오프셋 커밋을 단일 Kafka 트랜잭션으로 묶어 정확히 한 번(EOS) 처리를 보장하는 설정입니다.
- **아키텍처 맥락:** Kafka 2.5(KIP-447)에 도입된 `exactly_once_v2`는 `StreamThread`당 1개의 Transactional Producer만 사용해 구버전 `exactly_once`(Task당 1개) 대비 리소스 소모를 대폭 줄였습니다.
- **시험 포인트:** `exactly_once_v2` 사용 시 브로커 버전 2.5+가 필요하며, 내부적으로 트랜잭션 커밋 주기(`commit.interval.ms`)가 100ms로 짧아져 지연시간도 개선됩니다.

### RocksDB State Store & Changelog Topic
- **정의:** Kafka Streams의 Stateful 연산(`count`, `aggregate`, `join`, `window`) 상태를 JVM Heap 밖의 로컬 디스크 기반 임베디드 키-값 엔진인 **RocksDB**에 저장하고, 장애 복구를 위해 모든 변경을 Kafka 컴팩트 **Changelog 토픽**에 백업하는 이중 구조입니다.
- **아키텍처 맥락:** JVM Heap 크기를 초과하는 수십~수백 GB 상태도 GC 부하 없이 빠르게 읽고 쓸 수 있습니다.
- **시험 포인트:** RocksDB는 Off-Heap 네이티브 메모리를 사용하므로 컨테이너 메모리 제한 설정 시 JVM `-Xmx` 외에 RocksDB 블록 캐시 여유분을 남기지 않으면 `OOMKilled` 장애가 발생합니다.

### Standby Replicas (`num.standby.replicas`)
- **정의:** Active StreamTask의 상태 저장소(RocksDB) 복제본을 다른 Streams 인스턴스에 미리 실시간 동기화(`Warm Standby`)해 두는 복제 개수 설정(기본값 `0`, 프로덕션 권장 `1` 이상)입니다.
- **아키텍처 맥락:** Active 인스턴스가 죽었을 때 새 인스턴스가 수십 GB짜리 Changelog 토픽을 처음부터 끝까지 재로딩하며 수십 분간 멈추는 대신, 이미 최신 상태를 가진 Standby 인스턴스로 태스크를 넘겨 수 초 만에 복구합니다.
- **시험 포인트:** `state.dir` 영구 볼륨(PVC) + `group.instance.id`(Static Membership) + `num.standby.replicas=1` 조합이 대규모 Stateful Streams 운영의 정석입니다.

### Tumbling Window & Hopping Window
- **정의:** 고정된 시간 길이(`size`)를 가지는 시간 창으로, `Tumbling`은 창이 서로 겹치지 않고 연속(`advance == size`)하며 `Hopping`은 창이 일정 간격(`advance < size`)으로 겹치며 이동하는 윈도우입니다.
- **아키텍처 맥락:** 둘 다 Epoch 시간 `0`을 기준으로 고정 격자에 정렬되며, "1분 고정 집계(Tumbling)" vs "10초마다 계산하는 최근 1분 이동 평균(Hopping)"에 각각 사용됩니다.
- **시험 포인트:** Hopping Window에서 `advance`가 `size`보다 작을수록 하나의 이벤트가 여러 윈도우에 중복 포함되므로 RocksDB 상태 쓰기량이 증가합니다.

### Sliding Window & Session Window
- **정의:** `Sliding Window`는 고정 격자 없이 두 이벤트의 시간 차이(`timeDifference`)를 기준으로 동적으로 평가하고, `Session Window`는 지정된 비활동 간격(`inactivityGap`)을 기준으로 이벤트들을 가변 길이 세션으로 묶는 윈도우입니다.
- **아키텍처 맥락:** Session Window는 과거 지연 이벤트(Late Arrival)가 두 기존 세션 사이의 공백에 도착하면 두 세션을 하나의 큰 세션으로 동적 병합(Merge)하는 고유한 동작을 수행합니다.
- **시험 포인트:** Stream-Stream Join의 시간 윈도우(`JoinWindows.ofTimeDifferenceWithNoGrace`)는 내부적으로 이벤트 시차 기준의 슬라이딩 방식으로 동작합니다.

### Event Time / Ingestion Time / Processing Time
- **정의:** 스트림 레코드의 시간 기준 3가지로, `Event Time`은 실제 사건 발생 시각(Producer/페이로드 기록), `Ingestion Time`은 브로커 디스크 적재 시각(`LogAppendTime`), `Processing Time`은 Streams 앱 소비 시각(`WallclockTimestampExtractor`)입니다.
- **아키텍처 맥락:** Kafka Streams 기본값은 `Event Time`이며, 이를 통해 네트워크 지연 도착이나 과거 데이터 재처리 시에도 항상 일관되고 재현 가능한 윈도우 집계가 보장됩니다.
- **시험 포인트:** `WallclockTimestampExtractor`(Processing Time)를 쓰면 과거 로그 백필 시 모든 과거 이벤트가 현재 시각 윈도우에 몰려 통계가 왜곡됩니다.

### Grace Period (`ofSizeAndGrace`) & `suppress()`
- **정의:** `Grace Period`는 윈도우 종료 시각이 지난 뒤에도 지연 도착(Out-of-Order) 레코드를 허용해 집계에 반영하는 유예 기간이며, `suppress(Suppressed.untilWindowCloses(...))`는 윈도우가 Grace Period까지 완전히 닫힌 후 최종 결과만 1회 방출하는 연산자입니다.
- **아키텍처 맥락:** 매 레코드 도착 시마다 중간 집계 업데이트가 쏟아져 다운스트림 알림이나 DB 쓰기가 폭주하는 것을 방지할 때 `suppress()`를 사용합니다.
- **시험 포인트:** `suppress(untilWindowCloses)`는 Event Time 기반의 `Stream Time`이 `(windowEnd + grace)`를 넘어야 방출되므로 입력 토픽 트래픽이 완전히 멈추면 마지막 창이 대기할 수 있습니다.

### Interactive Queries
- **정의:** Kafka Streams 애플리케이션 내부에 분산된 RocksDB State Store의 최신 상태를 별도 외부 DB 복제 없이 HTTP/RPC로 직접 조회하는 기능입니다.
- **아키텍처 맥락:** 인스턴스마다 `application.server` 주소를 등록하면 `queryMetadataForKey()` API를 통해 특정 키를 소유한 원격 인스턴스 위치를 찾아 라우팅할 수 있습니다.
- **시험 포인트:** Interactive Queries의 조회 정확도는 로컬 상태 복제 지연에 의존하며 쓰기-읽기 간 Eventual Consistency 특성을 갖습니다.

### ksqlDB (`CREATE STREAM` / `CREATE TABLE` & Push vs. Pull Query)
- **정의:** Java 코딩 없이 표준 SQL 문법만으로 Kafka 토픽을 스트림/테이블로 선언해 필터링·조인·집계하는 이벤트 스트리밍 데이터베이스(내부적으로 Kafka Streams 토폴로지 실행)입니다.
- **아키텍처 맥락:** `EMIT CHANGES`를 붙인 **Push Query**는 지속적인 실시간 변화 스트림을 구독하고, `EMIT` 없는 **Pull Query**는 Materialized `TABLE`의 현재 상태 스냅샷을 단발 HTTP 요청으로 조회합니다.
- **시험 포인트:** Pull Query는 집계/테이블화되어 State Store가 있는 `TABLE`에만 실행 가능하며 무상태 `STREAM`에는 사용할 수 없습니다.

### TLS / SSL & Mutual TLS (mTLS)
- **정의:** 클라이언트-브로커 및 브로커 간 네트워크 통신을 X.509 인증서(`Keystore` 개인키, `Truststore` 신뢰 CA)로 암호화하는 프로토콜이며, 브로커에 `ssl.client.auth=required`를 켜면 클라이언트 신원까지 상호 검증하는 `mTLS`가 됩니다.
- **아키텍처 맥락:** 도청 및 중간자 공격을 차단하며, mTLS 사용 시 인증서의 Distinguished Name(DN) 또는 커스텀 Principal Builder로 추출한 이름이 ACL의 `Principal`로 사용됩니다.
- **시험 포인트:** TLS 암호화를 켜면 브로커에서 커널 `sendfile()` Zero-Copy가 비활성화되므로 브로커 CPU 여유를 더 확보해야 합니다.

### SASL (`PLAIN` / `SCRAM-SHA-512` / `OAUTHBEARER` / `GSSAPI`)
- **정의:** `SASL_SSL` 리스너 위에서 클라이언트 신원을 인증하는 4대 메커니즘(정적 JAAS `PLAIN`, 동적 해시 인증 `SCRAM`, OIDC/JWT 토큰 `OAUTHBEARER`, Kerberos `GSSAPI`)입니다.
- **아키텍처 맥락:** 프로덕션에서는 브로커 재시작 없이 `kafka-configs.sh`로 계정 추가·비밀번호 회전이 가능한 `SCRAM-SHA-512` 또는 중앙 IdP SSO 연동용 `OAUTHBEARER`가 표준입니다.
- **시험 포인트:** `SASL_PLAINTEXT`는 암호화가 없어 토큰/자격증명이 평문 노출되므로 반드시 TLS와 결합된 `SASL_SSL`을 사용해야 합니다.

### Kafka ACLs (`StandardAuthorizer`)
- **정의:** 인증된 주체(`Principal`)가 특정 리소스(`Topic`, `Group`, `Cluster`, `TransactionalId`)에 대해 수행할 수 있는 작업(`READ`, `WRITE`, `CREATE`, `DESCRIBE`, `ALTER`)을 `ALLOW`/`DENY`로 제어하는 인가 체계입니다.
- **아키텍처 맥락:** KRaft 모드에서는 `StandardAuthorizer`를 사용하며, `allow.everyone.if.no.acl.found=false`(기본값)일 때 ACL이 지정되지 않은 모든 접근은 거부됩니다(`super.users` 제외).
- **시험 포인트:** Consumer가 토픽을 읽으려면 **`Topic` `READ` ACL뿐 아니라 `Group` 리소스에 대한 `READ` ACL도 반드시 함께 부여**해야 합니다.

### MirrorMaker 2 (MM2)
- **정의:** Kafka Connect 프레임워크 기반으로 `MirrorSourceConnector`, `MirrorCheckpointConnector`, `MirrorHeartbeatConnector`를 묶어 멀티 클러스터 간 토픽 데이터·설정·ACL·컨슈머 오프셋을 복제하는 공식 도구입니다.
- **아키텍처 맥락:** 기본적으로 소스 클러스터 별칭 접두사(`<source>.<topic>`)를 붙여 타겟에 생성함으로써 Active-Active 양방향 복제 시 무한 복제 루프(Ping-Pong)를 방지합니다.
- **시험 포인트:** 소스와 타겟 파티션의 오프셋 번호는 1:1로 일치하지 않으므로 DR 페일오버 시 `MirrorCheckpointConnector`와 `RemoteClusterUtils`를 통한 **Offset Translation**이 필수입니다.

### Consumer Lag (`records-lag-max`)
- **정의:** 파티션에 기록된 최신 끝 오프셋(`LEO`)에서 특정 Consumer Group이 마지막으로 커밋한 오프셋을 뺀 값으로, 소비가 실시간 유입보다 얼마나 뒤처져 있는지를 나타냅니다.
- **아키텍처 맥락:** `kafka-consumer-groups.sh --describe`, Burrow, Prometheus JMX Exporter로 모니터링하며 컨슈머 증설이나 장애 조기 경보의 1차 지표입니다.
- **시험 포인트:** Lag이 일시 증가하더라도 `CURRENT-OFFSET`이 계속 전진하면 정상 스파이크이고 정지해 있으면 장애이며, 트랜잭션 토픽에서는 Control Record 때문에 `Lag=1~2`처럼 보일 수 있습니다.

### JMX 핵심 브로커 메트릭 (`URP` / `OfflinePartitions` / `ActiveController`)
- **정의:** 클러스터 건강도를 감시하는 최우선 3대 브로커 JMX 지표(`UnderReplicatedPartitions == 0`, `OfflinePartitionsCount == 0`, 합계 `ActiveControllerCount == 1`)입니다.
- **아키텍처 맥락:** `URP > 0`은 일부 팔로워가 리더 복제를 따라잡지 못하는 디스크/네트워크/GC 이상 신호이고, `OfflinePartitionsCount > 0`은 리더 자체가 없어 서비스가 중단된 P1 긴급 장애입니다.
- **시험 포인트:** `ISRShrinksPerSec`와 `ISRExpandsPerSec`가 반복 치솟는다면 `replica.lag.time.max.ms` 경계에서 브로커가 흔들리는(Flapping) 징후입니다.

### Partition Reassignment & Throttle (`kafka-reassign-partitions.sh`)
- **정의:** 브로커를 새로 증설하거나 기존 브로커를 퇴역시킬 때 파티션 레플리카를 다른 브로커로 물리적 이동·재배치하는 운영 CLI 절차입니다.
- **아키텍처 맥락:** 브로커를 추가해도 기존 파티션은 자동 이동하지 않으므로 `--generate`로 계획을 세우고 `--execute --throttle <bytes/sec>`로 대역폭을 제한해 운영 트래픽을 보호하며 이동합니다.
- **시험 포인트:** 이동 완료 후 반드시 `--verify`를 실행해야 설정되었던 복제 스로틀(`leader/follower.replication.throttled.rate`)이 안전하게 해제됩니다.

### Client Quotas (클라이언트 쿼터)
- **정의:** 특정 User Principal 또는 `client-id`가 브로커의 네트워크 대역폭(`producer_byte_rate`, `consumer_byte_rate`)이나 요청 처리 CPU 비율(`request_percentage`)을 독점하지 못하도록 브로커가 동적으로 스로틀링(응답 지연)하는 멀티테넌시 보호 기능입니다.
- **아키텍처 맥락:** 잘못 구현된 폭주 배치 애플리케이션이 클러스터 전체 I/O를 마비시키는 Noisy Neighbor 문제를 원천 차단합니다.
- **시험 포인트:** 쿼터 초과 시 연결을 강제 끊는 것이 아니라 브로커가 응답 지연 시간(`throttle_time_ms`)을 계산해 지연 응답함으로써 클라이언트 속도를 제어합니다.
