# 대규모 분산 시스템 아키텍처 (System Design & High-Scale) 종합 학습 가이드

**대규모 분산 시스템 아키텍처(System Design & High-Scale)** 트랙은 초당 수십만~수백만 요청(RPS), 페타바이트(PB)급 데이터, 다중 리전(Multi-Region) 99.99%+ 가용성을 요구하는 현대 프로덕션 시스템을 설계·운영·진단하기 위한 **Staff Architect 수준의 실전 설계 바이블**입니다.

단순히 기술 컴포넌트 이름만 나열하는 입문 수준을 넘어, **"왜 이 아키텍처를 선택하는가, 어떤 부하·장애 시나리오에서 무너지는가, 그리고 비용·지연(Latency)·일관성(Consistency)·운영 복잡도 사이의 트레이드오프를 어떻게 정량적으로 절충하는가"**를 체계적으로 다룹니다.

> **핵심 포인트:** 시스템 설계에 "만능 정답(Silver Bullet)"은 없습니다. 모든 아키텍처 결정은 **1) 읽기 대 쓰기 비율, 2) 허용 가능한 일관성 모델과 지연 SLO(p99), 3) Hot Key 및 실패 반경(Blast Radius) 격리, 4) TCO 및 운영 오버헤드**라는 네 가지 축 위의 공학적 타협입니다.

---

## 1. Staff Architect 설계 프레임워크 5단계 (45분 실전 청사진)

대규모 시스템 설계 면접이나 사내 RFC(Request for Comments) 아키텍처 리뷰에서는 막연하게 "Kafka와 Redis를 붙이자"고 말하기 전에, 반드시 정량적 근거와 제약조건을 먼저 고정해야 합니다.

| 단계 | 권장 시간 비중 | 핵심 산출물 | Staff Architect 차별화 포인트 |
| :--- | :---: | :--- | :--- |
| **1단계: 요구사항 & 제약 경계 확정** | 10% | 기능적 요구(Core API 3~4개) + 비기능적 요구(DAU, QPS, p99 Latency, 가용성 SLA, 데이터 정합성) | 모호한 요구를 수치화 ("빠르게" → "p99 < 150ms", "유실 금지" → "RPO=0, Idempotent") |
| **2단계: Back-of-the-Envelope 용량 산정** | 10% | 평균/피크 QPS, 대역폭(Mbps/Gbps), 5년 스토리지, 캐시 RAM 용량(20% 법칙) | 단순 곱셈에 그치지 않고 **병목 지점(단일 NIC 10Gbps, 단일 DB 10K Write IOPS)** 선제 식별 |
| **3단계: High-Level Architecture & API** | 25% | End-to-End 데이터 흐름도(Edge → LB → App → Cache/Queue → Storage) 및 핵심 스키마/API | 읽기 경로(Read Path)와 쓰기 경로(Write Path)를 분리해 독립 확장 가능성 입증 |
| **4단계: Deep Dive (병목·일관성·장애)** | 45% | 샤딩 키/Hot Key 해법, 캐시 스탬피드, Saga/Outbox, 서킷 브레이커, 페일오버 시나리오 | **"이게 죽으면 무슨 일이 벌어지나?"**에 대한 RCA 및 백프레셔·펜싱 토큰 방어 설계 |
| **5단계: 관측성·운영·진화 로드맵** | 10% | Golden Signals(지연·트래픽·오류·포화도), Tail-Based Tracing, 무중단 마이그레이션 | 초기 10배 트래픽 → 100배 확장 시 아키텍처 전환 트리거 명시 |

---

## 2. Back-of-the-Envelope 용량 산정 치트시트

아키텍트는 계산기 없이 30초 안에 시스템의 규모(Order of Magnitude)를 가늠할 수 있어야 합니다. 10억 단위(Billion)와 일일 초수(`86,400 ≈ 10^5`)를 활용한 암산 공식을 체화하세요.

### 2.1 시간·단위·하드웨어 기준 상수

| 항목 | 근사 기준값 | 실전 암산 팁 |
| :--- | :--- | :--- |
| **1일(Day) 초 수** | `86,400초 ≈ 10^5초` | `100M DAU × 10 req = 10^9 req/day` → 평균 `10^9 / 10^5 = 10,000 RPS` |
| **피크 트래픽 계수** | 평균 QPS × **2 ~ 5배** (프로모션/알림 시 **10배+**) | 평균 10K RPS → 일반 피크 30K~50K RPS, 푸시 알림 동시 유입 시 100K RPS |
| **데이터 크기 단위** | `1 KB = 10^3 B`, `1 MB = 10^6 B`, `1 GB = 10^9 B`, `1 TB = 10^12 B`, `1 PB = 10^15 B` | 10억(`10^9`) 건 × 1 KB 레코드 = **1 TB** |
| **단일 RDBMS 처리 한계** | Read ~10K~30K QPS / Write ~3K~10K QPS (인덱스 수에 반비례) | Write 20K QPS 이상이면 단일 마스터 불가 → **샤딩·큐 버퍼링·LSM-Tree** 검토 |
| **단일 Redis 노드 한계** | ~80K~100K ops/sec, RAM 64~256 GB (실용적 샤드당 25~50 GB) | 단일 노드 100K ops 초과 또는 단일 키 Hot Spot 시 **Redis Cluster + 로컬 캐시** |
| **네트워크 NIC 한계** | 범용 VM 10 Gbps (약 1.25 GB/s), 고성능 25~100 Gbps | 비디오/대용량 파일 전송량이 10 Gbps를 넘으면 Origin 직결 불가 → **CDN Offload** 필수 |

### 2.2 Latency Numbers Every Architect Should Know (지연 시간 감각)

```
L1 캐시 참조                  :     1 ns
메모리(DRAM) 참조             :   100 ns   (0.1 µs)
같은 데이터센터 내 1KB 전송   :    10 µs   (0.01 ms)
SSD 랜덤 읽기 (NVMe)          :   100 µs   (0.1 ms)
같은 리전 내 Redis 왕복       :   0.5 ms   (500 µs)
같은 리전 내 RDBMS 단순 쿼리  :   1~5 ms
HDD 디스크 Seek               :    10 ms   (메모리의 100,000배 느림!)
리전 간 왕복 (서울 ↔ 도쿄)    :    35 ms
대륙 간 왕복 (서울 ↔ 미국 서부):   130 ms   (광속 물리적 하한: c ≈ 200,000 km/s in fiber)
대륙 간 왕복 (미국 ↔ 유럽)    :   150 ms
```

> **아키텍처 시사점:** 서울에서 미국 서부의 분산 DB를 동기 `Quorum`으로 1회 왕복하면 최소 **130ms**가 걸립니다. 만약 1개의 API 요청 안에서 직렬 DB 쿼리를 5번 호출하면 **650ms 이상**의 네트워크 RTT만 소모되므로, 대륙 간 동기 호출 체인을 끊고 **Geo-Distributed Read Replica, Edge Caching, 비동기 이벤트 복제**로 전환해야 합니다.

### 2.3 실전 암산 예시: 1억 DAU 소셜 피드 서비스
- **전제:** DAU `100M`, 1인당 하루 평균 피드 조회 `10회`, 글 작성 `0.5회`, 글 1건 메타데이터 `1 KB`, 이미지 첨부율 `20%` (평균 `500 KB`).
- **읽기 QPS:** `100M × 10 / 86,400 ≈ 11,574 QPS` (피크 3배 가정 시 **~35,000 QPS**).
- **쓰기 QPS:** `100M × 0.5 / 86,400 ≈ 578 QPS` (피크 5배 시 **~3,000 QPS**).
- **일일 메타데이터 증가량:** `50M posts × 1 KB = 50 GB/day` → 5년 보관 시 `50 GB × 365 × 5 ≈ 91 TB` (복제본 3배 포함 시 **~273 TB** → 샤딩 필수).
- **일일 미디어(이미지) 증가량:** `50M × 20% × 500 KB = 5 TB/day` → 5년 시 `~9 PB` (객체 스토리지 S3 + CDN 서빙).
- **피드 캐시 RAM (80-20 파레토 법칙):** 일일 활성 게시글 `50 GB` 중 상위 20% 핫 데이터만 캐싱하거나, 1인당 최신 800개 Post ID(`800 × 8B = 6.4 KB`)를 `100M DAU` 대상으로 캐싱하면 `100M × 6.4 KB = 640 GB RAM` (64 GB Redis 노드 12~16대 클러스터로 충분히 수용 가능!).

---

## 3. 4대 핵심 도메인 및 아키텍처 청사진

본 포털은 대규모 분산 시스템을 4개의 핵심 도메인(각 25% 비중, 도메인별 500문항 = 총 2,000문항)으로 체계화했습니다.

| 도메인 | 핵심 주제 | 아키텍처 핵심 질문 |
| :--- | :--- | :--- |
| **[Domain 1](./domain1.md)** | **트래픽 · 네트워킹 · 캐싱 (25%)** | 전 세계 트래픽을 어떻게 엣지에서 흡수하고, L4/L7·Consistent Hashing으로 균등 분산하며, Rate Limiter와 Redis 캐싱으로 원본 DB를 보호할 것인가? |
| **[Domain 2](./domain2.md)** | **분산 데이터 · 샤딩 · 합의 (25%)** | 네트워크 분할과 지연 속에서 CAP/PACELC 일관성을 어떻게 선택하고, Quorum·샤딩·B-Tree/LSM-Tree·Raft·Fencing Token으로 데이터 정합성을 지킬 것인가? |
| **[Domain 3](./domain3.md)** | **비동기 메시징 · 복원력 · MSA (25%)** | Dual-Write 없이 Outbox/CDC·Saga·Idempotency Key로 분산 상태를 맞추고, Circuit Breaker·Bulkhead·Backpressure로 연쇄 장애를 어떻게 차단할 것인가? |
| **[Domain 4](./domain4.md)** | **실전 대규모 시스템 설계 패턴 (25%)** | Snowflake ID, URL 단축기, 하이브리드 Fan-out 뉴스 피드, WebSocket 채팅, 복식부기 결제 원장, 역색인 검색·Top-K·Geohash를 어떻게 종단 간 설계할 것인가? |

### 대규모 분산 시스템 전체 조감도

아래 두 아키텍처 다이어그램은 4개 도메인이 실제 엔터프라이즈 프로덕션 환경에서 어떻게 맞물려 작동하는지 보여줍니다. 첫 번째 그림은 **사용자 요청이 엣지·로드밸런서·캐시·분산 스토리지·합의 계층까지 내려가는 수직 데이터 경로(D1+D2)**이며, 두 번째 그림은 **비동기 신뢰성·장애 격리 패턴(D3)과 실전 도메인 Case Study(D4)**를 정리합니다.

![고규모 엣지·트래픽 제어·캐싱·분산 스토리지 아키텍처](./images/01_sysdesign_edge_cache_storage.svg)

![비동기 메시징·복원력 엔지니어링·실전 설계 패턴](./images/02_sysdesign_resilience_patterns.svg)

---

## 4. 4주 Staff Architect 집중 마스터 로드맵

| 주차 | 학습 목표 | 핵심 학습 범위 | 실행 및 점검 과제 |
| :---: | :--- | :--- | :--- |
| **Week 1** | **엣지, 트래픽 제어 & 캐시 방어 (D1)** | • BGP Anycast vs GeoDNS & CDN Origin Shield<br>• L4(DSR) vs L7 LB, Consistent Hashing + Virtual Nodes<br>• Token/Leaky/Fixed/Sliding Window Rate Limiter<br>• Cache-Aside/Write-Behind & Stampede/Penetration 방어 | • [Domain 1](./domain1.md) 정독 및 Rate Limiter Lua 코드 분석<br>• 3대 캐시 장애(Stampede/Avalanche/Penetration) 처방 표 암기<br>• D1 500문항 풀 중 50문항 집중 풀이 |
| **Week 2** | **분산 스토리지, 샤딩 & 합의 (D2)** | • CAP, PACELC(PC/EC vs PA/EL), Causal/Read-Your-Writes<br>• Leader-Follower(Semi-Sync), Multi-Leader, Quorum `R+W>N`<br>• Hash vs Range 샤딩, Virtual Buckets 리샤딩, B-Tree vs LSM-Tree<br>• Raft Leader Election, GC Pause & Fencing Token, Split-Brain | • [Domain 2](./domain2.md) 정독 및 Quorum 조합(`N=3/5`) 계산 연습<br>• Hot Key Salting 트레이드오프 분석<br>• D2 500문항 풀 중 50문항 집중 풀이 |
| **Week 3** | **비동기 신뢰성 & 복원력 패턴 (D3)** | • Transactional Outbox + Debezium CDC vs Dual-Write<br>• Saga Choreography vs Orchestration, Idempotency Key<br>• Circuit Breaker, Bulkhead, Backoff+Jitter, Deadline Propagation<br>• Backpressure, Adaptive Load Shedding, Tail-Based Tracing | • [Domain 3](./domain3.md) 정독 및 아웃박스·멱등성 SQL/상태머신 점검<br>• Fail-Open vs Fail-Closed 폴백 경계 분류<br>• D3 500문항 풀 중 50문항 집중 풀이 |
| **Week 4** | **실전 Case Studies & 모의고사 (D4)** | • Snowflake ID, KGS URL Shortener (`301` vs `302`)<br>• Hybrid Fan-out 피드, Keyset Cursor Pagination<br>• WebSocket Chat + Presence, Double-Entry 복식부기 원장<br>• Inverted Index, Count-Min Sketch Top-K, Geohash/Quadtree | • [Domain 4](./domain4.md) 정독 및 용량 산정 직접 계산<br>• [대백과 용어사전](./glossary.md) 90+ 용어 전체 회독<br>• 60문항 120분 공식 CBT 모의고사 2회 이상(75%+ 목표) |

---

## 5. Staff Architect 실전 설계 Top 10 함정 체크리스트

아키텍처 리뷰 및 시나리오 CBT에서 시니어 엔지니어조차 자주 빠지는 10가지 함정입니다. 선택지를 고르기 전 반드시 자문해 보세요.

1. **[ ] "Dual-Write 무시" 함정:** 주문 DB에 `COMMIT`한 직후 코드에서 `kafka.send()`를 호출하면 크래시 시 데이터-이벤트 영구 불일치가 발생합니다. → **Transactional Outbox + CDC(Debezium)**가 정답입니다.
2. **[ ] "단순 Modulo(`% N`) 샤딩" 함정:** `user_id % N`으로 샤딩하면 노드 증설 시 거의 모든 데이터를 이동해야 합니다. → **Consistent Hashing(Virtual Nodes)** 또는 **고정 논리 버킷(Virtual Shards) 매핑**을 사용하세요.
3. **[ ] "Hot Key를 샤딩만으로 해결하려는" 함정:** 샤드가 100개여도 특정 셀럽/인기 상품 키 1개에 트래픽 80%가 몰리면 해당 1개 샤드만 터집니다. → **Key Salting(`key#0..9`) + 로컬 인메모리 캐시**가 필요합니다.
4. **[ ] "Redlock/분산 락 만능주의" 함정:** JVM GC Stop-the-World로 락 TTL이 만료된 뒤 깨어난 구 워커가 DB를 덮어쓸 수 있습니다. → 스토리지가 단조 증가 번호를 검증하는 **Fencing Token**을 병행해야 합니다.
5. **[ ] "지터 없는 재시도(Retry Storm)" 함정:** 장애 복구 순간 수만 개 클라이언트가 `2s, 4s, 8s`로 동시에 재시도하면 서버를 다시 쓰러뜨립니다. → **Exponential Backoff + Full Jitter + Retry Budget + Circuit Breaker**를 결합하세요.
6. **[ ] "브로커 EOS(Exactly-Once) 과신" 함정:** Kafka EOS는 Kafka-to-Kafka 스트림 내부에만 유효합니다. → 외부 DB/API 호출까지 안전하려면 **At-Least-Once + Idempotent Consumer / Idempotency-Key**가 필수입니다.
7. **[ ] "무제한 큐(Unbounded Queue) 버퍼링" 함정:** 트래픽 폭주 시 메모리 큐에 무한 적재하면 지연만 수십 초로 늘고 결국 OOM으로 인플라이트 메시지가 전멸합니다. → **Bounded Queue + Backpressure + Adaptive Load Shedding**을 적용하세요.
8. **[ ] "단축 URL 분석에 `301` 사용" 함정:** `301 Moved Permanently`는 브라우저가 영구 캐싱하므로 클릭 트래킹이 서버에 도달하지 않습니다. → 클릭 분석이 필요하면 **`302 Found`**를 반환해야 합니다.
9. **[ ] "고경합 재고 차감에 낙관적 락 남용" 함정:** 1초에 수천 건이 몰리는 한정판 재고에 `version` 기반 Optimistic Lock을 쓰면 99% 충돌 롤백(Livelock)이 발생합니다. → **비관적 락(`FOR UPDATE` + 락 순서 고정) 또는 Redis Lua/파티션 직렬화**가 적합합니다.
10. **[ ] "1% Head-Based Tracing" 함정:** 요청 시작 시 1%만 랜덤 샘플링하면 희귀한 0.01% 결제 장애 트레이스의 99%가 버려집니다. → **OTel Collector 기반 Tail-Based Sampling**으로 에러와 p99 지연 트레이스만 100% 보존하세요.
