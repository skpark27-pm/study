#!/usr/bin/env python3
"""
Build dedicated Apache Kafka & Event Streaming (Confluent CCDAK) track (/kafka-streaming, 2,000 CBT Qs):
  - Domain 1 (25%, 500 Qs): Kafka Architecture, KRaft & Storage
  - Domain 2 (25%, 500 Qs): Producers, Consumers & Delivery Guarantees
  - Domain 3 (25%, 500 Qs): Kafka Connect & Schema Registry
  - Domain 4 (25%, 500 Qs): Kafka Streams, ksqlDB, Security & Operations
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

KAFKA_CFG = {
    "slug": "kafka-streaming",
    "prefix": "KFK",
    "title": "Apache Kafka & Event Streaming (Confluent CCDAK)",
    "short_title": "Apache Kafka (CCDAK)",
    "subtitle": "Confluent CCDAK 기준 · KRaft/Partition/ISR/Tiered Storage · acks/EOS/Rebalancing/DLQ · Kafka Connect/Debezium/Schema Registry · Kafka Streams/ksqlDB/보안 & 2,000문항 CBT",
    "badge_text": "CONFLUENT · KAFKA",
    "accent": "#1e293b",
    "accent_dark": "#0f172a",
    "accent_light": "#f1f5f9",
    "grad_end": "#334155",
    "passing_pct": 70,
    "passing_label": "70% 이상 (Confluent CCDAK 기준)",
    "official_count": 60,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: KRaft, Partition, Segment, ISR, min.insync.replicas, Log Compaction, Tiered Storage, acks=all, Idempotent Producer, EOS, Cooperative Sticky, Offset Commit, DLQ, Kafka Connect, Debezium CDC, SMT, Schema Registry, Avro, KStream, KTable, GlobalKTable, RocksDB, ksqlDB, SASL, MirrorMaker 2)...",
    "seed": 20261263,
    "svgs": [
        (
            "01_kafka_kraft_producer_consumer.svg",
            "Apache Kafka Core: KRaft Quorum, Storage & Producer/Consumer",
            "D1 아키텍처·KRaft·저장소(Partition/ISR/Tiered) · D2 Producer(acks/EOS)·Consumer(Rebalancing/DLQ)",
            [
                ("1. KRaft & Brokers (D1)", "NO ZOOKEEPER QUORUM", [
                    ("KRaft Metadata Quorum", "Raft 합의 기반 메타데이터 로그 내장"),
                    ("Controller & Broker 분리", "Dedicated Quorum · 빠른 장애 복구"),
                    ("Bootstrap & Rack Aware", "클라이언트 메타데이터 탐색·랙 분산"),
                    ("Unclean Leader Election", "false 유지로 데이터 유실 원천 차단"),
                ]),
                ("2. Storage & Replication", "APPEND-ONLY LOG", [
                    ("Partition & Segment", ".log / .index / .timeindex 세그먼트"),
                    ("Zero-Copy & Page Cache", "OS 커널 sendfile 직결 · 초고속 I/O"),
                    ("ISR & min.insync.replicas", "acks=all + min.insync=2 내구성 보장"),
                    ("Compaction & Tiered", "키별 최신 상태 보존 · S3/GCS 오프로드"),
                ]),
                ("3. Producer Path (D2)", "DURABILITY & BATCHING", [
                    ("acks=0 / 1 / all(-1)", "지연 vs 무유실 내구성 트레이드오프"),
                    ("Idempotent & EOS", "PID+Seq 중복 제거 · 트랜잭션 원자성"),
                    ("batch.size & linger.ms", "StickyPartitioner · lz4/zstd 압축"),
                    ("delivery.timeout.ms", "재시도 상한 · max.in.flight<=5 순서"),
                ]),
                ("4. Consumer Path (D2)", "SCALE & RECOVERY", [
                    ("Consumer Group 매핑", "1 파티션 = 그룹 내 최대 1 컨슈머"),
                    ("Cooperative Sticky", "Stop-the-World 없는 점진적 리밸런스"),
                    ("Offset Commit & Poll", "CommitSync/Async · max.poll.interval"),
                    ("read_committed & DLQ", "커밋된 트랜잭션만 소비 · Poison 방어"),
                ]),
            ],
        ),
        (
            "02_kafka_connect_streams_security.svg",
            "Kafka Ecosystem: Connect, Schema Registry, Streams & Security",
            "D3 Kafka Connect·Debezium CDC·Schema Registry · D4 Kafka Streams·ksqlDB·보안·MirrorMaker 2",
            [
                ("1. Kafka Connect (D3)", "DECLARATIVE PIPELINES", [
                    ("Distributed Mode", "config/offsets/status 내부 토픽 저장"),
                    ("Source & Sink Tasks", "tasks.max 병렬화 · REST API 관리"),
                    ("Debezium CDC & Outbox", "DB WAL/Binlog 실시간 캡처·이중쓰기 방지"),
                    ("SMT & Connect DLQ", "레코드 경량 변환 · 실패 메시지 격리"),
                ]),
                ("2. Schema Registry (D3)", "DATA CONTRACTS", [
                    ("5-Byte Wire Header", "Magic Byte(0) + 4B Schema ID 전송"),
                    ("Avro · Protobuf · JSON", "압축·스키마 진화 vs 가독성·도구 생태계"),
                    ("Subject Naming 전략", "TopicName vs RecordName 멀티 이벤트"),
                    ("Compatibility Modes", "BACKWARD / FORWARD / FULL 호환 규칙"),
                ]),
                ("3. Streams & ksqlDB (D4)", "REALTIME PROCESSING", [
                    ("KStream · KTable · Global", "이벤트 스트림 vs 최신 상태 테이블"),
                    ("RocksDB & Changelog", "로컬 상태 저장 · Standby 빠른 복구"),
                    ("Windows & Event Time", "Tumbling/Hopping/Session · Grace"),
                    ("ksqlDB Push & Pull", "SQL 스트림 변환 · 상태 포인트 조회"),
                ]),
                ("4. Security & Ops (D4)", "GOVERNANCE & DR", [
                    ("TLS / mTLS & SASL", "구간 암호화 · SCRAM-SHA-512 / OAUTH"),
                    ("ACLs & Least Privilege", "Principal·Resource·Operation 세밀 제어"),
                    ("MirrorMaker 2 (MM2)", "크로스 클러스터 복제·오프셋 변환"),
                    ("Lag & JMX Monitoring", "URP=0 유지 · Consumer Lag & Quota"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🏗️", "D1: Kafka 아키텍처 · KRaft · 저장소", 25, 500, "Domain 1: Kafka Architecture, KRaft & Storage (25%)", [
            ("브로커 · KRaft 쿼럼 · 컨트롤러 아키텍처", [
                {
                    "name": "KRaft (Kafka Raft Metadata Mode) vs ZooKeeper 제거",
                    "option": "외부 ZooKeeper 클러스터 없이 Kafka 자체가 `__cluster_metadata` 토픽과 Raft 합의 알고리즘으로 메타데이터를 관리하는 KRaft 모드를 사용해 수백만 파티션 확장성과 밀리초 단위 컨트롤러 페일오버를 확보한다",
                    "best_for": "단일 보안·배포 모델로 클러스터 운영 복잡도를 낮추고 대규모 파티션 환경에서 빠른 메타데이터 전파 달성",
                    "constraint": "KRaft 쿼럼은 과반수(Quorum, (N/2)+1) 유지를 위해 3개 또는 5개 홀수 노드 구성이 필수임",
                    "limit": "ZooKeeper 기반 레거시(Kafka 3.x 이전/마이그레이션 미완료) 환경에서는 브로커 재시작 시 컨트롤러 로드 병목이 발생할 수 있음",
                    "diff": "CCDAK에서 가장 먼저 묻는 Kafka 3.3+/4.0 표준 메타데이터 아키텍처인 KRaft와 레거시 ZooKeeper의 구조적 차이를 구분합니다.",
                },
                {
                    "name": "KRaft Combined Mode vs Isolated Controller/Broker Mode",
                    "option": "개발·소규모 환경에서는 한 노드가 브로커와 컨트롤러를 겸하는 `process.roles=broker,controller`(Combined)를 쓰고, 프로덕션에서는 리소스 경합과 장애 전파를 막기 위해 `controller`와 `broker` 노드를 분리(Isolated)한다",
                    "best_for": "트래픽 급증이나 GC Pause 발생 시 브로커 부하가 메타데이터 컨트롤러 쿼럼 안정성을 침해하지 않도록 격리",
                    "constraint": "Isolated 모드에서는 `controller.quorum.voters` 또는 동적 쿼럼(KIP-853)에 전용 컨트롤러 엔드포인트를 정확히 지정해야 함",
                    "limit": "대규모 프로덕션에서 Combined 모드를 사용하면 브로커 디스크/네트워크 포화 시 컨트롤러 하트비트 지연으로 클러스터 전체 메타데이터가 흔들림",
                    "diff": "프로덕션 고가용성 클러스터 설계 시 `process.roles` 분리 전략의 판단 기준을 판별합니다.",
                },
                {
                    "name": "Active Controller 선출 및 Unclean Leader Election 통제",
                    "option": "메타데이터 및 파티션 리더십을 총괄하는 Active Controller를 쿼럼에서 단일 선출하고, 금융·주문 등 무유실 워크로드에서는 `unclean.leader.election.enable=false`를 유지해 ISR 외부의 뒤처진 레플리카가 리더가 되는 것을 차단한다",
                    "best_for": "네트워크 분할이나 브로커 장애 복구 과정에서 이미 커밋된 메시지가 덮어써지는 데이터 유실 원천 방지",
                    "constraint": "모든 ISR 레플리카가 다운되면 해당 파티션은 ISR 복구 전까지 일시적으로 쓰기/읽기 불가(가용성 희생, 일관성 우선) 상태가 됨",
                    "limit": "`unclean.leader.election.enable=true`로 설정하면 가용성은 유지되나 ISR 밖의 구버전 레플리카가 리더가 되어 데이터 유실·오프셋 불일치가 발생함",
                    "diff": "CAP 트레이드오프에서 데이터 일관성(Consistency) vs 가용성(Availability)을 결정하는 대표 설정을 구분합니다.",
                },
                {
                    "name": "Bootstrap Servers · Metadata Discovery & Rack Awareness",
                    "option": "클라이언트는 `bootstrap.servers` 중 연결 가능한 아무 브로커에 초기 연결해 전체 토픽·파티션 리더 메타데이터를 받아 직접 리더 브로커와 통신하며, 브로커 `broker.rack` 설정으로 레플리카를 가용 영역(AZ) 간 분산 배치한다",
                    "best_for": "특정 AZ 장애 시에도 파티션 레플리카와 ISR이 살아남아 무중단 페일오버 달성",
                    "constraint": "`bootstrap.servers`에는 단일 브로커가 아닌 최소 2~3개 브로커 주소를 콤마로 나열해 초기 접속 단일 장애점(SPOF)을 제거해야 함",
                    "limit": "모든 브로커가 동일 `broker.rack`을 갖거나 설정이 누락되면 한 랙/AZ에 모든 레플리카가 몰려 랙 장애 시 파티션 전체가 중단됨",
                    "diff": "Kafka 클라이언트의 직접 리더 라우팅 원리와 물리적 장애 격리(Rack Awareness) 설정을 확인합니다.",
                },
            ]),
            ("토픽 · 파티션 · 세그먼트 물리 저장 구조", [
                {
                    "name": "파티션(Partition) 병렬성 및 키 기반 순서 보장",
                    "option": "토픽을 여러 파티션(Append-Only 불변 로그)으로 분할해 다수 브로커에 분산 저장·병렬 처리하되, 동일 비즈니스 엔티티(예: `order_id`)를 메시지 Key로 지정해 해시(`murmur2`)로 항상 같은 파티션에 라우팅함으로써 키 단위 순서를 엄격히 보장한다",
                    "best_for": "주문 생성→결제→배송 상태 변경처럼 키별 순서가 필수인 대규모 이벤트 스트림의 수평 확장",
                    "constraint": "토픽 전체의 전역 순서(Global Ordering)가 필요하면 파티션 1개만 사용해야 하며 이는 처리량 상한을 초래함",
                    "limit": "운영 중 파티션 수를 늘리면 기존 키의 `hash(key) % numPartitions` 매핑이 달라져 이전 메시지와 신규 메시지가 다른 파티션에 기록됨",
                    "diff": "파티션 수 확장 시 키 해시 재분배 함정과 Kafka의 순서 보장 범위(파티션 내부 한정)를 판별합니다.",
                },
                {
                    "name": "세그먼트(Log Segment: .log / .index / .timeindex) 롤링",
                    "option": "각 파티션 디렉토리 내부는 `segment.bytes`(기본 1GB) 또는 `segment.ms`(기본 7일) 조건에 따라 여러 세그먼트 파일(`.log`, `.index`, `.timeindex`)로 분할되며, 오직 Active Segment에만 추가(Append)되고 비활성 세그먼트만 삭제·압축 대상이 된다",
                    "best_for": "오프셋 및 타임스탬프 기반 희소 인덱스(Sparse Index) 이진 탐색으로 O(log N) 수준의 빠른 시크와 안전한 백그라운드 정리 수행",
                    "constraint": "Active Segment는 아직 롤링되지 않았으므로 보존 기간(`retention.ms`)이 지나도 즉시 삭제되지 않음",
                    "limit": "`segment.bytes`를 지나치게 작게 설정하면 파일 디스크립터(Open File Handles) 고갈과 잦은 파일 핸들 오버헤드가 발생함",
                    "diff": "디스크 세그먼트 물리 구조와 왜 만료된 메시지가 즉시 삭제되지 않을 수 있는지(Active Segment 규칙)를 구분합니다.",
                },
                {
                    "name": "파티션 수 산정 원칙 (Throughput vs Recovery/FD 비용)",
                    "option": "목표 처리량을 단일 파티션의 Producer/Consumer 처리량으로 나눈 값과 최대 컨슈머 병렬성 요구치를 기준으로 적정 파티션 수를 산정하되, 브로커당 권장 파티션 한도와 장애 시 리더 선출 지연 및 오픈 파일 수를 함께 고려한다",
                    "best_for": "과소 파티션으로 인한 컨슈머 병렬성 병목과 과다 파티션으로 인한 메모리·복제·리밸런스 지연을 동시에 회피",
                    "constraint": "Kafka에서 파티션 수는 늘릴 수는 있어도(단 키 매핑 변경 주의) 직접 줄이는 것은 불가능하며 새 토픽 마이그레이션이 필요함",
                    "limit": "단순히 '많으면 좋다'고 수천 개 파티션을 무분별하게 생성하면 Producer 버퍼 메모리 단편화, 파일 핸들 급증, E2E 지연 증가가 발생함",
                    "diff": "파티션 수 축소 불가 제약과 적정 파티션 사이징의 트레이드오프를 확인합니다.",
                },
                {
                    "name": "Zero-Copy (sendfile) & OS Page Cache 기반 I/O 가속",
                    "option": "Kafka 브로커는 JVM Heap에 메시지를 캐싱하지 않고 OS 커널의 Page Cache에 의존하며, TLS 미사용 일반 소비 시 `sendfile()` 시스템 콜(Zero-Copy)로 Page Cache에서 NIC 소켓 버퍼로 유저 공간 복사 없이 데이터를 직접 전송한다",
                    "best_for": "컨텍스트 스위칭과 JVM GC(Garbage Collection) 부하를 극소화해 네트워크 대역폭 한계까지 읽기/쓰기 성능 극대화",
                    "constraint": "JVM Heap은 통상 6GB 내외로 작게 유지하고 나머지 서버 RAM을 OS Page Cache에 할당해야 효율이 극대화됨",
                    "limit": "SSL/TLS 암호화를 활성화하면 브로커가 유저 공간으로 데이터를 복호화/암호화해야 하므로 Zero-Copy가 우회되어 CPU 사용량이 증가함",
                    "diff": "Kafka의 고성능 비밀(Sequential Disk I/O + Page Cache + Zero-Copy)과 JVM Heap 과다 할당 안티패턴을 판별합니다.",
                },
            ]),
            ("복제(Replication) · ISR · min.insync.replicas 내구성", [
                {
                    "name": "Leader-Follower 복제 모델과 ISR (In-Sync Replicas)",
                    "option": "모든 Producer 쓰기와 기본 Consumer 읽기는 파티션 Leader가 처리하고 Follower들이 비동기 Pull 방식으로 로그를 복제하며, `replica.lag.time.max.ms`(기본 30초) 이내에 Leader를 따라잡고 있는 레플리카 집합을 ISR로 유지한다",
                    "best_for": "단일 브로커 장애 시에도 최신 커밋 데이터를 보유한 ISR 멤버 중 하나로 즉시 리더를 전환해 무손실 복구",
                    "constraint": "복제 팩터(`replication.factor`)는 프로덕션 최소 3으로 설정해야 1대 브로커 점검 중 1대 장애가 겹쳐도 내구성이 유지됨",
                    "limit": "Follower가 디스크 병목이나 긴 GC Pause로 30초 이상 Fetch를 못하면 ISR에서 제외(Shrink)되며, `UnderReplicatedPartitions` 알람이 발생함",
                    "diff": "ISR 동적 축소·확장 메커니즘과 Leader 중심 읽기/쓰기 모델의 원리를 구분합니다.",
                },
                {
                    "name": "min.insync.replicas & acks=all 조합의 내구성 공식",
                    "option": "프로덕션 무유실 쓰기를 위해 `replication.factor=3`, `min.insync.replicas=2`(브로커/토픽 설정)와 Producer `acks=all`을 결합해 최소 2개 레플리카(리더 1 + 팔로워 1)에 기록될 때만 성공 응답을 반환한다",
                    "best_for": "1대의 브로커 장애를 완벽히 견디면서(N-1 가용) 동시에 단 한 건의 커밋된 메시지도 유실하지 않는 표준 내구성 패턴",
                    "constraint": "`min.insync.replicas`를 `replication.factor`와 같게(예: 3과 3) 두면 브로커 1대만 재시작해도 `NotEnoughReplicasException`으로 쓰기가 전면 중단됨",
                    "limit": "Producer가 `acks=1`을 쓰면 토픽에 `min.insync.replicas=2`가 설정되어 있어도 검증 없이 리더 단독 기록 후 즉시 성공 처리되어 장애 시 유실됨",
                    "diff": "CCDAK 단골 계산 문제인 RF=3, min.isr=2, acks=all 조합과 `NotEnoughReplicasException` 발생 조건을 판별합니다.",
                },
                {
                    "name": "High Watermark (HW) · Log End Offset (LEO) & Leader Epoch",
                    "option": "모든 ISR 레플리카에 복제가 완료된 오프셋 경계인 High Watermark(HW) 이하의 메시지만 Consumer에게 노출하고, Leader Epoch를 기록해 리더 전환 시 잘못된 오프셋 절단(Truncation)이나 로그 분기를 방지한다",
                    "best_for": "복제 중인 미확정 데이터를 소비자가 먼저 읽어 나중에 롤백·불일치가 생기는 더티 리드(Dirty Read) 방지",
                    "constraint": "LEO(Log End Offset)는 각 레플리카가 가진 마지막 오프셋+1이며, HW는 모든 ISR의 최소 LEO로 전진함",
                    "limit": "구버전 HW 기반 Truncation의 미세한 장애 시나리오(리더 재선출 직후)에서 데이터 손실·분기 위험이 있어 KIP-101 Leader Epoch가 필수 도입됨",
                    "diff": "HW(소비 가능 경계)와 LEO(물리적 로그 끝), 그리고 Leader Epoch의 역할을 정확히 구분합니다.",
                },
                {
                    "name": "Follower Fetching (KIP-392 Rack-Aware Consumer Fetch)",
                    "option": "멀티 AZ 클러스터에서 지연시간과 Cross-AZ 네트워크 전송 비용을 줄이기 위해 브로커의 `replica.selector.class=RackAwareReplicaSelector`와 컨슈머 `client.rack`을 설정해 동일 랙의 최신 Follower로부터 직접 메시지를 읽는다",
                    "best_for": "클라우드 환경(AWS/GCP/Azure)에서 Cross-AZ 데이터 전송 비용을 대폭 절감하고 읽기 지연시간을 단축",
                    "constraint": "읽기 일관성(HW 이하만 읽기)은 유지되나 Follower 복제 지연만큼 아주 미세한 읽기 지연이 추가될 수 있으며 Consumer만 지원(Producer는 항상 Leader 쓰기)",
                    "limit": "컨슈머 `client.rack`과 브로커 `broker.rack` 값이 일치하지 않으면 기본값인 Leader Fetch로 폴백됨",
                    "diff": "기본 '항상 Leader 읽기' 규칙과 KIP-392 Follower Fetching의 예외 적용 조건을 판별합니다.",
                },
            ]),
            ("보존 정책 · Log Compaction · Tiered Storage", [
                {
                    "name": "Time/Size Retention (cleanup.policy=delete)",
                    "option": "시계열 로그·클릭스트림 등 이벤트 이력 보존에는 `cleanup.policy=delete`를 적용하고 `retention.ms`(기본 7일) 또는 `retention.bytes`(무제한 -1) 기준으로 만료된 비활성 세그먼트를 삭제한다",
                    "best_for": "소비 완료 여부와 무관하게 일정 기간(예: 7일·30일) 동안 다수 컨슈머가 자유롭게 리플레이할 수 있는 이벤트 백본 유지",
                    "constraint": "`retention.bytes`는 토픽 전체가 아니라 **파티션당(per-partition)** 최대 바이트 한도임에 유의해야 함",
                    "limit": "RabbitMQ 같은 전통 큐와 달리 Kafka는 소비자가 읽었다고 해서 즉시 메시지를 삭제하지 않으며, 디스크 계산 시 파티션 수 × retention.bytes를 간과하면 디스크 풀 장애가 발생함",
                    "diff": "retention.bytes의 '파티션당' 단위 함정과 Consumer 소비 여부와 무관한 보존 원리를 확인합니다.",
                },
                {
                    "name": "Log Compaction (cleanup.policy=compact & Tombstone)",
                    "option": "각 메시지 Key별로 가장 최신 Value만 유지해야 하는 변경 이력·상태 토픽에는 `cleanup.policy=compact`를 설정하고, 특정 Key를 영구 삭제할 때는 Value가 `null`인 Tombstone 메시지를 발행한다",
                    "best_for": "사용자 프로필 스냅샷, Kafka Connect 오프셋 토픽, KTable Changelog처럼 키별 최신 상태 복원이 필수인 무한 보존 토픽",
                    "constraint": "모든 레코드에 반드시 non-null Key가 있어야 하며, Tombstone은 `delete.retention.ms`(기본 24시간) 이후 완전히 제거되어 오프라인 컨슈머가 삭제 이벤트를 놓치지 않게 함",
                    "limit": "컴팩션은 비활성 세그먼트에만 백그라운드 스레드(`log.cleaner`)로 실행되므로 Active Segment나 `min.cleanable.dirty.ratio` 미달 구간에서는 중복 키가 일시적으로 남아있을 수 있음",
                    "diff": "Log Compaction의 비결정적 실행 시점(최소 1개 이상 최신 보장), Tombstone(`null` value), `delete.retention.ms` 역할을 판별합니다.",
                },
                {
                    "name": "Hybrid Retention (cleanup.policy=compact,delete)",
                    "option": "동일 키의 최신 상태를 압축해 공간을 절약하면서도 오래된 미갱신 키는 일정 기간 후 완전히 파기해야 할 때 `cleanup.policy=compact,delete`를 동시 지정한다",
                    "best_for": "규제 보존 기간(예: 90일) 내에 중복 상태 업데이트는 압축하되 장기 미접속 고객 상태는 자동 만료시켜야 하는 파이프라인",
                    "constraint": "콤마로 두 정책을 연결하며 `retention.ms`와 `min.compaction.lag.ms`를 함께 튜닝해 의도치 않은 조기 삭제/압축을 방지함",
                    "limit": "단순 `compact`만 써야 할 마스터 데이터(예: `__consumer_offsets`, `_schemas`)에 `delete`를 섞으면 장기 미갱신 핵심 메타데이터가 영구 소실됨",
                    "diff": "두 보존 정책의 병합 동작과 절대 delete를 섞으면 안 되는 시스템 토픽 구분을 확인합니다.",
                },
                {
                    "name": "Tiered Storage (KIP-405: Remote Storage 오프로딩)",
                    "option": "롤링 완료된 비활성 로컬 세그먼트를 브로커 SSD/EBS 대신 객체 스토리지(S3/GCS/Azure Blob)로 자동 오프로드하는 Tiered Storage(`remote.storage.enable=true`)를 활성화해 `local.retention.ms`와 전체 `retention.ms`를 분리한다",
                    "best_for": "수개월~수년 장기 이벤트 보존과 대용량 과거 리플레이(Backfill)를 저비용 객체 스토리지로 처리하면서 로컬 디스크 증설·리밸런싱 비용 제거",
                    "constraint": "Active Segment는 항상 로컬 디스크에 유지되며 `local.retention.ms`는 전체 `retention.ms`보다 작거나 같아야 함",
                    "limit": "과거 데이터를 원격 스토리지에서 읽는 Cold Consumer가 늘어나도 로컬 디스크 병목은 없으나 원격 스토리지 GET API 지연 및 전송 비용을 고려해야 함",
                    "diff": "컴퓨팅(브로커)과 장기 스토리지(S3)를 분리하는 Kafka 3.6+/4.0 Tiered Storage의 로컬 vs 원격 보존 설정 차이를 판별합니다.",
                },
            ]),
        ]),
        ("domain2", "📨", "D2: Producer · Consumer · 전달 보장", 25, 500, "Domain 2: Producers, Consumers & Delivery Guarantees (25%)", [
            ("Producer 내구성 · acks · Idempotent · Transactions(EOS)", [
                {
                    "name": "acks=0 vs acks=1 vs acks=all (-1) 내구성 스펙트럼",
                    "option": "메트릭·로그 유실 허용 초저지연에는 `acks=0`(전송 즉시 성공) 또는 `acks=1`(리더 기록만 확인)을 쓰고, 중요 비즈니스 이벤트에는 `acks=all`과 `min.insync.replicas=2`를 조합해 모든 ISR 기록 완료 후 응답을 받는다",
                    "best_for": "비즈니스 중요도에 맞춰 처리 지연시간과 데이터 유실 확률 사이의 최적 지점 선택",
                    "constraint": "`acks=1`에서는 리더가 기록 후 팔로워 복제 전에 급사하면 유실이 발생하며, `acks=all`은 단독으로는 불충분하고 반드시 `min.insync.replicas>=2`와 짝을 이뤄야 함",
                    "limit": "`acks=0`에서는 브로커가 내려가거나 직렬화·파티션 예외 외에 브로커 측 기록 실패를 Producer가 전혀 감지할 수 없음",
                    "diff": "acks 3단계의 정확한 확인 시점과 `acks=all` + `min.insync.replicas=1`일 때 발생하는 무용지물 함정을 판별합니다.",
                },
                {
                    "name": "Idempotent Producer (enable.idempotence=true · PID & Sequence)",
                    "option": "Kafka 3.0+ 기본값인 `enable.idempotence=true`를 통해 브로커가 각 Producer ID(PID)와 파티션별 단조 증가 Sequence Number를 추적하게 하여, 네트워크 타임아웃 재시도로 인한 중복 저장을 단일 파티션 내에서 완벽히 제거한다",
                    "best_for": "네트워크 불안정으로 브로커 ACK가 유실되어 Producer가 재전송할 때 발생하는 메시지 중복(At-Least-Once 부작용) 차단",
                    "constraint": "멱등성 활성화를 위해서는 반드시 `acks=all`, `retries > 0`, `max.in.flight.requests.per.connection <= 5` 조건을 만족해야 함",
                    "limit": "Idempotent Producer의 중복 제거 범위는 **단일 Producer 세션 × 단일 파티션**으로 한정되며, 여러 토픽/파티션 간 원자성이나 Producer 재시작 후 이전 세션 중복은 트랜잭션이 필요함",
                    "diff": "Idempotent Producer(단일 파티션·세션 중복 제거)와 Transactional EOS(다중 파티션 원자성)의 경계를 명확히 구분합니다.",
                },
                {
                    "name": "max.in.flight.requests.per.connection (≤5) 순서 보장 원리",
                    "option": "Idempotent Producer 활성화 상태에서 `max.in.flight.requests.per.connection`을 5 이하(기본값 5)로 유지해, 파이프라이닝으로 높은 처리량을 내면서도 브로커 버퍼가 Sequence Number 기준으로 최대 5개 배치의 순서를 재정렬·보장하게 한다",
                    "best_for": "`max.in.flight=1`로 낮출 때 발생하는 극심한 네트워크 왕복 지연 없이 파이프라이닝 성능과 파티션 내 엄격한 순서 동시 확보",
                    "constraint": "Idempotence가 비활성화된 구버전/특수 설정에서는 `max.in.flight > 1` + `retries > 0` 조합 시 배치1 실패 재시도 중 배치2가 먼저 기록되어 순서 역전이 발생함",
                    "limit": "Idempotent 모드에서 `max.in.flight`를 6 이상으로 설정하면 Kafka 클라이언트가 `ConfigException`을 발생시켜 실행을 거부함",
                    "diff": "과거 `max.in.flight=1` 권장 사항이 현대 Kafka(Idempotent + `<=5`)에서 어떻게 대체되었는지 판별합니다.",
                },
                {
                    "name": "Transactional Producer & Exactly-Once Semantics (EOS)",
                    "option": "고유한 `transactional.id`를 부여하고 `initTransactions()` / `beginTransaction()` / `sendOffsetsToTransaction()` / `commitTransaction()` API를 사용해 다수 파티션 쓰기와 Consumer 오프셋 커밋을 단일 원자적(Atomic) 트랜잭션으로 묶는다",
                    "best_for": "Consume-Transform-Produce 파이프라인에서 입력 오프셋 커밋과 출력 토픽 기록 중 하나만 성공하는 부분 실패(좀비 중복) 차단",
                    "constraint": "다운스트림 Consumer가 반드시 `isolation.level=read_committed`로 설정되어야 미커밋·중단된 트랜잭션 레코드를 읽지 않음",
                    "limit": "트랜잭션은 Kafka 내부(Kafka→Kafka)에만 원자성을 보장하며, 외부 DB나 REST API 호출까지 2PC로 묶어주지는 못함(외부는 Outbox/Idempotent Sink 필요)",
                    "diff": "EOS가 작동하는 정확한 경계(Kafka 클러스터 내부 한정)와 `transactional.id`의 Zombie Fencing 역할을 구분합니다.",
                },
            ]),
            ("Producer 배치 · 압축 · 파티셔닝 · 재시도 튜닝", [
                {
                    "name": "batch.size & linger.ms 처리량-지연시간 균형",
                    "option": "파티션별 배치 최대 크기인 `batch.size`(기본 16KB)와 배치가 꽉 차기를 기다리는 최대 대기 시간 `linger.ms`(기본 0→5ms+)를 상향 조정해 네트워크 요청 횟수와 브로커 CPU 부하를 줄이고 압축 효율을 높인다",
                    "best_for": "초당 수십만 건 이상의 고처리량 이벤트 수집 파이프라인에서 네트워크·브로커 오버헤드 대폭 절감",
                    "constraint": "배치가 `batch.size`에 먼저 도달하면 `linger.ms`를 다 기다리지 않고 즉시 전송되며, 둘 중 먼저 도래하는 조건이 발송 트리거가 됨",
                    "limit": "트래픽이 적은 저빈도 토픽에 `linger.ms`를 과도하게(예: 1000ms) 주면 불필요한 E2E 지연이 발생하고, `batch.size`가 단일 메시지보다 작으면 배칭 없이 즉시 전송됨",
                    "diff": "Producer 배칭의 OR 트리거(`batch.size` 도달 OR `linger.ms` 만료)와 지연시간 트레이드오프를 확인합니다.",
                },
                {
                    "name": "Compression Codec 선택 (none / gzip / snappy / lz4 / zstd)",
                    "option": "Producer 측에서 `compression.type`을 지정해 배치 단위로 압축 전송하고 브로커는 재압축 없이 그대로 디스크 저장 및 Consumer 전송까지 End-to-End로 유지하며, 일반 표준은 `lz4` 또는 `snappy`, 높은 압축률은 `zstd`를 선택한다",
                    "best_for": "네트워크 대역폭, 브로커 디스크 사용량, Consumer 전송량을 동시에 절감",
                    "constraint": "압축은 단일 레코드가 아니라 **배치(Batch)** 단위로 동작하므로 `linger.ms > 0`으로 배치 크기를 키워야 압축률이 급상승함",
                    "limit": "토픽 설정(`compression.type=producer` 기본값)과 다른 코덱을 브로커에 강제하면 브로커가 매 배치를 풀고 재압축하느라 CPU가 폭증하며, `gzip`은 CPU 부하가 가장 커 실시간 고처리량에 불리함",
                    "diff": "Kafka 압축의 E2E 유지 원리(브로커 압축해제 없음)와 코덱별 CPU vs 압축률 특성을 판별합니다.",
                },
                {
                    "name": "StickyPartitioner & Keyed vs Null-Key 파티셔닝 전략",
                    "option": "키가 있는 메시지는 `murmur2(key) % numPartitions`로 동일 파티션에 고정하고, 키가 `null`인 메시지는 Kafka 2.4+ 기본 `StickyPartitioner`를 통해 한 배치가 가득 찰 때까지 동일 파티션에 모은 뒤 다음 파티션으로 전환한다",
                    "best_for": "Null-Key 메시지가 파티션마다 1건씩 흩어져 배칭이 깨지던 구버전 Round-Robin의 성능 저하 해결",
                    "constraint": "특정 핫 키(Hot Key, 예: 전체 트래픽의 80%가 단일 고객 ID)가 존재하면 파티션 스큐(Partition Skew)가 발생하므로 복합 키/솔팅이 필요함",
                    "limit": "파티션 스큐 상태에서 키가 없는 데이터만 Sticky하게 쏠릴 때 `partitioner.adaptive.partitioning.enable=true`를 쓰지 않으면 느린 브로커로 계속 배치가 몰릴 수 있음",
                    "diff": "Round-Robin 대비 StickyPartitioner의 배칭 이점과 Hot Key 편향 해결 전략을 구분합니다.",
                },
                {
                    "name": "delivery.timeout.ms · retries · buffer.memory & max.block.ms",
                    "option": "Producer의 총 전송 허용 시간은 `delivery.timeout.ms`(기본 120초)로 제어하고(`retries`는 기본 `Integer.MAX_VALUE`), `buffer.memory` 고갈 시 `send()`가 블로킹되는 최대 대기 시간은 `max.block.ms`(기본 60초)로 제한한다",
                    "best_for": "브로커 리더 전환 같은 일시적 장애(`NotLeaderOrFollowerException`)를 애플리케이션 크래시 없이 안전하게 자동 재시도",
                    "constraint": "`delivery.timeout.ms >= linger.ms + request.timeout.ms` 부등식을 반드시 만족해야 설정 오류가 나지 않음",
                    "limit": "네트워크 중단이 60초 이상 지속되어 `buffer.memory`가 꽉 차면 `max.block.ms` 이후 `TimeoutException`이 발생해 호출 스레드가 예외를 받게 됨",
                    "diff": "Producer 내부 타임아웃 계층 구조(`max.block.ms` vs `linger.ms` vs `request.timeout.ms` vs `delivery.timeout.ms`)를 판별합니다.",
                },
            ]),
            ("Consumer Group · Rebalancing 프로토콜 · 오프셋 관리", [
                {
                    "name": "Consumer Group 파티션 할당 (1 Partition = 1 Consumer in Group)",
                    "option": "동일 `group.id`에 속한 컨슈머들은 토픽 파티션을 상호 배타적으로 나눠 처리(Queue 모델)하고, 서로 다른 `group.id`는 동일 토픽 전체를 독립적으로 각자 소비(Pub/Sub 모델)한다",
                    "best_for": "단일 애플리케이션의 수평 확장(Scale-out)과 다수 마이크로서비스의 독립적 이벤트 팬아웃을 단일 아키텍처로 동시 지원",
                    "constraint": "컨슈머 그룹 내 컨슈머 인스턴스 수가 토픽 파티션 수를 초과하면 초과된 컨슈머는 어떤 파티션도 받지 못하고 유휴(Idle) 상태가 됨",
                    "limit": "처리 병목을 해결하려고 파티션을 늘리지 않은 채 컨슈머 인스턴스만 10대에서 20대로 증설하면 나머지 10대는 놀게 됨",
                    "diff": "CCDAK 기본 핵심인 '파티션 수 = 그룹 내 최대 유효 병렬 컨슈머 수' 법칙을 확인합니다.",
                },
                {
                    "name": "Eager (Range/RoundRobin) vs CooperativeStickyAssignor",
                    "option": "모든 컨슈머가 보유 파티션을 일괄 반납하고 잠시 멈추는(Stop-the-World) Eager 리밸런싱 대신 `partition.assignment.strategy=CooperativeStickyAssignor`를 적용해 이동이 필요한 파티션만 점진적(Incremental)으로 재할당한다",
                    "best_for": "대규모 컨슈머 그룹 배포·롤링 리스타트 중 전체 파이프라인 소비가 수십 초간 멈추는 가용성 절벽 방지",
                    "constraint": "롤링 업그레이드 시 구버전 Eager 할당자와 섞일 경우 호환성 목록(`RangeAssignor,CooperativeStickyAssignor`)을 거쳐 2단계로 전환해야 함",
                    "limit": "기본값 `RangeAssignor`는 여러 토픽을 함께 구독할 때 앞번호 파티션(P0)이 특정 컨슈머에 몰리는 불균형과 Stop-the-World 현상을 유발함",
                    "diff": "Eager vs Cooperative Sticky 리밸런싱의 중단 여부와 `RangeAssignor`의 멀티 토픽 편향 문제를 구분합니다.",
                },
                {
                    "name": "Static Group Membership (group.instance.id) & session.timeout.ms",
                    "option": "각 컨슈머에 고유한 `group.instance.id`를 부여하는 Static Membership을 활성화하고 `session.timeout.ms`를 충분히 설정하면, 컨테이너 재시작·짧은 GC 동안 컨슈머가 LeaveGroup을 보내지 않고 복귀 시 기존 파티션을 리밸런스 없이 그대로 유지한다",
                    "best_for": "Kubernetes Pod 재시작이나 Kafka Streams 상태 저장소(RocksDB) 재할당 비용이 큰 애플리케이션의 불필요한 리밸런스 스톰 제거",
                    "constraint": "실제 영구 스케일 인(축소) 시에는 `session.timeout.ms` 만료를 기다리거나 AdminClient로 명시적 멤버 제거를 수행해야 함",
                    "limit": "동일한 `group.instance.id`를 실수로 두 개의 실행 중 인스턴스에 중복 할당하면 선점(Fencing)으로 기존 인스턴스가 강제 탈퇴됨",
                    "diff": "Dynamic Membership의 즉시 리밸런싱 vs Static Membership의 무중단 재연결 원리를 판별합니다.",
                },
                {
                    "name": "Offset Commit 전략 (Auto Commit vs CommitSync vs CommitAsync)",
                    "option": "중복/유실 방지가 중요할 때는 `enable.auto.commit=false`로 두고 비즈니스 DB/외부 처리가 완료된 직후 `commitSync()`(재시도 보장) 또는 루프 내 `commitAsync()` + 종료 `finally` 블록의 `commitSync()` 조합을 사용한다",
                    "best_for": "메시지를 `poll()`로 가져오자마자 아직 처리하기 전에 자동 커밋 타이머가 돌아 장애 시 메시지가 유실되는 현상 차단",
                    "constraint": "자동 커밋(`auto.commit.interval.ms=5000`)은 다음 `poll()` 호출 시점에 이전 배치의 오프셋을 일괄 커밋하므로, 처리 중 크래시 시 At-Least-Once로 재처리되거나 순서 꼬임 시 유실 위험이 있음",
                    "limit": "`commitAsync()`만 쓰고 재시도를 안 하면 일시 실패 후 더 큰 오프셋이 먼저 커밋될 때 리밸런싱 시 옛 오프셋 덮어쓰기 역전이 일어남(그래서 콜백/비동기+종료시 동기 패턴 사용)",
                    "diff": "Auto Commit의 내부 동작 시점(`poll()` 호출 시)과 동기/비동기 수동 커밋의 안전한 조합 패턴을 구분합니다.",
                },
            ]),
            ("Consumer 폴링 · 격리 수준 · 에러 핸들링 및 DLQ", [
                {
                    "name": "max.poll.interval.ms & max.poll.records 폴 루프 생존 관리",
                    "option": "하트비트 스레드는 `heartbeat.interval.ms`/`session.timeout.ms`로 네트워크 생존을 알리고, 실제 비즈니스 처리 시간 상한은 `max.poll.interval.ms`(기본 5분)로 관리하므로 1회 처리량이 무거우면 `max.poll.records`(기본 500)를 줄여 타임아웃 리밸런스를 방지한다",
                    "best_for": "메시지 처리 시간이 길어 Group Coordinator가 컨슈머를 사망 판정하고 무한 리밸런싱 루프(Rebalance Storm)에 빠지는 장애 예방",
                    "constraint": "`max.poll.interval.ms` 내에 다음 `poll()`을 호출하지 못하면 하트비트가 정상이어도 그룹에서 추방됨",
                    "limit": "단순히 `max.poll.interval.ms`만 수 시간으로 늘리면 진짜 애플리케이션 데드락 발생 시 장애 감지와 파티션 인계가 그만큼 지연됨",
                    "diff": "Heartbeat 스레드(`session.timeout.ms`)와 Main Poll 스레드(`max.poll.interval.ms`)의 분리된 역할을 판별합니다.",
                },
                {
                    "name": "isolation.level (read_uncommitted vs read_committed)",
                    "option": "Transactional Producer가 발행한 토픽을 소비할 때 Consumer에 `isolation.level=read_committed`를 설정해 커밋 완료된 트랜잭션 메시지와 비트랜잭션 메시지만 읽고 중단(Aborted)된 트랜잭션은 건너뛴다",
                    "best_for": "롤백된 결제/주문 이벤트를 컨슈머가 잘못 읽어 상태 오염이 발생하는 문제 방지",
                    "constraint": "트랜잭션이 아직 열려(Open) 있으면 그 뒤에 이미 커밋된 오프셋이라도 LSO(Last Stable Offset) 경계에서 트랜잭션 종료 시점까지 소비가 대기함",
                    "limit": "기본값 `read_uncommitted` 상태에서는 Producer가 `abortTransaction()`을 호출해도 Consumer가 해당 레코드를 그대로 읽어버림",
                    "diff": "High Watermark(HW) vs Last Stable Offset(LSO)과 `read_committed`의 블로킹 특성을 구분합니다.",
                },
                {
                    "name": "Non-Blocking Retry Topics & Dead Letter Queue (DLQ) 패턴",
                    "option": "일시적 외부 API 장애 시 메인 컨슈머 스레드를 `Thread.sleep`으로 막지 않고 `retry-1m`, `retry-5m` 토픽으로 지연 라우팅하고, 최대 재시도 초과나 영구 오류는 원본 페이로드·예외 스택·헤더를 담아 DLQ 토픽으로 격리한다",
                    "best_for": "특정 1건의 실패 메시지가 전체 파티션의 수만 건 정상 메시지 소비(Lag 급증)를 멈추게 하는 Head-of-Line Blocking 해소",
                    "constraint": "동일 키의 엄격한 순서가 필수인 파이프라인에서 Retry 토픽을 쓰면 재시도 메시지가 후속 메시지보다 늦게 처리되어 순서가 바뀔 수 있음",
                    "limit": "예외 발생 시 아무 조치 없이 `seek()`로 무한 재시도하거나 `Thread.sleep`을 오래 걸면 `max.poll.interval.ms` 초과로 그룹 전체가 리밸런싱됨",
                    "diff": "Blocking Retry(순서 유지 vs 처리량 저하)와 Non-Blocking Retry/DLQ(고가용성 vs 키 순서 주의) 트레이드오프를 판별합니다.",
                },
                {
                    "name": "Backpressure 제어 (pause/resume) & Poison Pill 직렬화 방어",
                    "option": "하위 시스템 부하 시 `consumer.pause(partitions)`로 폴링을 유지하며 데이터 수신만 일시 중지해 리밸런싱을 피하고, 역직렬화 불가 메시지(Poison Pill)는 `ErrorHandlingDeserializer`로 감싸 예외를 포착한 뒤 DLQ로 보낸다",
                    "best_for": "잘못된 포맷의 단 1건 메시지가 컨슈머를 무한 재시작(Crash Loop)시키는 장애와 백프레셔로 인한 그룹 이탈을 동시 예방",
                    "constraint": "`pause()` 상태에서도 `poll()` 루프는 주기적으로 호출되어야 `max.poll.interval.ms` 만료 및 하트비트가 유지됨",
                    "limit": "일반 `Deserializer`를 그대로 쓰면 `poll()` 내부에서 역직렬화 예외가 터져 애플리케이션 코드의 try-catch가 오프셋을 넘기지 못하고 같은 오프셋에서 무한 실패함",
                    "diff": "Poison Pill 대응을 위한 Deserializer 래핑과 `pause()/resume()` 기반 안전한 백프레셔 제어를 확인합니다.",
                },
            ]),
        ]),
        ("domain3", "🔌", "D3: Kafka Connect · Schema Registry", 25, 500, "Domain 3: Kafka Connect & Schema Registry (25%)", [
            ("Kafka Connect 아키텍처 · Worker 모드 · Task 병렬성", [
                {
                    "name": "Standalone Mode vs Distributed Mode (내부 토픽 3종)",
                    "option": "로컬 테스트나 단일 파일 수집에는 Standalone 모드를 쓰고, 프로덕션에서는 여러 Worker가 클러스터를 이루어 설정(`config.storage.topic`), 오프셋(`offset.storage.topic`), 상태(`status.storage.topic`)를 Kafka 내부 토픽에 저장하는 Distributed 모드를 사용한다",
                    "best_for": "Worker 장애 시 다른 Worker로 Task를 자동 리밸런스해 무중단 고가용성 및 수평 확장 확보",
                    "constraint": "Distributed 모드 내부 토픽 3개는 모두 `cleanup.policy=compact`여야 하며 특히 `config.storage.topic`은 반드시 단일 파티션(`partitions=1`)이어야 함",
                    "limit": "Distributed 클러스터에서 서로 다른 `group.id`를 주면 별도 클러스터로 분리되고, 로컬 파일에 오프셋을 저장하는 Standalone은 노드 장애 시 복구가 안 됨",
                    "diff": "Connect Distributed 모드의 3대 내부 컴팩트 토픽(`config`/`offset`/`status`)과 Standalone의 한계를 판별합니다.",
                },
                {
                    "name": "Connector vs Task 분리 및 tasks.max 병렬 실행",
                    "option": "Connector는 외부 시스템 스키마/테이블을 탐색해 작업을 분할(Partitioning)하는 논리적 조정자이고, 실제 데이터 복사는 상태 없는 Task들이 수행하며 `tasks.max`로 최대 병렬 Task 수를 제한한다",
                    "best_for": "Worker 수에 따라 다수의 Task를 클러스터 전체에 균등 분산해 데이터 수집·적재 처리량을 선형 확장",
                    "constraint": "Sink Connector의 실제 병렬성은 `min(tasks.max, 구독 토픽의 총 파티션 수)`를 넘을 수 없고, Source Connector는 소스 시스템 분할 단위(예: DB 테이블 수)에 의해 제약됨",
                    "limit": "토픽 파티션이 4개인데 Sink Connector `tasks.max=10`으로 올려도 6개 Task는 유휴 상태가 되며, 단일 테이블 로그를 읽는 Debezium MySQL Source는 `tasks.max=1`로 고정됨",
                    "diff": "Connector(작업 분할)와 Task(실제 I/O 실행)의 역할 및 `tasks.max` 상한 제약 조건을 구분합니다.",
                },
                {
                    "name": "Source Connector vs Sink Connector 오프셋 저장 메커니즘",
                    "option": "Source Connector는 외부 시스템의 커서(LSN/Binlog 위치/타임스탬프)를 Connect의 `offset.storage.topic`에 저장하고, Sink Connector는 Kafka Consumer Group으로 동작하므로 표준 `__consumer_offsets` 토픽에 오프셋을 커밋한다",
                    "best_for": "Source와 Sink 각각의 원천 시스템 특성에 맞춘 정확한 재시작 지점(Checkpoint) 추적",
                    "constraint": "Sink Connector 오프셋을 되감기(Reset)하려면 Kafka Consumer Group 오프셋 리셋 절차(`kafka-consumer-groups`) 또는 Connect REST API `offsets` 엔드포인트를 사용해야 함",
                    "limit": "Sink Connector의 오프셋이 `offset.storage.topic`에 있다고 착각하면 장애 후 재처리 위치 수정 시 엉뚱한 토픽을 건드리게 됨",
                    "diff": "CCDAK에서 자주 혼동하는 Source(`offset.storage.topic`) vs Sink(`__consumer_offsets`) 오프셋 저장 위치를 판별합니다.",
                },
                {
                    "name": "Connect REST API · Converter (Avro/JsonConverter) & Error Tolerance",
                    "option": "포트 8083 REST API(`POST /connectors`, `PUT /connectors/{name}/config`)로 커넥터를 동적 관리하고, Worker/Connector 단위로 `key.converter`/`value.converter`를 Schema Registry와 연동(예: `AvroConverter`)한다",
                    "best_for": "별도 애플리케이션 코딩·배포 없이 JSON 설정 선언만으로 표준화된 엔터프라이즈 통합 파이프라인 운영",
                    "constraint": "Converter는 Kafka Connect 내부 Struct(Connect Schema)와 바이트 포맷(Avro/JSON/Protobuf) 간 직렬화를 담당하며, Producer Serializer와 구분됨",
                    "limit": "`JsonConverter`에서 `schemas.enable=true`(기본값)일 때 Schema 없는 순수 JSON 토픽을 Sink로 읽으면 `Unknown magic byte` 또는 스키마 파싱 에러로 Task가 즉시 실패함",
                    "diff": "`schemas.enable` 불일치 에러와 Connect `Converter` vs Kafka Client `Serializer` 계층 차이를 구분합니다.",
                },
            ]),
            ("Debezium CDC · Outbox 패턴 · Single Message Transforms (SMT)", [
                {
                    "name": "Log-Based CDC (Debezium WAL/Binlog) vs Polling JDBC Source",
                    "option": "운영 RDBMS의 변경사항을 실시간 캡처할 때 주기적 `SELECT` 쿼리로 DB 부하를 주고 `DELETE`를 놓치는 JDBC Polling 대신, DB 트랜잭션 로그(PostgreSQL WAL, MySQL Binlog)를 비침습적으로 테일링하는 Debezium Log-Based CDC를 사용한다",
                    "best_for": "운영 DB 성능 영향 없이 INSERT/UPDATE/DELETE 모든 변경과 변경 전후 상태(before/after)를 밀리초 단위로 캡처",
                    "constraint": "DB 서버의 Binlog/Logical Replication 활성화, 충분한 WAL 보존 정책, 초기 스냅샷(Initial Snapshot) 락/부하 관리가 필수임",
                    "limit": "JDBC Source Connector는 타임스탬프/증분 ID 컬럼이 없으면 사용 불가하며 물리적 `DELETE` 행과 두 폴링 주기 사이의 중간 상태 변경을 감지할 수 없음",
                    "diff": "Polling CDC(JDBC)의 삭제 누락·DB 부하 한계와 Log-Based CDC(Debezium)의 완전성을 판별합니다.",
                },
                {
                    "name": "Transactional Outbox Pattern + Debezium Event Router",
                    "option": "마이크로서비스가 DB 업데이트와 Kafka 발행을 동시에 하다 한쪽만 실패하는 Dual-Write 문제를 막기 위해, 비즈니스 테이블 변경과 이벤트 기록(`outbox` 테이블 INSERT)을 단일 로컬 ACID DB 트랜잭션으로 묶고 Debezium + Outbox Event Router SMT로 Kafka 토픽에 발행한다",
                    "best_for": "분산 2PC(Two-Phase Commit) 없이도 비즈니스 상태 변경과 이벤트 발행 간 원자성과 최소 한 번(At-Least-Once) 전달 보장",
                    "constraint": "다운스트림 컨슈머는 Debezium 재시작 시 동일 Outbox 이벤트 중복 수신에 대비해 이벤트 ID 기반 멱등 소비(Idempotent Consumer)를 구현해야 함",
                    "limit": "서비스 코드에서 DB 커밋 직후 `kafkaProducer.send()`를 직접 호출하는 Dual-Write는 네트워크 단절 시 영구 데이터 불일치를 유발함",
                    "diff": "마이크로서비스 이벤트 발행 정석인 Dual-Write 회피 & Outbox 패턴의 동작 흐름을 확인합니다.",
                },
                {
                    "name": "Single Message Transforms (SMT: MaskField, ExtractField, TimestampRouter)",
                    "option": "별도의 Kafka Streams 앱을 띄우지 않고 Connect 파이프라인 내부에서 레코드 단위로 `MaskField`(PII 마스킹), `ReplaceField`(컬럼명 변경/제외), `TimestampRouter`(날짜별 토픽/인덱스 라우팅), `ExtractField` 같은 경량 SMT 체인을 적용한다",
                    "best_for": "단순 필드 제거·마스킹·토픽명 라우팅을 선언적 설정만으로 저비용 처리",
                    "constraint": "SMT는 **단일 메시지(Stateless, 1-to-1)** 변환만 가능하며, 여러 메시지 집계(Aggregation), 다중 토픽 조인(Join), 상태 조회는 절대 수행할 수 없음",
                    "limit": "조인·윈도우 집계·복잡한 분기 로직이 필요한 변환을 무리하게 커스텀 SMT로 구현하려 하면 확장성과 상태 관리가 붕괴됨(Kafka Streams/ksqlDB 영역)",
                    "diff": "SMT(단일 레코드 무상태 경량 변환) vs Kafka Streams(상태 기반 조인/집계) 선택 기준을 명확히 판별합니다.",
                },
                {
                    "name": "Connect DLQ (errors.deadletterqueue.topic.name) & Error Tolerance",
                    "option": "일부 레코드의 변환·역직렬화 오류 때문에 전체 Connector Task가 `FAILED`로 멈추지 않도록 `errors.tolerance=all`과 `errors.deadletterqueue.topic.name`, `errors.deadletterqueue.context.headers.enable=true`를 설정해 문제 레코드와 원인 헤더를 격리한다",
                    "best_for": "스파이크성 스키마 불일치나 오염된 레코드가 들어와도 정상 파이프라인 가동률을 100% 유지하면서 사후 추적 가능",
                    "constraint": "Connect DLQ와 `errors.tolerance`는 Sink Connector에서 변환/직렬화/쓰기 오류를 주로 다루며, 잘못된 설정으로 인한 시스템 인증/연결 오류까지 무시하지는 않음",
                    "limit": "`errors.tolerance=all`만 켜고 DLQ 토픽을 지정하지 않으면 실패 메시지가 로그 외에 아무 곳에도 남지 않고 조용히 유실됨",
                    "diff": "DLQ 없는 `errors.tolerance=all`의 조용한 데이터 유실 위험과 헤더 컨텍스트 활성화의 중요성을 확인합니다.",
                },
            ]),
            ("Schema Registry 아키텍처 · 직렬화 포맷 비교", [
                {
                    "name": "Schema Registry Wire Format (Magic Byte + 4-byte Schema ID)",
                    "option": "Producer는 매 메시지에 전체 스키마 텍스트를 넣는 대신 Schema Registry에서 스키마를 등록/조회해 얻은 4바이트 정수 Schema ID를 `0x00`(Magic Byte 1B) + `Schema ID`(4B) 헤더로 붙여 전송하고, Consumer는 ID로 스키마를 캐시 조회해 역직렬화한다",
                    "best_for": "네트워크 페이로드 크기를 획기적으로 줄이면서도 모든 메시지에 강타입 데이터 계약(Data Contract)과 버전 추적 적용",
                    "constraint": "Schema Registry가 장애 나더라도 이미 ID를 캐시한 Producer/Consumer는 일정 시간 동작하나 신규 스키마 등록/조회는 실패하므로 Active-Passive(또는 Primary-Secondary) 이중화가 필수임",
                    "limit": "Schema Registry를 거치지 않고 순수 JSON이나 문자열을 섞어 발행된 토픽을 AvroDeserializer로 읽으면 첫 바이트가 `0x00`이 아니므로 `Unknown magic byte!` 예외가 발생함",
                    "diff": "5바이트 와이어 헤더 구조와 실무·시험 단골 에러인 `Unknown magic byte` 원인을 판별합니다.",
                },
                {
                    "name": "Apache Avro vs Protobuf vs JSON Schema 포맷 선택 기준",
                    "option": "필드명 없이 태그/위치 기반 초경량 바이너리 인코딩과 성숙한 Kafka/Hadoop 생태계가 필요하면 **Avro**, gRPC·다중 언어 명시적 필드 번호(`field tag`)가 중요하면 **Protobuf**, 사람이 읽을 수 있는 텍스트 기반 계약이 필요하면 **JSON Schema**를 선택한다",
                    "best_for": "성능, 페이로드 크기, 개발 생산성, 스키마 진화 엄격도 요구사항에 맞는 최적 직렬화 표준 확립",
                    "constraint": "Avro는 스키마가 없으면 바이너리를 전혀 해독할 수 없으므로 Schema Registry 의존성이 가장 높으며, 필드 이름 변경 시 `aliases` 또는 기본값(`default`) 관리가 중요함",
                    "limit": "JSON Schema는 필드명이 매 메시지에 반복되어 페이로드 크기가 크고 파싱 CPU 비용이 높으며 스키마 진화 제약이 Avro/Protobuf보다 느슨할 수 있음",
                    "diff": "CCDAK에서 비교 출제되는 3대 직렬화 포맷(Avro/Protobuf/JSON Schema)의 와이어 효율성과 생태계 특성을 구분합니다.",
                },
                {
                    "name": "Subject Naming Strategy (TopicName vs RecordName vs TopicRecordName)",
                    "option": "단일 토픽에 하나의 이벤트 타입만 흐르는 표준 구조에서는 `TopicNameStrategy`(`<topic>-value`)를, 하나의 토픽에 OrderCreated·OrderCancelled 등 여러 이벤트 타입을 함께 담고 싶을 때는 `RecordNameStrategy` 또는 `TopicRecordNameStrategy`를 사용한다",
                    "best_for": "동일 엔티티의 다양한 이벤트를 단일 토픽에 모아 파티션 내 엄격한 인과 순서를 보장하면서 각 타입별 독립 스키마 검증 유지",
                    "constraint": "Producer와 Consumer 양쪽 설정(`value.subject.name.strategy`)이 반드시 일치해야 올바른 Subject 경로에서 스키마를 조회함",
                    "limit": "기본값 `TopicNameStrategy` 상태에서 한 토픽에 서로 다른 두 Avro 레코드를 발행하면 호환성 검사(Compatibility Check)에서 즉시 거부됨",
                    "diff": "단일 토픽 다중 이벤트 타입(Multi-Event Topic) 구현 시 필수 변경 설정인 Subject Naming Strategy 3종을 판별합니다.",
                },
                {
                    "name": "Schema Registry 고가용성 (_schemas 토픽 & Leader 선출)",
                    "option": "여러 Schema Registry 인스턴스를 stateless하게 띄우고 동일한 `kafkastore.topic=_schemas`(단일 파티션, `cleanup.policy=compact`)와 `kafkastore.bootstrap.servers`를 공유하게 해 Primary(Leader) 선출과 Secondary 읽기/프록시 구조로 고가용성을 구성한다",
                    "best_for": "별도 외부 RDBMS 없이 Kafka 자체 컴팩트 토픽을 단일 진실 원천(SSOT)으로 삼아 메타데이터 내구성 확보",
                    "constraint": "`_schemas` 토픽은 반드시 파티션 1개(`partitions=1`) 및 `cleanup.policy=compact`로 생성되어 스키마 ID 할당의 전역 순서를 보장해야 함",
                    "limit": "Secondary 노드로 쓰기 요청이 들어오면 내부적으로 Primary 노드로 포워딩하므로 Primary 선출이 깨지면 신규 스키마 등록이 불가능해짐",
                    "diff": "Schema Registry의 상태 저장 방식(`_schemas` 단일 파티션 컴팩트 토픽)과 다중 인스턴스 동작 원리를 확인합니다.",
                },
            ]),
            ("Schema Evolution · 호환성 모드(Compatibility Modes)", [
                {
                    "name": "BACKWARD & BACKWARD_TRANSITIVE (Consumer 선 업그레이드)",
                    "option": "새 스키마(V2)로 만든 Consumer가 이전 스키마(V1)로 기록된 기존 데이터를 문제없이 읽을 수 있게 하는 기본값 **BACKWARD**(직전 버전만 호환) 또는 **BACKWARD_TRANSITIVE**(과거 모든 버전과 호환)를 적용해 Consumer를 먼저 업그레이드한다",
                    "best_for": "토픽에 과거 버전 데이터가 많이 남아 있어 새 Consumer가 과거~현재 데이터를 모두 재처리해야 하는 환경",
                    "constraint": "BACKWARD 호환을 지키려면 새 필드 추가 시 반드시 `default` 값을 지정해야 하며(선택적 삭제는 허용), 기본값 없는 필수 필드 추가는 거부됨",
                    "limit": "BACKWARD 모드에서 Producer를 먼저 V2로 올려버리면 기존 V1 Consumer가 V2 데이터를 읽지 못해 파이프라인 장애가 발생함",
                    "diff": "Schema Registry 기본값 `BACKWARD`의 허용 변경(기본값 있는 필드 추가/필드 삭제)과 안전한 배포 순서(Consumer 먼저)를 판별합니다.",
                },
                {
                    "name": "FORWARD & FORWARD_TRANSITIVE (Producer 선 업그레이드)",
                    "option": "이전 스키마(V1)를 쓰는 구버전 Consumer가 새 스키마(V2)로 작성된 데이터를 안전하게 읽고 무시할 수 있도록 **FORWARD** / **FORWARD_TRANSITIVE**를 적용해 Producer를 먼저 업그레이드한다",
                    "best_for": "다수의 다운스트림 Consumer 팀을 동시에 통제·업그레이드하기 어려워 Producer가 먼저 새 스키마를 내보내야 하는 환경",
                    "constraint": "FORWARD 호환을 지키려면 필드 추가는 자유로우나, 기존 필드를 삭제할 때는 구 스키마에서 해당 필드에 `default` 값이 있었어야 함(필수 필드 삭제 불가)",
                    "limit": "FORWARD 모드에서 구버전 Consumer가 없애고 싶은 필수 필드를 무작정 지우면 이전 스키마 기반 Consumer가 역직렬화에 실패함",
                    "diff": "BACKWARD(새 Consumer가 옛 데이터 읽음)와 FORWARD(옛 Consumer가 새 데이터 읽음)의 대칭 규칙 및 배포 순서를 판별합니다.",
                },
                {
                    "name": "FULL & FULL_TRANSITIVE 양방향 스키마 진화",
                    "option": "Producer와 Consumer 중 어느 쪽을 먼저 업그레이드해도 안전해야 하는 엄격한 엔터프라이즈 환경에서는 BACKWARD와 FORWARD를 모두 만족하는 **FULL** / **FULL_TRANSITIVE** 호환성 모드를 강제한다",
                    "best_for": "독립적으로 배포되는 수많은 마이크로서비스 간 무중단 롤링 업그레이드 및 양방향 롤백 안전성 보장",
                    "constraint": "FULL 모드에서는 **기본값(`default`)이 있는 선택적 필드 추가**와 **기본값이 있던 필드의 삭제**만 허용되어 스키마 변경 자유도가 가장 엄격함",
                    "limit": "비전이적(`BACKWARD`/`FORWARD`/`FULL`) 모드는 직전 버전 V(n-1)만 검사하므로 V1→V2→V3 과정에서 V1과 V3 호환성이 깨질 수 있음(완전 보장에는 `*_TRANSITIVE` 사용)",
                    "diff": "단일 직전 버전 검사 vs `*_TRANSITIVE` 전 버전 누적 검사, 그리고 FULL 모드의 최소 허용 변경 규칙을 구분합니다.",
                },
                {
                    "name": "NONE vs Broker-Side Schema Validation & Logical Types",
                    "option": "호환성 검사를 끄는 `NONE`은 개발 초기 프로토타이핑 외 프로덕션 사용을 피하고, 임의의 미승인 Producer가 쓰레기 데이터를 넣지 못하도록 브로커 측 `confluent.value.schema.validation=true`와 Avro Logical Types(`timestamp-millis`, `decimal`)를 활용한다",
                    "best_for": "클라이언트가 Schema Registry를 우회해 깨진 바이트를 토픽에 직접 쓰는 사고를 브로커 입구에서 원천 차단",
                    "constraint": "브로커 측 스키마 검증은 브로커가 Schema ID 헤더 유무와 유효성을 검사하므로 소폭의 브로커 CPU 오버헤드가 추가됨",
                    "limit": "프로덕션에서 호환성 모드를 `NONE`으로 바꾸면 호환되지 않는 변경으로 인해 다운스트림 컨슈머 전체가 즉시 크래시함",
                    "diff": "Schema Registry(클라이언트 협력 계약) vs 브로커 측 강제 검증(Broker-side Validation)의 보안 경계를 판별합니다.",
                },
            ]),
        ]),
        ("domain4", "⚡", "D4: Kafka Streams · ksqlDB · 보안/운영", 25, 500, "Domain 4: Kafka Streams, ksqlDB, Security & Operations (25%)", [
            ("Kafka Streams 추상화: KStream · KTable · GlobalKTable", [
                {
                    "name": "KStream (Append-Only 이벤트 스트림) vs KTable (Changelog 최신 상태)",
                    "option": "결제 발생·클릭 로그처럼 모든 사건이 독립적 의미를 갖는 불변 이벤트 흐름은 `KStream`으로, 고객 주소·상품 재고처럼 동일 Key에 대해 가장 최신 값으로 덮어써지는(Upsert) 상태 뷰는 `KTable`로 모델링한다",
                    "best_for": "이벤트 소싱(Event Stream)과 현재 상태(Materialized Table)의 이중성(Stream-Table Duality)을 직관적으로 표현",
                    "constraint": "KTable에서 특정 Key를 삭제하려면 Value가 `null`인 Tombstone 레코드를 입력해야 상태 저장소에서 해당 엔트리가 제거됨",
                    "limit": "결제 트랜잭션 이력을 KTable로 읽으면 동일 고객 ID의 이전 결제 건들이 모두 마지막 결제로 덮어써져 매출 합계가 누락됨",
                    "diff": "KStream(모든 레코드 보존/Insert) vs KTable(키별 최신 값 Upsert/Delete)의 의미론적 차이를 판별합니다.",
                },
                {
                    "name": "GlobalKTable (전체 파티션 브로드캐스트 & Non-Key Join)",
                    "option": "국가 코드, 상품 카테고리, 환율표처럼 크기가 작고 자주 바뀌지 않는 마스터 참조 테이블은 모든 Streams 인스턴스에 전체 파티션 데이터를 복제하는 `GlobalKTable`로 로드해 Co-Partitioning 없이 Foreign-Key Join을 수행한다",
                    "best_for": "주문 스트림의 Key는 `order_id`인데 조인할 참조 테이블의 Key가 `country_code`인 Non-Key Join 문제 해결",
                    "constraint": "GlobalKTable은 토픽의 **모든 파티션** 데이터를 각 인스턴스 로컬에 전부 저장하므로 대용량 테이블에 사용하면 메모리/디스크 폭발을 일으킴",
                    "limit": "KTable과 달리 GlobalKTable은 입력 이벤트의 도착 순서와 비동기적으로 먼저 로드되므로 조인 시점의 엄격한 시간 동기화가 약할 수 있으며 Changelog 백업 토픽을 따로 만들지 않고 원본 토픽에서 복구함",
                    "diff": "KTable(파티션 분할·Co-Partitioning 필수) vs GlobalKTable(전체 복제·KeyValueMapper 임의 키 조인)을 판별합니다.",
                },
                {
                    "name": "Stream-Table Join · Co-Partitioning 요건 (동일 파티션 수/키)",
                    "option": "`KStream-KStream`, `KStream-KTable`, `KTable-KTable` 기본 키 조인을 수행할 때는 조인 대상 양쪽 토픽이 **동일한 파티션 수**, **동일한 키(Key)**, **동일한 파티셔너**를 갖도록 Co-Partitioning을 보장한다",
                    "best_for": "동일 키의 두 스트림/테이블 레코드가 항상 같은 StreamTask 내부의 로컬 RocksDB에 떨어지도록 보장해 네트워크 셔플 없이 초고속 조인 수행",
                    "constraint": "앞선 연산에서 `selectKey()`나 `map()`으로 키를 변경(Key-Changing Operation)하면 Kafka Streams가 자동으로 `repartition` 내부 토픽을 생성해 데이터를 재분배함",
                    "limit": "양쪽 토픽의 파티션 수가 다르면 `TopologyException`이 발생하며, 키가 같더라도 커스텀 파티셔너가 다르면 조인 매칭이 조용히 실패함",
                    "diff": "Co-Partitioning 3대 조건과 `map()`/`selectKey()` vs `mapValues()`/`flatMapValues()`의 Repartition 트리거 여부를 구분합니다.",
                },
                {
                    "name": "Topology · StreamThread & processing.guarantee (exactly_once_v2)",
                    "option": "Processor DAG(Topology)를 파티션 수만큼의 StreamTask로 분할해 `num.stream.threads`로 병렬 실행하며, 상태 업데이트·내부 리파티션·출력 토픽 발행을 원자적으로 처리하려면 `processing.guarantee=exactly_once_v2`를 설정한다",
                    "best_for": "별도 Spark/Flink 클러스터 없이 일반 Java/Spring 마이크로서비스 프로세스만으로 탄력적·정확히 한 번(EOS) 스트림 처리 구현",
                    "constraint": "`exactly_once_v2`(Kafka 2.5+)는 스레드당 단일 Producer를 사용해 구버전 `exactly_once`(Task당 Producer) 대비 메모리와 트랜잭션 오버헤드를 크게 줄였으나 브로커 2.5+가 필요함",
                    "limit": "애플리케이션의 총 유효 스레드 합계가 입력 토픽 최대 파티션 수를 초과하면 남는 스레드는 할 일 없이 대기함",
                    "diff": "`exactly_once_v2`의 동작 기반(Kafka 2.5+ KIP-447)과 클러스터리스 임베디드 라이브러리로서의 Kafka Streams 특성을 판별합니다.",
                },
            ]),
            ("Stateful 연산 · RocksDB · Windowing · Time Semantics", [
                {
                    "name": "RocksDB State Store + Changelog Topic 장애 복구 & Standby Replicas",
                    "option": "집계·조인 상태는 로컬 임베디드 `RocksDB`에 저장하고 동시에 모든 변경을 Kafka의 컴팩트 Changelog 토픽에 백업하며, 장애 복구 시 수백 GB 상태 재구축 시간을 줄이기 위해 `num.standby.replicas=1` 이상을 설정한다",
                    "best_for": "JVM Heap OOM 없이 디스크 기반 대용량 상태(Window/Aggregate)를 유지하고 인스턴스 장애 시 Warm Standby로 즉시 전환",
                    "constraint": "Kubernetes 등 컨테이너 환경에서 `state.dir`을 영구 볼륨(PVC)에 마운트하고 Static Membership(`group.instance.id`)과 결합해야 재시작 복구 속도가 극대화됨",
                    "limit": "RocksDB는 JVM Heap 밖의 Off-Heap(Native Memory)을 사용하므로 컨테이너 메모리 제한 설정 시 JVM `-Xmx` 외에 RocksDB 블록 캐시 메모리를 반드시 여유분으로 남겨야 OOMKilled를 피함",
                    "diff": "Changelog 토픽의 내구성 역할, `num.standby.replicas`의 복구 가속, RocksDB Off-Heap OOM 함정을 판별합니다.",
                },
                {
                    "name": "Windowing 유형 (Tumbling · Hopping · Sliding · Session Window)",
                    "option": "고정 비겹침 구간 집계에는 **Tumbling**(TimeWindows), 이동 평균처럼 겹치는 고정 구간에는 **Hopping**(advanceBy), 이벤트 발생 시점 전후 정밀 차분에는 **Sliding**, 사용자 비활동 간격(`inactivityGap`) 기반 동적 그룹화에는 **Session Window**를 사용한다",
                    "best_for": "금융 이상 거래 탐지(5분 이동 창), 실시간 대시보드(1분 고정 창), 웹 사용자 세션 분석 등 다양한 시계열 패턴 정밀 처리",
                    "constraint": "Tumbling과 Hopping은 시간 격자(Epoch 정렬)에 맞춰 미리 구간이 고정되는 반면, Session Window는 레코드 간 시간 간격에 따라 동적으로 병합(Merge)됨",
                    "limit": "5초마다 1분 이동 평균을 내야 하는 문제에 Tumbling Window를 쓰면 1분 간격으로만 점프하는 집계만 가능하고 겹치는 구간 계산이 불가능함",
                    "diff": "CCDAK 단골 문제인 4가지 Window 유형의 겹침(Overlap) 여부, 고정 크기 vs 동적 크기 구분을 판별합니다.",
                },
                {
                    "name": "Event Time vs Ingestion Time vs Processing Time & Grace Period",
                    "option": "모바일 오프라인 전송 등으로 지연 도착(Out-of-order)하는 이벤트를 이벤트 생성 시각 기준으로 정확히 집계하기 위해 `TimestampExtractor`(Event Time)와 지연 허용 창인 `grace(Duration)`를 설정하고, Grace Period 이후 도착 레코드는 폐기한다",
                    "best_for": "네트워크 지연이나 재처리가 발생해도 이벤트가 실제로 일어난 시간대(Event Time)의 집계 일관성과 결정론적 결과 보장",
                    "constraint": "Window의 `grace()` 기간이 길수록 정확한 지연 데이터 수용이 가능하나 그만큼 RocksDB에 오래된 윈도우 상태를 더 오래 유지해야 함",
                    "limit": "`WallclockTimestampExtractor`(Processing Time)를 쓰면 과거 로그를 재처리할 때 모든 과거 이벤트가 현재 시각 윈도우에 몰려 집계가 왜곡됨",
                    "diff": "3대 시간 개념(Event/Ingestion/Processing Time)과 지연 데이터 허용 한계선(`grace` vs `retention`)을 구분합니다.",
                },
                {
                    "name": "Suppress 연산자 · Interactive Queries (RPC Metadata API)",
                    "option": "윈도우 중간 업데이트가 매 레코드마다 다운스트림으로 쏟아지는 것을 막고 윈도우가 완전히 닫힌(`untilWindowCloses()`) 뒤 최종 결과 1건만 내보내려면 `suppress()`를 쓰고, 상태 저장소를 REST로 직접 조회할 때는 `Interactive Queries`로 키를 소유한 호스트 메타데이터를 찾아 라우팅한다",
                    "best_for": "알림 폭주 방지(최종 확정값만 발행) 및 별도 외부 조회 DB 없이 Streams 상태 저장소를 직접 조회 서비스화",
                    "constraint": "`suppress(Suppressed.untilWindowCloses(...))`는 Event Time의 Stream Time이 `(windowEnd + grace)`를 넘어야 방출되므로 트래픽이 완전히 끊기면 마지막 윈도우가 바로 방출되지 않을 수 있음",
                    "limit": "Interactive Queries에서 `application.server` 설정 없이 로컬 인스턴스만 조회하면 다른 파티션에 속한 키 조회 시 null이 반환됨",
                    "diff": "`suppress()`의 최종 1회 방출 조건(Stream Time 전진 필요)과 Interactive Queries의 분산 라우팅 패턴을 확인합니다.",
                },
            ]),
            ("ksqlDB 스트림 SQL · Kafka 보안(TLS · SASL · ACL)", [
                {
                    "name": "ksqlDB CREATE STREAM vs CREATE TABLE & Push vs Pull Query",
                    "option": "SQL 구문으로 토픽을 불변 이벤트 스트림(`CREATE STREAM`)이나 최신 상태(`CREATE TABLE`)로 선언하고, 지속적 실시간 변화를 구독할 때는 `EMIT CHANGES`(Push Query)를, 특정 키의 현재 집계 상태를 단발성 HTTP 조회할 때는 `EMIT` 없는 **Pull Query**를 실행한다",
                    "best_for": "Java 코드 컴파일·배포 없이 SQL만으로 실시간 필터링, 스트림 조인, 윈도우 집계, 머티리얼라이즈드 뷰 API 구축",
                    "constraint": "Pull Query는 집계 결과 등 Kafka Streams Materialized State Store로 구체화된 TABLE에만 수행할 수 있으며(WHERE 키 조건 권장), STREAM에는 연속 Push Query를 사용함",
                    "limit": "ksqlDB는 내부적으로 Kafka Streams 토폴로지를 생성해 실행하므로 무상태 변환과 달리 RocksDB 디스크 용량 및 `ksql.service.id` 클러스터 분리 관리가 필수임",
                    "diff": "ksqlDB Push Query(`EMIT CHANGES`) vs Pull Query(포인트 조회)의 실행 모델 및 TABLE 제약을 판별합니다.",
                },
                {
                    "name": "전송 구간 암호화 (TLS/SSL) 및 mTLS 상호 인증",
                    "option": "클라이언트-브로커 및 브로커-브로커 구간 통신을 `SSL` 또는 `SASL_SSL` 리스너로 암호화(Keystore/Truststore)하고, 인증서 기반 클라이언트 신원 확인이 필요할 때 브로커에 `ssl.client.auth=required`를 설정해 상호 TLS(mTLS) 인증을 적용한다",
                    "best_for": "네트워크 스니핑(도청) 및 중간자 공격 차단과 인증서 기반 강력한 비대칭 키 신원 인증 확보",
                    "constraint": "브로커 `listeners`와 `advertised.listeners`에 프로토콜별 포트(예: `SSL://:9093`, `INTERNAL://:9092`)를 분리하고 `inter.broker.listener.name`을 명확히 지정해야 함",
                    "limit": "TLS 암호화를 켜면 브로커에서 OS `sendfile()` Zero-Copy가 비활성화되므로 CPU 코어 여유분을 확보해야 함",
                    "diff": "단방향 TLS(암호화+서버 인증) vs mTLS(`ssl.client.auth=required` 양방향 신원 인증) 및 리스너 분리 설정을 판별합니다.",
                },
                {
                    "name": "SASL 인증 메커니즘 (PLAIN · SCRAM-SHA-256/512 · OAUTHBEARER · GSSAPI)",
                    "option": "반드시 `SASL_SSL` 위에서 운영하며, 정적 JAAS 파일 기반 `PLAIN` 대신 동적 자격증명 회전이 가능한 `SASL/SCRAM-SHA-512` 또는 엔터프라이즈 IdP(OIDC/JWT) 연동용 `OAUTHBEARER`, Kerberos 환경용 `GSSAPI`를 선택한다",
                    "best_for": "브로커 재시작 없이 CLI(`kafka-configs`)로 사용자 계정을 동적 추가/변경하거나 중앙 SSO/OAuth2 토큰 기반 통합 인증 구현",
                    "constraint": "`SASL_PLAINTEXT`는 비밀번호나 토큰이 평문 노출될 수 있으므로 프로덕션에서는 반드시 TLS와 결합한 `SASL_SSL`만 사용해야 함",
                    "limit": "SASL/PLAIN은 JAAS 설정 파일 수정 후 브로커 재시작(또는 동적 리로드)이 필요하고 평문 패스워드를 보관하므로 보안 요구사항이 높은 환경에 부적합함",
                    "diff": "SASL 메커니즘 4종의 인증 원리와 '동적 계정 추가·회전(SCRAM)' vs 'OIDC/JWT(OAUTHBEARER)' 선택 기준을 판별합니다.",
                },
                {
                    "name": "Kafka ACLs (Principal · Resource · Operation · Host) & Least Privilege",
                    "option": "`StandardAuthorizer`(KRaft 모드 기본 Authorizer)를 활성화하고 `[Principal, PermissionType(ALLOW/DENY), Host, Operation(READ/WRITE/CREATE/DESCRIBE), ResourceType(Topic/Group/Cluster)]` 5요소 ACL을 최소 권한 원칙으로 부여한다",
                    "best_for": "인증된(Authenticated) 클라이언트라도 허용되지 않은 타 부서 토픽의 데이터 읽기/쓰기나 임의 토픽 삭제를 엄격히 차단",
                    "constraint": "Consumer는 `Topic`에 대한 `READ` 권한뿐 아니라 자신이 속한 `Group` 리소스에 대한 `READ` 권한이 모두 있어야 소비가 가능하며, Transactional Producer는 `TransactionalId` 권한도 필요함",
                    "limit": "Authorizer를 켠 상태에서 `allow.everyone.if.no.acl.found=false`(기본값)이면 ACL이 등록되지 않은 모든 일반 사용자의 접근이 거부됨(`super.users` 제외)",
                    "diff": "Consumer ACL 구성 시 자주 빠뜨리는 `Group` READ 권한과 KRaft `StandardAuthorizer` 설정을 확인합니다.",
                },
            ]),
            ("다중 클러스터 복제(MirrorMaker 2) · 모니터링 · 운영 트러블슈팅", [
                {
                    "name": "MirrorMaker 2 (MM2) Active-Active / Active-Passive 및 Offset Translation",
                    "option": "Kafka Connect 프레임워크 기반의 MirrorMaker 2(`MirrorSourceConnector`, `MirrorCheckpointConnector`, `MirrorHeartbeatConnector`)를 사용해 소스 토픽 이름에 클러스터 별칭 접두사(`<source>.<topic>`)를 붙여 무한 복제 루프를 막고 주기적 오프셋 매핑 체크포인트를 동기화한다",
                    "best_for": "재해 복구(DR Active-Passive), 글로벌 멀티 리전 Active-Active 데이터 통합, 클러스터 무중단 마이그레이션",
                    "constraint": "소스 오프셋과 타겟 오프셋 번호는 1:1로 같지 않으므로 페일오버 시 `MirrorCheckpointConnector`와 `RemoteClusterUtils`를 통해 컨슈머 오프셋을 변환해야 함",
                    "limit": "Active-Active 양방향 복제에서 토픽 접두사 구분이나 별도 필터 없이 동일 토픽명으로 양방향 미러링하면 메시지가 무한 증식하는 Ping-Pong 루프가 발생함",
                    "diff": "MM2 3대 커넥터(Source/Checkpoint/Heartbeat) 역할과 원격 클러스터 간 오프셋 불일치 해결 원리를 판별합니다.",
                },
                {
                    "name": "Consumer Lag 모니터링 (Burrow / JMX / kafka-consumer-groups)",
                    "option": "컨슈머 그룹의 현재 커밋 오프셋과 파티션 최신 LEO 간의 차이인 **Consumer Lag**(`records-lag-max`)을 CLI(`kafka-consumer-groups --describe`)나 JMX/Burrow/Prometheus로 지속 추적해 소비 지연과 장애를 조기 경보한다",
                    "best_for": "컨슈머 처리량 부족, Poison Pill 정체, 다운스트림 DB 슬로우 쿼리 등으로 쌓이는 백로그를 SLA 위반 전에 선제 감지",
                    "constraint": "단순 Lag 숫자 스파이크보다 시간 경과에 따른 Lag 증가 추세(오프셋이 전진하는지 정지했는지)를 함께 봐야 정상 배치 스파이크와 장애를 구분할 수 있음",
                    "limit": "Transactional Producer 토픽에서는 트랜잭션 제어 마커(Control Record) 오프셋 때문에 실제 읽을 메시지가 없어도 1~2의 작은 Lag처럼 보일 수 있음",
                    "diff": "Consumer Lag의 정의(LEO - Committed Offset)와 단순 스파이크 vs 정체(Stalled) 구분 기준을 확인합니다.",
                },
                {
                    "name": "브로커 핵심 JMX 메트릭 (UnderReplicatedPartitions · ActiveControllerCount)",
                    "option": "클러스터 건강도 최우선 알람으로 `UnderReplicatedPartitions == 0`, `OfflinePartitionsCount == 0`, 전체 클러스터 합계 `ActiveControllerCount == 1`, `ISRShrinksPerSec / ISRExpandsPerSec` 안정성을 JMX(Prometheus JMX Exporter)로 상시 감시한다",
                    "best_for": "브로커 디스크 성능 저하, 네트워크 단절, Split-Brain 징후, 복제 적체를 사용자 체감 장애 전에 즉시 탐지",
                    "constraint": "`OfflinePartitionsCount > 0`은 리더가 없어 읽기/쓰기가 전면 마비된 긴급 장애(P1) 신호이며, `ActiveControllerCount` 합계가 0이거나 2 이상이면 메타데이터 제어 불능 상태임",
                    "limit": "CPU/메모리 사용률만 보고 `UnderReplicatedPartitions`나 `RequestHandlerAvgIdlePercent`를 놓치면 무음 데이터 유실 위험(단일 레플리카 생존 상태)을 방치하게 됨",
                    "diff": "Kafka 운영자/개발자가 반드시 외워야 할 핵심 JMX 알람 임계치(`URP=0`, `Offline=0`, `ActiveController=1`)를 판별합니다.",
                },
                {
                    "name": "Rolling Restart · Partition Reassignment & Client Quota Throttling",
                    "option": "브로커 패치 시 `ControlledShutdown`으로 리더를 미리 넘기며 한 대씩 Rolling Restart하고, 브로커 증설 후 `kafka-reassign-partitions`로 파티션을 이동할 때는 `--throttle` 대역폭 제한과 클라이언트 Quota(`producer_byte_rate`)를 걸어 운영 트래픽을 보호한다",
                    "best_for": "대규모 파티션 데이터 복제나 특정 폭주 클라이언트가 클러스터 네트워크/디스크 I/O를 독점해 전체 장애를 일으키는 Noisy Neighbor 방지",
                    "constraint": "파티션 재할당(`--execute --throttle`) 완료 후에는 반드시 `--verify` 실행으로 설정된 복제 스로틀을 해제해야 이후 정상 ISR 복제 속도가 저하되지 않음",
                    "limit": "스로틀 없이 수 TB 파티션을 새 브로커로 한꺼번에 재할당하면 네트워크 NIC가 포화되어 실시간 Producer `acks=all` 지연시간이 폭증하고 ISR 이탈이 연쇄 발생함",
                    "diff": "파티션 재할당 후 스로틀 해제 필수 규칙과 Client Quota 기반 멀티테넌시 보호 전략을 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Apache Kafka & Event Streaming (Confluent CCDAK) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: Kafka 아키텍처 · KRaft · 저장소 (25%)\n",
        "domain2": "# Domain 2: Producer · Consumer · 전달 보장 (25%)\n",
        "domain3": "# Domain 3: Kafka Connect · Schema Registry (25%)\n",
        "domain4": "# Domain 4: Kafka Streams · ksqlDB · 보안/운영 (25%)\n",
    },
    "glossary_md": "# 📖 Apache Kafka & Event Streaming (Confluent CCDAK) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, KAFKA_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(KAFKA_CFG["overview_md"]):
            KAFKA_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(KAFKA_CFG["glossary_md"]):
            KAFKA_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(KAFKA_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(KAFKA_CFG["domain_mds"][dk]):
                KAFKA_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(KAFKA_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, KAFKA_CFG["slug"])
    pmp_portal_js = os.path.join(repo, "pmp", "portal.js")
    if os.path.exists(pmp_portal_js):
        shutil.copy2(pmp_portal_js, os.path.join(track_root, "portal.js"))
    sap_portal_css = os.path.join(repo, "sap", "portal.css")
    if os.path.exists(sap_portal_css):
        shutil.copy2(sap_portal_css, os.path.join(track_root, "portal.css"))
    sap_cbt_css = os.path.join(repo, "sap", "cbt-app", "style.css")
    if os.path.exists(sap_cbt_css):
        shutil.copy2(sap_cbt_css, os.path.join(track_root, "cbt-app", "style.css"))


if __name__ == "__main__":
    main()
