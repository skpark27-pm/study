# 🌍 Domain 2: 신규 솔루션 설계 — Multi-Region Active-Active & 초고속 DR (29%)

> **핵심 목표**: `SAP-C03`에서 가장 높은 출제 비중(29%)을 차지하는 신규 솔루션 아키텍처—Multi-Region Active-Active, 초고속 DR(RTO/RPO < 1분), 글로벌 데이터 일관성(Aurora DSQL/Global DB, DynamoDB Global Tables, S3 MRAP), 대규모 비동기 디커플링, HPC 및 엔터프라이즈 배포 자동화—를 마스터합니다.

<figure class="textbook-figure">
  <img src="./assets/images/03_multi_region_active_active.svg" alt="Multi-Region Active-Active 글로벌 아키텍처" />
  <figcaption><strong>[그림 3]</strong> Global Accelerator · Route 53 ARC · Aurora Global/DSQL · DynamoDB Global Tables · S3 MRAP 통합 Multi-Region Active-Active 아키텍처</figcaption>
</figure>

---

## 1. 비즈니스 연속성 & 4대 재해 복구(DR) 전략 정밀 비교

| DR 전략 | RPO (데이터 손실) | RTO (복구 시간) | 평소 비용 | 아키텍처 핵심 구성 |
| :--- | :---: | :---: | :---: | :--- |
| **Backup & Restore** | 수 시간 | 수 시간~24시간 | **최저 (1x)** | AWS Backup 크로스 리전 스냅샷 복사, S3 CRR, 장애 시 CloudFormation/Terraform으로 전체 스택 신규 배포 |
| **Pilot Light** | 초~분 단위 | 10~30분 | **낮음 (1.2x)** | **데이터 계층(Aurora Global DB, DynamoDB Global)만 실시간 활성**, 컴퓨팅(EC2/ECS)은 0대(AMI만 준비) → 장애 시 Auto Scaling 기동 |
| **Warm Standby** | 초 단위 | 수 분 | **중간 (1.5x)** | 데이터 계층 실시간 활성 + **축소된 컴퓨팅(예: 10~20% 용량)이 상시 실행** → 장애 시 트래픽 전환 + 즉시 스케일 아웃 |
| **Multi-Site Active-Active** | **~0 (수 ms~1초)** | **~0 (< 1분)** | **최대 (2x)** | 모든 리전이 100% 프로덕션 용량으로 실시간 트래픽 동시 처리 (`Global Accelerator` / `Route 53 ARC`) |

> **🎯 실전/시험 함정**: 지문에서 `"평소 DR 리전의 컴퓨팅 비용을 최소화하되, DB는 1초 이내 복제로 데이터 유실을 막고 15분 내 복구(RTO 15m)"` 를 요구하면 **`Pilot Light`** 가 정답입니다. 반면 `"DR 리전에서도 헬스체크가 통과되는 최소한의 웹/API 서버가 항상 떠 있어야 하며 수 분 내 전환"` 이면 **`Warm Standby`** 입니다.

---

## 2. 글로벌 트래픽 라우팅: Global Accelerator vs Route 53 ARC vs CloudFront

### 2.1 왜 DNS(Route 53)만으로는 1분 미만 페일오버가 어려운가?
- 전통적 Route 53 DNS Failover는 클라이언트 OS, 브라우저, ISP 로컬 리졸버가 **DNS TTL을 무시하고 캐싱**할 수 있어 전 세계 트래픽이 정상 리전으로 완전히 넘어가는 데 수 분~수십 분이 걸립니다.
- **AWS Global Accelerator**: 전 세계 Edge Location에서 **고정 Anycast IP 2개**로 TCP/UDP L4 트래픽을 받아 AWS 글로벌 사설 백본을 통해 정상 리전 ALB/NLB로 직접 터널링합니다. 헬스체크 실패 시 **DNS 캐시와 무관하게 30초 내외**로 정상 리전으로 트래픽을 즉시 우회하며, **Traffic Dial (0~100%)** 로 리전 간 카나리 전환도 지원합니다.
- **Amazon Route 53 ARC (Application Recovery Controller)**:
  - **Readiness Check**: DR 리전의 Auto Scaling 쿼터, KMS 키, DB 용량, 라우팅 테이블이 실제 페일오버 트래픽을 감당할 수 있는지 **사전 지속 검증**.
  - **Routing Control**: 극단적 리전 장애로 AWS 컨트롤 플레인이 마비되어도 고가용성 데이터 플레인 클러스터 API를 통해 리전 온/오프를 전환하며, **Safety Rules**로 두 리전이 동시에 꺼지는 사고를 원천 차단합니다.

### 2.2 Global Accelerator vs CloudFront 선택 매트릭스

| 구분 | Amazon CloudFront | AWS Global Accelerator |
| :--- | :--- | :--- |
| **계층 / 프로토콜** | **L7** (HTTP / HTTPS / WebSocket) | **L4** (TCP / UDP) |
| **캐싱 여부** | 엣지 로케이션에 정적/동적 응답 캐싱 | 캐싱 없음 (최적 경로 프록시 가속) |
| **고정 IP 제공** | 기본 동적 IP (별도 Static Anycast 유료 옵션) | **기본 2개 고정 Anycast IPv4 제공** |
| **최적 사용처** | 정적 자산, S3 다운로드, WAF 통합 웹/API, 미디어 스트리밍 | **비-HTTP(IoT MQTT, 게임 UDP, VoIP, 금융 FIX), 고정 IP 화이트리스트, 1분 미만 리전 페일오버** |

---

## 3. 글로벌 데이터베이스 & 스토리지 일관성 아키텍처

### 3.1 Aurora Global Database vs Aurora DSQL vs DynamoDB Global Tables

| 데이터베이스 | 데이터 모델 | 다중 리전 쓰기(Active-Active) | 복제 지연 & 일관성 | 최적 아키텍처 |
| :--- | :--- | :--- | :--- | :--- |
| **Aurora Global DB** | RDBMS (MySQL/PG) | **단일 Primary 쓰기** + Secondary **Write Forwarding** | 스토리지 레벨 **< 1초** 물리 복제 | 읽기 집중 글로벌 서비스, RPO 1초 / RTO < 1분 DR |
| **Aurora DSQL** *(신규)* | 서버리스 분산 SQL (PG 호환) | **진정한 Multi-Region Active-Active 쓰기** | **강한 ACID 일관성** (스냅샷 격리) | 인프라 관리 없는 글로벌 금융·결제·원장 동시 쓰기 |
| **DynamoDB Global Tables** | Key-Value / Document NoSQL | **진정한 Multi-Region Active-Active 쓰기** | ~1초 비동기 복제, **Last-Writer-Wins** (최종 일관성) | 초저지연(ms) 글로벌 세션, 장바구니, 게임 리더보드 |

### 3.2 Amazon S3 Multi-Region Access Points (MRAP) + CRR + RTC
- **동작 구조**:
  1. `us-east-1`, `eu-west-1`, `ap-northeast-2` 버킷을 하나의 글로벌 MRAP 엔드포인트(`*.accesspoint.s3-global.amazonaws.com`)로 묶습니다.
  2. **S3 Cross-Region Replication (CRR)** 양방향 복제 + **Replication Time Control (RTC)** 을 활성화해 객체의 99.99%가 **15분 이내(대부분 수 초)** 타 리전으로 복제되도록 SLA를 보장합니다.
  3. 리전 장애 시 MRAP **Failover Controls**로 수 분 내 Active 리전을 전환합니다(코드 변경 0줄).

### 3.3 AWS KMS Multi-Region Keys (`mrk-...`)
- 클라이언트 측 암호화(AWS Encryption SDK)나 DynamoDB Global Tables 클라이언트 암호화 시, 리전 A에서 `mrk-1234`로 암호화한 데이터를 리전 B의 동일한 키 물질을 가진 `mrk-1234` 복제 키로 **재암호화 없이 즉시 복호화**합니다.

---

## 4. 엔터프라이즈 복합 패턴 5대 치트시트 & 비동기·HPC 설계

<figure class="textbook-figure">
  <img src="./assets/images/06_sap_master_patterns.svg" alt="AWS SA Professional 실전 복합 아키텍처 5대 핵심 패턴 치트시트" />
  <figcaption><strong>[그림 4]</strong> SAP-C03 실전 복합 아키텍처 5대 핵심 패턴 (EventBridge Pipes · Step Functions Saga · VPC Lattice · FSx Lustre HPC · CloudFront OAC + Lambda@Edge)</figcaption>
</figure>

### 4.1 대규모 비동기 디커플링 & 분산 트랜잭션 (Saga Pattern)
1. **EventBridge Pipes**: SQS, Kinesis, DynamoDB Streams 등 소스에서 이벤트를 받아 **Event Filtering + Enrichment(Lambda/API Gateway) + Target(Step Functions)** 을 접착제 코드 없이 연결합니다.
2. **AWS Step Functions (Standard vs Express)**:
   - **Standard Workflow**: 최대 **1년** 실행, **Exactly-once** 실행 보장, 실행 이력 시각화 → **결제·주문·보상 트랜잭션(Saga Pattern)** 필수.
   - **Express Workflow**: 최대 **5분** 실행, 초당 10만 건+ 초고처리량, At-least-once → IoT 수집, 실시간 스트림 보강, 마이크로서비스 오케스트레이션.
3. **Amazon EventBridge Global Endpoints**: Route 53 헬스체크와 연동해 Primary 리전 장애 시 이벤트 수집을 Secondary 리전 Event Bus로 자동 페일오버합니다.

### 4.2 고성능 컴퓨팅 (HPC) & 대규모 파일 스토리지 결정 표

| 요구사항 | 최적 AWS 스토리지 / 네트워크 | 핵심 이유 |
| :--- | :--- | :--- |
| **수백 GB/s 초고속 병렬 연산 (ML 학습, 유전체, 금융 시뮬)** | **Amazon FSx for Lustre** + **EFA (Elastic Fabric Adapter)** | S3와 네이티브 연동(Lazy Loading) + POSIX 병렬 파일시스템 + OS 우회 RDMA 초저지연 노드 간 통신 |
| **Windows Active Directory + SMB/DFS-R 사내 파일 서버** | **Amazon FSx for Windows File Server** | AD 통합, NTFS ACL, Shadow Copies, Multi-AZ 자동 페일오버 |
| **엔터프라이즈 NetApp ONTAP / 멀티프로토콜(NFS+SMB)** | **Amazon FSx for NetApp ONTAP** | SnapMirror 온프렘 복제, 중복제거/압축, 멀티프로토콜 동시 접근 |
| **Linux 컨테이너(ECS/EKS)/Lambda 공유 POSIX 스토리지** | **Amazon EFS (Elastic File System)** | 서버리스 자동 확장, 다중 AZ 동시 마운트(`RWX`), EFS Access Points |

### 4.3 엔터프라이즈 배포 전략: Blue/Green · Canary · Immutable
- **CodeDeploy / ALB Weighted Target Groups**: Blue(v1) 90% → Green(v2) 10% 카나리 트래픽 분할 후 CloudWatch Alarm(`5xx > 1%`) 발생 시 1분 내 자동 롤백.
- **CloudFront OAC (Origin Access Control) + Signed URL / Signed Cookies**: S3 버킷을 완전 비공개로 두고 OAC로만 접근 허용(구 OAI는 SSE-KMS 및 최신 리전 미지원으로 폐기 대상!). 다수 파일(HLS 동영상 스트리밍 세그먼트 등) 권한 제어 시 **Signed Cookies**를 사용합니다.


---

## 5. 실전 Multi-Region Active-Active & 초고속 DR 심화 설계 (Deep-Dive)

### 5.1 Multi-Region Active-Active 인증·세션·충돌 해결 아키텍처

단순히 컴퓨트와 DB를 두 리전에 띄우는 것만으로는 진정한 Active-Active가 완성되지 않습니다. **사용자 세션, 상태 비저장 JWT, 쓰기 충돌(Write Conflict), 멱등성(Idempotency)** 까지 해결해야 합니다.

| 계층 | Active-Active 설계 난제 | 엔터프라이즈 표준 해법 |
| :--- | :--- | :--- |
| **DNS / 라우팅** | 리전 장애 시 DNS 캐싱으로 인한 수 분간 에러 | **AWS Global Accelerator** (Anycast 2개 IP, 30초 내 헬스체크 우회) + **Route 53 ARC** (Safety Rules) |
| **웹 세션 / 캐시** | 서울 리전 로그인 후 장애로 도쿄 리전 전환 시 로그아웃됨 | **Stateless JWT (KMS Multi-Region Key 서명)** 또는 **DynamoDB Global Tables 세션 스토어** (ElastiCache는 리전 간 네이티브 Active-Active 미지원!) |
| **트랜잭션 DB** | 두 리전에서 동시에 같은 행(Row) UPDATE 시 데이터 유실 | **Aurora DSQL** (다중 리전 강한 ACID 일관성) 또는 **DynamoDB Global Tables** (Last-Writer-Wins + 조건부 쓰기 설계) |
| **객체 스토리지** | 리전 A에 업로드 직후 리전 B 사용자가 즉시 조회 | **S3 MRAP + 양방향 CRR + RTC (15분 SLA)** + 업로드 직후엔 원본 리전 우선 읽기 Fallback |
| **결제/주문 멱등성** | 네트워크 재시도나 페일오버 중 중복 결제 요청 발생 | API Gateway/Lambda에서 `Idempotency-Key` 헤더를 **DynamoDB Global Tables 조건부 쓰기(`attribute_not_exists`)** 로 원자적 검증 |

### 5.2 Amazon S3 MRAP Failover Control & Route 53 ARC 실전 CLI

```bash
# 1. S3 MRAP 라우팅 상태 확인 (Active-Active vs Active-Passive 전환)
aws s3control get-multi-region-access-point-routes \
  --account-id 123456789012 \
  --mrap global-app-data-mrap

# 2. 리전 장애 시 2분 이내에 us-east-1(0%) -> ap-northeast-2(100%)로 트래픽 즉시 전환!
aws s3control submit-multi-region-access-point-routes \
  --account-id 123456789012 \
  --mrap global-app-data-mrap \
  --route-updates '[{"Bucket":"prod-us-east-1","TrafficDialPercentage":0},{"Bucket":"prod-ap-northeast-2","TrafficDialPercentage":100}]'
```

### 5.3 대규모 이벤트 드리븐 Saga 패턴 (Step Functions + 보상 트랜잭션)

분산 마이크로서비스에서 2PC(Two-Phase Commit)는 확장성 병목을 일으키므로 **Saga 패턴(순방향 실행 + 실패 시 역방향 보상 트랜잭션)** 을 사용합니다.

```
[1. 주문 생성 (Pending)] ──▶ [2. 재고 차감] ──▶ [3. 결제 승인] ──▶ [4. 주문 확정 (Confirmed)]
                                  │ 실패              │ 실패
                                  ▼                   ▼
                         [주문 취소 보상] ◀── [재고 복구 보상]
```
- **구현 핵심**: 반드시 **Step Functions Standard Workflow** (`Catch` 블록으로 보상 상태 연결) + 각 Lambda/ECS 태스크의 **멱등성 보장** + **DLQ(SQS)** 를 결합합니다.

### 5.4 컨테이너 & 서버리스 대규모 동시성 제어 (Lambda · ECS · EKS)

1. **AWS Lambda Concurrency & SnapStart**:
   - **Reserved Concurrency**: 특정 중요 함수에 동시성 슬롯을 영구 예약(계정 기본 1,000 한도에서 차감)하고, 동시에 **최대 동시성 상한선(Throttle Cap)** 으로 다운스트림 RDS 보호.
   - **Provisioned Concurrency**: Cold Start 0ms가 필요한 결제/인증 API에 사전 초기화 컨테이너 상시 대기(비용 발생).
   - **Lambda SnapStart**: Java/Python/.NET 함수의 초기화 스냅샷(MicroVM Firecracker)을 캐싱해 추가 비용 없이 Cold Start를 10배 이상 단축.
2. **Amazon EKS 대규모 확장 아키텍처**:
   - **Karpenter**: 기존 Cluster Autoscaler보다 수십 초 빠르게 워크로드 Pod 스펙에 딱 맞는 EC2(Spot/On-Demand/Graviton 혼합)를 직접 프로비저닝·통합(Consolidation)해 컴퓨트 비용을 최대 40% 절감.
   - **VPC CNI Prefix Delegation**: ENI당 보조 IP 개수 한계를 극복해 단일 노드(`c6i.xlarge` 등)에 110개 이상의 Pod를 배치할 수 있게 `/28` IPv4 프리픽스를 할당.


---

## 6. 엔터프라이즈 데이터 · 메시징 · 미디어 · GenAI 신규 솔루션 심층 설계

### 6.1 대규모 데이터 레이크하우스 & Zero-ETL 통합 패턴

엔터프라이즈에서 운영 DB(OLTP)의 데이터를 분석 웨어하우스(OLAP)로 실시간 동기화할 때, 전통적인 Glue/Airflow 배치 ETL은 지연시간(Latency)과 운영 복잡성이 큽니다. `SAP-C03`에서는 요구사항에 따라 3가지 패턴을 정확히 구분해야 합니다.

| 요구사항 | 최적 아키텍처 패턴 | 핵심 장단점 및 제약 조건 |
| :--- | :--- | :--- |
| **Aurora/RDS/DynamoDB → Redshift/OpenSearch 실시간 복제 (코드 0줄)** | **AWS Zero-ETL Integration** | 수 초 이내 복제, Glue ETL 스크립트 관리 불필요. 단, 복잡한 다중 테이블 조인/변환이 필요하면 부적합 |
| **실시간 스트림 변환 + 다중 타겟 (S3 Iceberg + Redshift + OpenSearch)** | **Kinesis Data Streams / MSK → Managed Service for Apache Flink → Data Firehose** | 1초 미만 윈도우 집계·조인·이상 탐지 가능, Apache Iceberg 테이블 직접 적재 |
| **다중 기업 간 원본 노출 없는 공동 데이터 분석** | **AWS Clean Rooms** | 파트너사와 S3/Glue 테이블을 직접 복제하지 않고 차분 프라이버시 + SQL 분석 규칙으로 협업 |
| **페타바이트급 S3 데이터 레이크 세밀한 컬럼/행 권한 제어** | **AWS Lake Formation** | IAM만으로는 불가능한 테이블/컬럼/행/셀 단위 RBAC + Tag-Based Access Control (LF-Tags) |

### 6.2 CloudFormation · CDK · Blue/Green 배포 자동화 심화

1. **CloudFormation StackSets vs Nested Stacks vs Stack Exports (`Fn::ImportValue`)**:
   - **Nested Stacks**: 단일 계정·단일 리전 내에서 재사용 가능한 하위 템플릿을 모듈화(단, 중첩 깊이 및 템플릿 크기 제한).
   - **Cross-Stack References (`Export` + `Fn::ImportValue`)**: 네트워크 스택이 `VPC-ID`를 Export하면 앱 스택이 Import합니다. **주의: 앱 스택이 Import하고 있는 동안에는 네트워크 스택의 해당 Export 값을 삭제하거나 수정할 수 없습니다!** (유연한 결합에는 **SSM Parameter Store**에 저장하고 `resolve:ssm`으로 참조하는 것이 모범 답안!)
   - **CloudFormation Custom Resources (`AWS::CloudFormation::CustomResource`)**: CloudFormation이 기본 지원하지 않는 서드파티 API 호출, ACM 인증서 검증 대기, DB 초기 스키마 시딩 시 Lambda/SNS를 트리거해 프로비저닝을 자동화합니다.

### 6.3 고성능 파일 시스템 & 엣지/IoT 하이브리드 아키텍처

```
[공장/지사 온프레미스]                    [AWS 리전]
  ├── [AWS Outposts] ──(< 5ms 로컬 지연)──▶ [로컬 EC2/EKS/RDS] ──▶ [리전 S3/CloudWatch]
  ├── [Storage Gateway (File/Volume)] ──(로컬 SSD 캐시)──▶ [Amazon S3]
  └── [IoT Greengrass (엣지 추론)] ──(MQTT/TLS)──▶ [IoT Core] ──▶ [Timestream / Kinesis]
```

* **Amazon Timestream vs Cloud Bigtable/InfluxDB**: 초당 수백만 건의 IoT 시계열 센서 데이터를 수집할 때 메모리 티어(최근 데이터 ms 조회) + 마그네틱 티어(과거 데이터 저비용 압축)를 자동 관리하는 서버리스 시계열 DB인 **Amazon Timestream**을 우선 고려합니다.
* **AWS IoT Greengrass**: 인터넷이 간헐적으로 끊기는 공장/선박/차량 엣지 게이트웨이에서 로컬 Lambda 함수와 ML 추론 모델을 실행하고, 연결 복구 시 AWS IoT Core와 상태를 자동 동기화합니다.

### 6.4 엔터프라이즈 GenAI (Amazon Bedrock) 보안 & RAG 아키텍처 설계

1. **Bedrock VPC PrivateLink + Guardrails**:
   - 프롬프트와 사내 기밀 문서가 퍼블릭 인터넷을 절대 타지 않도록 **`com.amazonaws.<region>.bedrock-runtime` Interface VPC Endpoint** 를 구성합니다.
   - **Bedrock Guardrails** 로 PII(주민번호, 카드번호) 자동 마스킹, 금지 주제(투자 자문, 경쟁사 언급) 차단, **Contextual Grounding** 으로 RAG 검색 결과에 없는 환각(Hallucination) 출력을 차단합니다.
2. **Cross-Region Inference Profile**: 단일 리전의 분당 토큰 한도(TPM) 스로틀링(`ThrottlingException`)을 방지하기 위해 동일 권역 내 타 리전 용량으로 자동 분산 라우팅합니다.

### 6.5 대규모 서버리스 워크플로우: Step Functions Distributed Map & EventBridge Scheduler

- **Step Functions Distributed Map**: S3에 저장된 **1,000만 개의 CSV/JSON/이미지 파일**을 별도 EMR/Spark 클러스터 없이 최대 **10,000개의 병렬 Lambda 실행**으로 처리하고 결과를 S3에 집계합니다 (`MaxConcurrency`로 다운스트림 DB 보호).
- **Amazon EventBridge Scheduler**: 구식 EventBridge Rules(계정당 300개 제한)를 대체해 **수백만 개의 일회성/반복(Cron+타임존+DST 지원) 스케줄**을 관리하며, 유연한 시간 창(Flexible Time Window)으로 트래픽 스파이크를 분산합니다.

### 6.6 Multi-Region Web Application 보안 4중 방어선 (CloudFront + WAF + Shield + Cognito)

1. **Edge Layer**: **CloudFront** + **AWS Shield Advanced** (DDoS L3/L4/L7 자동 완화 + 24/7 SRT 지원 + DDoS 과금 보호) + **AWS WAF** (Bot Control, Rate-Based Rule: 5분당 IP별 요청 제한, Managed Rules).
2. **Origin Protection**: S3 오리진은 **OAC (Origin Access Control)** 로 퍼블릭 차단, ALB 오리진은 **CloudFront Prefix List (`com.amazonaws.global.cloudfront.origin-facing`)** + **커스텀 비밀 헤더(`X-Origin-Verify`)** 로 CloudFront를 우회한 직접 ALB 공격 원천 차단!
3. **Auth Layer**: **Amazon Cognito User Pools** (MFA + Adaptive Authentication) 또는 외부 SAML/OIDC IdP.
4. **API Layer**: **API Gateway** Usage Plan / Throttling + Request Validation (백엔드 Lambda 호출 전 잘못된 JSON 스키마 사전 차단).

### 6.7 Domain 2 실전 아키텍처 의사결정 심화 Q&A 5선

| 실전 시험 시나리오 | 핵심 제약 조건 | 정답 아키텍처 & 이유 |
| :--- | :--- | :--- |
| **1. 글로벌 금융 원장 시스템: 서울·도쿄·버지니아 3개 리전에서 동시 쓰기 + 강한 ACID 일관성 + 최소 운영 부담** | Multi-Region Active-Active Write + Strong Consistency | **Amazon Aurora DSQL** + **Global Accelerator** (Aurora Global DB는 단일 Primary 쓰기 한정, DynamoDB는 최종 일관성) |
| **2. 전 세계 100개국에 실시간 UDP 게임 패킷 전송 + 고정 IP 화이트리스트 + 30초 내 리전 페일오버** | Non-HTTP(UDP) + Static IP + Sub-minute Failover | **AWS Global Accelerator** (CloudFront는 HTTP/HTTPS 전용, Route 53 DNS는 TTL 캐시 지연) |
| **3. S3에 매일 500만 개 이미지가 올라오며, 이를 병렬 리사이징·OCR 처리 후 결과 저장 (서버 관리 X)** | 수백만 파일 병렬 서버리스 오케스트레이션 | **Step Functions Distributed Map** (S3 Inventory/List → 최대 10,000 병렬 Lambda) |
| **4. 200명이 동시에 접속하는 사내 AI 챗봇: 사내 SharePoint/S3 문서를 권한(ACL)에 맞게 검색하되 환각 차단** | ACL 준수 엔터프라이즈 RAG + 환각 방어 | **Amazon Q Business** (40+ 커넥터 ACL 자동 상속) 또는 **Bedrock Knowledge Bases + Guardrails (Contextual Grounding)** |
| **5. 다중 리전 S3 버킷 간 RPO 15분 이하 복제 SLA 보장 + 장애 시 코드 변경 없이 타 리전 버킷으로 자동 전환** | 15분 복제 SLA + 단일 글로벌 엔드포인트 | **S3 MRAP + 양방향 CRR + S3 Replication Time Control (RTC)** |


---

## 7. Multi-Region Active-Active 실전 아키텍처 블루프린트 (End-to-End Blueprint)

### 7.1 글로벌 핀테크 결제 플랫폼 참조 아키텍처 (RTO < 30초, RPO ~ 0)

글로벌 3개 대륙(`us-east-1`, `eu-west-1`, `ap-northeast-2`)에서 동시 트래픽을 처리하며, 단일 리전 전체 장애(Region-wide Outage) 시에도 무중단으로 살아남는 엔터프라이즈 표준 청사진입니다.

```
[글로벌 사용자]
     │
     ├──(HTTP/S 웹/정적/API)──▶ [CloudFront + WAF + Shield Advanced]
     │                                 │ (Origin Failover Group: Primary ALB -> Secondary ALB)
     └──(고정 IP / 비-HTTP / 30초 Failover)──▶ [AWS Global Accelerator (Anycast 2 IP)]
                                                       │ (Traffic Dial 100% / Route 53 ARC)
                             ┌─────────────────────────┴─────────────────────────┐
                             ▼                                                   ▼
                  [Region A: ap-northeast-2]                          [Region B: us-east-1]
                  - EKS (Karpenter) / ECS Fargate                     - EKS (Karpenter) / ECS Fargate
                  - Aurora DSQL (Multi-Region Strong ACID)            - Aurora DSQL (동시 Active-Active 쓰기!)
                  - DynamoDB Global Tables (세션/멱등성 키)            - DynamoDB Global Tables (자동 복제)
                  - S3 MRAP + 양방향 CRR + RTC (<15m SLA)              - S3 MRAP + 양방향 CRR + RTC
                  - KMS Multi-Region Key (mrk-...)                    - KMS Multi-Region Key (mrk-...)
```

### 7.2 Aurora Global Database vs DynamoDB Global Tables 장애 전환(Failover) 절차 비교

| 단계 | Aurora Global Database (Managed Planned vs Unplanned) | DynamoDB Global Tables |
| :--- | :--- | :--- |
| **1. 정상 운영** | Primary 리전 1곳만 쓰기, Secondary는 읽기 전용(또는 Write Forwarding) | 모든 리전이 독립적으로 동시 읽기/쓰기 처리 (RPO ~1초 비동기) |
| **2. 장애 감지** | Route 53 ARC / CloudWatch Alarm으로 Primary 리전 불능 판단 | 별도 DB 승격 불필요! 앱 트래픽만 정상 리전으로 우회 |
| **3. 전환 실행** | **Planned Failover (Switchover)**: `failover-global-cluster` (RPO **0**, 1분 내 완료)<br>**Unplanned Failover**: `remove-from-global-cluster`로 Secondary 승격 (RPO ~1초) | **전환 시간 0초** (Global Accelerator가 30초 내 앱 트래픽만 정상 리전으로 이동) |
| **4. 복구 후 원복** | 기존 Primary는 구 클러스터가 되므로 새로 Global DB에 재합류(Rebuild) 필요 | 장애 리전 복구 즉시 밀린 변경분 자동 동기화(Eventual Consistency) |

### 7.3 Step Functions Saga 패턴 실전 ASL (Amazon States Language) 구조

```json
{
  "Comment": "Order Payment Saga with Compensation",
  "StartAt": "ReserveInventory",
  "States": {
    "ReserveInventory": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "reserve-inventory", "Payload.$": "$" },
      "Catch": [{ "ErrorEquals": ["States.ALL"], "Next": "OrderFailed" }],
      "Next": "ChargePayment"
    },
    "ChargePayment": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "charge-payment", "Payload.$": "$" },
      "Retry": [{ "ErrorEquals": ["TransientError"], "IntervalSeconds": 2, "MaxAttempts": 3, "BackoffRate": 2.0 }],
      "Catch": [{ "ErrorEquals": ["States.ALL"], "Next": "CompensateInventory" }],
      "Next": "OrderConfirmed"
    },
    "CompensateInventory": {
      "Type": "Task",
      "Resource": "arn:aws:states:::lambda:invoke",
      "Parameters": { "FunctionName": "release-inventory", "Payload.$": "$" },
      "Next": "OrderFailed"
    },
    "OrderConfirmed": { "Type": "Succeed" },
    "OrderFailed": { "Type": "Fail", "Error": "SagaRolledBack" }
  }
}
```

### 7.4 대규모 컨테이너(EKS/ECS) · 서버리스 아키텍처 트레이드오프 심화

1. **AWS Fargate vs EC2 Launch Type (ECS/EKS)**:
   - **Fargate**: 서버 패치/AMI 관리 0, 태스크 단위 격리(보안 우수), 예측 가능한 중·소규모 및 스파이크 워크로드에 최적. 단, GPU 워크로드·특권 데몬셋·초저가 장기 대용량 배치에는 EC2가 유리.
   - **Fargate Spot**: 내결함성 컨테이너 배치/CI 러너 실행 시 Fargate 대비 **최대 70% 추가 절감**.
2. **Amazon API Gateway Throttling & Caching & Private Integration**:
   - 백엔드 마이크로서비스(ALB/NLB)를 퍼블릭에 노출하지 않고 API Gateway에서 연결할 때는 **VPC Link** 를 사용합니다 (REST API는 NLB 필요, HTTP API는 ALB/NLB/Cloud Map 직접 연결 가능!).
   - **Burst Limit (계정 리전당 5,000) & Rate Limit (10,000 RPS)**: 특정 고객사(Tenant)가 전체 API 한도를 독식하지 않도록 **API Key + Usage Plan (고객별 RPS/일일 할당량)** 을 적용합니다.

### 7.5 대용량 미디어 · 스트리밍 · IoT 실시간 파이프라인 설계

* **실시간 비디오 온디맨드(VOD) & 라이브 스트리밍**:
  - S3 업로드 → EventBridge → **AWS Elemental MediaConvert** (HLS/DASH 다중 해상도 트랜스코딩) → S3 → **CloudFront + Signed Cookies** (구독자만 수천 개 `.ts` 세그먼트 재생 허용!).
* **실시간 수백만 IoT 텔레메트리**:
  - 디바이스(MQTT/mTLS X.509 인증서) → **AWS IoT Core** (Rules Engine) → **Kinesis Data Streams** → **Managed Service for Apache Flink** (1분 슬라이딩 윈도우 이상 탐지) → **Amazon Timestream** (시계열 저장) + **SNS/EventBridge** (즉시 경보).

### 7.6 CloudFormation Custom Resource & Drift Prevention 심화

- **DeletionPolicy (`Retain` / `Snapshot`) & UpdateReplacePolicy**: 운영 RDS·S3·DynamoDB 리소스에는 반드시 `DeletionPolicy: Retain` (또는 `Snapshot`)을 선언해, 실수로 Stack을 삭제하거나 리소스 교체 업데이트가 발생해도 데이터가 영구 손실되지 않도록 보호합니다.
- **Stack Policy**: 프로덕션 스택 업데이트 시 실수로 핵심 DB(`AWS::RDS::DBCluster`)가 교체(Replace)되지 않도록 `Deny Update:Replace` 스택 정책을 부착합니다.


---

## 8. 대규모 분산 시스템 · 데이터 레이크 · 네트워킹 신규 설계 심화 (30,000자+ 완결)

### 8.1 고가용성 배치 · HPC · ML 분산 학습 아키텍처 심화

대규모 유전체 분석, 금융 몬테카를로 리스크 시뮬레이션, 3D 렌더링, 대규모 LLM 파인튜닝을 위한 **AWS Batch + FSx for Lustre + EFA + Spot Fleet** 통합 청사진입니다.

```
[S3 Raw Data Lake (Parquet/FASTQ)]
       │ (Data Repository Association: Lazy Loading & Auto Export)
       ▼
[Amazon FSx for Lustre (Scratch vs Persistent SSD)] ◀── 수백 GB/s 병렬 POSIX 파일시스템
       │
       ├── [AWS Batch Managed Compute Environment]
       │      ├── Allocation Strategy: SPOT_CAPACITY_OPTIMIZED (중단율 최저 Spot 풀 자동 선택!)
       │      ├── Cluster Placement Group + EFA (OS 우회 RDMA, 100~400 Gbps 노드 간 초저지연)
       │      └── Multi-Node Parallel Jobs (MPI) / Array Jobs (수만 개 독립 작업 병렬)
       ▼
[결과물 S3 자동 Export] ──▶ [FSx Lustre 클러스터 자동 삭제 (비용 0원화!)]
```

* **Batch Allocation Strategy 핵심 차이**:
  - `BEST_FIT_PROGRESSIVE`: 비용이 가장 싼 Spot 풀 선택.
  - **`SPOT_CAPACITY_OPTIMIZED` / `PRICE_CAPACITY_OPTIMIZED` (실무·시험 권장!)**: Spot 중단(Interruption) 확률이 가장 낮은 가용 용량 풀을 우선 선택해 장시간 배치 작업의 재실행 낭비를 방지합니다.

### 8.2 실시간 데이터 분석 & 스트리밍 3대 아키텍처 정밀 비교

| 요구사항 | 최적 스트리밍 파이프라인 | 핵심 설계 포인트 & 시험 함정 |
| :--- | :--- | :--- |
| **1. 초당 100만 건 IoT/클릭스트림 → S3 Data Lake (Apache Iceberg) 적재** | **Kinesis Data Streams (On-Demand)** → **Amazon Data Firehose** → **S3 (Iceberg / Parquet)** | Firehose는 최소 60초/1MB 버퍼링 후 S3로 적재(동적 파티셔닝 지원) — 별도 소비자 코드 0줄! |
| **2. 실시간 사기 탐지 (최근 5분간 동일 카드 3개 국가 결제 시 1초 내 차단)** | **Kinesis / MSK** → **Managed Service for Apache Flink** → **EventBridge / Lambda** | Flink의 상태 저장 **Sliding/Tumbling Window** 로 서브초 단위 집계 및 체크포인트 S3 저장 |
| **3. 기존 온프렘 Kafka (Spring Kafka/Debezium) 무수정 클라우드 이전** | **Amazon MSK (Provisioned/Serverless)** + **MSK Connect** | **MirrorMaker 2** 로 온프렘 Kafka 토픽/오프셋을 MSK로 무중단 복제 |

### 8.3 AWS AppSync (GraphQL) & Real-Time Subscription 패턴

- 다중 데이터 소스(DynamoDB, Aurora Serverless, OpenSearch, Lambda, HTTP)를 단일 **GraphQL API** 로 통합하고, 모바일/웹 클라이언트에게 **WebSocket 기반 실시간 데이터 구독(Subscriptions)** 과 오프라인 동기화(Conflict Detection)를 서버리스로 제공합니다.
- 인증 모드 5종 동시 지원: **Cognito User Pools**, **IAM**, **OIDC**, **AWS Lambda Authorizer**, **API Key**.

### 8.4 CloudFront + Lambda@Edge vs CloudFront Functions 실전 코드 패턴

```javascript
// [CloudFront Functions (Viewer Request)] 1ms 미만 초고속 실행: A/B 테스트 쿠키 라우팅 & 보안 헤더 주입
function handler(event) {
    var request = event.request;
    var headers = request.headers;
    // Accept-Language 또는 쿠키 기반 동적 오리진 경로 분기
    if (!request.cookies['ab-group']) {
        var group = Math.random() < 0.1 ? 'canary' : 'control';
        request.uri = '/' + group + request.uri;
    }
    return request;
}
```

* **언제 Lambda@Edge를 써야 하는가?**:
  - 요청 본문(Body) 접근, 외부 DynamoDB/Secrets Manager 네트워크 호출, 이미지 동적 리사이징(Sharp), SSR(Server-Side Rendering), 또는 **Origin Request / Origin Response** 단계에서 오리진 응답을 가공할 때는 반드시 **Lambda@Edge** 를 선택합니다 (CloudFront Functions는 네트워크 호출·파일시스템·Body 접근 불가!).

### 8.5 엔터프라이즈 B2B 파일 전송 & API 통합: Transfer Family · API Gateway · SQS

1. **AWS Transfer Family (SFTP / FTPS / AS2)**:
   - 금융/유통 B2B 파트너가 SFTP로 파일을 올리면 즉시 S3에 저장되고 **Transfer Family Managed Workflows** 가 파일을 PGP 복호화 → Malware 스캔 → 대상 버킷 이동까지 서버리스로 처리합니다.
   - 보안 강화: 퍼블릭 엔드포인트 대신 **VPC Endpoint + NLB(Elastic IP 고정)** 로 특정 파트너 IP만 Security Group으로 허용합니다.
2. **Amazon SQS Large Payload (Extended Client Library)**:
   - SQS/SNS 메시지 최대 크기는 **256KB** 입니다. 10MB~2GB 대용량 페이로드를 비동기 큐에 넣어야 할 때는 **Amazon SQS Extended Client Library** 를 사용해 실제 본문은 S3에 올리고 SQS에는 **S3 포인터(버킷/키)** 만 전달합니다.

### 8.6 Multi-Region 데이터 정합성 & 장애 복구 최종 체크리스트

| 점검 항목 | Single-Region Multi-AZ | Multi-Region Active-Active |
| :--- | :--- | :--- |
| **DNS / 진입점** | Route 53 Alias → ALB / CloudFront | **Global Accelerator** (Anycast) + **Route 53 ARC** |
| **관계형 DB** | RDS Multi-AZ Cluster / Aurora Multi-AZ | **Aurora DSQL** (동시 쓰기) 또는 **Aurora Global DB** (Write Forwarding) |
| **NoSQL / 세션** | DynamoDB + ElastiCache (Multi-AZ) | **DynamoDB Global Tables** (ElastiCache는 리전 간 Active-Active 불가!) |
| **객체 스토리지** | S3 (기본 3개 이상 AZ 자동 분산) | **S3 MRAP + 양방향 CRR + RTC (<15분 SLA)** |
| **암호화 키** | KMS Single-Region CMK | **KMS Multi-Region Keys (`mrk-...`)** |
| **비밀 정보** | Secrets Manager | **Secrets Manager Multi-Region Replication** |


---

## 9. 실전 Multi-Region 서버리스 · API · 데이터베이스 복합 아키텍처 사례 연구

### 9.1 글로벌 SaaS 멀티테넌트 격리 모델 3단계 (Silo · Bridge · Pool)

엔터프라이즈 B2B SaaS를 설계할 때 규정 준수(HIPAA/금융), 비용, 노이지 네이버(Noisy Neighbor) 방지 수준에 따라 3가지 테넌트 격리 모델을 조합합니다.

| 모델 | 컴퓨트/스토리지 격리 | 장점 & 단점 | 적용 대상 |
| :--- | :--- | :--- | :--- |
| **Silo Model** | 테넌트마다 **독립 AWS 계정 / VPC / RDS** | 완벽한 보안·규제 격리, 개별 과금 용이 / 운영 복잡·비용 최대 | 대형 금융사, 정부/국방 엔터프라이즈 고객 |
| **Bridge Model** | 컴퓨트는 공유(ECS/EKS) + **DB/스키마만 테넌트별 분리** | 비용과 격리의 균형 | 중견 B2B 고객 (데이터 물리/논리 분리 요구) |
| **Pool Model** | 컴퓨트·DB 모두 공유 (**DynamoDB/Aurora에 `tenant_id` 파티션 키**) | **최저 원가, 초고속 온보딩** / IAM Session Policy로 테넌트 간 데이터 접근 차단 필수! | 중소기업/스타트업/무료 플랜 대량 테넌트 |

* **Pool Model DynamoDB 테넌트 격리 실전 IAM 조건 (`LeadingKeys`)**:
  ```json
  {
    "Effect": "Allow",
    "Action": ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:Query"],
    "Resource": "arn:aws:dynamodb:ap-northeast-2:123456789012:table/MultiTenantOrders",
    "Condition": {
      "ForAllValues:StringEquals": {
        "dynamodb:LeadingKeys": ["${aws:PrincipalTag/TenantId}"]
      }
    }
  }
  ```

### 9.2 대용량 비동기 이벤트 폭주(Burst) 방어: SQS + Lambda + DynamoDB + CloudFront Waiting Room

- **시나리오**: 티켓팅/한정판 드롭 오픈 정각에 초당 50만 명의 동시 접속자가 몰릴 때, 오리진 ALB와 RDS가 즉시 붕괴하지 않도록 4단계 보호막을 설계합니다.
  1. **CloudFront + Virtual Waiting Room (Edge 대기열)**: CloudFront Functions/Lambda@Edge가 JWT 대기열 토큰을 검증해, 토큰 없는 사용자는 S3 정적 대기실 페이지로 우회시키고 분당 허용 인원만 오리진 통과.
  2. **API Gateway + SQS Buffer**: 통과된 주문 요청을 동기 DB 쓰기 대신 **SQS FIFO (`MessageGroupId = event_id`)** 에 즉시 적재 후 `202 Accepted` 반환.
  3. **Lambda Reserved Concurrency**: 소비 Lambda의 동시성을 DB가 감당 가능한 수준(예: 100)으로 제한해 다운스트림 보호.
  4. **DynamoDB On-Demand + Pre-warmed Capacity**: 사전 워밍된 DynamoDB 테이블에서 조건부 쓰기(`attribute_not_exists`)로 재고 차감 100% 정합성 보장.

### 9.3 엔터프라이즈 GraphQL + Event-Driven 실시간 알림 아키텍처
- 모바일/웹 클라이언트가 주문 상태 변경을 1초 내에 수신해야 할 때 폴링(Polling) 대신 **DynamoDB Streams → EventBridge Pipes → Lambda → AWS AppSync (Mutation/Subscription)** 로 연결하면, 수백만 동시 접속 WebSocket 세션을 서버 관리 없이 자동 확장할 수 있습니다.


---

## 10. SAP-C03 Domain 2 실전 아키텍처 심층 CLI · CloudFormation · 트러블슈팅 부록 (30,000자+ 완결)

### 10.1 Amazon Aurora DSQL vs Aurora Global DB 실전 연결 & 페일오버 설계
- **Aurora DSQL**은 IAM 기반 토큰 인증(`dsql:DbConnectAdmin`, `dsql:DbConnect`)만 지원하며 정적 DB 비밀번호를 제거할 수 있습니다. 다중 리전 엔드포인트에 연결할 때는 클라이언트 SDK가 AWS SigV4 토큰을 자동 갱신하고, 리전 장애 시 Global Accelerator 또는 Route 53 헬스체크가 정상 리전의 DSQL 클러스터 엔드포인트로 즉시 트래픽을 전환합니다.
- **Aurora Global Database Planned Switchover CLI**:
  ```bash
  # 무손실(RPO=0) 계획된 리전 전환: Secondary를 새 Primary로 승격
  aws rds switchover-global-cluster \
    --global-cluster-identifier prod-global-aurora \
    --target-db-cluster-identifier arn:aws:rds:us-east-1:123456789012:cluster:prod-aurora-us-east
  ```

### 10.2 EventBridge Pipes + Enrichments + SQS DLQ 실전 구성 패턴
- **EventBridge Pipes** 는 소스(DynamoDB Streams / Kinesis / SQS)에서 이벤트를 폴링할 때 **Filter Criteria** 로 불필요한 이벤트(예: `status != "PAID"`)를 90% 걸러내어 **Enrichment(Lambda/API Destination) 및 Target(Step Functions) 호출 비용을 1/10로 줄입니다.**
- **Batching & Concurrency**: Pipes의 `BatchSize` 와 `MaximumBatchingWindowInSeconds` 를 조절해 다운스트림 처리 효율을 극대화하고, 실패한 배치는 반드시 `DeadLetterConfig` (SQS/SNS)로 보내 데이터 유실을 방지합니다.

### 10.3 대규모 IoT · 엣지 · 하이브리드 컴퓨트 선택 기준 요약
| 요구사항 | 최적 서비스 | 핵심 이유 |
| :--- | :--- | :--- |
| **온프렘 데이터센터 내 AWS API/EC2/RDS 5ms 이하 로컬 실행** | **AWS Outposts** | AWS 하드웨어 랙을 사내 DC에 설치, 로컬 S3/EBS/RDS 지원 |
| **대도시(비-AWS 리전 도시) 최종 사용자 10ms 미만 응답** | **AWS Local Zones** | 통신/게임/미디어 렌더링용 초저지연 VPC 서브넷 확장 |
| **5G 모바일 기지국 내 자율주행/AR 초저지연 추론** | **AWS Wavelength** | 통신사 5G MEC 내부에 임베드 (인터넷 홉 제거) |
| **수백만 IoT 센서 MQTT 수집 + 오프라인 엣지 ML 추론** | **AWS IoT Core + IoT Greengrass** | 단절 시 엣지 로컬 실행 후 재연결 시 자동 동기화 |

### 10.4 Domain 2 최종 합격 체크리스트
- [ ] **글로벌 L4/고정 IP/30초 페일오버** → `AWS Global Accelerator` + `Route 53 ARC`
- [ ] **다중 리전 Active-Active RDBMS** → `Aurora DSQL` (강한 ACID) / NoSQL → `DynamoDB Global Tables`
- [ ] **다중 리전 S3 15분 복제 SLA** → `S3 MRAP` + 양방향 `CRR` + `S3 RTC`
- [ ] **보상 트랜잭션(Saga)** → `Step Functions Standard Workflow` (`Catch` 보상 상태)
- [ ] **수백만 S3 파일 병렬 처리** → `Step Functions Distributed Map`
