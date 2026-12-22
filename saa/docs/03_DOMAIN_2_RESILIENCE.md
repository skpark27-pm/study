# 🔄 Domain 2: 복원력 · 고가용성(HA) · 재해 복구(DR) 아키텍처 (26%)

> **장애는 "발생할지 여부"가 아니라 "언제 발생하느냐"의 문제다 — 단일 장애점(SPOF) 제거와 연쇄 장애 차단의 공학**  
> **Task 2.1** 확장 가능하고 느슨하게 결합된 아키텍처 · **Task 2.2** 고가용성 및 내결함성(Fault-Tolerant) 아키텍처  
> 공식 참조: [AWS Reliability Pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html) · [DR Workloads on AWS](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [Aurora Storage & Reliability](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)

---

## 1. Multi-AZ 고가용성(HA) vs Multi-Region 재해 복구(DR)

실무 회의에서 PM과 엔지니어가 가장 자주 혼동하는 두 개념은 **고가용성(High Availability)**과 **재해 복구(Disaster Recovery)**입니다.

- **Multi-AZ (고가용성 · HA)**: 동일 AWS 리전 내 물리적으로 분리된 2개 이상의 가용 영역(AZ)에 리소스를 분산 배치합니다. AZ 간 초저지연 광통신으로 **동기(Synchronous) 복제**가 가능하며, 단일 데이터센터 정전·화재 시 데이터 손실 없이 자동 복구합니다.
- **Multi-Region (재해 복구 · DR)**: 지리적으로 떨어진 다른 리전(예: 서울 `ap-northeast-2` ↔ 도쿄 `ap-northeast-1`)으로 워크로드를 보호합니다. 광속 지연 때문에 대부분 **비동기(Asynchronous) 복제**를 사용하며, 리전 전체 장애·광역 재해·글로벌 저지연 요구에 대응합니다.

<figure class="textbook-figure">
  <img src="./assets/images/04_multi_az_dr_rto_rpo.svg" alt="Multi-AZ 고가용성과 AWS 4대 재해 복구 전략 RTO/RPO 스펙트럼" />
  <figcaption><strong>[그림 4]</strong> AWS 4대 재해 복구(DR) 전략(Backup &amp; Restore → Pilot Light → Warm Standby → Multi-Site Active-Active)의 RTO/RPO·비용 스펙트럼과 RDS/Aurora 비교</figcaption>
</figure>

### 1.1 RPO vs RTO와 4대 재해 복구(DR) 전략 정밀 비교

- **RPO (Recovery Point Objective)**: 재해 발생 시 감수할 수 있는 **최대 데이터 손실량(시간)**. *"마지막 백업/복제 이후 몇 분 치 데이터가 날아가도 괜찮은가?"*
- **RTO (Recovery Time Objective)**: 재해 발생 후 서비스가 정상화될 때까지 허용되는 **최대 복구 시간**. *"몇 분 안에 서비스가 다시 떠야 하는가?"*

| DR 전략 | DR 리전 평시 상태 | RPO | RTO | 상시 유지 비용 | AI PM / 실무 선택 기준 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1. Backup & Restore** | 백업·스냅샷만 S3 CRR / AWS Backup 보관 (컴퓨트 0) | 수 시간 | 수 시간 | `$` (최저) | 사내 어드민, 일일 배치 분석, 비핵심 백오피스 |
| **2. Pilot Light** | **핵심 DB만 실시간 복제** (Aurora/RDS Replica), 앱 서버는 중지 상태 | 수 분 | 10~30분 | `$$` (가성비) | B2B SaaS, 일반 AI API — **비용 대비 복구력 최적 표준** |
| **3. Warm Standby** | **축소된 전체 스택**이 DR 리전에 상시 가동 → 장애 시 Auto Scaling 확장 | 수 초~분 | 수 분 | `$$$` (중상) | 결제·커머스·핵심 고객 대면 SaaS (RTO 5분 이내) |
| **4. Multi-Site Active-Active** | 양쪽 리전이 **평시에도 동시 트래픽 처리** (Route 53 + Global DB) | ~0초 | 실시간 | `$$$$` (최고) | 글로벌 금융·실시간 AI 플랫폼 (SLA 99.995%+) |

> **⚠️ AWS 공식 DR 모범 사례**: 리전 장애 시 Control Plane(EC2 신규 생성·CloudFormation 배포) API가 함께 지연될 수 있으므로, 미션 크리티컬 시스템은 Route 53 헬스체크 전환이나 사전 프로비저닝된 DB 승격 같은 **Data Plane 중심 페일오버**를 설계하고, 논리적 데이터 손상(실수 `DROP TABLE`이 복제본까지 전파되는 사고)을 막기 위해 **독립 불변 백업(AWS Backup Vault Lock / S3 Object Lock)**을 반드시 병행해야 합니다.

---

## 2. 데이터베이스 고가용성 & 글로벌 복제 전략

### 2.1 RDS Multi-AZ vs RDS Read Replicas vs Amazon Aurora

| 구분 | RDS Multi-AZ | RDS Read Replicas | Amazon Aurora (Global / DSQL) |
| :--- | :--- | :--- | :--- |
| **복제 방식** | **동기(Synchronous)** | **비동기(Asynchronous)** | 스토리지 레벨 **3 AZ 6중 복제** (Quorum 쓰기 4/6, 읽기 3/6) |
| **핵심 목적** | **고가용성(HA)** 및 자동 페일오버 | **읽기 성능 확장(Read Scaling)** + 타 리전 DR | 초고성능 + 자가 치유 스토리지(최대 128 TiB) + 글로벌 DR |
| **읽기 분산** | **불가** (Multi-AZ DB Instance 기준) | **가능** (최대 5~15개 복제본) | **가능** (최대 15개 Aurora Replica, 공유 스토리지로 복제 지연 ms) |
| **장애 복구** | 자동 DNS 전환 (60~120초) | 수동 승격(Promote) 필요 | 자동 페일오버 (<30초) · **Global DB** 타 리전 RPO ~1초 / RTO <1분 |
| **2025–2026 진화** | Multi-AZ DB Cluster (2개 읽기 가능 스탠바이) | 크로스 리전 지연 최소화 | **Aurora DSQL**: 서버리스 Active-Active 다중 리전 **99.999% SLA** |

### 2.2 DynamoDB Global Tables & 상태 비저장(Stateless) 웹 계층

1. **DynamoDB Global Tables**: 다중 리전 **Active-Active** 양방향 자동 복제(보통 1초 이내 전파, Last-Writer-Wins 충돌 해결). 글로벌 사용자 세션·AI 대화 컨텍스트·실시간 피처 스토어에 이상적입니다.
2. **웹/앱 계층의 무상태(Stateless) 설계**:
   - EC2 로컬 디스크나 메모리에 로그인 세션·임시 파일을 저장하면 Auto Scaling 축소나 AZ 장애 시 사용자 세션이 증발합니다.
   - **해법**: 세션은 **ElastiCache(Valkey) 또는 DynamoDB**로 외부화하고, 업로드 파일은 **Amazon S3**에, 공유 POSIX 파일은 **Amazon EFS**에 분리 저장합니다.

---

## 3. 비동기 디커플링 & 이벤트 드리븐 아키텍처

동기식 HTTP 호출만으로 마이크로서비스를 연결하면, 하위 서비스 하나가 느려질 때 상위 API 스레드가 전부 고갈되는 **연쇄 장애(Cascading Failure)**가 발생합니다. 이를 원천 차단하는 것이 **느슨한 결합(Loose Coupling)**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/05_event_driven_decoupling.svg" alt="비동기 디커플링 및 이벤트 드리븐 아키텍처" />
  <figcaption><strong>[그림 5]</strong> Amazon SQS · SNS · EventBridge · Step Functions 4대 디커플링 엔진과 SNS+SQS Fan-Out 및 DLQ 장애 격리 패턴</figcaption>
</figure>

### 3.1 SQS vs SNS vs EventBridge vs Step Functions 선택 공식

| 서비스 | 통신 모델 | 핵심 특성 & 한계 | 실무·시험 정답 트리거 키워드 |
| :--- | :---: | :--- | :--- |
| **Amazon SQS** | **Pull** (큐) | Standard(무제한 TPS, 최소 1회) vs FIFO(엄격 순서·정확히 1회, `MessageGroupId`). 최대 보관 14일. | *"트래픽 급증 완충(Buffer)"*, *"워커 비동기 처리"*, *"순서 보장 + 중복 제거(FIFO)"* |
| **Amazon SNS** | **Push** (Pub/Sub) | 1개 토픽 → 다수 구독자(SQS, Lambda, Email, SMS) 동시 발송. 메시지 영구 보관 없음. | *"하나의 이벤트를 여러 독립 시스템에 동시 전파(Fan-Out)"* |
| **Amazon EventBridge** | **Event Bus** | JSON 본문 기반 정교한 필터링 룰, AWS 서비스 + 3rd-party SaaS(Stripe/Datadog 등) 연동, **Archive & Replay**. | *"SaaS 이벤트 연동"*, *"콘텐츠 기반 동적 라우팅"*, *"과거 이벤트 재실행(Replay)"* |
| **AWS Step Functions** | **State Machine** | 시각적 워크플로 오케스트레이션(Retry, Catch, Parallel, Human Approval). Standard(최대 1년) vs Express(최대 5분). | *"다단계 분산 트랜잭션(Saga)"*, *"15분 초과 Lambda 작업 분할"*, *"사람 승인 대기"* |

### 3.2 SQS 핵심 메커니즘 3대 실무 함정

1. **Visibility Timeout (가시성 제한 시간)**: 워커가 SQS에서 메시지를 꺼내 처리하는 동안 다른 워커에게 보이지 않게 숨기는 시간(기본 30초). **처리 시간이 Visibility Timeout보다 길어지면** 다른 워커가 같은 메시지를 중복 처리하는 대형 장애가 발생합니다 → 처리 시간보다 길게 설정하거나 Heartbeat로 연장해야 합니다.
2. **Long Polling (`WaitTimeSeconds = 20`)**: Short Polling은 큐가 비어 있어도 즉시 빈 응답을 돌려 API 호출 비용을 낭비합니다. Long Polling을 켜면 최대 20초 대기 후 메시지가 도착하는 즉시 반환하여 비용과 지연 모두 개선합니다.
3. **Dead-Letter Queue (DLQ)**: JSON 파싱 오류 같은 **독성 메시지(Poison Pill)**가 무한 재시도하며 전체 큐를 마비시키지 않도록 `maxReceiveCount`(예: 3~5회) 초과 시 DLQ로 격리하고, CloudWatch Alarm으로 운영팀에 경보한 뒤 버그 수정 후 **DLQ Redrive**로 안전하게 재처리합니다.

### 3.3 실전 Lab: SQS 백로그 기반 Auto Scaling & SNS+SQS Fan-Out

```bash
# 1. SQS 큐 깊이(ApproximateNumberOfMessagesVisible)를 확인해 워커 오토스케일링 지표로 활용
aws sqs get-queue-attributes \
  --queue-url https://sqs.ap-northeast-2.amazonaws.com/123456789012/ai-doc-ingest-queue \
  --attribute-names ApproximateNumberOfMessagesVisible ApproximateNumberOfMessagesNotVisible

# 2. 실무 핵심 공식: Backlog Per Instance = ApproximateNumberOfMessagesVisible / InServiceInstances
#    → 이 커스텀 지표를 EC2/ECS Target Tracking 정책에 연결하면 CPU가 아닌 "대기 작업량" 기준으로 정밀 스케일링!
```

---

## 4. 글로벌 트래픽 라우팅: Route 53 & Global Accelerator

- **Amazon Route 53**: DNS 기반 글로벌 라우팅.
  - **Failover Routing**: Active-Passive DR(헬스체크 실패 시 DR 리전으로 자동 전환).
  - **Latency Routing**: 사용자에게 네트워크 지연이 가장 적은 리전으로 라우팅.
  - **Geolocation vs Geoproximity**: 법적 규제(예: EU 유저는 반드시 프랑크푸르트 리전)는 **Geolocation**, 단순 물리적 거리 + 트래픽 비중 조절(Bias `-99`~`+99`)은 **Geoproximity**.
  - **Alias Record vs CNAME**: 존 최상위(Zone Apex, `study.askpapa.net`)에는 CNAME 불가 → 반드시 **Route 53 Alias 레코드** 사용(쿼리 무료 + ALB/CloudFront/S3 직접 매핑).
- **AWS Global Accelerator**: DNS TTL 캐싱 지연 없이 **Anycast 고정 IP 2개**를 통해 전 세계 사용자를 가장 가까운 AWS 엣지에서 AWS 사설 백본망으로 즉시 인입합니다. TCP/UDP 기반 금융·게임·실시간 음성 AI처럼 **1초 미만의 초고속 리전 페일오버**가 필요할 때 Route 53 대신(또는 함께) 사용합니다.

---

## 5. AI PM & 아키텍트 실전 케이스 스터디: 10배 트래픽 폭주 AI 문서 요약 파이프라인

> **시나리오**: 월말 정산일에 수만 명의 기업 고객이 대용량 PDF 계약서를 동시에 업로드해 LLM 요약을 요청합니다. 현재 동기식 API(`ALB → Lambda → Bedrock`) 구조에서는 Bedrock 토큰 스로틀링(`ThrottlingException`)과 Lambda 15분 타임아웃으로 30%의 요청이 504 에러로 실패합니다.

- **복원력 리팩토링 해법**:
  1. **즉시 응답 + 비동기 버퍼링**: 클라이언트가 **S3 Presigned URL**로 PDF를 직접 업로드 → S3 Event Notification이 **Amazon SQS**에 작업 적재 (사용자 화면에는 즉시 `"분석 접수 완료"` 반환).
  2. **멀티스텝 오케스트레이션**: **AWS Step Functions**가 `PDF 텍스트 추출(Textract) → 청크 분할 → Bedrock 병렬 요약(Map State, 동시성 제한으로 스로틀링 방지) → 결과 DB 저장`을 실행하며, `ThrottlingException` 발생 시 지수 백오프(Exponential Backoff) 자동 재시도.
  3. **장애 격리 & 완료 알림**: 3회 재시도 실패 문서는 **DLQ**로 격리하고, 완료된 작업은 **Amazon SNS** Fan-Out으로 사용자 웹소켓 알림 + 사내 분석 파이프라인에 동시 전달.


---

## 5. 실전 SAA-C03 복원력(Resilience) 심화: Auto Scaling 정책 & RDS 페일오버 매트릭스

### 5.1 EC2 Auto Scaling 4대 동적 정책 비교
| 정책 유형 | 동작 원리 | 적합한 워크로드 |
| :--- | :--- | :--- |
| **Target Tracking (목표 추적)** | CPU 평균 60% 또는 ALB RequestCountPerTarget 1,000 유지 자동 조절 | **대부분의 일반 웹/API 앱 (기본 권장!)** |
| **Step Scaling (단계별)** | 알람 임계치 초과 폭에 따라 `+2대`, `+5대` 차등 증설 | 급격한 트래픽 점프 시 정교한 다단계 증설 |
| **Simple Scaling (단순)** | 단일 알람에 고정 수량 증설 + Cooldown 대기 | 레거시 단순 환경 (Step Scaling으로 대체 권장) |
| **Predictive Scaling (예측)** | 지난 14일간의 ML 패턴으로 **트래픽 급증 30분 전에 미리** 인스턴스 기동 | 매일 오전 9시 출근, 주말 저녁 등 **주기적 패턴** + 부팅 시간이 긴 앱 |

### 5.2 RDS Multi-AZ Instance vs Multi-AZ DB Cluster vs Read Replica
- **Multi-AZ DB Instance (1 Primary + 1 Standby)**: 동기식 물리 복제, Standby는 **읽기 불가(오직 DR 전용)**, 자동 페일오버 60~120초.
- **Multi-AZ DB Cluster (1 Writer + 2 Readable Standbys)**: **읽기 부하 분산 + 35초 미만 초고속 페일오버 + 2배 쓰기 처리량** 동시 제공.
- **Read Replica (최대 15개)**: 비동기 복제, **Cross-Region 가능**, 읽기 확장 및 수동 승격 DR 용도.


---

## 6. 실전 SAA-C03 고가용성 · DR · 디커플링 심화 아키텍처

### 6.1 Route 53 헬스체크 & 7대 라우팅 정책 실전 매핑

| 라우팅 정책 | 핵심 동작 원리 | 시험 정답 키워드 |
| :--- | :--- | :--- |
| **Simple** | 단일 리소스 또는 다중 IP 랜덤 반환 (헬스체크 미지원) | 단순 단일 웹서버 |
| **Weighted** | 가중치 비율(예: `90 : 10`)로 트래픽 분할 | **A/B 테스트, Blue/Green 카나리 배포** |
| **Latency** | 사용자와 **네트워크 지연시간(RTT)이 가장 짧은** 리전으로 안내 | 글로벌 사용자 성능 최적화 |
| **Failover** | Primary 헬스체크 실패 시 Secondary(DR/S3 정적 사과 페이지)로 전환 | **Active-Passive DR** |
| **Geolocation** | 사용자의 **실제 국가/대륙** 기반 라우팅 | **국가별 법적 규제(GDPR 데이터 거주지), 언어/통화 현지화** |
| **Geoproximity** | 리소스·사용자 위치 + **Bias(-99 ~ +99)** 로 트래픽 범위 조절 | 특정 리전 수용량에 따라 트래픽 유입 반경 조절 |
| **Multivalue Answer** | 헬스체크를 통과한 정상 IP 최대 8개 반환 | 클라이언트 측 간단한 부하분산 (ELB 대체 불가) |

### 6.2 ALB vs NLB vs GWLB 3대 로드밸런서 선택 매트릭스

| 구분 | Application LB (ALB) | Network LB (NLB) | Gateway LB (GWLB) |
| :--- | :--- | :--- | :--- |
| **계층** | **L7** (HTTP / HTTPS / gRPC / WebSocket) | **L4** (TCP / UDP / TLS) | **L3/L4** (IP 패킷 투명 프록시, GENEVE 6081) |
| **성능 / 지연** | 높은 유연성 (수만 RPS) | **초저지연 + 초당 수백만 요청** | 라인 레이트 투명 검사 |
| **고정 IP** | 불가 (DNS CNAME/Alias만, Global Accelerator 결합 시 가능) | **기본 AZ당 고정 Elastic IP 할당 가능!** | — |
| **핵심 기능** | URL 경로(`/api/*`), 호스트 헤더, HTTP 메서드, **Cognito/OIDC 인증 통합** | **클라이언트 원본 IP 보존**, PrivateLink Endpoint Service 제공자 | **서드파티 NGFW 방화벽/IDS/IPS** 투명 삽입 |

### 6.3 비동기 디커플링 패턴: SQS + DLQ + Lambda Event Source Mapping
- **배압 제어(Backpressure)**: 갑자기 주문이 100배 폭증해도 API Gateway → SQS에 먼저 적재하고, Lambda/ECS가 처리 가능한 속도(`Reserved Concurrency`)로 꺼내어 처리하면 뒷단 RDS가 절대 죽지 않습니다.
- **부분 배치 실패 처리 (`ReportBatchItemFailures`)**: Lambda가 SQS에서 10개 메시지를 한 번에 받아 처리할 때 7번째 메시지만 실패하면, 전체 10개를 재시도하지 않고 **실패한 7번째 메시지 ID만 반환**해 중복 처리를 막습니다.


---

## 7. 실전 SAA-C03 복원력(Resilience) & 이벤트 기반 디커플링 심화

### 7.1 다중 계층 웹 애플리케이션 99.99% 가용성 청사진

1. **DNS & Edge Layer**: Route 53 Alias + Health Check (또는 **Global Accelerator**) → **CloudFront** (다중 AZ/리전 Origin Failover Group).
2. **Load Balancing & Compute Layer**: **ALB** (최소 2~3개 AZ 활성화 + Cross-Zone Load Balancing) → **ECS Fargate / EC2 Auto Scaling Group** (3개 AZ 균등 분산, `HealthCheckType: ELB` 설정으로 앱 장애 즉시 감지·교체!).
   > **🎯 시험 함정**: Auto Scaling Group의 `HealthCheckType` 기본값은 **`EC2`** (하드웨어 상태만 검사)입니다. 웹 서버 프로세스(Nginx/Node)가 죽어 502 에러를 뿜는데 EC2 OS가 살아있으면 ASG가 인스턴스를 교체하지 않으므로, ALB 뒤에 연결된 ASG는 반드시 **`HealthCheckType: ELB`** 로 변경해야 합니다!
3. **Database Layer**: **Amazon Aurora Multi-AZ** (3개 AZ에 6개 사본 자동 분산 + 1개 Writer + 다수 Reader) 또는 **RDS Multi-AZ DB Cluster** (35초 미만 페일오버).
4. **Decoupling Layer**: 동기 호출로 타임아웃이 발생하는 이메일 발송, PDF 변환, 외부 결제 웹훅 연동은 **API Gateway → SQS → Lambda/ECS** 로 분리해 부분 장애가 전체 서비스 다운으로 번지지 않게 격리합니다.

### 7.2 Amazon SQS · SNS · EventBridge · Step Functions 4대 통합 서비스 선택 매트릭스

| 요구사항 | 최적 서비스 | 핵심 이유 |
| :--- | :--- | :--- |
| **1:1 비동기 버퍼링, 소비자가 자기 속도로 Pull 처리, 재시도 + DLQ** | **Amazon SQS** | Standard(무제한 TPS, At-least-once) vs FIFO(순서 보장, Exactly-once) |
| **1:N Fan-Out 브로드캐스트 (주문 1건 → 결제/재고/알림 SQS 동시 전달)** | **Amazon SNS + SQS** | SNS Filter Policy로 구독 큐마다 관심 있는 이벤트만 필터링 수신 가능 |
| **AWS 서비스 상태 변화(EC2 종료, S3 업로드) + SaaS 이벤트 기반 규칙 라우팅** | **Amazon EventBridge** | 200+ AWS 서비스 & SaaS 네이티브 이벤트 버스, 스키마 레지스트리, Cron/Rate 스케줄 |
| **다단계 비즈니스 워크플로우 상태 관리, 조건 분기, 병렬 실행, 오류 보상(Saga)** | **AWS Step Functions** | 최대 1년 실행(Standard), 시각적 감사 추적, Try/Catch/Retry 내장 |

### 7.3 재해 복구(DR) RPO/RTO별 실전 아키텍처 매핑
- **RPO 4시간 / RTO 4시간 (저비용)**: AWS Backup 크로스 리전 복사 + CloudFormation 템플릿으로 DR 리전에 수동/스크립트 배포 (**Backup & Restore**).
- **RPO 1분 / RTO 15분 (중간 비용)**: DR 리전에 Aurora Read Replica / DynamoDB Global Table만 상시 유지하고, 앱 서버는 Auto Scaling Min=0 대기 (**Pilot Light**).
- **RPO < 1분 / RTO < 5분**: DR 리전에 최소 용량 앱 서버(10~20%) 상시 가동 + Route 53 Failover (**Warm Standby**).
- **RPO ~ 0 / RTO < 1분**: 양 리전 100% 활성 + Global Accelerator + Aurora Global DB / DynamoDB Global Tables (**Multi-Site Active-Active**).


---

## 8. 실전 SAA-C03 복원력(Resilience) & 고가용성 심화 설계 (22,000자+ 완성)

### 8.1 Amazon RDS & Aurora 백업 · PITR · 장애 복구 메커니즘 정밀 비교

| 기능 | Amazon RDS (MySQL/PG/Oracle/MSSQL) | Amazon Aurora (MySQL/PG) |
| :--- | :--- | :--- |
| **자동 백업 & PITR** | 일일 스냅샷 + 5분마다 트랜잭션 로그 S3 백업 (최대 35일 보관) | **연속 스트리밍 백업**(성능 저하 0!), 최대 35일 내 초 단위 PITR |
| **수동 스냅샷** | 사용자가 삭제할 때까지 영구 보관 (DB 삭제 후에도 유지) | 동일 + **Aurora Cloning** (Copy-on-Write로 수 TB DB를 **수 분 만에 추가 스토리지 비용 없이** 스테이징 복제!) |
| **Read Replica** | 최대 **15개** (Cross-Region 가능, 비동기, 별도 스토리지) | 최대 **15개** (같은 리전 내 **스토리지 공유**로 복제 지연 10~20ms 미만 + **Auto Scaling** 지원!) |
| **Failover 우선순위** | Primary → Standby 자동 전환 (60~120초) | **Promotion Tier (`tier-0` ~ `tier-15`)** 지정 가능 (동일 스펙 Replica를 `tier-0`으로 우선 승격, 30초 미만!) |

### 8.2 Amazon EFS · FSx 고가용성 및 백업 전략
- **EFS Standard vs EFS One Zone**:
  - `EFS Standard` (Regional): 데이터를 **3개 이상의 AZ** 에 동기 복제(99.99% 가용성 SLA). 프로덕션 필수!
  - `EFS One Zone`: **단일 AZ** 에만 저장(비용 47% 저렴) — 개발/테스트 또는 쉽게 재생성 가능한 CI 캐시/분석 스크래치 전용.
- **EFS Lifecycle Management**: `30일 미접근 → EFS IA`, `90일 미접근 → EFS Archive` 자동 이동으로 스토리지 비용 최대 92% 절감.

### 8.3 마이크로서비스 복원력 4대 패턴 (Retry · Backoff · Circuit Breaker · DLQ)
1. **Exponential Backoff + Full Jitter**: 일시적 스로틀링(`503`/`429`) 시 재시도 간격을 `1s → 2s → 4s` 로 늘리되 무작위 지터(Jitter)를 섞어 모든 클라이언트가 동시에 재요청하는 충돌을 방지합니다.
2. **Idempotency (멱등성)**: 네트워크 타임아웃으로 결제/주문 API가 2번 호출되어도 중복 처리되지 않도록 DynamoDB 조건부 쓰기(`attribute_not_exists(idempotency_key)`)를 적용합니다.
3. **SQS Dead-Letter Queue (DLQ) + Redrive**: `maxReceiveCount = 3` 초과한 독성 메시지(Poison Pill)는 DLQ로 격리해 정상 메시지 처리를 막지 않으며, 버그 수정 후 **DLQ Redrive** 버튼으로 원본 큐에 안전 재주입합니다.
4. **CloudWatch Synthetics + Route 53 Health Check**: 외부에서 실제 API 응답(`200 OK` + 본문 JSON 검증)을 주기적으로 체크해 장애 시 즉시 Failover를 트리거합니다.
---

## 9. 글로벌 트래픽 관리 · Route 53 ARC · AWS FIS(카오스 엔지니어링) 심화 Lab

고가용성 아키텍처를 설계하는 것만큼 중요한 것은 **실제 리전 장애가 발생했을 때 DNS 캐시 지연 없이 트래픽을 전환하고, 평소에 장애 주입(Chaos Engineering)으로 복원력을 검증**하는 것입니다.

### 9.1 Amazon Route 53 Application Recovery Controller (ARC) 2대 기능

| 기능 | 핵심 역할 | 실무·시험 출제 포인트 |
| :--- | :--- | :--- |
| **Readiness Checks (준비 상태 점검)** | Primary/Standby 리전의 용량(Auto Scaling Max, DynamoDB WCU, RDS IOPS, IAM/Quota)이 장애 시 트래픽을 감당할 수 있는지 지속 감시 | 페일오버 직전에야 보조 리전 쿼터 부족으로 실패하는 참사 방지 |
| **Routing Control (라우팅 제어)** | 데이터 플레인(Cluster 5개 리전 분산)에 극도로 단순한 On/Off 스위치를 두어 **Route 53 콘솔이나 API 장애 시에도 안전하게 리전 트래픽 차단/전환** | **Zonal Shift / Zonal Autoshift**로 특정 단일 AZ의 장애(Gray Failure) 시 해당 AZ를 ALB/NLB 타겟에서 즉시 격리 |

### 9.2 AWS Global Accelerator vs Amazon CloudFront 정밀 선택 기준

* **Global Accelerator**: **고정 Anycast IPv4 2개**를 제공하며 **TCP/UDP** 트래픽(게임, IoT, VoIP, 금융 FIX 프로토콜, IP 화이트리스트가 필요한 B2B API)을 AWS 엣지 로케이션에서 전용 백본 망으로 태워 최적 리전의 ALB/NLB/EC2로 전달합니다. 장애 시 **1분 이내(DNS TTL 무관!)** 엔드포인트 그룹 간 트래픽을 전환합니다.
* **CloudFront**: HTTP/HTTPS 정적·동적 콘텐츠 캐싱, S3 OAC, WAF/Lambda@Edge 실행에 최적화되어 있습니다. (캐싱이 전혀 불필요한 비HTTP TCP/UDP 초저지연 라우팅 및 고정 IP 요구 시 Global Accelerator가 정답!)

### 9.3 AWS Fault Injection Service (FIS) 실전 장애 주입 CLI Lab

```bash
# 1. Multi-AZ RDS 장애 조치 또는 EC2 인스턴스 절반 종료 시 서비스 SLO가 유지되는지 검증하는 FIS 템플릿 실행
aws fis start-experiment \
  --experiment-template-id EXT1234567890abcdef \
  --tags Purpose=GameDay-Resilience-Test

# 2. Stop Condition (CloudWatch Alarm 연동): 에러율이 2%를 초과하면 FIS가 즉시 실험을 자동 중단하고 원복!
```

---

## 10. 데이터베이스·스토리지 재해복구 & 비동기 오케스트레이션 심화 청사진

### 10.1 Aurora Global Database 쓰기 전달(Write Forwarding) & 계획된/비계획적 페일오버

```text
[Primary Region: us-east-1]              [Secondary Region: ap-northeast-2]
┌─────────────────────────┐             ┌─────────────────────────┐
│ Aurora Writer + Readers │ ──<1초 복제──► │ Aurora Readers (로컬 읽기)│
└─────────────────────────┘  (전용 백본)  └───────────▲─────────────┘
                                                     │ (로컬 앱의 Write 요청을 Primary로 자동 포워딩!)
                                              [Seoul App Tier]
```

* **Managed Planned Failover (계획된 무중단 전환)**: DR 훈련이나 리전 이전 시 Primary와 Secondary의 스토리지 LSN(Log Sequence Number)이 100% 일치할 때까지 기다린 뒤 역할을 교대하므로 **RPO = 0 (데이터 손실 0건)** 을 보장합니다.
* **Unplanned Failover (재해 비상 승격)**: Primary 리전 전체 마비 시 `failover-global-cluster` 명령이 아닌 **`remove-from-global-cluster`** 후 Secondary 클러스터를 독립 Writer로 승격시켜 **보통 1분 이내(RTO < 1m)** 에 쓰기를 재개합니다(비동기 복제 특성상 1초 미만 RPO 발생 가능).

### 10.2 Step Functions (Standard vs Express) & Distributed Map & Callback 패턴

| 비교 항목 | Standard Workflow | Express Workflow (Sync / Async) |
| :--- | :--- | :--- |
| **최대 실행 기간** | **최대 1년** (장기 인간 승인, ML 학습 파이프라인) | **최대 5분** (초고속 이벤트 처리, API 백엔드 오케스트레이션) |
| **실행 보장 & 요금** | **정확히 1회(Exactly-once)** · 상태 전이(State Transition) 횟수 과금 | **최소 1회(At-least-once)** · 실행 횟수 + 기간/메모리 과금 (대량 트래픽에서 훨씬 저렴!) |
| **핵심 고급 패턴** | **`.waitForTaskToken` (Callback)**: SQS/외부 결제/사람 승인 완료 시까지 0원 비용으로 대기 후 `SendTaskSuccess`로 재개<br>**Distributed Map**: S3의 수백만 개 CSV/이미지 객체를 최대 10,000개 병렬 자식 실행으로 처리 | API Gateway + Step Functions Synchronous Express 조합으로 초당 수만 건 실시간 마이크로서비스 조율 |

### 10.3 EventBridge Pipes vs SQS + Lambda vs Kinesis 선택 공식

* **EventBridge Pipes**: SQS, DynamoDB Streams, Kinesis, MSK 같은 **단일 소스(Source)** 에서 이벤트를 꺼내 선택적 필터링(Filtering) → Lambda/API로 데이터 보강(Enrichment) → Step Functions/EventBridge/SQS **단일 대상(Target)** 으로 글루 코드(Glue Code) 없이 직결합니다.
* **DynamoDB Global Tables**: Active-Active 다중 리전 쓰기가 가능하며, 동일 항목의 동시 수정 충돌은 **Last Writer Wins (LWW)** 타임스탬프 기준으로 자동 해결됩니다. (단, 엄격한 단조 증가 시퀀스나 은행 잔고 차감 같은 전역 분산 ACID 트랜잭션에는 부적합 — 그 경우 Aurora/DSQL 또는 단일 리더 설계 사용!)

---

## 11. Domain 2 복원력 & 고가용성 시험 함정 10선 요약표

| 자주 출제되는 시험 함정 상황 | 오답 (흔한 착각) | 정확한 SAA-C03 정답 |
| :--- | :--- | :--- |
| **RDS Multi-AZ 스탠바이에 읽기 트래픽 분산?** | Multi-AZ Standby로 읽기 분산 | **불가!** 스탠바이는 장애 조치 전용. 읽기 확장은 **Read Replica** (단, Multi-AZ DB Cluster는 2개 읽기 전용 인스턴스 활용 가능) |
| **Auto Scaling Group이 헬스체크 실패 시 기본 행동?** | EC2 인스턴스를 Stop 또는 Reboot | **즉시 Terminate(종료) 후 새 인스턴스 Launch!** (따라서 로컬 디스크에 상태 저장 금지) |
| **ALB와 NLB 중 고정 탄력적 IP(EIP) 및 소스 IP 보존 필요?** | ALB에 EIP 연결 | **NLB (Network Load Balancer)** 만 서브넷별 고정 EIP 할당 및 L4 클라이언트 IP 투명 보존 지원 |
| **EC2 Auto Scaling 스케일인(축소) 시 중요 작업 중인 인스턴스 보호?** | Cooldown 기간만 늘림 | **Instance Scale-In Protection** 또는 **Lifecycle Hook**(`autoscaling:EC2_INSTANCE_TERMINATING`)으로 작업 완료 후 종료 |
| **SQS 메시지 처리가 30초 넘게 걸리는데 다른 워커가 중복 수신함** | Long Polling 시간 증가 | **Visibility Timeout** 증가 또는 작업 중 **`ChangeMessageVisibility`** API 호출로 타임아웃 연장 |
| **EFS 성능이 파일 수 증가와 무관하게 단일 리전 다중 AZ 공유 필요** | EBS Multi-Attach 사용 | **Amazon EFS** (Multi-AZ 자동 분산, Elastic Throughput). EBS Multi-Attach는 **단일 AZ 내 io2 볼륨** 전용! |
| **AWS Backup으로 교차 계정/교차 리전 랜섬웨어 방지(삭제 불가 백업)** | S3 Versioning만 활성화 | **AWS Backup Vault Lock (Compliance Mode)** + Cross-Account/Cross-Region Copy |
| **NAT Gateway 자체의 AZ 장애 대비** | 1개 Public Subnet에 NAT GW 1개만 배치 | **각 AZ의 Public Subnet마다 독립된 NAT Gateway 배치** 및 AZ별 Private Route Table 분리! |
| **DNS TTL 캐시 때문에 장애 조치 후에도 구 리전 IP로 접속됨** | Route 53 Alias TTL을 0초로 설정 | **AWS Global Accelerator** (고정 Anycast IP 2개 유지하며 백엔드만 1분 내 즉시 전환) |
| **SQS FIFO 큐 처리량 한계 (배치 미사용 시 300 TPS / 배치 시 3,000 TPS) 초과** | Standard 큐로 바꾸고 순서 포기 | **High Throughput Mode for FIFO** 활성화 (파티션 분할로 리전별 수만~70,000+ TPS 달성) |
---

## 12. 하이브리드 & 온프레미스 복원력: Direct Connect 이중화 · Storage Gateway · Snowball

멀티 클라우드 및 하이브리드 엔터프라이즈 환경에서는 온프레미스 데이터센터와 AWS 리전 사이의 연결 구간 자체가 단일 장애점(SPOF)이 되지 않도록 설계해야 합니다.

### 12.1 AWS Direct Connect (DX) 4단계 복원력 토폴로지 비교

| 복원력 등급 | 물리적 구성 | SLA / 시험 출제 키워드 |
| :--- | :--- | :--- |
| **기본 백업형 (DX + Site-to-Site VPN)** | 단일 DX 회선 + 인터넷 기반 **IPsec VPN 백업** (BGP AS-Path Prepending으로 DX 우선) | 비용 효율적 하이브리드 백업, 시험에서 *"가장 저렴하게 DX 장애에 대비"* 정답! |
| **High Resiliency (이중 DX 로케이션)** | 서로 다른 2개 DX Location에 각 1개씩 총 2개 연결 | **99.9% SLA** (단일 DX 설비 정전/화재 방어) |
| **Maximum Resiliency (쿼드 연결)** | 2개 이상의 서로 다른 DX Location × 각 2개 장비/포트 = 총 4개 연결 | **99.99% SLA** (미션 크리티컬 금융/의료 코어망 필수) |
| **Direct Connect Gateway** | 단일 DX 연결을 **전 세계 모든 리전의 여러 VPC(Transit Gateway 경유)** 와 사설 연결 | 글로벌 멀티 리전 하이브리드 허브 구축 시 필수 |

### 12.2 AWS Storage Gateway 4대 모드 vs AWS DataSync 정밀 비교

* **S3 File Gateway**: 온프레미스 앱이 표준 **NFS / SMB** 프로토콜로 로컬 캐시(저지연)에 쓰면 비동기로 **Amazon S3 객체**로 변환 저장합니다. (기존 앱 코드 수정 0줄로 S3 클라우드 확장!)
* **FSx File Gateway**: 온프레미스에서 **Amazon FSx for Windows File Server**의 SMB 공유 폴더를 저지연 로컬 캐싱합니다.
* **Volume Gateway (Cached vs Stored)**: iSCSI 블록 스토리지 백업/DR용. Cached는 주 데이터를 S3에 두고 최근 핫 데이터만 로컬 캐시, Stored는 전체 데이터를 온프렘에 유지하며 EBS 스냅샷으로 비동기 백업.
* **Tape Gateway (VTL)**: 기존 물리 테이프 백업 소프트웨어(Veeam, Veritas)를 수정 없이 S3 Glacier / Deep Archive 가상 테이프로 대체.
* **AWS DataSync**: 에이전트 기반 **고속 온라인 데이터 마이그레이션(TLS + 무결성 검증 + 대역폭 제한)** 및 S3/EFS/FSx 간 주기적 증분 동기화 전용 (로컬 앱의 실시간 캐시 마운트 용도가 아님!).

---

## 13. 실전 Multi-Region Active-Active & AWS Backup DR 자동화 Lab

### 13.1 AWS Backup Cross-Region + Vault Lock CLI Lab

```bash
# 1. 삭제·변조가 불가능한(WORM) Compliance Mode 백업 볼트 잠금 설정 (랜섬웨어 방어!)
aws backup put-backup-vault-lock-configuration \
  --backup-vault-name prod-immutable-vault \
  --min-retention-days 30 \
  --max-retention-days 3650 \
  --changeable-for-days 3

# 2. EBS / RDS / EFS / DynamoDB를 매일 스냅샷 찍어 도쿄(ap-northeast-1) 리전 볼트로 자동 복제하는 플랜 확인
aws backup get-backup-plan --backup-plan-id 9c2b1a0e-1234-5678-90ab-cdef12345678
```

### 13.2 Stateless Web Tier & Sticky Sessions 제거 아키텍처

* **안티패턴**: ALB의 Sticky Sessions(쿠키 기반 세션 고정)에 의존해 로그인 세션을 EC2 로컬 메모리에 저장하면, Auto Scaling Scale-In 또는 AZ 장애 시 해당 EC2가 종료되면서 모든 사용자의 장바구니와 로그인이 날아갑니다.
* **정석 아키텍처**: 애플리케이션 계층을 완전 **Stateless**로 만들고, 세션 상태는 **Amazon ElastiCache (Valkey/Redis Multi-AZ)** 또는 **DynamoDB(TTL 자동 만료 활성화)** 로 외부화합니다. 정적 업로드 파일 역시 EC2 로컬 EBS가 아닌 **Amazon S3** 또는 **Amazon EFS**에 저장해야 무중단 Auto Scaling과 Blue/Green 배포가 가능합니다.
---

## 14. 실전 엔터프라이즈 3-Tier Multi-Region DR 아키텍처 & AWS DMS 무중단 이관 청사진

### 14.1 Pilot Light vs Warm Standby vs Multi-Site Active-Active 실제 전환 절차 비교

| DR 전략 | 장애 발생 시 실제 복구 절차 (Runbook) | RPO / RTO |
| :--- | :--- | :--- |
| **Pilot Light** | ① Secondary 리전 Aurora Read Replica 승격(또는 Global DB 승격), ② 미리 준비된 Launch Template으로 EC2/ECS ASG Desired Capacity를 `0 → N` 스케일아웃, ③ Route 53 Failover 헬스체크 전환 | RPO: 수 초~분<br>RTO: 10~30분 |
| **Warm Standby** | ① 이미 최소 1~2대씩 가동 중인 Secondary 웹/앱 ASG를 `Target Tracking`으로 즉시 증설, ② Secondary Aurora 승격, ③ Route 53 / Global Accelerator 전환 | RPO: 수 초<br>RTO: 수 분 이내 |
| **Multi-Site Active-Active** | 모든 리전이 상시 100% 트래픽 처리 중이므로 장애 리전 헬스체크 실패 시 Route 53 Latency/Weighted 또는 Global Accelerator가 건강한 리전으로만 자동 분산 (DynamoDB Global Tables / Aurora Global Write Forwarding) | RPO: ~0~1초<br>RTO: 실시간(<1분) |

### 14.2 AWS DMS (Database Migration Service) + SCT 무중단 이관 핵심 포인트

* **동종(Homogeneous) vs 이기종(Heterogeneous) 이관**:
  - Oracle → Aurora PostgreSQL처럼 엔진이 다를 때는 먼저 **AWS Schema Conversion Tool (SCT)** 로 스키마·저장 프로시저·뷰를 변환한 뒤, **AWS DMS (Full Load + Ongoing CDC)** 로 운영 DB 다운타임 없이 실시간 복제합니다.
  - CDC(Change Data Capture) 진행 중 원본 DB에 LOB(대용량 BLOB/CLOB) 컬럼이 있으면 `Limited LOB mode` 크기를 정확히 설정해 데이터 잘림과 성능 저하를 방지합니다.
---

## 15. ECS/EKS 컨테이너 고가용성 · Graceful Shutdown · ALB Deregistration Delay

컨테이너 기반 마이크로서비스를 무중단 배포 및 오토스케일링할 때 가장 자주 발생하는 502 Bad Gateway 장애는 **인스턴스/태스크 종료 시 기존 처리 중이던 요청이 강제 절단되는 문제**입니다.

### 15.1 Zero-Downtime 502 방지 3종 세트 설정

| 구성 요소 | 핵심 설정 파라미터 | 동작 원리 및 권장 값 |
| :--- | :--- | :--- |
| **ALB Target Group** | `deregistration_delay.timeout_seconds` | 기본 300초. 신규 요청은 끊고 처리 중인 요청만 대기하므로 API 서버는 보통 **15~30초**로 단축해 배포 속도 향상 |
| **ECS Task / K8s Pod** | `stopTimeout` (ECS) / `terminationGracePeriodSeconds` + `preStop` sleep | SIGTERM 수신 후 즉시 종료하지 않고 ALB가 타겟을 빼는 시간(5~10초) 동안 인플라이트 요청 완료 후 정상 종료 |
| **Health Check Grace Period** | `health_check_grace_period_seconds` (ASG / ECS) | JVM/Spring Boot 부팅에 90초 걸리는데 Grace Period가 30초면 부팅 중 ALB가 불량 판정으로 무한 재시작(Crash Loop) 유발! |

```bash
# ALB Target Group의 Deregistration Delay를 30초로 최적화해 무중단 롤링 배포 가속
aws elbv2 modify-target-group-attributes \
  --target-group-arn arn:aws:elasticloadbalancing:ap-northeast-2:111122223333:targetgroup/prod-api/12345678 \
  --attributes Key=deregistration_delay.timeout_seconds,Value=30
```
### 15.2 Amazon S3 CRR vs SRR & Object Lock 복원력 패턴
* **Cross-Region Replication (CRR)**: 규정 준수·지리적 리전 재해 복구를 위해 타 리전 버킷으로 비동기 복제합니다. **반드시 원본·대상 버킷 모두 Versioning이 활성화**되어야 하며, 삭제 마커(Delete Marker) 복제는 기본 비활성화되어 있어 실수 삭제 전파를 막을 수 있습니다.
* **Same-Region Replication (SRR)**: 동일 리전 내 운영(Prod) 계정 버킷에서 보안 감사(Audit) 전용 계정의 잠금 버킷으로 실시간 로그를 집계할 때 사용하며, 리전 간 전송비가 들지 않습니다.
* **S3 Batch Replication**: CRR 설정 **이전**에 이미 존재하던 과거 수억 개 객체를 일괄 복제할 때 사용합니다.

### 15.3 AWS Elastic Disaster Recovery (AWS DRS) vs AWS Backup
* **AWS Elastic Disaster Recovery (AWS DRS)**: 온프레미스 물리 서버나 타 클라우드 VM의 블록 레벨 데이터를 실시간으로 경량 스테이징 리전(저렴한 EBS + 소형 복제 서버)에 지속 복제하다가, 재해 발생 시 수 분 이내에 완전한 운영 EC2 인스턴스로 기동(RTO 수 분, RPO 수 초)하는 서비스입니다.
* **AWS Backup**: EC2/EBS/RDS/Aurora/DynamoDB/EFS/FSx 같은 **AWS 네이티브 리소스**의 중앙 정책 기반 스냅샷 백업 및 Vault Lock(불변성) 관리에 사용합니다.
