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
