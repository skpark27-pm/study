#!/usr/bin/env python3
"""
Build dedicated System Design & High-Scale Distributed Architecture track (/system-design, 2,000 CBT Qs):
  - Domain 1 (25%, 500 Qs): Traffic, Networking, Rate Limiting & Caching
  - Domain 2 (25%, 500 Qs): Distributed Data, Sharding & Consensus
  - Domain 3 (25%, 500 Qs): Async Messaging, Resilience & Microservices
  - Domain 4 (25%, 500 Qs): Real-World High-Scale System Design Case Studies
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

SYSTEM_DESIGN_CFG = {
    "slug": "system-design",
    "prefix": "SYS",
    "title": "대규모 분산 시스템 아키텍처 (System Design & High-Scale)",
    "short_title": "대규모 시스템 설계 (System Design)",
    "subtitle": "Staff Architect 수준 시스템 설계 바이블 · CDN/LB/Consistent Hashing/Redis 캐싱 · CAP/PACELC/Sharding/Raft · Outbox/Saga/Circuit Breaker · 실전 대규모 설계 패턴 & 2,000문항 CBT",
    "badge_text": "ARCHITECTURE · HIGH-SCALE",
    "accent": "#6d28d9",
    "accent_dark": "#5b21b6",
    "accent_light": "#f5f3ff",
    "grad_end": "#3b0764",
    "passing_pct": 75,
    "passing_label": "75% 이상 (Staff Architect 기준)",
    "official_count": 60,
    "official_min": 120,
    "glossary_placeholder": "키워드 검색 (예: Anycast, CDN, L4 vs L7, Consistent Hashing, Rate Limiter, Token Bucket, Cache-Aside, Cache Stampede, CAP, PACELC, Quorum, Sharding, B-Tree, LSM-Tree, Raft, Outbox Pattern, Saga, Idempotency Key, Circuit Breaker, Bulkhead, Backpressure, Snowflake ID, Fan-out, Double-Entry)...",
    "seed": 20261264,
    "svgs": [
        (
            "01_sysdesign_edge_cache_storage.svg",
            "High-Scale Edge, Traffic Control, Caching & Distributed Storage",
            "D1 글로벌 엣지·트래픽 제어·캐싱 · D2 분산 복제·샤딩·스토리지 엔진·합의 프로토콜 통합 흐름",
            [
                ("1. Global Edge (D1)", "DNS · ANYCAST · CDN", [
                    ("Anycast + BGP PoP", "최단 엣지 PoP 자동 라우팅"),
                    ("CDN Push vs Pull", "정적·동적 캐시 · Origin Shield"),
                    ("L4 DSR vs L7 ALB", "패킷 포워딩 vs 경로/헤더 라우팅"),
                    ("Consistent Hashing", "가상 노드로 리밸런싱 최소화"),
                ]),
                ("2. Rate Limit & Cache", "PROTECTION & SPEED", [
                    ("Token Bucket", "버스트 허용 · 평균 RPS 제어"),
                    ("Sliding Window Log/Cnt", "경계 스파이크 없는 정밀 제한"),
                    ("Cache-Aside / Write-Thru", "읽기 지연 적재 vs 쓰기 동기화"),
                    ("Stampede / Penetration", "Singleflight · Bloom Filter 방어"),
                ]),
                ("3. Partition & Store (D2)", "SHARDING & ENGINES", [
                    ("CAP & PACELC", "분할 시 C/A · 평시 Latency/C"),
                    ("Quorum (R + W > N)", "Leaderless 정족수 읽기·쓰기"),
                    ("Hash vs Range Shard", "균등 분산 vs 범위 스캔 · Hot Key"),
                    ("B-Tree vs LSM-Tree", "Read-heavy vs Write-heavy I/O"),
                ]),
                ("4. Consensus & Locks", "RAFT · FENCING TOKEN", [
                    ("Raft Leader Election", "과반 투표를 통한 단일 리더 선출"),
                    ("Log Replication Commit", "Majority 복제 후 상태 머신 반영"),
                    ("Fencing Token", "GC Stop-the-World 구버전 쓰기 차단"),
                    ("Split-Brain 방지", "Quorum 기반 리더·펜싱 스토리지"),
                ]),
            ],
        ),
        (
            "02_sysdesign_resilience_patterns.svg",
            "Async Messaging, Resilience Engineering & Real-World Patterns",
            "D3 비동기 신뢰성·장애 격리·부하 제어 · D4 실전 대규모 시스템 설계 아키텍처 패턴",
            [
                ("1. Async Reliability (D3)", "OUTBOX · SAGA · IDEMPOTENCY", [
                    ("Transactional Outbox", "DB 커밋과 이벤트 발행 원자성"),
                    ("CDC (Debezium WAL)", "로그 기반 저지연 이벤트 스트리밍"),
                    ("Saga Orchestration", "중앙 조율자 기반 보상 트랜잭션"),
                    ("Idempotency Key", "재시도 중복 결제·이중 실행 방지"),
                ]),
                ("2. Fault Isolation", "RESILIENCE & OVERLOAD", [
                    ("Circuit Breaker", "Closed/Open/Half-Open 연쇄 장애 차단"),
                    ("Bulkhead 격리", "스레드·커넥션 풀 분리로 전파 차단"),
                    ("Backoff + Full Jitter", "Thundering Herd 재시도 폭풍 완화"),
                    ("Backpressure & Shed", "큐 상한·우선순위 기반 부하 차단"),
                ]),
                ("3. Core Case Studies (D4)", "ID · FEED · CHAT", [
                    ("Snowflake 64-bit ID", "Time+DC+Worker+Seq 시간순 분산 ID"),
                    ("URL Shortener KGS", "Base62 + 사전 생성 키 + Redis 캐시"),
                    ("Hybrid Fan-out Feed", "일반 Push + 셀럽 Pull 하이브리드"),
                    ("WebSocket Chat GW", "Stateful 게이트웨이 + Presence 하트비트"),
                ]),
                ("4. Financial & Search", "LEDGER · TOP-K · GEO", [
                    ("Double-Entry Ledger", "차변=대변 불변 복식부기 원장"),
                    ("Scatter-Gather Search", "역색인 샤드 병렬 질의 + 병합 정렬"),
                    ("Heavy Hitters Top-K", "Count-Min Sketch + Min-Heap 근사"),
                    ("Geohash / Quadtree", "공간 인덱싱 기반 반경 내 근접 탐색"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🌐", "D1: 트래픽 · 네트워킹 · 캐싱", 25, 500, "Domain 1: Traffic, Networking, Rate Limiting & Caching (25%)", [
            ("DNS, Anycast & Global CDN Edge Architecture", [
                {
                    "name": "BGP Anycast + 지리적 PoP 기반 글로벌 엣지 라우팅",
                    "option": "전 세계 다수의 엣지 PoP에서 동일한 IP 대역을 BGP Anycast로 광고해 사용자 트래픽을 네트워크 토폴로지상 최단 거리의 PoP로 자동 유입시키고, L7 엣지에서 TLS 종료·DDoS 흡수·캐시 응답을 처리한다",
                    "best_for": "전 세계 사용자에게 50ms 미만의 TLS 핸드셰이크와 정적/준동적 에셋 초저지연 응답 및 대용량 L3/L4 DDoS 흡수 제공",
                    "constraint": "BGP 경로 변경 시 진행 중인 장시간 TCP 연결이 다른 PoP로 재라우팅되어 연결이 끊길 수 있는 경로 플랩(Flap) 리스크를 제어해야 함",
                    "limit": "단일 리전 Unicast DNS만으로는 대륙 간 왕복 RTT와 TLS 3-way 핸드셰이크 지연을 줄이지 못하며, DNS TTL 캐싱 때문에 장애 PoP 트래픽 우회가 느림",
                    "diff": "DNS 기반 Geo-routing의 TTL 전파 지연 한계를 BGP Anycast 엣지 라우팅이 어떻게 즉각 대체하는지 구분합니다.",
                },
                {
                    "name": "CDN Origin Shield + Pull-Through 캐싱 계층화",
                    "option": "지역 엣지 PoP들과 원본(Origin) 서버 사이에 중앙 집중형 중간 캐시 계층인 Origin Shield를 배치하고 Cache-Control max-age·stale-while-revalidate 헤더로 캐시 적중률을 극대화한다",
                    "best_for": "수십 개 엣지 PoP의 동시 캐시 만료(Cache Miss)가 원본 DB/스토리지로 직결되는 원본 부하 폭주 방지",
                    "constraint": "개인화·인증 응답에 실수로 public 캐시 헤더가 붙지 않도록 Vary 헤더와 Cache Key 정규화를 엄격히 검증해야 함",
                    "limit": "Origin Shield 없이 다수 엣지 PoP가 각각 원본에서 Pull하면 동일 콘텐츠를 PoP 수만큼 중복 요청해 원본 Egress와 CPU가 급증함",
                    "diff": "단순 Edge Pull 캐시와 Origin Shield 2단계 캐시 계층이 원본 보호 및 비용 절감에서 갖는 결정적 차이를 판별합니다.",
                },
                {
                    "name": "Push CDN vs Pull CDN 아키텍처 선택",
                    "option": "트래픽이 예측 불가능하고 롱테일(Long-tail) 객체가 많은 웹 서비스는 요청 시점 적재(Pull CDN)를, 대용량 OS 이미지·게임 패치·VOD처럼 배포 시점과 대상 파일이 명확하고 트래픽이 확정된 에셋은 사전 푸시(Push CDN)를 선택한다",
                    "best_for": "스토리지 복제 비용과 첫 요청 지연(Cold Miss) 트레이드오프를 워크로드 패턴에 맞게 최적화",
                    "constraint": "Push CDN은 엣지 스토리지 용량 과금과 무효화(Purge) 동기화 파이프라인 관리가 필수임",
                    "limit": "자주 바뀌고 90%가 한 번도 읽히지 않는 수억 개 사용자 이미지를 Push CDN으로 전 세계 PoP에 미리 복제하면 스토리지 비용이 기하급수적으로 낭비됨",
                    "diff": "요청 기반 Pull 방식과 사전 배포 Push 방식의 스토리지 효율성·콜드 스타트 지연 차이를 구분합니다.",
                },
                {
                    "name": "GeoDNS (Latency-Based Routing) + Active Health Check 장애 조치",
                    "option": "다중 리전 백엔드 엔드포인트에 대해 DNS 레벨에서 클라이언트 리졸버 위치·실시간 RTT 측정값(LBR)과 능동 헬스체크 결과를 결합해 정상 리전의 VIP로 라우팅하고, 짧은 TTL(30~60s)로 리전 장애를 우회한다",
                    "best_for": "상태 저장형 백엔드(Stateful Origin/Region) 간 다중 리전 액티브-액티브 분산 및 리전 단위 재해 복구",
                    "constraint": "로컬 ISP DNS 리졸버가 TTL을 무시하고 캐싱하거나 EDNS0 Client Subnet(ECS)을 전달하지 않아 부정확한 리전으로 매핑될 수 있음",
                    "limit": "GeoDNS만으로 수초 내 초고속 페일오버나 L7 HTTP 헤더 기반 카나리(Canary) 가중치 분배를 수행하려 하면 DNS 캐시 잔존으로 일부 트래픽이 계속 장애 리전으로 유입됨",
                    "diff": "Anycast(네트워크 계층 동일 IP)와 GeoDNS(DNS 응답 IP 분기)의 장애 복구 속도와 상태 유지 특성을 구분합니다.",
                },
            ]),
            ("L4 vs L7 Load Balancing & Consistent Hashing", [
                {
                    "name": "L4 로드밸런싱 (Maglev / Direct Server Return, DSR)",
                    "option": "전송 계층(IP/Port 5-tuple)에서 L4 밸런서가 패킷 헤더만 경량 검사·해싱해 백엔드로 전달하고, 백엔드가 로드밸런서를 거치지 않고 클라이언트에게 직접 응답(DSR)하여 초당 수천만 패킷을 처리한다",
                    "best_for": "비디오 스트리밍, 게임 서버, 대규모 인그레스 게이트웨이 앞단처럼 대역폭이 크고 TCP 연결 유지량이 막대한 초고성능 프록시 계층",
                    "constraint": "HTTP URL 경로·쿠키·JWT 클레임 기반 라우팅이나 요청 단위 재시도가 불가능하며, 백엔드 서버에 VIP 루프백 인터페이스를 구성해야 함",
                    "limit": "HTTP/2 멀티플렉싱 환경에서 L4 밸런싱만 쓰면 단일 장기 TCP 연결에 수천 개 RPC 요청이 묶여 특정 백엔드 파드에만 부하가 쏠리는 불균형이 발생함",
                    "diff": "TCP/UDP 패킷 단위 L4(DSR)와 애플리케이션 요청 단위 L7 프록시의 대역폭·멀티플렉싱 처리 한계를 판별합니다.",
                },
                {
                    "name": "L7 애플리케이션 로드밸런싱 (HTTP/2·gRPC·경로 기반 라우팅)",
                    "option": "애플리케이션 계층에서 TLS를 종료하고 HTTP/2·gRPC 프레임을 파싱해 URL 경로, 헤더, 카나리 가중치, 헬스 상태에 따라 요청 단위로 백엔드 커넥션 풀에 균등 분배한다",
                    "best_for": "마이크로서비스 API 게이트웨이, gRPC 스트림 멀티플렉싱 균등 분산, 블루/그린·카나리 배포 및 요청 단위 재시도",
                    "constraint": "모든 페이로드를 메모리에서 파싱·암복호화하므로 L4 대비 CPU/메모리 오버헤드가 크고 홉당 수 밀리초 지연이 추가됨",
                    "limit": "초당 수백 Gbps의 대용량 미디어 다운링크 응답을 모두 L7 프록시가 중계하면 프록시 NIC 대역폭과 CPU가 병목이 됨",
                    "diff": "gRPC HTTP/2 연결 쏠림 해결과 경로/헤더 기반 지능형 라우팅에서 L7 LB가 필수인 이유를 확인합니다.",
                },
                {
                    "name": "Consistent Hashing + Virtual Nodes (가상 노드 해시 링)",
                    "option": "서버와 요청 키를 동일한 원형 해시 공간(0 ~ 2^32-1)에 매핑하고, 각 물리 서버당 수백 개의 가상 노드(Virtual Nodes)를 분산 배치해 노드 추가·제거 시 전체 키의 약 1/N만 재매핑되도록 설계한다",
                    "best_for": "인메모리 분산 캐시, 세션 어피니티, 스테이트풀 웹소켓/샤드 라우팅처럼 노드 수 변동 시 캐시 무효화 폭풍을 막아야 하는 계층",
                    "constraint": "Hot Key(특정 유명인/인기 상품 키에 트래픽 90% 집중) 발생 시 해당 키가 매핑된 단일 노드의 과부하는 가상 노드만으로 해결되지 않으므로 키 솔팅(Salting)이나 로컬 캐시를 병행해야 함",
                    "limit": "단순 `hash(key) % N` 모듈로 해싱을 사용하면 서버 1대 증설/장애 시 전체 캐시 키의 대부분(최대 ~90% 이상)이 다른 노드로 쏠려 대규모 Cache Miss가 발생함",
                    "diff": "Modulo Hashing의 대규모 리밸런싱 장애와 가상 노드 없는 기본 해시 링의 부하 불균형(Skew)을 어떻게 해결하는지 구분합니다.",
                },
                {
                    "name": "Power of Two Choices (P2C) + EWMA 동적 부하 분산",
                    "option": "로드밸런서가 무작위로 2개의 백엔드 노드를 샘플링한 뒤, 활성 요청 수(Least Outstanding Requests)나 지수가중이동평균(EWMA) 응답 지연이 더 낮은 노드를 O(1) 시간에 선택한다",
                    "best_for": "수백~수천 대의 비균질 백엔드 노드 환경에서 전역 상태 동기화 병목 없이 Tail Latency(p99)를 억제하는 분산 LB",
                    "constraint": "오류를 즉각 반환(Fail-fast)하는 장애 노드가 응답 지연이 가장 짧은 것처럼 착시되어 트래픽을 빨아들이는 '오류 블랙홀' 방지를 위해 에러율 페널티를 함께 반영해야 함",
                    "limit": "단순 Round-Robin은 노드별 스펙 차이나 특정 요청의 처리 시간 편차(Slow Query)를 무시해 느린 노드에 요청 큐가 쌓이는 대기열 폭발을 유발함",
                    "diff": "Round-Robin의 이질적 지연 무시 문제와 전역 Least-Connection의 O(N) 동기화 병목을 P2C가 어떻게 해결하는지 판별합니다.",
                },
            ]),
            ("Distributed Rate Limiting Algorithms", [
                {
                    "name": "Token Bucket (토큰 버킷) 알고리즘",
                    "option": "버킷 최대 용량(Burst Capacity) 한도 내에서 일정 속도(Refill Rate)로 토큰을 보충하며, 요청당 1개(또는 가중치) 토큰을 소비하고 토큰 부족 시 429 Too Many Requests를 반환한다",
                    "best_for": "평균 트래픽(Sustained RPS)은 엄격히 제한하되 정상 사용자의 순간적인 트래픽 버스트(예: 페이지 로드 시 병렬 API 10개 호출)는 유연하게 허용해야 하는 공개 API",
                    "constraint": "분산 Redis 환경에서는 토큰 잔량 조회와 차감이 경쟁 조건(Race Condition)에 빠지지 않도록 Lua 스크립트 또는 원자적 명령으로 실행해야 함",
                    "limit": "다운스트림 레거시 DB나 외부 벤더 API가 순간 버스트조차 절대 견디지 못하고 일정한 등속 처리율만 수용할 수 있는 경우에는 버킷 용량만큼의 버스트 유입이 장애를 유발함",
                    "diff": "트래픽 버스트를 허용하는 Token Bucket과 출력을 일정 속도로 평탄화하는 Leaky Bucket의 차이를 구분합니다.",
                },
                {
                    "name": "Leaky Bucket (리키 버킷 / FIFO 큐 셰이핑)",
                    "option": "유입되는 요청을 고정 크기의 FIFO 큐(버킷)에 적재하고, 다운스트림으로 일정한 고정 속도(Constant Outflow Rate)로만 배출하며 큐가 가득 찬 이후의 요청은 즉시 폐기(Drop)한다",
                    "best_for": "결제 PG 게이트웨이, 외부 파트너 레거시 API 호출, 네트워크 패킷 트래픽 셰이핑처럼 백엔드 유입 속도를 완전히 평탄화해야 하는 구간",
                    "constraint": "큐에 대기하는 요청들의 지연시간이 증가하므로 실시간 동기 API에서는 큐 크기와 타임아웃(SLO)을 엄격히 제한해야 함",
                    "limit": "사용자 경험상 즉각적인 버스트 처리가 필요한 대화형 UI 요청에 작은 큐의 Leaky Bucket을 적용하면 불필요한 대기 지연이나 조기 드롭이 발생함",
                    "diff": "출력 트래픽 평탄화(Traffic Shaping)에 특화된 Leaky Bucket의 용도와 지연 트레이드오프를 판별합니다.",
                },
                {
                    "name": "Fixed Window Counter (고정 윈도우 카운터)와 경계 스파이크 한계",
                    "option": "분·초 단위의 고정 시간 버킷(예: `user_id:12:00`)마다 Redis `INCR` + `EXPIRE` 카운터를 증가시켜 임계치 초과 시 차단함으로써 최소한의 메모리와 O(1) 연산으로 속도 제한을 적용한다",
                    "best_for": "메모리 효율과 초고속 처리가 최우선이고 경계 시점의 일시적 2배 허용 오차를 감내할 수 있는 일일 할당량(Daily Quota) 또는 대략적 DDoS 방어",
                    "constraint": "12:00:59에 한도 100건, 12:01:01에 한도 100건을 연속 요청하면 2초 사이에 최대 200건(2×)이 통과하는 윈도우 경계 스파이크(Boundary Burst)가 발생함",
                    "limit": "엄격한 계약상 분당 SLA나 악성 스크래핑 봇의 경계 우회 공격을 막아야 하는 보안 민감 엔드포인트에는 경계 2배 통과 허점이 치명적임",
                    "diff": "가장 단순한 Fixed Window Counter의 메모리 이점과 2배 경계 버스트(Boundary Spike) 결함을 정확히 판별합니다.",
                },
                {
                    "name": "Sliding Window Counter (슬라이딩 윈도우 카운터) 하이브리드",
                    "option": "이전 윈도우와 현재 윈도우 두 개의 카운터만 유지하면서 현재 시점의 경과 비율에 따라 이전 윈도우 카운트를 가중 합산(`prev * (1 - elapsed) + curr`)하여 경계 스파이크를 억제하고 메모리를 O(1)로 유지한다",
                    "best_for": "수백만 사용자별 정밀한 분당/초당 API Rate Limiting을 제공하면서 Redis 메모리를 최소화해야 하는 대규모 멀티테넌트 API 게이트웨이",
                    "constraint": "요청 타임스탬프가 이전 윈도우에 균등 분포했다고 근사(Approximation)하므로 극단적 몰림 시 소수점 오차(약 0.003% 수준)가 존재함",
                    "limit": "Sliding Window Log(Redis Sorted Set에 모든 요청 타임스탬프 저장) 방식은 100% 정확하지만 초당 수만 건 사용자당 로그 메모리가 폭증해 대규모 환경에서 OOM 위험이 큼",
                    "diff": "Sliding Window Log(O(K) 메모리, 100% 정확)와 Sliding Window Counter(O(1) 메모리, 가중 근사)의 규모 확장성 차이를 구분합니다.",
                },
            ]),
            ("Redis Caching Patterns & Cache Failure Modes", [
                {
                    "name": "Cache-Aside (Lazy Loading) + 명시적 무효화(Invalidation)",
                    "option": "애플리케이션이 캐시 조회(Hit 시 반환, Miss 시 DB 조회 후 캐시에 적재)를 주도하고, 데이터 변경 시에는 DB 업데이트 후 캐시 키를 삭제(Delete)해 스테일 데이터 잔존을 줄인다",
                    "best_for": "읽기 비중이 90% 이상이고 실제로 자주 조회되는 핫 데이터만 캐시에 적재해야 하는 범용 웹·커머스 서비스",
                    "constraint": "DB 업데이트와 캐시 삭제 사이에 동시 읽기 요청이 끼어들면 구버전 데이터가 캐시에 다시 적재되는 레이스 컨디션이 가능하므로 짧은 TTL을 안전망으로 병행해야 함",
                    "limit": "첫 조회 시 캐시 미스 지연(Cache Miss Penalty)이 발생하며, 쓰기 시 캐시를 갱신(Update)하는 대신 삭제하지 않으면 동시 쓰기 순서 역전으로 영구적 스테일 데이터가 남음",
                    "diff": "가장 표준적인 Cache-Aside에서 왜 갱신보다 삭제(Delete)와 TTL 병행이 정석인지 구분합니다.",
                },
                {
                    "name": "Write-Through vs Write-Behind (Write-Back) 캐싱 전략",
                    "option": "강한 정합성이 필요하면 캐시와 DB에 동기적으로 동시 기록(Write-Through)하고, 초고속 쓰기 처리량과 배치 병합(Coalescing)이 최우선이면 캐시에만 즉시 기록 후 비동기 워커가 DB에 플러시(Write-Behind)한다",
                    "best_for": "Write-Behind는 게임 플레이어 좌표·조회수 카운터·IoT 텔레메트리처럼 잦은 동일 키 갱신을 배치로 합쳐 DB 쓰기 IOPS를 10~100배 절감하는 워크로드",
                    "constraint": "Write-Behind는 캐시 노드 장애 시 아직 DB에 반영되지 않은 최신 쓰기 데이터가 영구 유실(Data Loss)될 위험이 있어 WAL/AOF 영속화나 복제가 필수임",
                    "limit": "금융 원장이나 주문 결제 상태에 Write-Behind를 적용하면 캐시 크래시 시 커밋된 것처럼 응답한 거래가 소실되는 치명적 정합성 장애가 발생함",
                    "diff": "동기 일관성 중심 Write-Through와 고성능 배치 쓰기 중심 Write-Behind의 데이터 유실 트레이드오프를 판별합니다.",
                },
                {
                    "name": "Cache Stampede (Thundering Herd) 방어 — Singleflight & Probabilistic Early Expiration",
                    "option": "인기 핫 키의 TTL 만료 순간 수만 개 스레드가 동시에 DB를 타격하지 않도록, 동일 키 미스 시 1개 요청만 DB를 조회하고 나머지는 결과를 공유(Singleflight / Distributed Mutex)하거나 만료 직전에 확률적으로 미리 갱신(PER)한다",
                    "best_for": "메인 페이지 배너, 실시간 랭킹, 플래시 세일 상품 상세처럼 단일 핫 키 만료 시 DB CPU가 순식간에 100%에 도달하는 환경",
                    "constraint": "분산 락(Mutex) 획득 대기 스레드가 타임아웃 없이 무한 대기하지 않도록 짧은 락 TTL과 Stale-While-Error 폴백을 함께 구현해야 함",
                    "limit": "단순 Cache-Aside만 사용하면 TTL=0이 되는 순간 수천 개 워커가 동시에 Cache Miss를 겪어 동일한 무거운 DB 쿼리를 중복 실행하고 연쇄 장애를 일으킴",
                    "diff": "Hot Key 만료 동시 타격(Cache Stampede/Dogpile)과 존재하지 않는 키 공격(Cache Penetration)의 방어 기법을 구분합니다.",
                },
                {
                    "name": "Cache Penetration & Avalanche 방어 (Bloom Filter + Jittered TTL)",
                    "option": "DB에도 존재하지 않는 악의적/무작위 키 반복 조회(Penetration)는 인메모리 Bloom Filter 또는 빈 값(Null Object) 짧은 캐싱으로 차단하고, 대량 키 동시 만료(Avalanche)는 TTL에 무작위 지터(Jitter)를 더해 만료 시점을 분산한다",
                    "best_for": "존재하지 않는 상품 ID 스캐닝 공격 방어 및 대량 배치 적재 후 특정 정각에 발생하는 주기적 DB 트래픽 스파이크 제거",
                    "constraint": "Bloom Filter는 거짓 양성(False Positive)은 가능하지만 거짓 음성(False Negative)이 없으며, 표준 Bloom Filter는 원소 삭제가 불가능하므로 Counting Bloom이나 주기적 재구축이 필요함",
                    "limit": "단순 랜덤 TTL Jitter만으로는 DB에 아예 없는 키를 매번 조회하는 Cache Penetration 공격을 막지 못하며, Null 캐싱만 쓰면 무작위 UUID 공격 시 캐시 메모리가 쓰레기 키로 고갈됨",
                    "diff": "Cache Stampede(단일 핫 키), Cache Avalanche(대량 키 동시 만료), Cache Penetration(미존재 키 반복)을 정확히 구분해 처방합니다.",
                },
            ]),
        ]),
        ("domain2", "🗄️", "D2: 분산 데이터 · 샤딩 · 합의", 25, 500, "Domain 2: Distributed Data, Sharding & Consensus (25%)", [
            ("CAP, PACELC & Consistency Models", [
                {
                    "name": "PACELC 정리에 기반한 정상/분할 시 일관성-지연 트레이드오프",
                    "option": "네트워크 분할(Partition) 시 일관성(C)과 가용성(A) 중 하나를 택할 뿐 아니라(CAP), 분할이 없는 평상시(Else)에도 복제 동기화로 인한 지연(Latency)과 일관성(Consistency) 사이의 트레이드오프(PC/EC vs PA/EL)를 아키텍처에 명시적으로 반영한다",
                    "best_for": "멀티 리전 분산 DB 설계 시 '평시 응답 속도'와 '대륙 간 합의 지연' 간의 정량적 비즈니스 선택 기준 수립",
                    "constraint": "비즈니스 엔티티별로 계좌 원장(PC/EC)과 장바구니/조회수(PA/EL)를 분리해 서로 다른 스토리지 프로파일을 적용해야 함",
                    "limit": "CAP 정리만 맹신해 '네트워크 분할이 거의 없으니 평시에도 항상 강일관성과 초저지연을 동시에 얻을 수 있다'고 설계하면 리전 간 물리적 광속 RTT 때문에 지연 SLO를 위반함",
                    "diff": "분할 시점만 다루는 CAP을 넘어 평상시 Latency vs Consistency까지 규정한 PACELC 분류(PC/EC vs PA/EL)를 구분합니다.",
                },
                {
                    "name": "Linearizability (선형성) vs Sequential / Causal Consistency",
                    "option": "단일 전역 시계와 실시간 순서를 보장하는 가장 강력한 Linearizability는 분산 락·유일성 검증에만 제한적으로 사용하고, 타임라인·댓글 스레드처럼 인과 관계(원인→결과)만 보존되면 충분한 워크로드는 Causal Consistency로 높은 가용성과 저지연을 확보한다",
                    "best_for": "글로벌 SNS 댓글 순서('질문'보다 '답글'이 먼저 보이는 역전 방지)와 결제/중복 방지(Linearizability)의 적재적소 분리",
                    "constraint": "Causal Consistency 구현 시 Lamport Clock 또는 Version Vector를 통해 클라이언트 간 인과 메타데이터를 전파해야 함",
                    "limit": "모든 읽기/쓰기 API에 Linearizability를 강제하면 매 읽기마다 리더 확인(Read-index)이나 정족수 통신이 발생해 처리량과 가용성이 급락함",
                    "diff": "실시간 전역 순서(Linearizability), 인과 순서(Causal), 최종 일관성(Eventual)의 보장 범위와 성능 비용 차이를 판별합니다.",
                },
                {
                    "name": "Read-Your-Writes (Session Consistency) 보장 패턴",
                    "option": "사용자가 자신의 프로필 수정·게시글 작성 직후 새로고침했을 때 비동기 복제본 지연으로 방금 쓴 데이터가 사라져 보이는 현상을 막기 위해, 작성자 본인 요청은 일정 시간 동안 리더(Primary)로 라우팅하거나 LSN/트랜잭션 타임스탬프를 비교해 최신 복제본만 읽도록 한다",
                    "best_for": "비동기 Read Replica를 활용해 읽기 확장성을 10배 높이면서도 사용자 체감 정합성 버그를 완전히 제거해야 하는 웹 서비스",
                    "constraint": "다른 사용자의 조회까지 모두 리더로 보내면 Read Replica 도입 의미가 상실되므로 '본인 수정 후 N초' 또는 '클라이언트 LSN >= 레플리카 LSN' 조건으로 대상을 한정해야 함",
                    "limit": "단순 Eventual Consistency Read Replica에 모든 읽기를 무작위 분산하면 사용자가 글 작성 직후 '저장 실패'로 오인해 중복 제출을 반복하는 장애를 유발함",
                    "diff": "전체 강일관성 없이도 사용자 체감 정합성을 보장하는 Read-Your-Writes 및 Monotonic Reads 세션 일관성 기법을 구분합니다.",
                },
                {
                    "name": "Conflict-Free Replicated Data Types (CRDT) 기반 멀티 마스터 병합",
                    "option": "오프라인 편집이나 다중 리전 동시 쓰기 환경에서 중앙 락이나 수동 충돌 해결 없이도 수학적 교환·결합·멱등 법칙을 통해 모든 복제본이 동일한 상태로 자동 수렴하는 CRDT(G-Counter, OR-Set, LWW-Register)를 적용한다",
                    "best_for": "공동 문서 편집, 분산 좋아요/장바구니(Add-Wins), 오프라인 우선 모바일 앱의 멀티 마스터 동기화",
                    "constraint": "LWW(Last-Write-Wins)는 물리적 시계 오차(Clock Skew)로 최신 쓰기가 덮어써질 수 있으며, 계좌 잔고처럼 음수 불변식(Invariant > 0)을 지켜야 하는 연산에는 부적합함",
                    "limit": "이체 출금 한도 검증처럼 전역 상호 배타적 불변식이 필요한 비즈니스 로직을 CRDT로 구현하면 두 리전에서 동시에 전액 출금(Double Spending)이 허용됨",
                    "diff": "자동 수렴형 CRDT가 적합한 영역과 전역 불변식 때문에 합의(Consensus)가 필수인 영역을 구분합니다.",
                },
            ]),
            ("Replication Topologies & Quorum Dynamics", [
                {
                    "name": "Leader-Follower 비동기 vs 반동기(Semi-Synchronous) 복제",
                    "option": "주 노드(Leader)가 로컬 커밋 후 최소 1개 이상의 팔로워(Follower)로부터 WAL 수신 ACK를 확인한 뒤 클라이언트에 성공을 반환하는 반동기(Semi-Synchronous) 복제를 구성해 RPO=0 내구성과 높은 쓰기 성능을 절충한다",
                    "best_for": "단일 리더 장애 시 데이터 유실(RPO>0)을 용납할 수 없으면서도 모든 팔로워의 동기 응답 대기로 인한 Tail Latency 급증을 피해야 하는 RDBMS",
                    "constraint": "동기 팔로워가 모두 다운되면 쓰기가 무한 대기하거나 비동기로 강등(Fallback)되는 설정 기준을 명확히 정의해야 함",
                    "limit": "순수 비동기 복제만 쓰면 리더 하드웨어 급사 시 최근 커밋된 수초 분량의 트랜잭션이 영구 유실되며, 전체 동기(Full-Sync) 복제는 가장 느린 팔로워 하나만 느려져도 전체 쓰기가 멈춤",
                    "diff": "Async(고성능/유실 위험), Semi-Sync(1개 이상 보장/균형), Full-Sync(전원 대기/가용성 저하)의 RPO·지연 차이를 판별합니다.",
                },
                {
                    "name": "Multi-Leader (Active-Active) 복제와 쓰기 충돌 해결",
                    "option": "대륙별 각 리전에 로컬 쓰기 리더를 두어 사용자 로컬 쓰기 지연을 낮추되, 동일 레코드 동시 수정 충돌을 방지하기 위해 사용자 홈 리전 어피니티 라우팅 또는 도메인별 충돌 병합 로직을 결합한다",
                    "best_for": "글로벌 협업 툴이나 다중 리전 엣지 쓰기 초저지연이 필수적이며 리전 간 네트워크 단절 시에도 각 리전 쓰기를 계속 수용해야 하는 시스템",
                    "constraint": "자동 증가 시퀀스(Auto-increment) 충돌, 외래키 제약 위반, LWW 타임스탬프 역전(Clock Skew) 문제가 발생하므로 분산 ID(UUID/Snowflake)와 결정론적 병합 규칙이 필수임",
                    "limit": "동일 재고/좌석 레코드를 여러 리전 리더에서 동시에 차감하면 복제 충돌이 발생해 초과 판매(Overselling)를 막을 수 없음",
                    "diff": "로컬 쓰기 지연 감소의 대가로 쓰기 충돌 해결(Conflict Resolution) 복잡성을 떠안는 Multi-Leader의 트레이드오프를 판별합니다.",
                },
                {
                    "name": "Leaderless (Dynamo 스타일) 복제 & Quorum (R + W > N)",
                    "option": "고정 리더 없이 N개의 복제 노드 중 최소 W개에 쓰기 성공하고 읽기 시 R개 노드에 질의하여 `R + W > N` 조건을 만족시킴으로써, 읽은 집합과 쓴 집합이 최소 1개 이상 겹쳐 최신 버전을 판별하고 Read Repair와 Hinted Handoff로 복제본을 동기화한다",
                    "best_for": "단일 리더 장애나 페일오버 멈춤 없이 99.999% 쓰기 가용성과 수평 확장을 유지해야 하는 대규모 키-밸류/시계열 저장소(Cassandra, DynamoDB 스타일)",
                    "constraint": "Sloppy Quorum(일시적 대체 노드에 쓰기) 상황이나 동시 쓰기 경합 시 버전 벡터(Version Vector) 기반 형제(Sibling) 병합 없이는 강일관성이 깨질 수 있음",
                    "limit": "R + W <= N으로 설정하면 방금 성공한 쓰기 결과를 직후 읽기에서 전혀 보지 못하는 스테일 읽기(Stale Read)가 구조적으로 발생함",
                    "diff": "정족수 공식 `R + W > N`의 수학적 의미와 Sloppy Quorum/Read Repair/Anti-Entropy Merkle Tree의 역할을 구분합니다.",
                },
                {
                    "name": "Anti-Entropy Merkle Tree 기반 백그라운드 복제본 동기화",
                    "option": "노드 간 저장된 수억 개 키-밸류 데이터의 불일치를 전체 스캔 없이 탐지하기 위해 키 범위별 해시 트리(Merkle Tree)를 비교해 해시가 다른 하위 서브트리 범위만 선별적으로 재전송·복구한다",
                    "best_for": "장시간 오프라인이었다가 복구된 분산 스토리지 노드의 누락 데이터를 최소 네트워크 대역폭으로 신속히 동기화",
                    "constraint": "키가 추가·삭제될 때마다 트리 해시를 재계산하는 CPU 비용이 발생하므로 키 범위(Token Range) 단위로 트리를 유지 관리해야 함",
                    "limit": "Read Repair만으로는 거의 조회되지 않는 콜드 데이터의 복제본 손실(Bit Rot)이나 장기 장애 노드의 누락 데이터를 영원히 복구하지 못함",
                    "diff": "읽기 시점 복구(Read Repair)와 백그라운드 전수 대조(Anti-Entropy Merkle Tree)의 상호 보완 관계를 판별합니다.",
                },
            ]),
            ("Sharding, Resharding & Storage Engines", [
                {
                    "name": "Hash-Based Sharding vs Range-Based Sharding",
                    "option": "쓰기 트래픽이 특정 최신 타임스탬프나 알파벳에 쏠리는 Hot Spot을 막고 균등 분산하려면 샤드 키 해시 기반 샤딩(Hash Sharding)을, 시간/ID 범위 스캔(`BETWEEN`) 쿼리가 핵심이면 범위 샤딩(Range Sharding)과 키 프리픽스 분산을 조합한다",
                    "best_for": "해시 샤딩은 대용량 포인트 조회·균등 쓰기 분산에, 범위 샤딩은 시계열 로그·범위 집계 스캔에 최적화",
                    "constraint": "해시 샤딩은 `ORDER BY`나 범위 검색 시 모든 샤드에 Scatter-Gather 질의를 날려야 하는 비효율이 발생함",
                    "limit": "단조 증가하는 `created_at`이나 순차 ID를 그대로 Range Sharding 키로 쓰면 모든 신규 쓰기가 마지막 1개 샤드에만 집중되어 전체 클러스터 증설 효과가 사라짐",
                    "diff": "균등 분산(Hash) vs 범위 스캔 효율(Range)과 단조 증가 키의 Write Hot Spot 함정을 정확히 구분합니다.",
                },
                {
                    "name": "Consistent Hashing / Directory 기반 무중단 Resharding",
                    "option": "데이터 증가로 샤드 수를 늘릴 때 물리적 고정 파티션 대신 수천 개의 논리적 가상 버킷(Virtual Shards / Tablets)을 먼저 생성하고, 버킷 소유권만 신규 노드로 점진적 이관(Dual-write + CDC Backfill + Atomic Switch)해 무중단으로 재분산한다",
                    "best_for": "테라바이트급 프로덕션 DB를 서비스 중단(Downtime) 없이 수십 개 샤드에서 수백 개 샤드로 온라인 수평 확장",
                    "constraint": "버킷-노드 매핑 메타데이터를 일관성 있게 배포하는 코디네이터(ZooKeeper/etcd)와 이관 중 이중 쓰기 정합성 검증이 필수임",
                    "limit": "`shard = id % num_nodes` 같은 동적 모듈로 수식을 쓰면 노드 수 변경 시 거의 모든 레코드를 대량 이동해야 해 서비스 장애를 유발함",
                    "diff": "논리적 가상 파티션(Fixed Virtual Buckets) 매핑 방식이 어떻게 온라인 무중단 리샤딩을 가능하게 하는지 판별합니다.",
                },
                {
                    "name": "Celebrity / Hot Key 분산 — Compound Shard Key (Key Salting)",
                    "option": "소수 인기 테넌트나 유명인 계정에 트래픽이 편중되는 Hot Key 문제는 단일 키 뒤에 무작위/라운드 로빈 접미사(`key#00..#09`)를 붙이는 Key Salting으로 쓰기를 N개 샤드에 분산하고, 읽기 시에는 N개 버킷을 병렬 조회해 병합한다",
                    "best_for": "파레토 법칙(상위 0.1% 키가 트래픽 80% 차지)으로 인해 해시 샤딩을 써도 특정 단일 샤드만 CPU 100% 포화되는 현상 해소",
                    "constraint": "모든 키에 Salting을 적용하면 일반 키 조회까지 N배의 읽기 증폭(Read Amplification)이 발생하므로 Hot Key 화이트리스트에만 선택적으로 적용해야 함",
                    "limit": "샤드 개수를 아무리 늘려도 단일 파티션 키 해시가 같은 노드로 매핑되는 한 Hot Key 1개의 물리적 처리량 한계는 전혀 해결되지 않음",
                    "diff": "샤드 추가만으로 풀리지 않는 데이터 스큐(Skew)·Hot Key 문제를 해결하는 Key Salting 패턴과 읽기 비용 트레이드오프를 판별합니다.",
                },
                {
                    "name": "B-Tree vs LSM-Tree (Log-Structured Merge-Tree) 스토리지 엔진",
                    "option": "읽기 비중이 압도적이고 예측 가능한 포인트·범위 조회 지연(p99)과 인플레이스 업데이트가 중요하면 B-Tree(InnoDB/PostgreSQL)를, 초당 수십만 건의 순차 Append·고집적 쓰기 처리량과 압축률이 핵심이면 MemTable+WAL+SSTable 기반 LSM-Tree(RocksDB/Cassandra)를 선택한다",
                    "best_for": "LSM-Tree는 IoT 텔레메트리·감사 로그·채팅 메시지 적재 같은 Write-heavy 워크로드, B-Tree는 OLTP 정형 트랜잭션·인덱스 조인",
                    "constraint": "LSM-Tree는 백그라운드 Compaction(병합) 작업 시 I/O 스파이크로 읽기 Tail Latency가 튀거나 여러 SSTable·Bloom Filter를 뒤져야 하는 Read/Space Amplification을 관리해야 함",
                    "limit": "Write-heavy 스트림에 무작위 디스크 페이지 갱신(Random I/O)이 발생하는 B-Tree와 보조 인덱스를 과도하게 걸면 Write Amplification과 페이지 분할로 쓰기 성능이 붕괴함",
                    "diff": "Random I/O 인플레이스 갱신(B-Tree) vs Sequential WAL+SSTable 컴팩션(LSM-Tree)의 읽기/쓰기 증폭 특성을 구분합니다.",
                },
            ]),
            ("Distributed Consensus, Raft & Distributed Locks", [
                {
                    "name": "Raft 합의 알고리즘 — Leader Election & Majority Quorum",
                    "option": "2F+1개의 노드로 클러스터를 구성하고, 랜덤화된 Election Timeout과 임기 번호(Term)를 이용해 과반수(F+1) 투표를 획득한 단일 리더만 로그를 수락하며 과반수 복제 확인 후 커밋(Commit)한다",
                    "best_for": "etcd, Consul, CockroachDB 메타데이터 등 분할 뇌(Split-Brain) 없이 강한 일관성을 보장해야 하는 핵심 제어 플레인(Control Plane)",
                    "constraint": "짝수 개(예: 2대 또는 4대) 노드 구성은 1대 장애 시 과반수 확보가 불가능하거나 가용성 이점 없이 합의 비용만 늘어므로 반드시 홀수(3, 5, 7대)로 구성해야 함",
                    "limit": "네트워크 단절로 소수 파티션(Minority)에 고립된 구 리더는 과반수 ACK를 받지 못해 쓰기 커밋이 불가능한데, 리더가 자체 로컬 메모리로 읽기를 응답(Stale Read)하면 선형성이 깨짐",
                    "diff": "Raft의 Term·Randomized Timeout·Majority Commit 조건과 왜 3/5/7 홀수 노드가 필수인지 판별합니다.",
                },
                {
                    "name": "분산 락의 GC Stop-the-World 함정 & Fencing Token",
                    "option": "분산 락 서비스(ZooKeeper/etcd/Redis)가 락 발급 시마다 단조 증가하는 Fencing Token(예: 33, 34)을 함께 발급하고, 최종 공유 스토리지/DB가 자신이 본 최대 토큰보다 작은 토큰의 쓰기 요청을 거부하도록 강제한다",
                    "best_for": "클라이언트 JVM의 장시간 GC Pause나 네트워크 지연으로 락 TTL이 만료된 뒤, 깨어난 구 클라이언트가 새 락 소유자의 데이터를 덮어쓰는 데이터 손상 완벽 차단",
                    "constraint": "단순 Redlock이나 Redis `SET NX PX`만으로는 클라이언트 프로세스 정지 후 지연 도착하는 좀비 쓰기 패킷을 스토리지 단에서 막을 수 없음",
                    "limit": "클라이언트가 락을 보유했다고 믿고 DB에 직접 쓰기를 보낼 때 DB가 토큰 순서 검증을 하지 않으면 락 타임아웃 경합 시 데이터가 조용히 오염됨",
                    "diff": "분산 락(Redlock 포함) 자체의 타이밍 한계와 이를 완결 짓는 스토리지 단조 증가 Fencing Token 메커니즘을 판별합니다.",
                },
                {
                    "name": "Chubby / ZooKeeper Ephemeral Node + Lease 기반 리더 선출",
                    "option": "일시적 세션 노드(Ephemeral Sequential Node)와 Watch 알림, 그리고 리더가 주기적으로 갱신하는 Lease(임대 시간)를 결합해 장애 감지 즉시 다음 순번 대기 노드가 Herd 현상 없이 안전하게 리더를 승계한다",
                    "best_for": "분산 스케줄러, Kafka 컨트롤러, 샤드 코디네이터처럼 단일 액티브 워커 선출과 클러스터 멤버십 관리가 필요한 인프라",
                    "constraint": "Watch 알림이 수천 개 클라이언트에 동시에 발송되는 Herd Effect를 피하기 위해 바로 앞 순번 노드(`n-1`)만 감시(Watch)하도록 설계해야 함",
                    "limit": "Watch 콜백을 모든 노드가 루트 경로에 걸어두면 리더 교체 시 수천 대 서버가 동시에 재등록 요청을 쏟아내 코디네이터 장애를 유발함",
                    "diff": "Sequential Ephemeral Node 기반 Herd Effect 회피 리더 선출과 Lease 기반 Read Optimization을 구분합니다.",
                },
                {
                    "name": "Split-Brain (스플릿 브레인) 탐지 및 Quorum + STONITH 펜싱",
                    "option": "네트워크 단절로 클러스터가 두 개로 쪼개져 양쪽 모두 자신이 리더라고 착각하는 Split-Brain을 막기 위해 과반수 정족수(Quorum)에 도달하지 못한 파티션은 즉시 자신을 읽기 전용/강제 종료(STONITH)하고 스토리지 펜싱을 적용한다",
                    "best_for": "액티브-스탠바이 DB 페일오버, 분산 파일 시스템(HDFS/Ceph), 고가용성 클러스터의 데이터 분기(Divergence) 원천 차단",
                    "constraint": "자동 페일오버 스크립트가 단순 Ping 실패만으로 대기 노드를 승격시키면 일시적 네트워크 패킷 유실 때 두 개의 Primary가 동시에 쓰기를 받는 대참사가 발생함",
                    "limit": "2노드 클러스터에서 외부 제3의 Witness(Tie-breaker) 노드 없이 자동 페일오버를 활성화하면 네트워크 단절 시 양쪽 모두 상대가 죽었다고 판단해 Split-Brain에 빠짐",
                    "diff": "2노드 자동 페일오버의 Split-Brain 위험과 Witness/Quorum/STONITH 펜싱의 필요성을 판별합니다.",
                },
            ]),
        ]),
        ("domain3", "🛡️", "D3: 비동기 메시징 · 복원력 · MSA", 25, 500, "Domain 3: Async Messaging, Resilience & Microservices (25%)", [
            ("Event-Driven Architecture & Transactional Guarantees", [
                {
                    "name": "Transactional Outbox Pattern (아웃박스 패턴)",
                    "option": "주문·결제 비즈니스 테이블 변경과 동일한 로컬 ACID DB 트랜잭션 안에 `outbox_events` 테이블 행을 함께 커밋하고, 별도의 비동기 릴레이 워커가 아웃박스 테이블을 읽어 메시지 브로커(Kafka/SQS)로 발행한다",
                    "best_for": "DB 커밋은 성공했는데 Kafka 발행이 실패하거나 그 반대가 발생하는 Dual-Write 불일치를 분산 트랜잭션(2PC) 없이 원천 제거",
                    "constraint": "릴레이 워커 장애 복구 과정에서 동일 이벤트를 브로커에 최소 한 번 이상(At-Least-Once) 중복 발행할 수 있으므로 소비자의 멱등성(Idempotency) 처리가 필수임",
                    "limit": "서비스 코드에서 `db.commit()` 직후 `kafka.send()`를 순차 호출(Dual-Write)하면 네트워크 끊김이나 프로세스 크래시 시 DB와 이벤트 스트림이 영구 불일치함",
                    "diff": "Dual-Write 안티패턴의 데이터 불일치 원인과 로컬 ACID 트랜잭션 기반 Outbox 패턴의 해법을 판별합니다.",
                },
                {
                    "name": "CDC (Change Data Capture · Debezium WAL) 기반 이벤트 스트리밍",
                    "option": "애플리케이션이나 폴링 워커가 DB를 주기적으로 SELECT 폴링하는 대신, DB 트랜잭션 로그(PostgreSQL WAL, MySQL Binlog)를 CDC 커넥터(Debezium)가 실시간 테일링해 저지연·순서 보장으로 Kafka에 스트리밍한다",
                    "best_for": "Outbox 테이블 폴링 부하를 없애고 밀리초 단위 지연으로 마이크로서비스 간 데이터 동기화 및 CQRS Read Model 구축",
                    "constraint": "DB 스키마 변경 시 다운스트림 소비자 호환성이 깨지지 않도록 Schema Registry(Avro/Protobuf)와 하위 호환성 규칙을 강제해야 함",
                    "limit": "주기적 `SELECT * FROM outbox WHERE published = false` 폴링만 쓰면 대량 트래픽 시 DB 인덱스 IOPS 부담이 커지고 폴링 간격만큼 지연이 누적됨",
                    "diff": "Outbox Polling Relay와 WAL 기반 CDC(Debezium)의 지연·DB 부하·순서 보장 차이를 구분합니다.",
                },
                {
                    "name": "At-Least-Once 전달 + 소비자 멱등성 vs 브로커 Exactly-Once 한계",
                    "option": "분산 환경에서 네트워크 장애로 인해 메시지 중복 전달이 필연적임을 전제로 At-Least-Once 전달을 채택하고, 소비자가 `processed_event_id` 유니크 제약이나 조건부 업데이트로 멱등(Idempotent Consumer)하게 처리해 종단 간 실질적 Exactly-Once 효과를 달성한다",
                    "best_for": "Kafka/SQS와 외부 DB·결제 API가 결합된 이종 분산 시스템에서 안전하고 고성능인 메시지 처리 보장",
                    "constraint": "Kafka의 Exactly-Once Semantics(EOS)는 Kafka-to-Kafka(Read-Process-Write) 내부 토픽 트랜잭션에만 유효하며 외부 RDBMS나 HTTP 호출까지는 자동 보장하지 못함",
                    "limit": "메시지 브로커 설정만으로 외부 DB와 API 호출까지 자동으로 Exactly-Once가 된다고 오해해 소비자 중복 제거 로직을 생략하면 이중 과금·이중 적립이 발생함",
                    "diff": "브로커 내부 EOS의 경계와 실무 표준인 At-Least-Once + Idempotent Consumer 설계 원칙을 판별합니다.",
                },
                {
                    "name": "Dead Letter Queue (DLQ) + Poison Pill 격리 전략",
                    "option": "역직렬화 오류나 영구적 비즈니스 결함으로 N회 재시도해도 실패하는 독성 메시지(Poison Pill)가 파티션 전체 소비를 블로킹하지 않도록 최대 재시도 후 별도 DLQ 토픽/큐로 격리하고 오프셋을 전진시킨다",
                    "best_for": "단 1건의 손상된 메시지 때문에 수백만 건의 정상 이벤트 처리가 수 시간 멈추는 파티션 헤드오브라인 블로킹 방지",
                    "constraint": "DLQ 적재 후 알림·대시보드·리플레이(Replay) 도구가 없으면 조용한 데이터 유실(Silent Drop)이 되며, 동일 엔티티 키의 후속 메시지 순서 역전 여부를 점검해야 함",
                    "limit": "Kafka 파티션 컨슈머가 실패 시 오프셋을 커밋하지 않고 무한 재시도만 반복하면 컨슈머 랙(Lag)이 무한히 쌓여 전체 파이프라인이 마비됨",
                    "diff": "무한 재시도 파티션 블로킹과 DLQ 격리·리플레이 파이프라인 운영 원칙을 구분합니다.",
                },
            ]),
            ("Distributed Transactions (Saga) & Idempotency", [
                {
                    "name": "Saga Choreography (코레오그래피) — 이벤트 기반 탈중앙 조율",
                    "option": "중앙 오케스트레이터 없이 각 마이크로서비스가 자신의 로컬 트랜잭션 완료 이벤트를 발행하고, 다음 서비스들이 해당 이벤트를 구독해 후속 작업이나 보상 트랜잭션(Compensating Transaction)을 자율적으로 수행한다",
                    "best_for": "참여 서비스가 2~4개로 적고 도메인 결합도가 낮아 단순하고 단일 장애점 없는 이벤트 흐름을 원할 때",
                    "constraint": "보상 트랜잭션(예: 재고 복원, 결제 취소)은 격리성(Isolation)이 없으므로 중간 상태 노출(Dirty Read)을 막기 위해 Semantic Lock(PENDING 상태)을 병행해야 함",
                    "limit": "참여 서비스가 6~10개 이상으로 늘어나고 조건부 분기와 타임아웃이 복잡해지면 어떤 서비스가 어떤 이벤트를 듣는지 전체 흐름 추적이 불가능해지고 순환 의존성이 발생함",
                    "diff": "소규모에 유리한 Choreography의 단순성과 복잡도 증가 시 나타나는 순환 의존·관측성 붕괴 한계를 판별합니다.",
                },
                {
                    "name": "Saga Orchestration (오케스트레이션) — 중앙 상태 머신 조율",
                    "option": "전용 Saga Orchestrator(예: Temporal, AWS Step Functions)가 전체 워크플로우 상태 머신, 타임아웃, 재시도 정책, 역순 보상 트랜잭션 실행 순서를 중앙에서 명시적으로 지휘한다",
                    "best_for": "주문→결제→재고→배송→정산처럼 단계가 많고 분기·타임아웃·역순 보상 트랜잭션 규칙이 복잡한 핵심 비즈니스 워크플로우",
                    "constraint": "오케스트레이터 자체에 비즈니스 로직이 비대해지는 God Service화를 막기 위해 오케스트레이터는 오직 흐름 제어와 상태 전이만 담당해야 함",
                    "limit": "복잡한 8단계 금융/이커머스 결제 흐름을 코레오그래피로만 구현하면 실패 시 어느 단계까지 롤백되었는지 디버깅과 장애 복구가 극도로 어려워짐",
                    "diff": "Choreography vs Orchestration 선택 기준(단계 수, 결합 방향, 보상 복잡도, 가시성)을 명확히 구분합니다.",
                },
                {
                    "name": "2PC (Two-Phase Commit)의 분산 환경 한계와 Saga 전환 기준",
                    "option": "모든 참여자 DB에 락을 건 채 Prepare/Commit 합의를 요구하는 2PC 대신, 각 서비스의 로컬 커밋과 비즈니스 의미적 역연산(보상 트랜잭션)을 조합하는 최종 일관성 기반 Saga 패턴을 적용한다",
                    "best_for": "서로 다른 벤더 DB, 외부 결제 게이트웨이, 독립 마이크로서비스가 공존하는 고가용성 클라우드 분산 아키텍처",
                    "constraint": "Saga는 ACID의 I(격리성)가 부재하므로 중간 상태(예: `PAYMENT_PENDING`) 관리와 멱등성·교환법칙(Commutativity) 기반 대책(Countermeasures)이 필수임",
                    "limit": "마이크로서비스 간 HTTP/REST 및 이종 DB 환경에 XA/2PC를 적용하면 코디네이터 장애 시 모든 참여 DB가 락을 쥔 채 블로킹되어 전체 시스템 가용성이 0이 됨",
                    "diff": "강한 원자성 대신 가용성을 희생하는 블로킹 프로토콜(2PC)과 비블로킹 보상 모델(Saga)의 근본 차이를 판별합니다.",
                },
                {
                    "name": "Idempotency Key (멱등성 키) 기반 API 이중 실행 방지",
                    "option": "클라이언트가 생성한 UUID 기반 `Idempotency-Key` 헤더를 API 서버가 수신해, 요청 페이로드 해시와 함께 Redis/DB에 원자적 상태(`IN_PROGRESS` / `COMPLETED` + 응답 캐시)로 저장하여 네트워크 타임아웃 재시도 시에도 동일 결과를 반환하고 실제 부수효과를 1회만 실행한다",
                    "best_for": "결제 승인, 송금 이체, 주문 생성처럼 네트워크 끊김 후 클라이언트 재시도로 인한 중복 실행이 치명적인 상태 변경(POST) API",
                    "constraint": "동일한 Idempotency-Key로 서로 다른 금액/파라미터가 들어오면 즉시 `422/409` 오류를 반환해 키 재사용 버그를 차단하고, 최초 요청 처리 중 동시 도착한 중복 요청은 `409 Conflict` 또는 완료 대기를 처리해야 함",
                    "limit": "단순 DB 유니크 인덱스만으로는 외부 PG사 API 호출 전 단계의 동시 레이스 컨디션이나 캐시된 정상 응답 재반환 요구를 깔끔히 처리하지 못함",
                    "diff": "단순 Retry 안전성과 `Idempotency-Key` 원자적 상태 머신(In-Progress/Completed/Payload Hash 검증) 구현을 구분합니다.",
                },
            ]),
            ("Fault Isolation & Resilience Patterns", [
                {
                    "name": "Circuit Breaker (서킷 브레이커 — Closed / Open / Half-Open)",
                    "option": "다운스트림 호출의 실패율·슬로우콜 비율이 임계치를 넘으면 회로를 Open 상태로 전환해 타임아웃 대기 없이 즉시 실패(Fail-Fast) 또는 폴백 응답을 반환하고, 냉각 시간(Cooldown) 후 Half-Open 상태에서 소수 시험 트래픽으로 복구 여부를 검증한다",
                    "best_for": "느려진 다운스트림 서비스 때문에 업스트림 스레드 풀·워커가 모두 타임아웃 대기로 고갈되는 연쇄 장애(Cascading Failure) 차단",
                    "constraint": "4xx 클라이언트 입력 오류는 서킷 실패율 집계에서 제외하고 5xx·타임아웃만 집계해야 정상 트래픽 오탐 차단을 막을 수 있음",
                    "limit": "서킷 브레이커 없이 타임아웃만 길게(예: 30초) 설정하면 장애 난 외부 API 1개 때문에 API 게이트웨이의 모든 워커 스레드가 30초씩 묶여 전체 서비스가 다운됨",
                    "diff": "연쇄 장애 방지용 Circuit Breaker의 3상태 전이와 Retry와의 결합 시 주의점(서킷 Open 시 재시도 중단)을 판별합니다.",
                },
                {
                    "name": "Bulkhead (격벽) 격리 패턴 — Thread/Connection Pool 분리",
                    "option": "배의 격벽처럼 핵심 결제 API와 비핵심 추천/통계 API가 사용하는 HTTP 커넥션 풀, 스레드 풀, DB 커넥션 풀, 세마포어를 물리·논리적으로 분리해 한 기능의 자원 고갈이 다른 핵심 기능으로 번지지 않게 차단한다",
                    "best_for": "단일 모놀리스 또는 BFF 게이트웨이에서 저우선순위 기능의 느린 쿼리가 전체 워커 풀을 점유해 로그인·결제까지 마비시키는 노이즈 네이버 방지",
                    "constraint": "풀을 너무 잘게 쪼개면 유휴 자원이 다른 풀로 융통되지 않아 전체 리소스 활용률(Utilization)이 떨어지는 트레이드오프가 있음",
                    "limit": "하나의 공유 스레드 풀/DB 커넥션 풀을 모든 API 엔드포인트가 함께 사용하면 비핵심 리포트 쿼리 지연 시 전체 서비스의 Health Check까지 실패해 Pod가 재시작 루프에 빠짐",
                    "diff": "시간적 장애 차단(Circuit Breaker)과 공간적 자원 격리(Bulkhead)가 어떻게 상보적으로 동작하는지 구분합니다.",
                },
                {
                    "name": "Exponential Backoff + Full Jitter (지수 백오프 및 무작위 지터)",
                    "option": "일시적 네트워크·503 오류 재시도 시 대기 시간을 `min(cap, base * 2^attempt)`로 지수 증가시키되, `random(0, sleep)` 범위의 Full Jitter를 적용해 동시 실패한 수만 개 클라이언트의 재시도 시점을 시간축에 고르게 분산한다",
                    "best_for": "서버 일시 재시작이나 DB 페일오버 직후 수만 개 클라이언트가 동시에 재접속을 시도해 복구 중인 서버를 다시 쓰러뜨리는 Retry Storm(Thundering Herd) 완화",
                    "constraint": "최대 재시도 횟수(Retry Budget)를 제한하고 비멱등(Non-idempotent) 쓰기 작업에는 멱등성 키 없이 자동 재시도를 금지해야 함",
                    "limit": "고정 간격(1초마다)이나 지터 없는 순수 지수 백오프(2s, 4s, 8s)를 쓰면 같은 시각에 실패한 클라이언트들이 정확히 같은 시각에 파도처럼 재요청해 서버 복구를 영구 방해함",
                    "diff": "Retry Amplification(계층별 중첩 재시도로 3^3=27배 폭증) 및 지터 없는 백오프와 Full Jitter의 파형 분산 효과를 판별합니다.",
                },
                {
                    "name": "Timeout Budgeting (마감 시한 전파) + Hedged Requests",
                    "option": "다단계 마이크로서비스 호출 체인에서 최초 요청에 남은 시간 예산(Deadline/Timeout Budget)을 헤더로 전파해 이미 만료된 요청의 무의미한 후속 작업을 중단하고, 극단적 p99 지연 민감 읽기 요청에는 짧은 지연(예: p95) 후 다른 복제본에 보조 요청을 보내는 Hedged Request를 적용한다",
                    "best_for": "호출 깊이가 4~5단계인 MSA에서 뒤쪽 서비스의 타임아웃 낭비 방지 및 분산 스토리지 읽기 Tail Latency(p99) 절감",
                    "constraint": "Hedged Request는 모든 요청에 즉시 중복 발사하면 부하가 2배로 뛰므로 전체 요청의 상위 5% 미만 느린 꼬리 요청에만 제한적으로 발동하고 취소 토큰을 전파해야 함",
                    "limit": "상위 게이트웨이 타임아웃은 2초인데 하위 서비스가 5초 타임아웃으로 동작하면, 게이트웨이가 이미 504를 반환한 뒤에도 하위 DB와 서비스들이 이미 버려진 작업을 계속 수행해 CPU를 낭비함",
                    "diff": "Deadline Propagation(낭비 작업 조기 중단)과 Hedged Requests(읽기 p99 완화, 쓰기 금지)의 적용 조건을 구분합니다.",
                },
            ]),
            ("Overload Control, Backpressure & Observability", [
                {
                    "name": "Backpressure (배압 제어) — Bounded Queue & Reactive Pull",
                    "option": "생산자가 소비자의 처리 속도보다 빠르게 이벤트를 밀어 넣을 때 무제한 메모리 큐를 두지 않고, 상한선(Bounded Queue)을 설정해 소비자가 처리 가능한 만큼만 Pull 요청(Demand Signaling)을 보내거나 생산자에게 429/느린 응답 신호를 역전파한다",
                    "best_for": "스트리밍 파이프라인, 메시지 컨슈머, 리액티브 I/O 프록시에서 급격한 유입 스파이크로 인한 JVM/프로세스 OOM 크래시 원천 방지",
                    "constraint": "연결된 업스트림 시스템이 배압 신호(429/TCP Window Zero/Flow Control)를 인지하고 속도를 늦추거나 드롭할 수 있어야 함",
                    "limit": "Unbounded Queue를 사용하면 일시적 장애나 속도 불일치 시 메모리가 무한 증가하다가 OOM Killer에 의해 프로세스가 강제 종료되어 큐 안의 모든 인플라이트 메시지가 소실됨",
                    "diff": "무제한 버퍼링의 OOM 붕괴와 Bounded Queue + Demand 기반 Backpressure 역전파의 차이를 판별합니다.",
                },
                {
                    "name": "Adaptive Load Shedding (우선순위 기반 적응형 부하 차단)",
                    "option": "서버의 동시 실행 요청 수나 큐 대기 시간(Little's Law 기반 목표 지연 초과)이 임계치를 넘으면, 들어오는 요청을 즉각 거절하되 요청의 비즈니스 중요도(예: 결제 확정 > 장바구니 > 추천 배너)에 따라 낮은 우선순위 트래픽부터 선별적으로 503/429로 조기 드롭한다",
                    "best_for": "수용 한계(Goodput 절벽)를 넘긴 트래픽 폭주 시 전체 요청이 타임아웃되는 '메타안정적 장애(Metastable Failure)'를 막고 핵심 매출 트래픽 생존 보장",
                    "constraint": "단순 CPU% 임계치만 보면 가비지 컬렉션이나 대기열 스파이크를 늦게 감지하므로 In-flight Concurrency Limit(Little's Law) 또는 Queue Sojourn Time을 기준으로 차단해야 함",
                    "limit": "과부하 시 모든 요청을 일단 큐에 받아 처리하려 하면 큐 대기 시간만 10초가 넘어 클라이언트가 이미 포기한 만료 요청만 처리하느라 유효 처리량(Goodput)이 0으로 추락함",
                    "diff": "Client-side Rate Limiting과 Server-side Adaptive Load Shedding(우선순위 기반 Goodput 보호)의 역할 차이를 구분합니다.",
                },
                {
                    "name": "Graceful Degradation (우아한 성능 저하) & Static Fallback",
                    "option": "개인화 ML 추천, 실시간 재고 카운트, 리뷰 서비스 등 부수적 다운스트림 장애 시 전체 페이지를 500 에러로 실패시키는 대신, 사전 계산된 인기 목록 캐시나 정적 기본 UI를 반환해 핵심 구매·조회 여정을 유지한다",
                    "best_for": "수십 개 마이크로서비스로 조합된 복합 화면에서 비핵심 컴포넌트 장애가 전체 페이지 가용성(Availability Product Rule)을 깎아먹는 현상 방지",
                    "constraint": "가격·결제 잔액·접근 권한 검증 같은 핵심 불변 데이터에 오래된 정적 폴백을 쓰면 재무·보안 사고가 발생하므로, 반드시 Fail-Open(폴백 가능)과 Fail-Closed(차단 필수) 경계를 분리해야 함",
                    "limit": "가용성 99.9%인 10개 마이크로서비스를 모두 필수 동기 의존성으로 묶으면 전체 페이지의 가용성은 `0.999^10 ≈ 99.0%`로 급락함",
                    "diff": "직렬 동기 의존성의 가용성 곱셈 저하(Availability Multiplication)와 Fail-Open/Fail-Closed 폴백 설계를 판별합니다.",
                },
                {
                    "name": "Distributed Tracing (W3C Trace Context) + Tail-Based Sampling",
                    "option": "모든 요청에 `traceparent` ID를 전파해 분산 호출 그래프를 수집하되, 수집 비용 폭증을 막기 위해 1% 무작위 Head Sampling 대신 수집 게이트웨이(OTel Collector) 버퍼에서 전체 스팬 완료 후 에러·고지연(p99) 트레이스만 100% 보존하는 Tail-Based Sampling을 적용한다",
                    "best_for": "초당 수십만 건 트래픽 환경에서 스토리지 비용을 95% 절감하면서도 간헐적 500 에러와 p99 꼬리 지연의 정확한 근본 원인(RCA) 트레이스를 놓치지 않고 확보",
                    "constraint": "Tail-Based Sampling은 동일 Trace ID의 모든 스팬이 같은 OTel Collector 인스턴스로 모이도록 Trace-ID 기반 일관 해싱 라우팅과 메모리 버퍼 관리가 필요함",
                    "limit": "1% 확률의 Head-Based Sampling만 쓰면 전체의 0.01% 빈도로 발생하는 치명적 결제 오류나 타임아웃 스파이크 트레이스의 99%가 시작 시점에 버려져 RCA가 불가능해짐",
                    "diff": "Head-Based Sampling의 희귀 장애 유실 문제와 Tail-Based Sampling의 Trace-ID 라우팅/버퍼 비용 트레이드오프를 판별합니다.",
                },
            ]),
        ]),
        ("domain4", "🏛️", "D4: 실전 대규모 시스템 설계 패턴", 25, 500, "Domain 4: Real-World High-Scale System Design Case Studies (25%)", [
            ("Unique ID Generation & URL Shortener", [
                {
                    "name": "Twitter Snowflake 64-bit 분산 유니크 ID 생성기",
                    "option": "중앙 DB 시퀀스 병목 없이 64비트를 `[1bit 부호 | 41bit 밀리초 타임스탬프 | 5bit DC ID | 5bit 워커 ID | 12bit 밀리초당 시퀀스]`로 분할해 각 워커 노드가 초당 최대 409만 개 이상의 대략적 시간순(K-sorted) 64-bit 정수 ID를 무조정 생성한다",
                    "best_for": "분산 DB 샤드 환경에서 B-Tree 인덱스 페이지 분할을 최소화하고 시간순 정렬이 가능한 초고속 기본키 생성",
                    "constraint": "NTP 동기화로 시스템 시계 역전(Clock Backward) 발생 시 ID 중복 위험이 있으므로 짧은 역전은 대기하고 큰 역전은 예외 처리하거나 논리적 시계를 병행해야 함",
                    "limit": "128-bit 무작위 UUID v4를 대용량 InnoDB/B-Tree 기본키로 쓰면 무작위 삽입으로 인해 B-Tree 페이지 분할과 버퍼 풀 캐시 미스가 폭증해 쓰기 성능이 급감함",
                    "diff": "UUID v4(무작위 B-Tree 단편화), DB Auto-Increment(단일 SPOF), Snowflake(64-bit 시간순/무조정/Clock Skew 주의)를 판별합니다.",
                },
                {
                    "name": "URL Shortener — Base62 카운터 vs 해시 충돌 해결",
                    "option": "긴 URL의 앞 N자 해시(MD5/SHA256) 절단 시 발생하는 해시 충돌(Collision)과 재조회 오버헤드를 피하기 위해, 분산 시퀀스 또는 KGS로 얻은 유일 정수 ID를 Base62(`[0-9a-zA-Z]`) 7자리 문자열로 결정론적 인코딩한다",
                    "best_for": "62^7 ≈ 3.5조 개의 짧은 URL 공간을 충돌 검사 쿼리 없이 O(1) 속도로 안전하게 발급해야 하는 단축 URL 서비스",
                    "constraint": "순차 카운터가 노출되면 경쟁사가 일일 생성량을 역산(Enumeration Attack)할 수 있으므로 비트 셔플(Feistel/XOR)이나 무작위 키 풀을 조합해야 함",
                    "limit": "MD5 해시의 앞 7글자만 잘라 쓰고 충돌 시 사후 재시도 루프를 돌리면 매 생성마다 DB 존재 여부 확인(Read-before-Write)과 Bloom Filter 유지 비용이 추가됨",
                    "diff": "해시 절단 방식의 충돌 루프 비용과 유일 정수 Base62 변환(및 보안상 예측 불가성 보완)의 설계 트레이드오프를 판별합니다.",
                },
                {
                    "name": "KGS (Key Generation Service) 사전 생성 풀 아키텍처",
                    "option": "오프라인 워커가 충돌 없는 7자리 Base62 키 수억 개를 미리 생성해 `unused_keys`와 `used_keys` 저장소에 적재하고, 각 API 서버가 메모리로 1,000~10,000개씩 배치 할당(In-memory Chunk)받아 동시성 락 없이 즉시 발급한다",
                    "best_for": "초당 수만 건의 단축 URL 생성 요청에서도 DB 유니크 인덱스 경합 없이 단일 메모리 팝(Pop) 연산으로 1ms 미만 응답 제공",
                    "constraint": "API 서버가 크래시하면 메모리에 할당받았던 미사용 키 배치가 유실되지만 3.5조 개 키 공간 대비 무시 가능하며, KGS 자체에 2중 락/상태 전환 원자성이 필요함",
                    "limit": "매 쓰기 요청마다 중앙 단일 DB `AUTO_INCREMENT`를 호출하면 DB가 쓰기 확장 병목 및 SPOF가 됨",
                    "diff": "실시간 중앙 카운터/해시 재시도 대비 사전 배치 할당형 KGS의 동시성 락 제거 원리를 판별합니다.",
                },
                {
                    "name": "읽기 편향(Read-Heavy 100:1) 리다이렉트 계층 & 301 vs 302",
                    "option": "읽기:쓰기 비율이 100:1 이상인 URL 리다이렉트는 CDN/Redis 다중 캐시 계층에서 DB 접근 없이 서빙하되, 클릭 수·유입 경로 실시간 분석(Analytics)이 필요하면 브라우저 캐싱을 우회하는 `302 Found`를, 서버 부하 최소화가 최우선이면 `301 Moved Permanently`를 선택한다",
                    "best_for": "초당 수십만 건의 리다이렉트 트래픽을 최소 비용으로 처리하면서 비즈니스 요구(분석 정확도 vs 캐시 효율)에 맞춘 HTTP 상태 코드 설계",
                    "constraint": "301 응답은 사용자 브라우저가 영구 캐싱하므로 추후 목적지 URL 변경이나 클릭 트래킹 집계가 불가능해짐",
                    "limit": "마케팅 클릭 분석이 핵심인 단축 URL에 `301 Moved Permanently`를 반환하면 첫 방문 이후 사용자의 클릭이 서버와 CDN에 전혀 도달하지 않아 통계가 누락됨",
                    "diff": "HTTP `301`(브라우저 영구 캐싱/분석 불가)과 `302`/`307`(서버 매번 도달/클릭 추적 가능)의 실전 설계 함정을 판별합니다.",
                },
            ]),
            ("News Feed & Social Timeline Architecture", [
                {
                    "name": "Fan-out on Write (Push 모델) — 타임라인 사전 적재",
                    "option": "사용자가 새 글을 작성할 때 비동기 워커가 작성자의 모든 팔로워 목록을 조회해 각 팔로워의 Redis 인메모리 홈 타임라인 리스트(예: 최신 800개 Post ID)에 미리 Push하여, 피드 조회 시 O(1) 단일 캐시 읽기로 밀리초 응답을 제공한다",
                    "best_for": "팔로워 수가 수백~수천 명 수준인 일반 사용자 위주 소셜 네트워크에서 읽기 비율이 압도적일 때",
                    "constraint": "비활성(휴면) 사용자들의 타임라인 캐시까지 모두 채우면 메모리가 낭비되므로 최근 30일 활성 사용자(MAU)로 Push 대상을 한정해야 함",
                    "limit": "팔로워가 5,000만 명인 유명인(Celebrity)이 글 1개를 올릴 때 5,000만 개 Redis 리스트에 Push하면 백그라운드 큐가 수 시간 적체되는 C10K/Celebrity Fan-out 병목(Hotkey Problem)이 발생함",
                    "diff": "읽기 O(1)의 Push 모델이 유명인/인플루언서(수천만 팔로워) 쓰기 순간 어떻게 붕괴되는지 판별합니다.",
                },
                {
                    "name": "Fan-out on Read (Pull 모델) — 조회 시점 동적 병합",
                    "option": "글 작성 시에는 작성자 개인 저장소(User Timeline)에만 1회 기록하고, 팔로워가 홈 피드를 열 때 팔로우 중인 N명의 최신 글을 조회해 메모리에서 K-way 병합 정렬(Merge)해 반환한다",
                    "best_for": "쓰기 빈도가 극단적으로 높거나 팔로워 수천만 명을 보유한 유명인 계정 처리, 또는 비활성 사용자가 많아 사전 Push 낭비가 큰 서비스",
                    "constraint": "사용자가 2,000명 이상을 팔로우할 경우 피드 조회 1회당 수천 개의 타임라인을 긁어 병합해야 하므로 읽기 지연(p99)과 DB/캐시 I/O가 급증함",
                    "limit": "모든 일반 사용자 피드 조회까지 Pull 모델로만 처리하면 피드 열기 요청이 몰리는 출퇴근 시간대에 수많은 Join/Scatter-Gather 쿼리로 읽기 계층이 마비됨",
                    "diff": "쓰기 O(1)이지만 읽기 병합 부하가 큰 Pull 모델의 장단점을 Push 모델과 대조해 판별합니다.",
                },
                {
                    "name": "Hybrid Fan-out 아키텍처 (일반 Push + 셀럽 Pull)",
                    "option": "팔로워 수가 임계치(예: 10만 명) 미만인 일반 사용자의 글은 Fan-out on Write로 팔로워 캐시에 미리 Push하고, 임계치 이상의 유명인(Celebrity) 글은 별도 캐시에 저장했다가 피드 조회 시점에만 Pull로 병합(Merge)한다",
                    "best_for": "인스타그램·X(트위터)처럼 대다수 일반 유저의 초저지연 피드 조회와 소수 메가 인플루언서의 쓰기 폭주 방어를 동시에 달성해야 하는 대규모 SNS",
                    "constraint": "유명인 여부가 동적으로 변할 수 있으므로 팔로워 임계치 초과 시 계정 플래그 전환과 두 소스의 중복 제거·시간순 병합 로직이 필요함",
                    "limit": "단일 순수 Push 또는 순수 Pull만 고집하면 유명인 글 게시 시 수십 분 지연 또는 일반 피드 조회 시 수초 지연 중 하나를 피할 수 없음",
                    "diff": "대규모 소셜 피드의 정석 해법인 하이브리드 Fan-out 분기 기준과 조회 시점 병합 구조를 판별합니다.",
                },
                {
                    "name": "Cursor-Based (Keyset) Pagination vs Offset Pagination",
                    "option": "실시간으로 새 글이 상단에 계속 추가되는 피드 목록에서 `OFFSET 100 LIMIT 20` 대신 마지막으로 본 항목의 `(created_at, id)`를 불투명 커서(Cursor)로 넘겨 `WHERE (created_at, id) < (:ts, :id) LIMIT 20`으로 조회한다",
                    "best_for": "무한 스크롤 타임라인·채팅 히스토리에서 페이지 이동 중 새 글 삽입으로 인한 항목 중복 노출 방지 및 깊은 페이지(Deep Pagination) O(log N) 성능 유지",
                    "constraint": "임의의 N페이지로 바로 점프하는 UI('10페이지로 이동')가 불가능하므로 무한 스크롤이나 이전/다음 버튼 UX에 적합함",
                    "limit": "`OFFSET 100000` 쿼리는 DB가 앞선 10만 건의 레코드를 모두 읽고 버려야 하므로 페이지가 깊어질수록 응답 시간이 선형으로 느려지고, 새 글 유입 시 같은 글이 다음 페이지에 또 뜸",
                    "diff": "Offset 페이지네이션의 Deep Scan 병목·중복 노출 문제와 Keyset Cursor 페이지네이션의 이점을 구분합니다.",
                },
            ]),
            ("Real-Time Chat & Financial Payment Ledger", [
                {
                    "name": "Stateful WebSocket Gateway + Service Discovery + Pub/Sub 라우팅",
                    "option": "수백만 동시 접속자를 여러 Stateful WebSocket 게이트웨이 서버에 분산 연결하고, Redis/ZooKeeper 매핑 테이블(`user_id → gateway_node`) 또는 Redis Pub/Sub 채널을 통해 수신자가 연결된 정확한 게이트웨이 노드로 메시지를 푸시한다",
                    "best_for": "양방향 초저지연(50ms 미만) 실시간 1:1·그룹 채팅 및 라이브 협업 알림 전송",
                    "constraint": "게이트웨이 서버 배포·교체 시 수십만 개의 장기 WebSocket 연결이 동시에 끊어지며 재접속 폭풍(Reconnect Storm)이 발생하므로 Connection Draining과 Jitter Reconnect가 필수임",
                    "limit": "모바일 HTTP Short Polling(매 1초 요청)을 수백만 유저에 적용하면 불필요한 HTTP 헤더 파싱과 빈 응답 트래픽으로 서버 CPU와 모바일 배터리가 고갈됨",
                    "diff": "Polling / Long Polling / SSE(단방향) / WebSocket(양방향 Stateful Gateway + Pub/Sub)의 연결 및 라우팅 구조를 구분합니다.",
                },
                {
                    "name": "Presence (온라인 상태) Heartbeat 관리와 Fan-out 억제",
                    "option": "클라이언트가 일정 주기(예: 15~30초)로 경량 Heartbeat를 보내 Redis TTL 키를 갱신하고, 오프라인 전환은 잦은 순간 끊김 오탐을 막기 위해 유예 임계치(Grace Period, 예: 3회 미수신) 이후에만 확정하며, 친구 목록 상태는 일괄 Push 대신 현재 화면에 보이는 상대만 On-Demand 구독한다",
                    "best_for": "수천만 사용자의 온라인/오프라인 초록불 상태 변경 이벤트가 매초 전체 친구 네트워크로 폭주하는 Presence Storm 방지",
                    "constraint": "네트워크 불안정 모바일 환경에서 WebSocket 1초 끊김마다 즉시 오프라인→온라인 상태 변경 브로드캐스트를 쏘면 알림 폭풍이 발생함",
                    "limit": "사용자가 로그인/로그아웃할 때마다 수천 명의 모든 친구에게 즉시 Pub/Sub 브로드캐스트를 날리면 출근 시간대 Presence Fan-out 트래픽이 실제 채팅 메시지보다 수십 배 커짐",
                    "diff": "Heartbeat TTL + Grace Period + Lazy/Viewport Presence Fetch가 어떻게 대규모 채팅의 상태 브로드캐스트 폭증을 막는지 판별합니다.",
                },
                {
                    "name": "Double-Entry Accounting (복식부기 불변 원장 아키텍처)",
                    "option": "잔액 컬럼을 `UPDATE balance = balance - 100`으로 덮어쓰는 대신, 모든 자금 이동을 불변(Append-Only) 원장 테이블에 차변(Debit `-100` from A)과 대변(Credit `+100` to B) 두 개의 분개 행으로 동일 트랜잭션에 기록해 전체 합계가 항상 `0`이 되도록 강제한다",
                    "best_for": "핀테크·결제·포인트·정산 시스템에서 완벽한 감사 추적성(Auditability), 사후 대사(Reconciliation) 검증, 동시성 갱신 투명성 확보",
                    "constraint": "매번 원장 전체를 `SUM()`하면 느려지므로 계좌별 스냅샷/캐시 잔액 테이블을 함께 갱신하되 진실의 원천(Source of Truth)은 불변 원장에 둠",
                    "limit": "단일 행의 `balance` 숫자만 덮어쓰는 단식부기 모델은 버그나 부분 실패로 돈이 어디서 증발하거나 복제되었는지 사후 감사 및 대사 추적이 불가능함",
                    "diff": "단순 잔액 UPDATE 모델의 감사 불가 한계와 차변·대변 합=0 불변식을 지키는 Double-Entry 원장 설계를 판별합니다.",
                },
                {
                    "name": "결제 경합 제어 — Pessimistic Lock (`FOR UPDATE`) vs Optimistic Lock (Version)",
                    "option": "동일 계좌나 인기 한정판 재고처럼 충돌 확률이 매우 높은 핫 레코드 차감에는 `SELECT ... FOR UPDATE`(비관적 락) 또는 직렬화된 파티션 액터로 경합 재시도 폭증을 막고, 충돌이 드문 일반 프로필/장바구니 갱신에는 `version` 컬럼 기반 낙관적 락(CAS)을 사용한다",
                    "best_for": "플래시 세일 재고 차감 및 계좌 동시 출금 시 이중 지출(Double Spending) 방지와 경합 수준별 처리량 최적화",
                    "constraint": "비관적 락을 여러 계좌에 걸 때는 Deadlock을 막기 위해 반드시 `account_id` 오름차순 등 일관된 락 획득 순서를 강제해야 함",
                    "limit": "1초에 수천 건이 몰리는 단일 인기 상품 재고에 낙관적 락(Optimistic Lock)만 쓰면 99%의 트랜잭션이 버전 충돌로 롤백·재시도를 반복하는 Livelock에 빠져 처리량이 급락함",
                    "diff": "고경합(High Contention)에서의 Pessimistic Lock + 순서 고정 vs 저경합에서의 Optimistic Lock 선택 기준을 판별합니다.",
                },
            ]),
            ("Distributed Search, Top-K & Spatial Systems", [
                {
                    "name": "분산 역색인(Inverted Index) + Scatter-Gather 검색 패턴",
                    "option": "문서를 토큰화·정규화해 `단어 → [문서ID, 위치]` 역색인을 샤드별로 분산 저장하고, 검색 시 코디네이터가 모든 샤드에 병렬 질의(Scatter)한 뒤 상위 K개 문서 ID와 점수(BM25)만 모아 재정렬·병합(Gather)한다",
                    "best_for": "수십억 건의 상품 카탈로그·로그·문서에서 밀리초 단위 전문 검색(Full-Text Search) 및 다중 필터 집계",
                    "constraint": "전체 결과의 깊은 페이지(예: 10,000번째 결과)를 요청하면 모든 샤드에서 10,000건씩 끌어와야 하는 Deep Pagination 메모리 폭발이 발생함",
                    "limit": "RDBMS의 `LIKE '%keyword%'` B-Tree 쿼리는 앞쪽 와일드카드 때문에 인덱스를 타지 못해 수천만 건 테이블에서 Full Table Scan을 유발함",
                    "diff": "Scatter-Gather 2단계 Fetch(Phase 1: ID+Score만 수집, Phase 2: 최종 Top-K 본문만 조회) 최적화 원리를 구분합니다.",
                },
                {
                    "name": "Heavy Hitters Top-K 근사 — Count-Min Sketch + Min-Heap",
                    "option": "초당 수백만 건의 클릭·검색어 스트림에서 정확한 빈도 해시맵(O(N) 메모리)을 유지하는 대신, 고정 크기 2차원 카운터 배열과 다중 해시 함수를 쓰는 Count-Min Sketch로 빈도를 O(1) 메모리로 추정하고 크기 K의 Min-Heap으로 실시간 Top-K를 유지한다",
                    "best_for": "유튜브 실시간 인기 급상승 동영상, DDoS 공격 IP 탐지, 대규모 스트림의 실시간 인기 검색어 Top-K 대시보드",
                    "constraint": "Count-Min Sketch는 해시 충돌로 인해 실제 빈도를 과대평가(Overestimate)할 수는 있어도 절대 과소평가하지 않는 특성이 있으므로, 정확한 과금 집계가 아닌 근사 Top-K에 사용해야 함",
                    "limit": "단일 서버 HashMap에 수억 개의 고유 검색어 문자열과 카운트를 모두 저장하려 하면 메모리(OOM)가 즉시 고갈되고, 분산 샤드마다 Top-K만 뽑아 합산하면 경계 밖 항목이 누락됨",
                    "diff": "정확한 MapReduce 배치 Top-K와 메모리 O(1) 스트리밍 근사 자료구조(Count-Min Sketch + Heap)의 적용 맥락을 판별합니다.",
                },
                {
                    "name": "다중 채널 우선순위 알림 시스템 (Priority Queue + Per-Channel Rate Limit)",
                    "option": "OTP 보안 인증, 주문 결제 알림, 마케팅 대량 푸시를 각각 독립된 우선순위 토픽/큐로 격리하고, 각 알림 채널(APNs/FCM/SMS/Email) 어댑터 워커에 별도의 Rate Limiter와 사용자 수신 동의·중복 제거 캐시를 배치한다",
                    "best_for": "500만 명에게 마케팅 푸시를 발송하는 도중에도 2FA 로그인 OTP SMS가 1초 이내에 지연 없이 전달되도록 보장",
                    "constraint": "모바일 푸시(APNs/FCM)나 SMS 벤더 장애 시 전체 알림 큐가 멈추지 않도록 채널별 독립 Circuit Breaker와 DLQ를 분리해야 함",
                    "limit": "모든 알림 유형을 단일 FIFO 큐에 넣으면 대량 마케팅 캠페인 발송 시 수백만 건의 홍보 메시지 뒤에 밀린 OTP 인증 문자가 30분 뒤에 도착하는 장애가 발생함",
                    "diff": "단일 FIFO 알림 큐의 Head-of-Line 지연 사고와 우선순위 큐 + 벤더별 Rate Limit/템플릿/Opt-out 분리 설계를 판별합니다.",
                },
                {
                    "name": "위치 기반 근접 탐색 — Geohash vs Quadtree 공간 인덱싱",
                    "option": "실시간으로 위치가 계속 바뀌는 수백만 대 차량·라이더 좌표의 반경 내 탐색에는 고정 2D 그리드 문자열 프리픽스(`Geohash` + Redis Geo/Sorted Set, 경계 8개 인접 셀 병행 조회)를 쓰고, POI 밀도가 극단적으로 불균형한 정적 매장 데이터에는 밀도에 따라 노드를 동적 분할하는 `Quadtree`를 활용한다",
                    "best_for": "우버/배달 앱의 반경 3km 내 가용 드라이버 매칭 및 지도 줌 레벨별 주변 장소 클러스터링",
                    "constraint": "Geohash는 두 지점이 물리적으로 바로 옆에 있어도 격자 경계선(적도·본초자오선 등) 양쪽에 걸치면 프리픽스가 완전히 달라질 수 있으므로 반드시 주변 8개 인접 셀을 함께 조회해야 함",
                    "limit": "2D 위도·경도에 일반 B-Tree 복합 인덱스(`INDEX(lat, lon)`)를 걸고 `BETWEEN`으로 조회하면 첫 번째 컬럼(lat) 좁히기 이후 나머지 전체 행을 스캔해 수천만 건 환경에서 성능이 붕괴함",
                    "diff": "Geohash의 8-Neighbor 경계 처리, Quadtree의 밀도 적응 분할(단, 빈번한 이동 시 트리 재균형 비용 주의), 2D B-Tree 비효율을 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# 대규모 분산 시스템 아키텍처 (System Design & High-Scale) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: 트래픽 · 네트워킹 · 캐싱 (25%)\n",
        "domain2": "# Domain 2: 분산 데이터 · 샤딩 · 합의 (25%)\n",
        "domain3": "# Domain 3: 비동기 메시징 · 복원력 · MSA (25%)\n",
        "domain4": "# Domain 4: 실전 대규모 시스템 설계 패턴 (25%)\n",
    },
    "glossary_md": "# 📖 대규모 분산 시스템 아키텍처 (System Design & High-Scale) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, SYSTEM_DESIGN_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(SYSTEM_DESIGN_CFG["overview_md"]):
            SYSTEM_DESIGN_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(SYSTEM_DESIGN_CFG["glossary_md"]):
            SYSTEM_DESIGN_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(SYSTEM_DESIGN_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(SYSTEM_DESIGN_CFG["domain_mds"][dk]):
                SYSTEM_DESIGN_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(SYSTEM_DESIGN_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, SYSTEM_DESIGN_CFG["slug"])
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
