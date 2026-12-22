# 📖 대규모 분산 시스템 아키텍처 (System Design & High-Scale) 대백과 용어사전

> **💡 검색 팁:** 상단 검색창에 영문 키워드(`Anycast`, `Consistent Hashing`, `CAP`, `PACELC`, `Raft`, `Outbox`, `Saga`, `Idempotency`, `Circuit Breaker`, `Snowflake`, `Double-Entry`)나 한글 키워드(`스탬피드`, `정족수`, `펜싱 토큰`, `배압`, `복식부기`)를 입력하면 88개 핵심 아키텍처 용어를 즉시 필터링할 수 있습니다.

---

## 1. 트래픽 · 네트워킹 · Rate Limiting & 캐싱 (Domain 1)

### BGP Anycast (애니캐스트 라우팅)
- **정의:** 전 세계 여러 지역에 분산된 엣지 PoP(Point of Presence)들이 동일한 공인 IP 대역을 BGP로 광고해, 인터넷 라우터가 네트워크 토폴로지상 최단 경로(AS Path)의 PoP로 사용자 트래픽을 자동 유도하는 L3 라우팅 기법입니다.
- **아키텍처/실무 맥락:** Cloudflare, AWS CloudFront 등 글로벌 CDN과 DNS 서버가 초저지연 응답과 대용량 L3/L4 DDoS 공격 분산 흡수를 위해 표준으로 사용합니다.
- **설계·면접 포인트:** 장애 PoP가 BGP 세션을 철회하면 수초 내 인접 PoP로 우회되지만, BGP 경로 플랩 시 장기 Stateful TCP 연결이 끊길 수 있으므로 엣지 TLS 종료 후 오리진 터널로 연결해야 합니다.

### GeoDNS (Latency-Based DNS Routing)
- **정의:** 사용자의 로컬 DNS 리졸버 위치(EDNS0 Client Subnet)와 리전별 실시간 RTT 지표를 기반으로, 도메인 질의 시 가장 가깝고 건강한 리전의 고유 VIP 주소를 반환하는 DNS 라우팅 방식입니다.
- **아키텍처/실무 맥락:** 멀티 리전 액티브-액티브 백엔드나 Stateful 게임/미디어 리전 선택에 활용됩니다.
- **설계·면접 포인트:** 로컬 ISP 리졸버가 DNS TTL을 무시하고 장시간 캐싱하는 특성이 있어, Anycast와 달리 수초 이내의 즉각적인 장애 우회(Failover)를 보장하기 어렵습니다.

### CDN Pull vs. Push Architecture (풀 vs 푸시 CDN)
- **정의:** Pull CDN은 첫 요청 시 Origin에서 객체를 가져와 TTL 동안 엣지에 캐싱하는 방식이고, Push CDN은 배포 파이프라인이 미리 전 세계 엣지 스토리지에 파일을 직접 업로드해 두는 방식입니다.
- **아키텍처/실무 맥락:** 수억 개 롱테일 이미지와 동적 웹 에셋은 스토리지 비용 효율이 높은 Pull CDN을, 수 GB 게임 패치나 OS 업데이트는 Cold Miss가 없는 Push CDN을 선택합니다.
- **설계·면접 포인트:** 롱테일 트래픽이 대부분인 서비스에 Push CDN을 쓰면 한 번도 읽히지 않는 파일의 전 세계 복제 스토리지 비용이 폭발합니다.

### Origin Shield (오리진 실드)
- **정의:** 전 세계 다수의 지역 엣지 PoP들과 실제 원본 서버(Origin) 사이에 배치하는 중앙 집중형 2단계 중간 캐시 계층입니다.
- **아키텍처/실무 맥락:** 수백 개 엣지 PoP에서 동일 인기 객체의 TTL이 동시에 만료되더라도 Origin Shield가 요청을 1회로 병합(Collapse)해 원본 서버와 S3 Egress 비용을 보호합니다.
- **설계·면접 포인트:** `stale-while-revalidate` 헤더와 결합하면 캐시 만료 순간에도 사용자에게는 0ms 응답을 주면서 백그라운드에서 안전하게 갱신할 수 있습니다.

### Surrogate-Key (Cache-Tag 기반 일괄 무효화)
- **정의:** HTTP 응답 헤더에 논리적 태그(예: `Surrogate-Key: product-101 seller-5`)를 달아 CDN 엣지에 저장한 뒤, 연관 데이터가 변경될 때 태그 단위로 수만 개 URL 캐시를 O(1)에 동시 Purge하는 기법입니다.
- **아키텍처/실무 맥락:** 정렬·필터 쿼리 조합이 수백 가지인 상품 상세·목록 캐시를 판매자 가격 변경 즉시 일관되게 무효화할 때 필수적입니다.
- **설계·면접 포인트:** CDN이 최종 사용자 브라우저로 응답을 내보내기 전 `Surrogate-Key` 헤더를 제거해 내부 식별자가 노출되지 않도록 구성해야 합니다.

### L4 Load Balancer & DSR (Direct Server Return)
- **정의:** IP/Port 5-Tuple 정보만 검사해 커널 바이패스·Maglev 해싱으로 패킷을 전달하고, 백엔드 서버가 LB를 거치지 않고 클라이언트에게 직접 응답을 반환(DSR)하는 전송 계층 로드밸런서입니다.
- **아키텍처/실무 맥락:** 요청은 작고 응답이 거대한 4K 스트리밍·게임 인그레스에서 LB의 아웃바운드 NIC 대역폭 병목을 없애며 초당 수천만 패킷을 처리합니다.
- **설계·면접 포인트:** HTTP/2(gRPC)처럼 단일 장기 TCP 연결에 수만 개 RPC를 멀티플렉싱하는 트래픽을 L4로 분산하면 연결이 특정 파드에 고정되어 극심한 부하 불균형이 발생합니다.

### L7 Load Balancer (Application Load Balancer)
- **정의:** HTTP/HTTPS/gRPC 페이로드를 파싱하고 TLS를 종료한 뒤 URL 경로, 헤더, 쿠키, 카나리 가중치에 따라 요청 단위로 백엔드 커넥션 풀에 분배하는 애플리케이션 계층 프록시입니다.
- **아키텍처/실무 맥락:** 마이크로서비스 API 게이트웨이, gRPC 스트림 균등 분산, 블루/그린 배포, 5xx 요청 재시도 라우팅의 핵심 인프라입니다.
- **설계·면접 포인트:** 백엔드 애플리케이션의 `keepAliveTimeout`을 앞단 L7 LB의 유휴 타임아웃보다 길게 설정하지 않으면 소켓 종료 경합으로 `502 Bad Gateway`가 간헐 발생합니다.

### Power of Two Choices (P2C + EWMA)
- **정의:** 전체 백엔드 노드 중 무작위로 2개만 샘플링한 뒤 지수가중이동평균(EWMA) 지연과 활성 요청 수가 더 적은 노드를 O(1) 시간에 선택하는 분산 부하 분산 알고리즘입니다.
- **아키텍처/실무 맥락:** Envoy, Linkerd 같은 현대 서비스 메시 프록시들이 전역 상태 동기화 오버헤드 없이 이질적 서버 환경의 Tail Latency(p99)를 억제하기 위해 채택합니다.
- **설계·면접 포인트:** 단순 Round-Robin은 느린 노드에 대기열이 쌓이는 문제를 방치하며, 단순 Least-Connections는 오류를 1ms 만에 뱉는 고장 노드에 트래픽이 쏠리는 블랙홀 함정이 있습니다.

### Consistent Hashing & Virtual Nodes (일관 해싱과 가상 노드)
- **정의:** 서버와 데이터 키를 원형 해시 링에 배치하되 물리 서버당 수백 개의 가상 노드를 분산 배치해, 노드 추가·제거 시 전체 키의 평균 1/N만 재매핑되도록 보장하는 분산 해싱 기법입니다.
- **아키텍처/실무 맥락:** 분산 인메모리 캐시(Memcached), 샤딩 라우터, Stateful 게이트웨이에서 스케일 아웃 시 캐시 무효화 폭풍을 막습니다.
- **설계·면접 포인트:** 가상 노드는 키 개수의 균등 분포를 보장할 뿐, 특정 단일 Hot Key에 트래픽 90%가 몰리는 현상은 막지 못하므로 L1 로컬 캐시나 Key Salting을 병행해야 합니다.

### Rendezvous Hashing (HRW) & Maglev Hashing
- **정의:** Rendezvous(Highest Random Weight) 해싱은 모든 후보 노드에 대해 `hash(key, node)`를 계산해 최댓값 노드를 뽑는 방식이고, Maglev 해싱은 65,537 크기 룩업 테이블을 순열로 채워 O(1) 배열 조회를 구현한 Google의 해싱 기법입니다.
- **아키텍처/실무 맥락:** 노드 수가 수십 대 이하인 샤드 라우터는 가상 노드 관리가 불필요한 Rendezvous가 깔끔하며, 초고속 패킷 처리기(L4 LB)는 이진 탐색조차 생략하는 Maglev를 씁니다.
- **설계·면접 포인트:** 해시 링 대비 각 기법의 메모리·조회 시간($O(N)$ vs $O(\log(NV))$ vs $O(1)$) 트레이드오프를 구분해 적재적소에 선택해야 합니다.

### Token Bucket (토큰 버킷)
- **정의:** 최대 버킷 용량(Burst Capacity) 안에서 일정 속도로 토큰이 보충되며, 요청마다 토큰을 소비하고 잔여 토큰이 없으면 `429 Too Many Requests`로 거절하는 Rate Limiting 알고리즘입니다.
- **아키텍처/실무 맥락:** 평균 처리율은 제어하면서도 정상 사용자의 순간적인 병렬 API 호출 버스트는 자연스럽게 허용해야 하는 공개 API 게이트웨이의 표준입니다.
- **설계·면접 포인트:** 분산 Redis 환경에서는 토큰 조회-갱신-차감 경쟁 조건을 막기 위해 반드시 **Redis Lua 스크립트**로 1 RTT 원자적 연산을 실행해야 합니다.

### Leaky Bucket (리키 버킷)
- **정의:** 유입 요청을 고정 크기의 FIFO 큐에 담은 뒤 다운스트림으로 일정한 등속(Constant Rate)으로만 배출하고, 큐가 가득 차면 초과 요청을 즉시 폐기하는 트래픽 셰이핑 알고리즘입니다.
- **아키텍처/실무 맥락:** 순간 버스트조차 견디지 못하는 레거시 결제 PG 게이트웨이나 외부 벤더 API 연동 구간의 유입 트래픽 평탄화에 최적화되어 있습니다.
- **설계·면접 포인트:** 버스트를 허용하는 Token Bucket과 달리 출력 속도를 완전히 일정하게 다듬지만, 큐 대기 시간만큼 요청 지연(Latency)이 증가합니다.

### Fixed Window vs. Sliding Window Counter
- **정의:** Fixed Window는 고정 시간 버킷 카운터를 쓰는 O(1) 기법이나 경계 시점 2배 버스트 허점이 있고, Sliding Window Counter는 이전 윈도우와 현재 윈도우 카운트를 경과 비율로 가중 합산해 경계 스파이크를 O(1) 메모리로 억제합니다.
- **아키텍처/실무 맥락:** 수천만 사용자별 분당/초당 API 제한을 제공해야 하는 멀티테넌트 SaaS에서 Sliding Window Log(O(K) 메모리)의 OOM 위험 없이 정밀한 제한을 구현할 때 사용합니다.
- **설계·면접 포인트:** 분당 100건 제한에서 `12:00:59`에 100건, `12:01:01`에 100건을 쏘아 2초간 200건이 통과하는 경계 스파이크(Boundary Burst)는 Fixed Window의 대표 결함입니다.

### Cache-Aside (Lazy Loading)
- **정의:** 애플리케이션이 먼저 캐시를 조회(Miss 시 DB 조회 후 캐시 적재)하고, 데이터 변경 시에는 DB를 갱신한 뒤 캐시 키를 삭제(Delete)하는 가장 보편적인 캐싱 패턴입니다.
- **아키텍처/실무 맥락:** 실제로 읽히는 핫 데이터만 메모리에 올라오므로 RAM 효율이 높고 캐시 장애 시에도 DB로 우회 동작이 가능합니다.
- **설계·면접 포인트:** 쓰기 시 캐시를 Update 대신 Delete하는 이유는 동시 쓰기 순서 역전으로 구버전 값이 캐시에 영구 잔존하는 문제를 줄이기 위함이며, 안전망으로 짧은 TTL을 병행해야 합니다.

### Write-Through vs. Write-Behind (Write-Back)
- **정의:** Write-Through는 캐시와 DB에 동기적으로 동시 기록해 강한 정합성을 지키는 방식이고, Write-Behind는 캐시에만 즉시 기록 후 백그라운드 워커가 배치를 모아 DB에 비동기 플러시하는 방식입니다.
- **아키텍처/실무 맥락:** Write-Behind는 게임 플레이어 위치나 조회수 카운터처럼 동일 키가 초당 수천 번 바뀌는 워크로드에서 DB 쓰기 IOPS를 10~100배 절감합니다.
- **설계·면접 포인트:** Write-Behind는 캐시 노드 크래시 시 DB에 아직 플러시되지 않은 최신 데이터가 영구 유실되므로 금융·주문 데이터에는 절대 적용하면 안 됩니다.

### Cache Stampede (Thundering Herd / Dogpile)
- **정의:** 트래픽이 집중된 단일 핫 키의 TTL이 만료되는 순간, 수천 개의 동시 요청이 모두 Cache Miss를 겪고 DB에 동일한 무거운 쿼리를 중복 실행해 DB가 마비되는 현상입니다.
- **아키텍처/실무 맥락:** 메인 페이지 랭킹, 플래시 세일 상품 상세처럼 읽기 편향이 극심한 엔드포인트에서 가장 빈번히 발생하는 프로덕션 장애입니다.
- **설계·면접 포인트:** 동일 프로세스 내 요청을 1건으로 합치는 **Singleflight**, 분산 뮤텍스 락, 또는 만료 직전 확률적으로 미리 갱신하는 **PER(Probabilistic Early Expiration)**로 방어합니다.

### Cache Avalanche (캐시 눈사태)
- **정의:** 대량으로 적재된 수많은 서로 다른 키들의 TTL이 동일한 시각(예: 자정)에 한꺼번에 만료되거나 캐시 클러스터가 다운되어 대규모 Read 부하가 DB로 쏟아지는 장애입니다.
- **아키텍처/실무 맥락:** 야간 배치 워밍업 후 정해진 고정 TTL(예: 3,600초)을 모든 키에 일괄 부여했을 때 정각마다 CPU 100% 스파이크로 나타납니다.
- **설계·면접 포인트:** TTL에 무작위 지터를 더하는 **Jittered TTL(`3600 + rand(0, 600)`)**, L1 로컬 캐시 + L2 Redis 계층화, Circuit Breaker 폴백으로 방지합니다.

### Cache Penetration (캐시 관통) & Bloom Filter
- **정의:** DB에도 존재하지 않는 키(예: 음수 ID, 무작위 UUID)를 반복 조회해 매번 캐시를 통과(Penetrate)하고 DB를 직접 타격하는 현상이며, 이를 앞단에서 비트 배열과 다중 해시로 차단하는 확률적 자료구조가 Bloom Filter입니다.
- **아키텍처/실무 맥락:** 존재하지 않는 상품 URL을 무작위 대입하는 스크래핑 봇 공격으로부터 RDBMS 인덱스를 보호할 때 필수입니다.
- **설계·면접 포인트:** Bloom Filter는 거짓 양성(False Positive)은 있어도 거짓 음성(False Negative = 존재하는 키를 없다고 착각)이 0%이므로, "없음"으로 판정되면 DB 조회 없이 즉시 404를 반환할 수 있습니다.

### Redis Cluster Hash Slots (16,384 슬롯) & Hash Tag
- **정의:** Redis Cluster가 데이터를 16,384개의 고정 해시 슬롯(`CRC16(key) % 16384`)으로 분할하고, 키 이름의 중괄호 `{...}` 부분만 해싱하는 Hash Tag로 연관 키들을 동일 슬롯/노드에 강제 배치하는 메커니즘입니다.
- **아키텍처/실무 맥락:** Gossip Heartbeat 패킷의 슬롯 비트맵 크기를 `2 KB`로 작게 유지해 클러스터 통신 부하를 줄이면서, `{user123}:tokens` 같은 다중 키 Lua/트랜잭션 실행을 지원합니다.
- **설계·면접 포인트:** 과도한 단일 Hash Tag(예: `{global}:...`)를 남용하면 모든 키가 단 1개 슬롯·1개 샤드에 몰려 Redis Cluster의 수평 분산 효과가 사라집니다.

### Redis Big Key & Eviction Policy (`allkeys-lru` vs `noeviction`)
- **정의:** Big Key는 수 MB 이상의 문자열이나 수백만 원소를 담은 단일 Hash/List를 뜻하며, Eviction Policy는 메모리 상한 도달 시 키를 축출하는 정책입니다.
- **아키텍처/실무 맥락:** 싱글 스레드 명령 엔진인 Redis에서 Big Key를 `DEL`로 지우면 수백 ms 멈추므로 비동기 **`UNLINK`**를 써야 하고, `KEYS *` 대신 커서 기반 `SCAN`을 써야 합니다.
- **설계·면접 포인트:** 순수 캐시 인스턴스는 `allkeys-lru`/`allkeys-lfu`를 쓰지만, 분산 락·세션·Rate Limiter 상태가 들어가는 Redis는 반드시 분리해 **`noeviction`**으로 설정해야 락 키가 조용히 증발하는 사고를 막습니다.

### TLS 1.3 0-RTT & Keep-Alive Timeout Race
- **정의:** TLS 1.3의 0-RTT는 재연결 시 핸드셰이크 대기 없이 첫 패킷에 HTTP 데이터를 실어 보내는 최적화이며, Keep-Alive Timeout Race는 백엔드 앱 유휴 타임아웃이 앞단 LB보다 짧아 소켓 종료 찰나에 `502 Bad Gateway`가 터지는 현상입니다.
- **아키텍처/실무 맥락:** 0-RTT 데이터는 네트워크 중간에서 재전송(Replay Attack)될 수 있으므로 `GET` 같은 멱등 읽기 전용 요청에만 허용하고 `POST` 결제에는 꺼야 합니다.
- **설계·면접 포인트:** 백엔드 앱(Node.js/Nginx/Tomcat)의 `keepAliveTimeout`은 항상 앞단 L7 로드밸런서보다 길게(예: ALB 60s → App 70s) 잡아야 합니다.

### HTTP/2 Multiplexing & HTTP/3 (QUIC)
- **정의:** HTTP/2는 단일 TCP 연결 위에서 여러 스트림을 병렬 전송(Multiplexing)하지만 TCP 패킷 1개 유실 시 전체 스트림이 멈추는 TCP Head-of-Line Blocking이 존재하며, HTTP/3(QUIC)는 UDP 기반 독립 스트림 전송과 0/1-RTT 연결 수립으로 이를 해결한 프로토콜입니다.
- **아키텍처/실무 맥락:** 패킷 손실률이 높은 모바일 4G/5G 환경이나 대륙 간 원거리 CDN 엣지 전송에서 HTTP/3(QUIC)가 Tail Latency를 크게 낮춥니다.
- **설계·면접 포인트:** HTTP/2 멀티플렉싱은 L4 로드밸런서 뒤에서 백엔드 파드 연결 쏠림을 유발하므로 반드시 L7 분산이나 Client-side LB가 필요합니다.

### Ephemeral Port Exhaustion & `TIME_WAIT`
- **정의:** 프록시나 NAT 게이트웨이가 동일한 목적지 `IP:Port`로 매 요청마다 새로운 TCP 연결을 열면, OS의 임시 소스 포트(약 28K~60K개)가 `TIME_WAIT` 상태 소켓으로 고갈되어 `EADDRNOTAVAIL` 연결 오류가 발생하는 장애입니다.
- **아키텍처/실무 맥락:** 고부하 L7 API 게이트웨이나 마이크로서비스 간 HTTP 호출에서 커넥션 풀(Keep-Alive)을 끄고 매번 새 연결을 맺을 때 가장 먼저 터집니다.
- **설계·면접 포인트:** 업스트림 커넥션 풀링 재사용을 기본으로 하고, 극한 트래픽에서는 멀티 백엔드 VIP 또는 `SO_REUSEPORT`를 병행합니다.

### Stale-While-Revalidate (SWR)
- **정의:** HTTP `Cache-Control` 지시자 중 하나로, 캐시 TTL이 만료된 직후 일정 유예 시간 동안은 오래된 캐시 응답을 0ms로 즉시 반환하면서 백그라운드에서 비동기로 Origin 최신 데이터를 갱신하는 기법입니다.
- **아키텍처/실무 맥락:** CDN 엣지나 로컬 인메모리 캐시에서 캐시 만료 시 사용자가 Origin 왕복 지연을 체감하지 않도록 보호하고 Cache Stampede를 완화합니다.
- **설계·면접 포인트:** 금융 잔액이나 재고 수량처럼 즉각 최신성이 필수인 데이터에는 SWR을 쓰지 말고 정적/준동적 목록·기사 콘텐츠에만 적용해야 합니다.

### Content-Encoding (Brotli vs. Gzip)
- **정의:** HTTP 텍스트 응답(HTML, JSON, JS, CSS)을 전송 전 압축해 대역폭과 전송 지연을 줄이는 기법으로, Gzip은 범용 저CPU 압축이고 Brotli는 정적 에셋에서 Gzip 대비 15~25% 더 높은 압축률을 제공하는 최신 알고리즘입니다.
- **아키텍처/실무 맥락:** 정적 JS/CSS 번들은 빌드 타임에 최고 레벨 Brotli로 사전 압축해 CDN에 올리고, 동적 JSON API는 CPU 부하를 낮추기 위해 낮은 압축 레벨(Gzip/Brotli Lv4)을 씁니다.
- **설계·면접 포인트:** 이미 압축된 JPEG/PNG/MP4 미디어 바이너리를 다시 Gzip/Brotli로 압축하면 CPU만 낭비되고 파일이 오히려 커질 수 있습니다.

---

## 2. 분산 데이터 · 복제 · 샤딩 · 합의 (Domain 2)

### CAP Theorem (CAP 정리)
- **정의:** 분산 데이터 저장소는 네트워크 분할(Partition) 발생 시 선형 일관성(Consistency)과 가용성(Availability) 중 최대 하나만 선택할 수 있다는 에릭 브루어의 정리입니다.
- **아키텍처/실무 맥락:** 물리 네트워크 단절과 패킷 드롭은 언제든 발생하므로 분산 시스템에서 P(분할 내성)는 포기할 수 없으며, 실제 선택은 분할 시 CP(쓰기 거절) vs AP(스테일 허용)로 귀결됩니다.
- **설계·면접 포인트:** "클라우드 단일 VPC는 안정적이므로 CA 시스템을 쓸 수 있다"는 설명은 분산 환경의 물리적 결함 가능성을 무시한 대표적 오답입니다.

### PACELC Theorem (PACELC 정리)
- **정의:** 네트워크 분할(P) 시 A 또는 C를 선택할 뿐 아니라, 분할이 없는 평상시(Else)에도 복제 동기화로 인한 응답 지연(Latency)과 일관성(Consistency) 사이의 트레이드오프를 명시한 확장 모델입니다.
- **아키텍처/실무 맥락:** Spanner·CockroachDB는 `PC/EC`, DynamoDB(기본)·Cassandra는 `PA/EL`, MongoDB 정족수 설정은 `PA/EC`로 분류됩니다.
- **설계·면접 포인트:** 서울과 미국 서부 간 광속 RTT(~130ms) 때문에 평상시에도 전 세계 강한 일관성(EC)과 초저지연(EL)을 동시에 얻을 수는 없음을 정량적으로 설명할 수 있어야 합니다.

### Linearizability (선형 일관성) vs. Causal Consistency (인과 일관성)
- **정의:** Linearizability는 모든 연산이 단일 복사본 위에서 실시간 전역 순서대로 실행된 것처럼 보이게 하는 최강 일관성이며, Causal Consistency는 원인과 결과 관계가 있는 연산의 순서만 모든 노드에 보존하는 모델입니다.
- **아키텍처/실무 맥락:** 분산 락·유일성 제약·잔고 차감에는 Linearizability가 필요하지만, SNS 게시글-댓글 순서 보전이나 채팅 스레드에는 오버헤드가 훨씬 적은 Causal Consistency가 이상적입니다.
- **설계·면접 포인트:** 모든 API에 Linearizability를 강제하면 매 읽기마다 리더 확인이나 정족수 왕복이 발생해 처리량과 가용성이 급격히 저하됩니다.

### Read-Your-Writes & Monotonic Reads (세션 일관성)
- **정의:** Read-Your-Writes는 사용자가 방금 쓴 데이터를 본인의 후속 읽기에서 즉시 볼 수 있도록 보장하는 모델이며, Monotonic Reads는 한 번 최신 데이터를 본 사용자가 이후 다른 복제본에서 더 과거 시점의 데이터로 역행하지 않도록 보장합니다.
- **아키텍처/실무 맥락:** 비동기 Read Replica 지연 때문에 사용자가 글 작성 직후 새로고침했을 때 빈 화면을 보고 중복 제출하는 버그를 막기 위해, 작성 후 N초간 본인 요청만 Primary로 보내거나 LSN을 비교합니다.
- **설계·면접 포인트:** 타인의 조회 트래픽까지 모두 Primary로 보내면 Read Replica 확장 효과가 사라지므로 반드시 본인 세션 또는 LSN 임계 조건으로 범위를 한정해야 합니다.

### CRDT (Conflict-Free Replicated Data Types)
- **정의:** 교환·결합·멱등 법칙을 만족하는 수학적 자료구조(G-Counter, PN-Counter, OR-Set, LWW-Register)를 통해, 중앙 락이나 조정 없이 다중 마스터 동시 수정 결과를 모든 복제본에서 동일 상태로 자동 수렴시키는 데이터 타입입니다.
- **아키텍처/실무 맥락:** Figma·Notion 스타일의 실시간 공동 편집, 오프라인 우선 모바일 앱, 글로벌 분산 좋아요/장바구니 동기화에 널리 활용됩니다.
- **설계·면접 포인트:** `잔고 >= 0`이나 `재고 >= 0`처럼 여러 노드에 걸친 상호 배타적 전역 불변식(Invariant)을 지켜야 하는 금융 출금에는 CRDT를 사용하면 이중 인출이 발생합니다.

### Semi-Synchronous Replication (반동기 복제)
- **정의:** Primary 노드가 로컬 WAL 디스크 커밋 후 최소 1개 이상의 Standby(Follower) 노드로부터 WAL 수신 확인(ACK)을 받은 시점에 클라이언트에 성공을 반환하고, 나머지 복제본은 비동기로 전송하는 복제 방식입니다.
- **아키텍처/실무 맥락:** 순수 비동기 복제의 리더 급사 시 최근 데이터 유실(RPO > 0) 위험과 전체 동기 복제의 느린 노드 1개 때문에 전체가 멈추는 가용성 저하를 절충한 프로덕션 RDBMS 표준입니다.
- **설계·면접 포인트:** 동기 팔로워가 모두 장애 났을 때 무한 대기(일관성 우선)할지 일정 시간 후 비동기로 자동 강등(가용성 우선)할지 타임아웃 정책을 사전 합의해야 합니다.

### Multi-Leader (Active-Active) Replication & Write Conflict
- **정의:** 여러 리전/데이터센터에 각각 쓰기를 수락하는 리더를 두어 로컬 쓰기 지연을 줄이되, 리전 간 비동기 복제 중 발생하는 동일 레코드 동시 수정 충돌(Write Conflict)을 해결해야 하는 토폴로지입니다.
- **아키텍처/실무 맥락:** 글로벌 협업 SaaS나 지역 단절 시에도 각 지역 쓰기 가용성을 유지해야 하는 캘린더·문서 앱에 적합합니다.
- **설계·면접 포인트:** Auto-increment PK 충돌을 피하기 위해 Snowflake/UUID를 쓰고, 충돌 해결 시 Clock Skew에 취약한 LWW 대신 사용자 홈 리전 어피니티나 도메인 병합 로직을 결합해야 합니다.

### Quorum (`R + W > N`) & Sloppy Quorum
- **정의:** $N$개 복제본 중 최소 $W$개에 쓰기 성공하고 읽기 시 $R$개에 질의해 $R + W > N$을 만족시키면 읽은 집합과 쓴 집합이 최소 1개 이상 겹쳐 최신 버전을 판별하는 Leaderless 정족수 기법입니다.
- **아키텍처/실무 맥락:** Cassandra와 DynamoDB 스타일 분산 저장소에서 $N=3, W=2, R=2$로 설정해 1대 장애를 허용하면서도 최신 버전 읽기를 수행합니다.
- **설계·면접 포인트:** 네트워크 단절로 정족수를 못 채울 때 임시 대체 노드에 기록하는 Sloppy Quorum(Hinted Handoff)이 발동하면 $R + W > N$ 교집합 불변식이 깨져 일시적으로 스테일 읽기가 발생할 수 있습니다.

### Read Repair & Anti-Entropy Merkle Tree
- **정의:** Read Repair는 읽기 시 $R$개 노드 간 버전 불일치를 발견하면 최신 버전을 구버전 노드에 비동기 푸시하는 기법이고, Merkle Tree는 백그라운드에서 키 범위 해시 트리를 비교해 누락된 콜드 데이터만 최소 대역폭으로 복구하는 Anti-Entropy 기법입니다.
- **아키텍처/실무 맥락:** 거의 조회되지 않는 콜드 데이터는 Read Repair가 실행되지 않으므로 장기 장애 후 복구된 노드를 완전히 동기화하려면 반드시 Merkle Tree 대조가 병행되어야 합니다.
- **설계·면접 포인트:** Merkle Tree의 루트 해시가 일치하면 두 노드 간 수억 개 데이터가 100% 동일함을 $O(1)$ 비교로 확인하고, 다를 때만 불일치 브랜치를 내려가며 최소 범위만 전송합니다.

### Hash Sharding vs. Range Sharding & Hot Spot
- **정의:** Hash Sharding은 샤드 키의 해시값으로 파티션을 나누어 쓰기를 균등 분산하는 방식이고, Range Sharding은 키 범위(날짜, 알파벳, ID 구간)로 연속 분할해 범위 스캔에 최적화된 방식입니다.
- **아키텍처/실무 맥락:** 범위 쿼리(`BETWEEN`)가 잦은 시계열 로그는 Range Sharding이 유리하지만, 단조 증가 타임스탬프를 그대로 샤드 키로 쓰면 모든 신규 쓰기가 마지막 1개 샤드에 몰리는 Write Hot Spot이 터집니다.
- **설계·면접 포인트:** Hash Sharding에서 범위 조회나 `ORDER BY`를 날리면 모든 샤드에 **Scatter-Gather** 질의가 나가므로, 샤드 키 설계 시 핵심 액세스 패턴을 먼저 확인해야 합니다.

### Key Salting (Compound Shard Key)
- **정의:** 소수 유명인이나 대형 테넌트 키(Hot Key)에 트래픽이 몰려 단일 샤드만 포화되는 Data Skew를 해소하기 위해, 키 뒤에 무작위 또는 해시 접미사(`celeb_1#00..#09`)를 붙여 쓰기를 K개 샤드로 강제 분산하는 기법입니다.
- **아키텍처/실무 맥락:** 파레토 법칙이 작동하는 대규모 SNS, 멀티테넌트 SaaS, IoT 단일 대형 고객사 파티션 쏠림 방어에 사용됩니다.
- **설계·면접 포인트:** 모든 키에 Salting을 적용하면 일반 키 조회까지 K배의 읽기 증폭이 발생하므로, Hot Key 화이트리스트에만 선별적으로 적용하고 읽기 시 K개 버킷을 병렬 병합해야 합니다.

### Logical Virtual Shards (무중단 온라인 리샤딩)
- **정의:** 물리 DB 대수 대신 처음부터 1,024~4,096개의 고정된 논리적 가상 샤드(Virtual Buckets/Tablets)를 두고, 스케일 아웃 시 백필(Backfill) + CDC 동기화 후 메타데이터 매핑만 원자적으로 전환하는 무중단 리샤딩 전략입니다.
- **아키텍처/실무 맥락:** `id % num_nodes` 모듈로 샤딩이 노드 증설 시 전체 데이터를 이동해야 하는 재앙을 피하기 위해 Vitess, DynamoDB, Spanner 등이 채택한 표준입니다.
- **설계·면접 포인트:** 컷오버 전환 직전 Shadow Read 대조 검증을 거치고 짧은 쓰기 펜싱 후 라우팅을 스위칭하면 서비스 다운타임 없이 테라바이트급 DB를 확장할 수 있습니다.

### B-Tree vs. LSM-Tree (Log-Structured Merge-Tree)
- **정의:** B-Tree는 디스크 고정 크기 페이지(4~16KB)를 Random I/O로 인플레이스 갱신하는 읽기/범위 스캔 최적화 엔진이고, LSM-Tree는 MemTable + 순차 WAL 기록 후 불변 SSTable을 백그라운드 Compaction으로 병합하는 쓰기 최적화 엔진입니다.
- **아키텍처/실무 맥락:** MySQL InnoDB/PostgreSQL은 예측 가능한 OLTP 읽기 지연을 위해 B-Tree를, RocksDB/Cassandra/ScyllaDB는 초당 수십만 건의 고집적 쓰기를 위해 LSM-Tree를 사용합니다.
- **설계·면접 포인트:** LSM-Tree는 여러 SSTable을 뒤지는 읽기 증폭을 Bloom Filter로 줄이지만, 대규모 백그라운드 Compaction Storm 시 디스크 I/O 포화로 읽기 p99 지연이 급증할 수 있습니다.

### Snapshot Isolation vs. Serializable (Write Skew)
- **정의:** Snapshot Isolation(MVCC)은 트랜잭션 시작 시점의 일관된 스냅샷을 읽어 읽기-쓰기 블로킹을 없애지만, 서로 다른 행을 수정해 전역 불변식을 깨는 **Write Skew(쓰기 편향)**가 가능하며, Serializable(SSI/2PL)은 이를 완전히 차단합니다.
- **아키텍처/실무 맥락:** "최소 1명의 당직 의사 유지"나 "동일 계좌 그룹 총 출금 한도"처럼 다중 행에 걸친 비즈니스 불변식은 Snapshot Isolation만으로 방어되지 않습니다.
- **설계·면접 포인트:** Write Skew를 막으려면 격리 수준을 `SERIALIZABLE`로 올리고 `40001` Serialization Failure 재시도 루프를 구현하거나, 상위 부모 행에 `SELECT ... FOR UPDATE` 락을 걸어야 합니다.

### TrueTime (GPS + 원자시계) vs. Hybrid Logical Clock (HLC)
- **정의:** TrueTime은 Google Spanner가 전용 GPS/원자시계로 시계 불확실성 반경 $\epsilon$을 7ms 미만으로 묶고 `Commit Wait`($2\epsilon$)를 대기해 외부 일관성을 달성하는 기술이며, HLC는 일반 클라우드 VM에서 물리 시간과 논리 카운터를 결합해 인과 순서를 지키는 소프트웨어 시계입니다.
- **아키텍처/실무 맥락:** 일반 NTP 서버 간 Clock Skew(수십~수백 ms) 환경에서 단순 타임스탬프 기반 Last-Write-Wins를 쓰면 더 늦은 쓰기가 조용히 덮어써지는 데이터 유실이 발생합니다.
- **설계·면접 포인트:** CockroachDB는 HLC를 쓰되 노드 간 시계 오차가 임계치(예: 500ms)를 넘으면 정합성 보호를 위해 해당 노드를 스스로 종료(Self-Shutdown)시킵니다.

### PgBouncer Transaction Pooling & Connection Multiplexing
- **정의:** DB 연결당 OS 프로세스를 생성하는 PostgreSQL의 부하를 줄이기 위해, 클라이언트의 단일 트랜잭션(`BEGIN..COMMIT`) 실행 동안만 백엔드 DB 커넥션을 대여하고 커밋 즉시 반납해 수만 개 앱 연결을 수십 개 DB 연결로 다중화하는 프록시 모드입니다.
- **아키텍처/실무 맥락:** 서버리스(Lambda)나 오토스케일링 파드가 폭증할 때 DB `max_connections` 고갈과 컨텍스트 스위칭 붕괴를 막는 필수 계층입니다.
- **설계·면접 포인트:** Transaction Pooling에서는 세션이 공유되므로 `SET` 세션 변수, `LISTEN/NOTIFY`, Advisory Lock, 구버전 프로토콜의 Prepared Statement 사용 시 세션 상태 오염 및 오류가 발생합니다.

### Raft Consensus Algorithm (래프트 합의 알고리즘)
- **정의:** 홀수($2F+1$) 노드 클러스터에서 임기(Term)와 랜덤 Election Timeout으로 과반수 투표 리더를 선출하고, 과반수($F+1$) 팔로워의 로그 디스크 복제가 확인된 엔트리만 커밋(Commit)해 강한 일관성을 보장하는 합의 알고리즘입니다.
- **아키텍처/실무 맥락:** Kubernetes의 상태 저장소인 `etcd`, Consul, CockroachDB/TiKV의 메타데이터 및 파티션 합의 엔진으로 널리 쓰입니다.
- **설계·면접 포인트:** 네트워크 분할 시 소수 파티션에 고립된 구 리더가 로컬 메모리만 읽고 응답하면 Stale Read가 나므로, 읽기 시에도 과반수 확인(ReadIndex) 또는 Lease를 거쳐야 합니다.

### Fencing Token & GC Stop-the-World
- **정의:** 분산 락 획득 시 락 서비스가 단조 증가하는 정수 토큰(예: 33, 34)을 함께 발급하고, 최종 공유 스토리지가 자신이 본 최대 토큰보다 작은 토큰을 가진 늦은 쓰기를 거부하도록 강제하는 안전 메커니즘입니다.
- **아키텍처/실무 맥락:** 클라이언트가 JVM GC Pause로 15초간 멈춘 사이 락 TTL이 만료되어 다른 클라이언트가 락을 가져간 뒤, 깨어난 구 클라이언트가 최신 데이터를 덮어쓰는 좀비 쓰기 사고를 차단합니다.
- **설계·면접 포인트:** 분산 락(Redlock 등)만으로는 타이밍 문제를 완결할 수 없으며, 데이터 무결성을 위해서는 반드시 DB/스토리지 계층의 토큰 검증이 결합되어야 합니다.

### Split-Brain (스플릿 브레인) & STONITH
- **정의:** 네트워크 단절로 클러스터가 둘로 쪼개져 양쪽 파티션 모두 상대가 죽었다고 오판해 스스로 Primary로 승격함으로써 데이터가 양쪽에서 분기되는 장애이며, STONITH(Shoot The Other Node In The Head)는 정족수를 잃은 노드를 강제 격리·종료하는 펜싱 기법입니다.
- **아키텍처/실무 맥락:** 2대 DB 클러스터에 제3의 Witness(Tie-breaker) 없이 자동 페일오버를 켜두면 네트워크 단절 시 100% Split-Brain이 발생합니다.
- **설계·면접 포인트:** 반드시 홀수 정족수(Witness 포함)와 스토리지/네트워크 레벨 펜싱을 결합해야 장애 복구 중 데이터 분기를 원천 차단할 수 있습니다.

### ZooKeeper Ephemeral Sequential Node & Herd Effect
- **정의:** 클라이언트 세션이 유지되는 동안만 존재하며 순차 번호가 붙는 ZooKeeper 임시 노드를 이용해 분산 리더 선출을 구현할 때, 모든 대기 노드가 루트 대신 바로 앞 순번(`n-1`) 노드만 감시(Watch)해 리더 교체 시 수천 대가 동시에 몰리는 Herd Effect를 피하는 패턴입니다.
- **아키텍처/실무 맥락:** Kafka 구버전 컨트롤러 선출, 분산 배치 스케줄러 액티브 워커 선출, 클러스터 멤버십 관리에 사용됩니다.
- **설계·면접 포인트:** 수천 개 대기 노드가 전부 0번 리더 노드 하나만 Watch하면 리더 장애 순간 수천 개의 Watch 알림과 재조회 폭풍이 ZooKeeper 클러스터를 마비시킵니다.

### Vector Clock & Version Vector (벡터 시계)
- **정의:** 분산 노드 각각이 자신의 논리 카운터를 벡터(`[N1:2, N2:1]`)로 유지해, 두 이벤트 간 인과적 선후 관계(`A → B`)뿐 아니라 어느 쪽도 지배하지 못하는 동시 수정 충돌(`A || B`)까지 100% 판별하는 논리 시계입니다.
- **아키텍처/실무 맥락:** Leaderless 저장소(Dynamo, Riak)에서 동시에 발생한 쓰기 충돌(Sibling 버전)을 탐지해 잃어버리지 않고 애플리케이션으로 전달할 때 사용합니다.
- **설계·면접 포인트:** 클라이언트가 계속 늘어나 벡터 크기가 커지는 것을 막기 위해 서버 노드 ID 기준으로 축약하는 Version Vector와 오래된 엔트리 가지치기(Pruning)를 씁니다.

### Hinted Handoff (힌티드 핸드오프)
- **정의:** Leaderless 클러스터에서 일시 장애가 난 대상 노드 대신 정상적인 인접 노드가 쓰기 요청과 목적지 메타데이터(Hint)를 임시 보관했다가, 대상 노드가 복구되는 즉시 밀린 데이터를 전달해 가용성을 높이는 기법입니다.
- **아키텍처/실무 맥락:** Cassandra/DynamoDB에서 네트워크 순단 중에도 높은 쓰기 성공률(Always-Writable)을 유지하기 위해 활용됩니다.
- **설계·면접 포인트:** Hinted Handoff가 개입된 Sloppy Quorum 상태에서는 $R + W > N$ 교집합이 잠시 깨질 수 있으므로, 복구 전까지 강일관성 읽기가 보장되지 않습니다.

### Write Amplification & Read Amplification (RUM Conjecture)
- **정의:** Write Amplification(WA)은 논리적 1KB 쓰기를 위해 디스크에 실제 기록되는 물리 바이트 배수이고, Read Amplification(RA)은 1건 조회를 위해 읽어야 하는 페이지/파일 횟수입니다.
- **아키텍처/실무 맥락:** B-Tree는 보조 인덱스가 많고 랜덤 페이지 갱신 시 WA가 높고 RA가 낮으며, LSM-Tree는 순차 WAL로 초기 WA가 낮지만 SSTable 조회 시 RA를 줄이기 위해 Bloom Filter와 Compaction(추가 WA)을 절충합니다.
- **설계·면접 포인트:** 읽기(Read), 쓰기(Update), 공간(Memory/Space) 오버헤드 세 가지를 동시에 최소화할 수 없다는 RUM Conjecture를 바탕으로 워크로드에 맞는 스토리지 엔진을 선택해야 합니다.

### Multi-Paxos vs. Raft
- **정의:** 두 프로토콜 모두 과반수 정족수 기반 상태 머신 복제(SMR) 합의 알고리즘이지만, Multi-Paxos가 비순차 슬롯 합의와 느슨한 리더 규칙으로 구현 복잡도가 높은 반면 Raft는 순차 로그 커밋과 엄격한 리더 선출 제약으로 이해·구현 용이성을 극대화한 모델입니다.
- **아키텍처/실무 맥락:** Chubby/Spanner가 Paxos 계열을, etcd/Consul/CockroachDB가 Raft 계열을 핵심 합의 엔진으로 채택했습니다.
- **설계·면접 포인트:** 이론적 내결함성 한계($2F+1$ 노드에서 $F$대 장애 허용)와 네트워크 메시지 비용은 두 알고리즘이 본질적으로 동일합니다.

---

## 3. 비동기 메시징 · 복원력 · MSA (Domain 3)

### Dual-Write Anti-Pattern (이중 쓰기 안티패턴)
- **정의:** 하나의 서비스 코드 안에서 로컬 DB 커밋을 실행한 직후 메시지 브로커(`kafka.send()`)나 캐시 갱신을 별도 네트워크 호출로 순차 실행해, 중간 크래시나 네트워크 타임아웃 시 두 저장소의 상태가 영구 불일치하게 되는 안티패턴입니다.
- **아키텍처/실무 맥락:** 주문 DB에는 저장됐는데 `OrderCreated` 이벤트가 유실되어 결제가 안 되거나, 반대로 Kafka만 발행되고 DB가 롤백되어 유령 결제가 진행되는 사고의 주범입니다.
- **설계·면접 포인트:** 마이크로서비스 간 분산 트랜잭션(2PC) 없이 이를 해결하는 표준 아키텍처는 **Transactional Outbox Pattern + CDC**입니다.

### Transactional Outbox Pattern & Debezium CDC
- **정의:** 비즈니스 데이터 변경과 발행할 이벤트를 동일한 로컬 ACID DB 트랜잭션 내 `outbox_events` 테이블에 함께 커밋하고, Debezium 같은 CDC 커넥터가 DB 트랜잭션 로그(WAL/Binlog)를 테일링해 Kafka로 안정적으로 스트리밍하는 패턴입니다.
- **아키텍처/실무 맥락:** Polling Publisher 방식이 초당 수만 건에서 DB 인덱스 IOPS 부하를 유발하는 반면, 로그 기반 CDC는 앱 DB 쿼리 부하 없이 밀리초 단위 지연과 커밋 순서를 보장합니다.
- **설계·면접 포인트:** Outbox 테이블은 릴레이 후 `DELETE`가 누적되면 PostgreSQL MVCC Dead Tuple(Bloat)이 쌓이므로 일별 파티셔닝 후 `DROP PARTITION`으로 정리하는 것이 정석입니다.

### At-Least-Once vs. Exactly-Once Semantics (EOS)
- **정의:** At-Least-Once는 메시지 유실 없이 최소 1회 이상 전달하되 중복 가능성을 허용하는 보장이고, EOS는 정확히 1회만 처리된 것과 동일한 결과를 내는 보장입니다.
- **아키텍처/실무 맥락:** Kafka의 내장 EOS는 Kafka-to-Kafka 스트림 파이프라인 내부에서만 유효하며, 외부 RDBMS나 외부 결제 HTTP API 호출까지 포함하면 네트워크 타임아웃 때문에 브로커 혼자 EOS를 보장할 수 없습니다.
- **설계·면접 포인트:** 분산 시스템 종단 간 실질적 EOS는 항상 **`At-Least-Once 전달 + 소비자의 멱등성 처리(processed_events 유니크 체크)`** 조합으로 달성합니다.

### Dead Letter Queue (DLQ) & Poison Pill
- **정의:** 역직렬화 오류나 영구 비즈니스 결함으로 반복 실패하는 독성 메시지(Poison Pill)가 전체 파티션 소비를 막는 Head-of-Line Blocking을 피하기 위해, 제한 횟수 재시도 후 별도 격리 큐(DLQ)로 빼내고 메인 오프셋을 전진시키는 패턴입니다.
- **아키텍처/실무 맥락:** 단 1건의 손상된 JSON 메시지 때문에 수백만 건의 정상 주문 처리가 수 시간 멈추는 사고를 방지합니다.
- **설계·면접 포인트:** DLQ를 만들기만 하고 모니터링 알람과 수정 후 재주입(Replay) 파이프라인을 두지 않으면 조용한 데이터 유실(Silent Drop)로 이어집니다.

### Kafka CooperativeStickyAssignor & Static Membership
- **정의:** 컨슈머 그룹 리밸런싱 시 전체 파티션을 일괄 중단(Stop-the-World)하는 Eager 방식 대신 이동이 필요한 일부 파티션만 점진적으로 회수·이관하는 할당 전략(`CooperativeStickyAssignor`)과, 파드 재시작 시 리밸런싱을 건너뛰게 하는 정적 ID(`group.instance.id`) 설정입니다.
- **아키텍처/실무 맥락:** 수백 개 파티션을 가진 대규모 컨슈머 그룹의 롤링 배포 중에 전체 파이프라인이 멈추고 컨슈머 랙이 폭증하는 Rebalance Storm을 차단합니다.
- **설계·면접 포인트:** 파티션 키 설계 시 단일 대형 고객사(`tenant_id`)에 트래픽 80%가 몰리면 Hot Partition이 되므로 `(tenant_id, entity_id)` 복합 키로 병렬성을 확보해야 합니다.

### Saga Choreography vs. Saga Orchestration
- **정의:** Choreography는 중앙 조율자 없이 각 서비스가 이벤트를 발행·구독해 연쇄 트랜잭션과 역순 보상을 수행하는 방식이고, Orchestration은 Temporal/Step Functions 같은 중앙 조율자가 상태 머신으로 단계별 실행과 보상을 지휘하는 방식입니다.
- **아키텍처/실무 맥락:** 참여 서비스가 2~4개로 적을 때는 Choreography가 단순하지만, 5개 이상 다단계·분기·타임아웃이 얽힌 결제/예약 흐름에서는 Orchestration이 가시성과 순환 의존 방지에 압도적으로 유리합니다.
- **설계·면접 포인트:** Saga는 ACID의 격리성(Isolation)이 없으므로 `PENDING` 상태인 **Semantic Lock**, 가감 연산 기반 **Commutative Updates**, 성패 분기점인 **Pivot Transaction** 설계로 동시성 이상을 막아야 합니다.

### 2PC (Two-Phase Commit) vs. Saga
- **정의:** 2PC는 Prepare와 Commit 두 단계 동안 모든 참여 DB가 코디네이터 응답을 기다리며 리소스 락을 점유하는 강한 원자성 프로토콜이고, Saga는 각 서비스가 로컬 커밋을 즉시 끝내고 실패 시 비즈니스 보상 트랜잭션으로 되돌리는 비블로킹 최종 일관성 패턴입니다.
- **아키텍처/실무 맥락:** 코디네이터 장애 시 모든 DB가 무한 블로킹되고 외부 REST API와 결합할 수 없는 2PC는 고가용성 클라우드 MSA에서 지양됩니다.
- **설계·면접 포인트:** 단일 분산 SQL DB(Spanner/CockroachDB) 내부 샤드 간 트랜잭션은 2PC+Raft로 안전하게 처리하지만, 독립 MSA 서비스 간 경계에는 Saga를 적용합니다.

### Idempotency Key (멱등성 키 상태 머신)
- **정의:** 클라이언트가 생성한 고유 UUID(`Idempotency-Key`)와 요청 페이로드 해시를 서버가 원자적으로 저장해, 네트워크 타임아웃 재시도나 더블 클릭 시에도 부수효과(결제/출금)를 정확히 1회만 실행하고 저장된 최초 응답을 재반환하는 API 설계 패턴입니다.
- **아키텍처/실무 맥락:** Stripe 등 현대 결제·주문 POST API의 필수 표준으로, `IN_PROGRESS`(동시 중복 시 `409 Conflict`), `COMPLETED`(응답 재생), 페이로드 해시 불일치(`422`) 상태 머신으로 구현합니다.
- **설계·면접 포인트:** 외부 PG사 HTTP 호출을 DB 트랜잭션 안에 두면 커넥션 풀이 고갈되므로, `IN_PROGRESS` 커밋 → PG 호출 → `COMPLETED` 커밋으로 트랜잭션을 분리하고 레코드 TTL을 설정해야 합니다.

### Circuit Breaker (서킷 브레이커)
- **정의:** 다운스트림 호출의 5xx 실패율·느린 호출 비율이 임계치를 넘으면 회로를 `OPEN` 상태로 전환해 타임아웃 대기 없이 즉시 실패(Fail-Fast) 또는 폴백을 반환하고, 냉각 시간 후 `HALF-OPEN` 상태에서 소수 시험 트래픽으로 복구 여부를 검증하는 패턴입니다.
- **아키텍처/실무 맥락:** 느려진 외부 API 1개 때문에 업스트림 API 게이트웨이의 모든 스레드와 커넥션이 묶여 전체 서비스가 다운되는 연쇄 장애를 차단합니다.
- **설계·면접 포인트:** `400/404` 같은 클라이언트 입력 오류를 서킷 실패율에 포함하면 잘못된 요청 100번으로 정상 서비스 서킷을 닫아버리는 자가 DoS 버그가 발생합니다.

### Bulkhead Pattern (격벽 패턴)
- **정의:** 선박의 방수 격벽처럼 서비스 내부의 스레드 풀, HTTP 커넥션 풀, DB 커넥션 풀, 세마포어를 기능·우선순위별로 격리해, 비핵심 기능의 지연이나 장애가 핵심 기능(결제·로그인)의 자원을 고갈시키지 못하게 차단하는 패턴입니다.
- **아키텍처/실무 맥락:** BFF 게이트웨이에서 추천·리포트 API가 DB/네트워크 지연을 겪더라도 결제 API용 전용 커넥션 풀은 100% 여유를 유지해 매출 경로를 보호합니다.
- **설계·면접 포인트:** Circuit Breaker가 시간 축의 차단기라면 Bulkhead는 공간(자원 풀) 축의 격리 벽으로, 두 패턴을 함께 배치해야 방어가 완결됩니다.

### Exponential Backoff + Full Jitter & Retry Amplification
- **정의:** 재시도 대기 시간을 지수적으로 늘리되 `random(0, min(cap, base * 2^attempt))` 무작위 지터를 섞어 동시 실패 클라이언트의 재시도 파형을 시간축에 고르게 분산시키는 기법입니다.
- **아키텍처/실무 맥락:** DB 페일오버나 서버 재시작 직후 수만 개 클라이언트가 동시에 재접속해 복구 중인 서버를 다시 쓰러뜨리는 Thundering Herd(Retry Storm)를 방지합니다.
- **설계·면접 포인트:** 4홉 MSA 체인에서 모든 계층이 각각 3회 재시도하면 하단 DB 부하가 $3^4 = 81\text{배}$로 폭증하는 **Retry Amplification**이 터지므로 재시도는 단 1개 계층 + **Retry Budget(10~20%)**으로 제한해야 합니다.

### Deadline Propagation & Hedged Requests
- **정의:** Deadline Propagation은 최초 요청의 남은 시간 예산을 하위 서비스 헤더로 전파해 이미 만료된 요청의 무의미한 후속 작업을 중단하는 기법이고, Hedged Requests는 p95 지연 초과 시 다른 복제본에 보조 읽기 요청을 보내 먼저 온 응답을 채택해 p99 꼬리 지연을 낮추는 기법입니다.
- **아키텍처/실무 맥락:** 게이트웨이가 이미 클라이언트에게 `504 Timeout`을 반환한 뒤에도 하위 DB가 수초간 무거운 쿼리를 계속 도는 좀비 리소스 낭비를 제거합니다.
- **설계·면접 포인트:** Hedged Requests는 전체 부하를 5%만 늘리면서 p99를 대폭 줄여주지만, 반드시 **멱등한 읽기 전용 요청**에만 적용하고 상태 변경 쓰기에는 절대 금지해야 합니다.

### Backpressure (배압 제어) & Adaptive Load Shedding
- **정의:** Backpressure는 소비자 처리 속도보다 생산자가 빠를 때 Bounded Queue와 수요 신호로 생산 속도를 늦추는 흐름 제어이며, Adaptive Load Shedding은 Little's Law 기반 동시성·대기 시간 한계 초과 시 우선순위가 낮은 트래픽부터 즉시 `503/429`로 조기 드롭하는 부하 차단입니다.
- **아키텍처/실무 맥락:** 무제한 큐에 요청을 쌓으면 OOM 크래시나 모든 요청이 타임아웃 만료된 뒤 처리되어 유효 처리량(Goodput)이 0이 되는 **Metastable Failure**가 발생합니다.
- **설계·면접 포인트:** 과부하 시 장바구니·추천 트래픽을 먼저 Shedding하고 결제 확정 트래픽을 통과시키는 비즈니스 우선순위 기반 Load Shedding이 핵심 매출 생존의 비결입니다.

### Graceful Degradation & Availability Multiplication
- **정의:** 직렬 동기 의존성이 10개일 때 각 서비스 가용성이 99.9%면 전체 가용성이 $0.999^{10} \approx 99.0\%$로 급락하는 곱셈 법칙을 피하기 위해, 비핵심 컴포넌트 장애 시 500 에러 대신 정적 캐시나 기능 축소 화면(Fallback)으로 핵심 여정을 유지하는 설계입니다.
- **아키텍처/실무 맥락:** 개인화 ML 추천이나 리뷰 서비스가 죽어도 기본 인기 상품 캐시를 내려주어 사용자가 정상적으로 장바구니 담기와 결제를 마칠 수 있게 합니다.
- **설계·면접 포인트:** 인증·권한(ACL)·잔액 검증 같은 보안·금융 핵심 경로는 반드시 **Fail-Closed(안전 차단)**로 두고, 추천·통계만 **Fail-Open(Graceful Degradation)**으로 분리해야 합니다.

### Distributed Tracing & Tail-Based Sampling
- **정의:** 요청 진입 시 `traceparent` ID를 전파해 분산 호출 그래프를 추적하되, 수집기(OTel Collector) 버퍼에서 전체 스팬 완료 후 에러·고지연(p99) 트레이스만 100% 보존하고 정상 트래픽은 극소 비율만 저장하는 관측성 전략입니다.
- **아키텍처/실무 맥락:** 시작 시점 무작위 1% Head-Based Sampling은 0.01% 빈도의 희귀 결제 오류나 타임아웃 스파이크 트레이스의 99%를 버려 근본 원인 분석(RCA)을 불가능하게 만듭니다.
- **설계·면접 포인트:** Tail-Based Sampling을 구현하려면 동일 `trace_id`의 모든 스팬이 같은 Collector 인스턴스에 모이도록 Trace-ID 일관 해싱 라우팅과 메모리 버퍼 관리가 필수입니다.

### SLO Error Budget Burn Rate Alerting
- **정의:** 30일 가용성 목표(예: 99.9% → 월 Error Budget 43.2분) 대비 현재 에러 예산이 소진되는 배수(Burn Rate)를 단기·장기 두 개의 슬라이딩 윈도우(Multi-Window, 예: 1시간 + 5분)로 동시 감시해 진짜 장애만 호출하는 SRE 알람 기법입니다.
- **아키텍처/실무 맥락:** 고정 에러율 임계치 알람의 1분짜리 오탐(Alert Fatigue)과 0.2% 저속 지속 장애 미탐을 동시에 해결하는 Google SRE 표준입니다.
- **설계·면접 포인트:** 예컨대 Burn Rate 14.4배(1시간에 월 예산 2% 소진)는 즉시 Pager 긴급 호출, 2배는 업무시간 티켓으로 심각도를 분리해 운영 피로를 낮춥니다.

### CQRS (Command Query Responsibility Segregation)
- **정의:** 상태를 변경하는 쓰기 모델(Command → 정규화된 RDBMS)과 복잡한 조회 모델(Query → 비정규화된 Elasticsearch/Redis Read Model)을 물리적으로 분리하고 이벤트 스트림(CDC)으로 동기화하는 아키텍처 패턴입니다.
- **아키텍처/실무 맥락:** 주문 생성의 엄격한 ACID 무결성을 해치지 않으면서, 판매자 정산·검색 대시보드의 다중 조인 부하를 읽기 전용 저장소로 완전히 오프로드할 수 있습니다.
- **설계·면접 포인트:** 비동기 동기화로 인한 수백 ms의 Eventual Consistency 지연이 발생하므로, 쓰기 직후 즉각 조회가 필요한 UI에는 Read-Your-Writes 보완이 필요합니다.

### Strangler Fig Pattern (교살자 무화과 패턴)
- **정의:** 거대한 레거시 모놀리스 시스템을 한 번에 전면 재작성(Big Bang)하지 않고, 앞단 API 게이트웨이/프록시에서 기능 단위로 트래픽을 신규 마이크로서비스로 점진적 전환하며 기존 시스템을 서서히 대체하는 무중단 마이그레이션 패턴입니다.
- **아키텍처/실무 맥락:** Shadow Traffic(미러링) 검증 → 1% 카나리 → 100% 컷오버 순서로 진행하며, 전환 기간 동안 양쪽 DB 정합성을 CDC로 유지합니다.
- **설계·면접 포인트:** 수개월간 신규 기능 개발을 멈추고 빅뱅 오픈을 시도하다 프로젝트가 좌초되는 실패를 막는 엔터프라이즈 현대화의 정석입니다.

### Metastable Failure (메타안정적 장애)
- **정의:** 일시적 트래픽 스파이크나 느린 DB 쿼리가 트리거가 되어, 큐 적체 → 타임아웃 → 클라이언트 자동 재시도(Retry Storm) → 추가 부하의 악순환 피드백 루프에 갇혀 원래 부하 수준으로 돌아와도 시스템이 스스로 회복하지 못하는 장애 상태입니다.
- **아키텍처/실무 맥락:** 대규모 장애 포스트모템에서 "외부 트래픽이 정상으로 내려온 뒤에도 2시간 동안 서버가 503을 뱉으며 죽어있던" 현상의 근본 원인입니다.
- **설계·면접 포인트:** 큐 상한(Bounded Queue), Adaptive Load Shedding, Circuit Breaker, Retry Budget 및 Full Jitter가 메타안정적 루프를 끊는 핵심 방어선입니다.

### API Gateway vs. Service Mesh (North-South vs. East-West)
- **정의:** API Gateway는 외부 클라이언트에서 내부 시스템으로 진입하는 North-South 트래픽(인증, WAF, 테넌트 Rate Limit)을 담당하고, Service Mesh(Envoy Sidecar)는 내부 서비스 간 East-West 트래픽(mTLS, P2C 분산, Circuit Breaker)을 담당하는 계층 분리 모델입니다.
- **아키텍처/실무 맥락:** 모든 내부 마이크로서비스 간 호출까지 중앙 API Gateway를 경유(Hairpinning)하게 설계하면 홉 지연 증가와 중앙 SPOF 병목이 생깁니다.
- **설계·면접 포인트:** 외부 엣지 보안·요금제 정책은 API Gateway에, 내부 서비스 간 복원력·암호화는 Service Mesh에 배치해 책임을 명확히 분리합니다.

---

## 4. 실전 대규모 시스템 설계 패턴 (Domain 4)

### Twitter Snowflake ID (64-bit K-Sorted ID)
- **정의:** 64비트 정수를 `[1bit 부호 | 41bit 밀리초 타임스탬프 | 5bit DC ID | 5bit 워커 ID | 12bit 시퀀스]`로 분할해 중앙 DB 락 없이 워커당 초당 409만 개 이상의 대략적 시간순(K-Sorted) 유일 ID를 생성하는 알고리즘입니다.
- **아키텍처/실무 맥락:** 128-bit 무작위 UUID v4가 MySQL InnoDB B-Tree 기본키에서 유발하는 랜덤 Page Split과 버퍼 풀 스래싱을 없애면서 수평 분산 생성을 달성합니다.
- **설계·면접 포인트:** NTP 동기화로 서버 시계가 과거로 점프(Clock Backward)할 때 중복 ID가 나올 수 있으므로 `lastTimestamp` 비교 기반 대기 또는 예외 격리 방어 로직이 필수입니다.

### Base62 Encoding & Key Generation Service (KGS)
- **정의:** `[0-9a-zA-Z]` 62진수 7자리 문자열(약 3.52조 개 조합)을 오프라인 KGS 워커가 충돌 없이 미리 생성해 `unused_keys` 풀에 적재하고, API 서버가 1,000개씩 메모리 청크로 받아 O(1)에 발급하는 URL 단축기 설계 패턴입니다.
- **아키텍처/실무 맥락:** MD5 해시 앞 7자 절단 방식의 해시 충돌 재조회(Read-before-Write) 오버헤드와 중앙 `AUTO_INCREMENT` DB의 단일 쓰기 병목을 동시에 제거합니다.
- **설계·면접 포인트:** 순차 정수 ID를 그대로 Base62 변환하면 경쟁사가 일일 생성량을 역산할 수 있으므로 Feistel/XOR 비트 셔플이나 무작위 KGS 키 풀을 사용해야 합니다.

### HTTP `301 Moved Permanently` vs. `302 Found`
- **정의:** `301`은 브라우저가 리다이렉트 목적지를 영구 캐싱해 이후 재방문 시 서버를 거치지 않고 바로 이동하게 하는 상태 코드이고, `302`(또는 `307`)는 임시 이동으로 매 클릭마다 브라우저가 단축 URL 서버/엣지를 방문하게 하는 상태 코드입니다.
- **아키텍처/실무 맥락:** 마케팅 캠페인 클릭 수, 지역·디바이스별 유입 분석, 목적지 URL 변경 기능이 필요한 URL Shortener에서는 반드시 `302`를 사용해야 합니다.
- **설계·면접 포인트:** 실무에서는 `302`를 반환하되 CDN 엣지나 Redis 캐시에서 즉시 응답하고 클릭 로그만 Kafka로 비동기 스트리밍해 지연과 분석 두 마리 토끼를 잡습니다.

### Fan-out on Write (Push) vs. Fan-out on Read (Pull)
- **정의:** Push 모델은 글 작성 시 모든 팔로워의 Redis 타임라인 캐시에 Post ID를 미리 복제해 읽기 O(1)을 달성하는 방식이고, Pull 모델은 작성자 저장소에만 1회 쓰고 피드 조회 시 팔로우 중인 N명의 글을 읽어 병합 정렬하는 방식입니다.
- **아키텍처/실무 맥락:** 팔로워 5,000만 명인 유명인(Celebrity)이 글 1개를 올릴 때 Push 모델은 5,000만 건 Redis 쓰기 적체(Hotkey Problem)로 터지고, 일반 유저에게 Pull 모델만 쓰면 읽기 트래픽에서 DB/캐시 조인이 폭발합니다.
- **설계·면접 포인트:** **Hybrid Fan-out**으로 팔로워 임계치(예: 10만 명) 미만은 활성 유저 캐시에 Push하고, 셀럽 글만 조회 시점에 Pull하여 메모리에서 K-way 병합하는 것이 정석입니다.

### Thin Timeline & Post Hydration
- **정의:** 사용자의 Redis 홈 타임라인 리스트에는 무거운 게시글 본문·이미지 URL 전체가 아닌 `post_id`(8바이트)와 스코어만 저장(Thin Timeline)하고, 피드 반환 직전에 `post:{id}` 캐시에서 `MGET`으로 본문을 일괄 조인(Hydration)하는 최적화 기법입니다.
- **아키텍처/실무 맥락:** 수억 명 팔로워 타임라인에 동일한 1KB 게시글 본문을 수백만 번 중복 복제할 때 드는 RAM 비용을 90% 이상 절감합니다.
- **설계·면접 포인트:** 게시글 내용이 수정되거나 삭제되었을 때 모든 팔로워 타임라인을 찾아다니며 고칠 필요 없이 단일 `post:{id}` 캐시만 갱신/삭제하면 즉시 반영됩니다.

### Cursor-Based (Keyset) Pagination vs. Offset Pagination
- **정의:** `OFFSET N`으로 앞선 N개 행을 스캔해 버리는 대신, 마지막으로 본 레코드의 정렬 키 `(created_at, id)`를 불투명 커서로 넘겨 `WHERE (created_at, id) < (:ts, :id) LIMIT 20`으로 조회하는 페이지네이션 기법입니다.
- **아키텍처/실무 맥락:** 무한 스크롤 뉴스 피드나 채팅 히스토리에서 페이지가 깊어져도 항상 $O(\log N)$ 일정 속도를 유지하며, 상단에 새 글이 끼어들어도 항목 중복 노출이 발생하지 않습니다.
- **설계·면접 포인트:** 임의 페이지("15페이지로 바로 점프") 기능이 필요 없고 최신순 무한 스크롤이 주력인 대규모 피드·로그 뷰어에서는 Offset을 금지하고 Keyset Cursor를 표준화합니다.

### SSE (Server-Sent Events) vs. WebSocket
- **정의:** SSE는 일반 HTTP/2 연결 위에서 서버가 클라이언트로만 이벤트를 밀어내는 단방향 스트리밍(자동 재연결 내장)이고, WebSocket은 핸드셰이크 후 전이중 양방향 TCP 소켓을 유지하는 프로토콜입니다.
- **아키텍처/실무 맥락:** 주식 호가창, 실시간 알림 배지, 생성형 AI의 LLM 토큰 스트리밍처럼 서버→클라이언트 단방향 푸시만 필요할 때는 방화벽 친화적이고 HTTP/2 멀티플렉싱이 되는 SSE가 가볍습니다.
- **설계·면접 포인트:** 실시간 1:1/그룹 채팅, 멀티플레이어 게임, 동시 편집처럼 클라이언트에서도 초당 빈번한 메시지를 쏘는 양방향 초저지연 통신에는 WebSocket과 Stateful Gateway가 필수입니다.

### WebSocket Connection Draining & Reconnect Storm
- **정의:** 수십만 동시 WebSocket 연결을 유지하는 채팅 게이트웨이 배포 시 파드를 한 번에 종료해 대규모 동시 재접속 폭풍(Reconnect Storm)이 인증·DB 계층을 마비시키지 않도록, 점진적으로 연결을 닫고 클라이언트 지터 백오프로 분산 재연결시키는 운영 기법입니다.
- **아키텍처/실무 맥락:** 채팅 GW 1대당 20만 개 소켓이 물려 있을 때 롤링 배포 중 Graceful GoAway 신호를 초당 일정 수씩만 흘려보내 재연결 트래픽을 평탄화합니다.
- **설계·면접 포인트:** 클라이언트 SDK에도 반드시 Exponential Backoff + Full Jitter 재연결 로직을 내장해야 서버 측 장애 복구 시 자가 폭주를 막을 수 있습니다.

### Presence Heartbeat & Grace Period
- **정의:** 채팅 사용자의 온라인 상태를 추적하기 위해 클라이언트가 주기적(예: 20초)으로 경량 Heartbeat를 보내 Redis TTL 키를 연장하되, 모바일 네트워크 순간 단절 오탐을 막기 위해 유예 기간(Grace Period) 후에만 오프라인으로 전환하고 화면에 보이는 상대 상태만 구독하는 패턴입니다.
- **아키텍처/실무 맥락:** 사용자 로그인/로그아웃마다 전체 친구 목록에 즉시 상태 변경을 브로드캐스트하면 실제 채팅 트래픽보다 몇 배 큰 Presence Storm이 발생합니다.
- **설계·면접 포인트:** 채팅방 목록 뷰포트(Viewport)에 실제로 렌더링된 10~20명의 상태만 On-Demand로 조회·구독하는 Lazy Pull 방식이 대규모 SNS의 정석입니다.

### Double-Entry Accounting (복식부기 불변 원장)
- **정의:** 계좌 잔액을 단일 행 `UPDATE`로 덮어쓰는 대신, 모든 자금 이동을 Append-Only 원장 테이블에 차변(Debit `-amount`)과 대변(Credit `+amount`) 한 쌍의 불변 분개 행으로 기록해 거래별 합계가 항상 `0`이 되게 하는 회계 아키텍처입니다.
- **아키텍처/실무 맥락:** 결제·송금·포인트·정산 시스템에서 완벽한 감사 추적성, 역분개(Reversal) 이력 보존, T+1 외부 PG 정산 대사를 보장합니다.
- **설계·면접 포인트:** 금액 컬럼에는 반올림 오차가 생기는 `FLOAT/DOUBLE`을 절대 금지하고 정수 최소 통화단위(`BIGINT` 원/센트)나 `DECIMAL`을 사용해야 합니다.

### Pessimistic Lock (`FOR UPDATE`) vs. Optimistic Lock (`version`)
- **정의:** 비관적 락은 데이터 조회 시점부터 트랜잭션 종료까지 배타적 행 락(`SELECT ... FOR UPDATE`)을 거는 방식이고, 낙관적 락은 락 없이 읽은 뒤 커밋 시 `WHERE version = :v`로 충돌 여부를 확인해 실패 시 재시도하는 방식입니다.
- **아키텍처/실무 맥락:** 충돌이 드문 일반 프로필 수정은 낙관적 락이 빠르지만, 플래시 세일 한정판 재고나 핫 플랫폼 수익 계좌처럼 초당 수천 건이 몰리는 고경합(High Contention) 구간에서는 낙관적 락이 99% 롤백 Livelock에 빠집니다.
- **설계·면접 포인트:** 다중 계좌에 비관적 락을 걸 때는 교착상태(Deadlock)를 막기 위해 모든 트랜잭션이 반드시 `account_id` 오름차순 등 동일한 순서로 락을 획득해야 합니다.

### Inverted Index (역색인) & 2-Phase Scatter-Gather
- **정의:** 문서 내 단어를 토큰화해 `단어 → [문서ID, 위치]` 맵으로 색인(Inverted Index)한 뒤, 분산 검색 시 코디네이터가 전 샤드에 병렬 질의해 `doc_id`와 BM25 점수만 먼저 모으고(Phase 1) 최종 상위 K개의 본문만 인출(Phase 2)하는 검색 아키텍처입니다.
- **아키텍처/실무 맥락:** Elasticsearch/OpenSearch의 핵심 구조로, RDBMS `LIKE '%keyword%'`의 Full Table Scan 없이 수십억 건 텍스트에서 밀리초 단위 검색을 제공합니다.
- **설계·면접 포인트:** 검색 결과의 깊은 페이지(`from=100000`)를 요청하면 전 샤드가 10만 개씩 ID를 뱉어 코디네이터가 OOM으로 죽으므로 `search_after` 커서를 사용해야 합니다.

### Count-Min Sketch & Min-Heap (Heavy Hitters Top-K)
- **정의:** 고정 크기 2차원 정수 배열과 다중 해시 함수로 스트림 원소의 빈도를 $O(1)$ 고정 메모리에 근사 기록(Count-Min Sketch)하고, 크기 $K$의 Min-Heap으로 실시간 상위 K개 인기 항목(Heavy Hitters)을 추적하는 스트리밍 알고리즘입니다.
- **아키텍처/실무 맥락:** 초당 수백만 건 클릭/검색어 스트림에서 모든 고유 키워드를 HashMap에 올려 OOM이 터지는 문제를 막고 실시간 인기 급상승 검색어·DDoS IP를 탐지합니다.
- **설계·면접 포인트:** Count-Min Sketch는 해시 충돌로 인해 실제 빈도보다 과대 추정은 해도 절대 과소 추정하지 않으며, 1건 오차도 불허하는 과금 집계에는 사용하면 안 됩니다.

### Geohash vs. Quadtree (공간 인덱싱)
- **정의:** Geohash는 2D 위경도 격자를 재귀 분할해 Base32 문자열 프리픽스(Z-order 1D 커브)로 변환하는 고정 그리드 인덱스이고, Quadtree는 POI 밀도에 따라 4사분면을 동적 분할하는 트리 인덱스입니다.
- **아키텍처/실무 맥락:** 초당 수백만 대의 드라이버·배달원 좌표가 계속 이동하는 우버/배달 앱은 Redis `GEOADD`로 $O(\log N)$ 갱신이 가능한 Geohash를, 정적 매장 데이터는 밀집 도심 적응 분할이 뛰어난 Quadtree를 선호합니다.
- **설계·면접 포인트:** Geohash는 물리적으로 바로 옆 좌표라도 격자 경계선 양쪽에 걸치면 프리픽스가 달라지므로 반경 검색 시 반드시 **중앙 셀 + 인접 8개 셀(총 9개)**을 함께 조회해야 합니다.

### Priority Notification Queue (우선순위 격리 알림 파이프라인)
- **정의:** 2FA OTP 인증, 주문 결제 알림, 대량 마케팅 푸시를 단일 FIFO 큐에 섞지 않고 중요도별 독립 토픽과 워커 풀로 분리하고, 채널별(APNs/FCM/SMS/Email) Rate Limiter와 사용자 Opt-out·중복 제거 필터를 결합한 알림 아키텍처입니다.
- **아키텍처/실무 맥락:** 500만 명 마케팅 캠페인 배치 발송 중에도 로그인 OTP 문자가 마케팅 큐 뒤에 갇히지 않고 1초 내 전달되도록 SLA를 격리합니다.
- **설계·면접 포인트:** SMS 벤더 장애가 모바일 앱 푸시 발송까지 마비시키지 않도록 각 채널 어댑터마다 독립된 Circuit Breaker와 DLQ를 배치해야 합니다.

### Mercator URL Frontier (웹 크롤러 Politeness 큐)
- **정의:** 대규모 웹 크롤러에서 우선순위(Front Queue)와 호스트별 예의 정책(Back Queue: `hash(host)` 매핑)을 분리해, 동일 웹사이트에 동시 다발적 요청을 쏟아부어 DDoS로 차단되는 것을 막는 이중 큐 스케줄링 구조입니다.
- **아키텍처/실무 맥락:** 초당 수천 페이지를 크롤링하면서도 특정 도메인에는 최소 1~5초 간격(Crawl-Delay)과 `robots.txt` 준수를 강제합니다.
- **설계·면접 포인트:** 크롤러 성능 병목 중 하나인 동기 DNS 조회 지연을 없애기 위해 자체 비동기 DNS 리졸버와 캐시를 반드시 앞단에 결합해야 합니다.

### Content-Addressable Storage & Block Delta Sync
- **정의:** 대용량 파일을 4MB 등 작은 블록(또는 가변 Rabin 청크)으로 분할해 SHA-256 해시로 식별·저장(CAS)하고, 파일 수정 시 변경된 블록의 해시만 비교해 바뀐 1개 블록만 전송(Delta Sync)하는 클라우드 스토리지 동기화 기법입니다.
- **아키텍처/실무 맥락:** Dropbox/Google Drive 스타일 파일 동기화에서 대역폭을 95% 이상 절감하고, 전 세계 사용자 간 동일 파일 블록의 전역 중복 제거(Deduplication)를 가능하게 합니다.
- **설계·면접 포인트:** 가벼운 메타데이터 동기화 API와 무거운 4MB 바이너리 블록 전송 경로를 S3 Pre-Signed URL로 분리해야 앱 서버 NIC 포화를 막습니다.

### Hierarchical Timing Wheel (계층적 타이밍 휠)
- **정의:** 초·분·시 단위의 원형 링 버퍼를 계층적으로 구성해, 수백만 개의 지연 실행 작업(Delayed Job)과 연결 타임아웃을 $O(\log N)$ 힙 정렬 대신 $O(1)$ 시간 복잡도로 삽입·만료시키는 스케줄링 자료구조입니다.
- **아키텍처/실무 맥락:** Kafka의 지연 요청 퍼거토리(Purgatory), Netty 타임아웃 관리, 초당 수십만 건 예약 알림·결제 만료 스케줄러의 핵심 엔진으로 쓰입니다.
- **설계·면접 포인트:** RDBMS `WHERE run_at <= NOW()` 풀스캔/인덱스 경합 한계를 넘기 위해 시간 버킷 파티셔닝과 인메모리 Timing Wheel을 결합하는 것이 정석입니다.

### Distributed Lock Lease & Redlock 한계
- **정의:** 분산 환경에서 상호 배제를 위해 일정 TTL(Lease) 동안만 락을 점유하고 주기적으로 연장(Watchdog/Heartbeat)하는 기법이며, Redlock은 독립 N개(예: 5대) Redis 마스터 과반수에서 동시 락 획득을 시도하는 알고리즘입니다.
- **아키텍처/실무 맥락:** Redis 단일 마스터 비동기 복제 시 마스터 급사로 락이 두 클라이언트에 중복 발급되는 사고를 줄이기 위해 제안되었습니다.
- **설계·면접 포인트:** Redlock 역시 JVM GC Pause와 시스템 시계 점프에 취약해 절대적 정합성을 혼자 보장하지 못하므로, 데이터 보호를 위해서는 반드시 스토리지 단의 Fencing Token 검증이 필요합니다.
