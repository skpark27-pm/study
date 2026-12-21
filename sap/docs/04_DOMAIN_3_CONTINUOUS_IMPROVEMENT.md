# ⚙️ Domain 3: 기존 솔루션 지속 개선 — 운영 자동화 · 성능 · 엔터프라이즈 FinOps (25%)

> **핵심 목표**: 이미 운영 중인 수백 개 AWS 계정의 아키텍처를 CloudFormation StackSets·Systems Manager·Service Catalog로 자동화하고, 병목 구간을 정밀 튜닝하며, Compute Optimizer·Savings Plans Discount Sharing·CUR 기반 FinOps로 비용 효율을 극대화합니다.

<figure class="textbook-figure">
  <img src="./assets/images/05_sap_ops_finops_automation.svg" alt="멀티 계정 운영 자동화 및 엔터프라이즈 FinOps 지속 개선" />
  <figcaption><strong>[그림 5]</strong> CloudFormation StackSets · Systems Manager Auto-Remediation · Compute Optimizer · Savings Plans Discount Sharing 통합 운영/FinOps 파이프라인</figcaption>
</figure>

---

## 1. 멀티 계정 운영 우수성 & Infrastructure as Code 자동화

### 1.1 CloudFormation StackSets (`SERVICE_MANAGED` vs `SELF_MANAGED`)

| 비교 항목 | `SERVICE_MANAGED` (조직 권장 표준) | `SELF_MANAGED` |
| :--- | :--- | :--- |
| **배포 대상 지정** | **Organizations OU ID** 단위 지정 | 개별 AWS 계정 ID 목록 수동 관리 |
| **신규 계정 자동화** | **`AutoDeployment` 활성화 시 OU 편입 즉시 자동 배포**, 탈퇴 시 자동 삭제 | 수동으로 Stack Instance 추가/삭제 필요 |
| **사전 IAM Role 설정** | 불필요 (Organizations 신뢰 통합 자동 처리) | 각 대상 계정에 `AWSCloudFormationStackSetExecutionRole` 사전 생성 필수 |
| **위임 관리자 지원** | 가능 (`--call-as DELEGATED_ADMIN`) | Management/개별 계정에서만 실행 |

* **StackSets 안전 롤아웃 옵션**: `MaxConcurrentCount / Percentage` 로 동시 배포 계정 수를 제한하고, `FailureToleranceCount` 로 일정 비율 이상 실패 시 전사 롤아웃을 즉시 중단해 장애 확산을 막습니다.

### 1.2 AWS Systems Manager (SSM) 대규모 플릿 관리

1. **Session Manager**: Bastion Host, 공인 IP, SSH 키(22번 포트)를 모두 없애고 IAM + VPC Endpoint만으로 EC2/온프렘 서버에 접속하며, **모든 터미널 입출력 명령어를 S3/CloudWatch Logs로 실시간 감사 기록**합니다.
2. **Patch Manager**: `Patch Baseline`으로 OS별(Amazon Linux, Ubuntu, Windows) 심각도(`Critical`, `Important`) 및 승인 대기일(예: 릴리스 7일 후 자동 승인)을 정의하고, **Maintenance Windows**에 태그(`PatchGroup=Prod-Web`) 기반으로 무중단 롤링 패치를 수행합니다.
3. **SSM Automation + AWS Config Auto-Remediation**:
   ```
   [AWS Config Rule (예: s3-bucket-public-read-prohibited)]
         │ (NON_COMPLIANT 탐지)
         ▼
   [SSM Automation Document (AWS-DisableS3BucketPublicReadWrite)] ──▶ 즉시 퍼블릭 차단!
   ```
   - EventBridge 규칙을 결합해 GuardDuty가 `UnauthorizedAccess:EC2/SSHBruteForce`를 탐지하면 SSM Automation이 해당 인스턴스의 보안 그룹을 격리 SG로 자동 교체하고 EBS 스냅샷을 증거 보전용으로 생성합니다.

### 1.3 AWS Service Catalog (셀프 서비스 거버넌스 포털)
- 개발팀에게 광범위한 `IAM`이나 `CloudFormation` 직접 실행 권한을 주지 않고, 중앙 플랫폼 팀이 검증·보안 강화한 **승인된 아키텍처 제품(Portfolio/Product)** 만 노출합니다.
- **Launch Constraint**: 사용자가 Service Catalog에서 RDS나 EKS를 배포할 때, **사용자 본인의 권한이 아니라 Service Catalog에 바인딩된 Launch Role 권한**으로 리소스가 프로비저닝되므로 최소 권한 원칙(PoLP)을 완벽히 지킬 수 있습니다.

---

## 2. 기존 워크로드 성능 · 안정성 병목 해결 패턴

### 2.1 데이터베이스 읽기/쓰기 병목 해법 결정 매트릭스

| 병목 증상 | 잘못된 접근 (시험 함정) | 최적 아키텍처 해결책 |
| :--- | :--- | :--- |
| **수천 개 Lambda가 동시에 RDS/Aurora 연결 시 `Too many connections` & CPU 100%** | RDS 인스턴스 크기만 무작정 상향 | **Amazon RDS Proxy** 도입 (연결 풀링·다중화 + IAM Auth + 페일오버 시간 최대 66% 단축) |
| **반복적인 동일 SELECT 쿼리(상품 카탈로그/랭킹)로 DB 부하 급증** | Read Replica만 계속 증설 (비용 급증) | **Amazon ElastiCache (Valkey / Redis)** Cache-Aside (Lazy Loading) 패턴 + TTL |
| **DynamoDB 핫 파티션 읽기 지연 (μs 단위 요구)** | GSI 추가 (쓰기 비용만 2배 증가) | **DAX (DynamoDB Accelerator)** 인메모리 캐시 (단, **강한 일관성 읽기/쓰기 집중 워크로드에는 부적합**) |
| **해외 지사 사용자의 대용량 정적/API 응답 지연** | 타 리전에 전체 앱 스택 복제 (비용 과다) | **Amazon CloudFront** + Origin Shield (오리진 부하 집중 방지) + Lambda@Edge/CloudFront Functions |
| **대규모 로그/분석 쿼리로 운영 OLTP DB 성능 저하** | 운영 DB에서 직접 BI 대시보드 실행 | **Zero-ETL Integration** (Aurora/RDS/DynamoDB → Redshift/OpenSearch 실시간 복제) |

### 2.2 탄력적 관측성(Observability) & Chaos Engineering
- **AWS Distro for OpenTelemetry (ADOT) + AWS X-Ray**: 마이크로서비스(API Gateway → Lambda → SQS → ECS → DynamoDB) 전 구간의 분산 트레이스 ID를 전파해 P99 지연 병목 구간을 ms 단위로 특정합니다.
- **CloudWatch Logs Live Tail & Metric Filters + Contributor Insights**: DynamoDB/VPC Flow Logs에서 트래픽을 가장 많이 유발하는 Top-N 키·IP를 실시간 식별합니다.
- **AWS Fault Injection Service (FIS)**: 실제 운영 전 스테이징/프로덕션 환경에 제어된 장애(AZ 격리, CPU 스파이크, RDS 페일오버, Spot 중단)를 주입해 **RTO/RPO와 자동 복구 알람이 실제로 작동하는지 검증**합니다.

---

## 3. 엔터프라이즈 FinOps — 대규모 비용 최적화 아키텍처

### 3.1 약정 할인 전략: Compute Savings Plans vs EC2 Instance Savings Plans vs RI

| 약정 유형 | 유연성 (리전/패밀리/OS/테넌시/서비스) | 최대 할인율 | 최적 선택 기준 |
| :--- | :--- | :---: | :--- |
| **Compute Savings Plans** | **EC2 (모든 패밀리/리전/OS) + AWS Fargate + AWS Lambda** 자동 적용 | 최대 **66%** | **컨테이너/서버리스 현대화 진행 중**이거나 워크로드 변화가 큰 엔터프라이즈 표준 |
| **EC2 Instance Savings Plans** | 특정 리전 내 **동일 인스턴스 패밀리** 한정 (크기·OS·테넌시 유연) | 최대 **72%** | 특정 리전/패밀리(`m7i` 등)가 1~3년간 확실히 고정된 워크로드 |
| **Reserved Instances (RI)** | Capacity Reservation 결합 가능 (RDS, ElastiCache, OpenSearch, Redshift 포함) | 최대 **72~75%** | **RDS / ElastiCache / OpenSearch 등 비-EC2 관리형 DB** 약정 시 필수 (Savings Plans 미적용!) |

> **🎯 실전/시험 함정**:
> 1. **Savings Plans는 RDS, ElastiCache, OpenSearch에 적용되지 않습니다!** 비-EC2 데이터베이스 약정 할인은 반드시 **Reserved Instances (RI)** 를 구매해야 합니다.
> 2. **Savings Plans / RI Discount Sharing**: A 사업부 계정이 구매한 약정 할인이 조직 내 다른 B 사업부 계정으로 공유되지 않게 격리하려면, **Management Account의 Billing Preferences에서 `Discount Sharing`을 특정 계정 그룹에만 허용하거나 비활성화**해야 합니다.

### 3.2 AWS Compute Optimizer & Cost and Usage Reports (CUR)

1. **AWS Compute Optimizer**: CloudWatch Agent(메모리 메트릭 포함 필수!) 데이터를 ML로 분석해 과잉 프로비저닝된 EC2(`m6i.4xlarge` → `m7g.xlarge` Graviton 전환), EBS(`gp2` → `gp3`), Lambda 메모리(Power Tuning), ECS 태스크 크기를 자동 추천합니다.
2. **CUR 2.0 (Data Exports) + Athena + QuickSight**: 가장 세분화된 시간별·리소스별·태그별 청구 데이터를 Parquet 포맷으로 S3에 내보내 **멀티테넌트 SaaS의 고객별(Tenant) 단위 원가(Unit Economics)** 를 분석합니다.
3. **숨겨진 비용 누수 4대 차단 포인트**:
   - **S3 Incomplete Multipart Uploads**: Lifecycle Rule `AbortIncompleteMultipartUpload (7 days)` 필수!
   - **NAT Gateway 데이터 처리 비용**: 동일 리전의 S3/DynamoDB 트래픽이 NAT Gateway를 타면 GB당 \$0.045~0.059 추가 과금 → **S3/DynamoDB Gateway VPC Endpoint (완전 무료!)** 생성으로 즉시 제거.
   - **Cross-AZ 데이터 전송 비용**: 다중 AZ Kafka/Elasticsearch/마이크로서비스 간 과도한 트래픽은 **ALB/NLB Cross-Zone Load Balancing 설정 검토** 및 **Availability Zone Affinity(로컬 AZ 우선 라우팅)** 로 절감.
   - **미연결(Unattached) EBS 볼륨 & 미사용 Elastic IP**: EC2 종료 시 `DeleteOnTermination=false`로 남은 고아 볼륨을 EventBridge/Config 또는 Trusted Advisor로 주기적 정리.


---

## 4. 실전 운영 자동화 · 성능 튜닝 · FinOps 심화 플레이북 (Deep-Dive)

### 4.1 CloudFormation StackSets + Drift Detection + GitOps 파이프라인

대규모 조직에서 수동 콘솔 변경(ClickOps)으로 인한 보안 사고를 막기 위해 **StackSets + Drift Detection + Config Remediation** 루프를 구축합니다.

```bash
# 1. Organizations OU 대상 SERVICE_MANAGED StackSet 생성 및 자동 배포 활성화
aws cloudformation create-stack-set \
  --stack-set-name baseline-security-guardrails \
  --template-body file://guardrails.yaml \
  --permission-model SERVICE_MANAGED \
  --auto-deployment Enabled=true,RetainStacksOnAccountRemoval=false \
  --call-as DELEGATED_ADMIN

# 2. 특정 OU에 최대 동시 20%, 실패 허용 5%로 안전 롤아웃
aws cloudformation create-stack-instances \
  --stack-set-name baseline-security-guardrails \
  --deployment-targets OrganizationalUnitIds=ou-xxxx-prod1234 \
  --regions ap-northeast-2 us-east-1 \
  --operation-preferences MaxConcurrentPercentage=20,FailureTolerancePercentage=5 \
  --call-as DELEGATED_ADMIN
```

### 4.2 성능 병목 진단 및 아키텍처 개선 6대 시나리오

| 시나리오 | 병목 원인 | 정석 개선 아키텍처 |
| :--- | :--- | :--- |
| **1. S3 대량 소형 파일 동시 PUT/GET 시 503 SlowDown** | 단일 S3 프리픽스당 초당 3,500 PUT / 5,500 GET 한계 초과 | 프리픽스 분산 설계 + 지수 백오프(Exponential Backoff) + **CloudFront 캐싱** |
| **2. DynamoDB 특정 파티션 키에 트래픽 집중 (ProvisionedThroughputExceeded)** | 핫 키(Hot Key: 예-오늘 날짜/인기 상품 ID)로 단일 파티션 1,000 WCU / 3,000 RCU 초과 | **Write Sharding** (`order_20261218#0`..`#9` 난수 접미사) + 읽기 캐시는 **DAX / ElastiCache** |
| **3. ECS/EC2가 매분 외부 API 호출 시 NAT Gateway 비용 폭증 & SNAT 포트 고갈** | 동일 대상 IP/포트로 55,000개 이상 동시 커넥션 시 NAT Gateway 포트 고갈 | **NAT Gateway에 탄력적 IP(EIP) 최대 8개 연결** + S3/DynamoDB는 **Gateway Endpoint**로 우회 |
| **4. Aurora PostgreSQL 대량 배치 INSERT 중 OLTP 읽기 지연 급증** | WAL/버퍼 풀 경합 및 Autovacuum I/O 스파이크 | **Aurora I/O-Optimized** 스토리지 전환 + 배치는 **SQS 버퍼링** 후 일정 속도로 적재 |
| **5. API Gateway 뒤 Lambda가 15분 이상 걸리는 대용량 PDF/영상 처리로 타임아웃** | API Gateway 최대 29초(기본), Lambda 최대 15분 제한 | **Presigned URL로 S3 직접 업로드 → S3 Event → SQS → ECS Fargate / Step Functions** 비동기 처리 |
| **6. 다중 리전 사용자가 동적 API 호출 시 TLS 핸드셰이크 왕복 지연** | 원거리 클라이언트 ↔ 오리진 간 TCP 3-way + TLS 핸드셰이크 3~4 RTT 소요 | **CloudFront (동적 콘텐츠 가속, 캐시 TTL=0)** 또는 **Global Accelerator**로 엣지에서 TCP/TLS 조기 종료 |

### 4.3 FinOps 고급 비용 절감 체크리스트 (엔터프라이즈 연 30~50% 절감)

1. **Graviton4 / Graviton3 (ARM64) 전환**: Lambda, Fargate, EC2(`m7g`, `c7g`, `r7g`), RDS/Aurora, ElastiCache, OpenSearch를 x86(`m6i`)에서 Graviton으로 전환 시 **동일 비용 대비 최대 40% 가격 대비 성능 향상**.
2. **S3 Intelligent-Tiering vs Lifecycle Policy**:
   - 접근 패턴이 예측 불가능한 데이터 레이크(수 MB 이상 객체) → **S3 Intelligent-Tiering** (조회 요금 0원, 자동 5단계 티어링; 단, 128KB 미만 소형 객체는 모니터링 비용이 더 크므로 Lifecycle 사용!).
   - 규정상 보존 기간이 명확한 감사 로그(30일 후 IA, 90일 후 Glacier Instant, 365일 후 Deep Archive) → **S3 Lifecycle Rules**.
3. **EBS `gp2` → `gp3` 일괄 전환**: `gp2`는 용량에 비례해 IOPS가 묶여 있지만, **`gp3`는 용량과 무관하게 기본 3,000 IOPS / 125 MB/s를 제공하면서 GB당 요금은 20% 저렴**합니다 (무중단 온라인 볼륨 타입 변경 가능!).
4. **CloudWatch Logs 보존 기간(Retention) & Infrequent Access 클래스**: 기본 `Never Expire`를 30~90일로 제한하고, 실시간 알람이 불필요한 대용량 디버그/VPC 로그는 **CloudWatch Logs Infrequent Access** 클래스(수집 비용 50% 절감) 또는 S3 직행으로 전환합니다.


---

## 5. 실전 운영 자동화 · 복원력 검증 · FinOps 심화 엔지니어링 (Deep-Dive)

### 5.1 대규모 패치 · 컴플라이언스 · 자동 복구(Auto-Remediation) 아키텍처

수백 개 계정의 수천 대 EC2/온프레미스 서버를 운영할 때, **AWS Config + Systems Manager (SSM) + EventBridge + Security Hub** 를 결합한 폐쇄 루프(Closed-Loop) 자동 복구 파이프라인을 구축합니다.

```
[리소스 변경 발생 (예: 누군가 EC2 SG에 0.0.0.0/0:22 오픈)]
       │
       ▼
[AWS Config Rule (restricted-ssh)] ──▶ NON_COMPLIANT 상태 전이
       │
       ├──▶ [AWS Security Hub] (중앙 대시보드 집계 + NIST/CIS 점수 반영)
       │
       └──▶ [SSM Automation Remediation (AWS-DisablePublicAccessForSecurityGroup)]
                   │
                   ▼ (3초 내 자동 실행)
            [문제의 인바운드 규칙 즉시 삭제 + SNS/Slack 보안팀 알림]
```

#### 실전 Lab: SSM Patch Manager & State Manager 무중단 롤링 패치 전략
1. **Patch Baseline**: `ApprovedPatchesAfterDays = 7` (Critical/Security 패치 출시 후 7일간 스테이징 검증 뒤 운영 자동 승인), `RejectedPatches` 로 특정 장애 유발 커널 패키지 제외.
2. **Tag 기반 Patch Group**: `PatchGroup = Prod-Blue` 와 `Prod-Green` 으로 나누어 ALB 타겟 그룹 절반씩 순차 패치 → 서비스 다운타임 0초.
3. **Maintenance Window**: 매주 일요일 02:00~04:00 KST, `MaxConcurrency = 20%`, `MaxErrors = 5%` 로 패치 중 오류 임계치 초과 시 전체 플릿 롤아웃 자동 중단.
4. **AWS Systems Manager Inventory**: 조직 내 모든 EC2에 설치된 OS 버전, 패키지, 실행 프로세스, 네트워크 포트를 중앙 S3 → Athena로 수집해 **Log4j 같은 제로데이 취약점 영향 서버를 1분 내 전수 색출**합니다.

### 5.2 AWS Fault Injection Service (FIS) 기반 카오스 엔지니어링 검증

단순히 "Multi-AZ로 설계했다"는 것만으로는 DR이 보장되지 않습니다. 실제 장애 시 **연결 풀 타임아웃, DNS 캐싱, 오토스케일링 쿨다운, 알람 오작동**이 발생하는지 **AWS FIS** 로 정기 게임데이(GameDay)를 수행합니다.

| FIS 실험 시나리오 | 주입하는 장애 (Action) | 검증 대상 & Stop Condition |
| :--- | :--- | :--- |
| **AZ 장애 시뮬레이션** | `aws:network:disrupt-connectivity` (특정 AZ 서브넷 트래픽 블랙홀) | 다른 AZ로 1분 내 자동 페일오버 여부 & `Stop Condition: 5xx > 10%` |
| **Aurora/RDS 페일오버** | `aws:rds:failover-db-cluster` | 앱의 RDS Proxy / 커넥션 풀 재연결 시간 (< 30초 목표) |
| **EC2 Spot 중단 테스트** | `aws:ec2:send-spot-instance-interruptions` (2분 전 경고) | ECS/EKS Karpenter의 우아한 드레이닝(Graceful Draining) 및 대체 노드 기동 |
| **EKS 노드 고갈/CPU 스파이크** | `aws:ssm:send-command` (stress-ng CPU 100%) | HPA + Karpenter 자동 스케일 아웃 속도 검증 |

### 5.3 엔터프라이즈 FinOps 심화: 데이터 전송(Data Transfer) 비용 최적화 완전 정복

대규모 AWS 청구서에서 컴퓨트/스토리지 다음으로 가장 크고 눈치채기 쉬운 비용 누수가 **데이터 전송(Data Transfer) 비용**입니다.

| 트래픽 경로 | 요금 (us-east-1/ap-northeast-2 기준) | 비용 절감 아키텍처 해법 |
| :--- | :---: | :--- |
| **인터넷 → AWS (Inbound)** | **무료 (\$0)** | — |
| **동일 AZ 내 사설 IP 통신** | **무료 (\$0)** | 밀결합 마이크로서비스/HPC/Kafka 브로커-컨슈머는 **AZ Affinity(로컬 AZ 우선 라우팅)** 적용 |
| **다른 AZ 간 통신 (Cross-AZ)** | **\$0.01/GB (양방향 각 \$0.01 = 총 \$0.02/GB)** | EKS Topology Aware Hints, ALB/NLB Cross-Zone 설정 검토, ElastiCache Read from Local AZ |
| **NAT Gateway 데이터 처리 + 인터넷 송신** | **\$0.045~0.059/GB + \$0.09~0.126/GB** | **S3/DynamoDB는 무료 Gateway VPC Endpoint** 사용! ECR/SSM 등은 Interface Endpoint 비용과 NAT 비용 손익분기점(약 150~200GB/월) 비교 |
| **AWS → 인터넷 직접 송신 vs CloudFront 경유** | 직접: \$0.09~0.126/GB vs CF: **\$0.085/GB 이하** (대량 할인 + 무료 Origin Fetch) | **S3/ALB 앞단에 CloudFront**를 두면 캐시 히트 시 오리진 전송료 \$0 + 인터넷 송신 단가도 더 저렴! (단, AWS → CloudFront 간 전송은 무료!) |
| **Direct Connect 송신 vs 인터넷 송신** | **\$0.02/GB** (인터넷 대비 **75~80% 저렴!**) | 온프렘으로 대량 데이터를 내려받는 하이브리드 기업은 인터넷 VPN 대신 Direct Connect 사용 시 네트워크 비용 대폭 절감 |

### 5.4 CloudWatch · X-Ray · OpenTelemetry (ADOT) 관측성 아키텍처

1. **CloudWatch Logs Contributor Insights**: VPC Flow Logs나 API Gateway 로그에서 가장 많은 에러(4xx/5xx)나 대역폭을 유발하는 Top-N IP/User-Agent/Partition Key를 실시간 식별.
2. **CloudWatch Application Signals & Synthetics Canary**: 실제 사용자 관점의 E2E 결제/로그인 시나리오를 주기적 실행해 **SLI/SLO 위반을 사용자 불만 접수 전에 조기 경보**.
3. **CloudWatch Cross-Account Observability**: 모니터링 계정(`Observability Account`) 1곳에서 수백 개 워크로드 계정의 메트릭, 로그, X-Ray 트레이스를 데이터 복제 비용 없이 실시간 통합 조회·대시보드화합니다.

### 5.5 Domain 3 실전 운영/FinOps 트러블슈팅 Q&A 5선

| 실전 시험 시나리오 | 숨겨진 함정 | 정답 해결책 |
| :--- | :--- | :--- |
| **1. 조직 내 50개 계정 중 R&D 계정이 구매한 Savings Plans 할인이 Prod 계정으로 적용되어 정산이 꼬임** | Management Account 기본 설정은 전사 Discount Sharing 활성 | **Management Account Billing Console → Billing Preferences → Discount Sharing**에서 R&D 계정 그룹만 격리 |
| **2. RDS MySQL/ElastiCache 비용을 줄이려고 Compute Savings Plans를 3년 약정했으나 할인이 0원** | Savings Plans는 EC2/Fargate/Lambda 전용! | **RDS / ElastiCache / OpenSearch / Redshift** 약정 할인은 반드시 **Reserved Instances (RI)** 구매 |
| **3. Compute Optimizer가 EC2 다운사이징 추천 시 메모리 사용량을 전혀 고려하지 않고 CPU만 보고 추천함** | 기본 EC2 하이퍼바이저는 OS 내부 메모리 사용량을 볼 수 없음 | 모든 EC2에 **CloudWatch Agent (메모리 메트릭 수집 활성화)** 설치 후 14~30일 수집 |
| **4. S3 버킷에 10KB짜리 소형 로그 파일 수억 개를 Intelligent-Tiering에 넣었더니 모니터링 비용이 저장 비용보다 더 나옴** | 128KB 미만 객체는 Intelligent-Tiering 자동 전환 제외 + 모니터링 과금 | 소형 객체는 **S3 Lifecycle Rule**로 Standard → IA/Glacier 직접 전환 (또는 Firehose로 128MB 단위 병합 저장!) |
| **5. 신규 AWS 계정이 특정 OU에 생성될 때마다 보안팀이 수동으로 IAM Role과 Config 규칙을 배포해야 함** | `SELF_MANAGED` StackSet 사용 중 | **`SERVICE_MANAGED` StackSets + `AutoDeployment: Enabled`** 로 전환해 OU 편입 즉시 자동 배포 |


---

## 6. 엔터프라이즈 운영 · 성능 · FinOps 심화 아키텍처 & 실전 CLI 랩

### 6.1 AWS Systems Manager (SSM) 대규모 플릿 보안 및 자동화 심화

전통적인 Bastion Host(Jump Box) + SSH 키 관리 방식은 키 유출 위험, Bastion 자체 패치 부담, 누가 어떤 명령을 실행했는지 추적 불가라는 치명적 약점이 있습니다. **SSM Session Manager** 는 이를 완벽히 대체합니다.

```bash
# 1. Bastion/공인 IP/22번 포트 없이 Private EC2에 SSM 세션 접속 + 포트 포워딩(RDS 터널링!)
aws ssm start-session \
  --target i-0abc123def4567890 \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["prod-aurora.cluster-xxxx.ap-northeast-2.rds.amazonaws.com"],"portNumber":["5432"],"localPortNumber":["15432"]}'
```

* **완전 폐쇄망(Air-Gapped VPC)에서 SSM 동작 조건 3대 Endpoint**:
  1. `com.amazonaws.<region>.ssm`
  2. `com.amazonaws.<region>.ssmmessages` (Session Manager 대화형 셸 필수)
  3. `com.amazonaws.<region>.ec2messages` (Run Command / Patch Manager 필수)
  *(+ S3 Gateway Endpoint로 패치/세션 로그 S3 저장)*

### 6.2 데이터베이스 · 스토리지 · 캐시 심층 성능 튜닝 매트릭스

| 워크로드 특성 | 병목 지표 (CloudWatch) | 정밀 진단 및 튜닝 해법 |
| :--- | :--- | :--- |
| **EBS `gp2` 볼륨 BurstBalance 0% 도달** | `VolumeQueueLength` 급증, IOPS 100으로 급락 | **`gp3`로 무중단 온라인 전환** (기본 3,000 IOPS 상시 보장, 버스트 크레딧 소진 개념 자체가 없음 + 20% 저렴) |
| **EC2 `t3/t4g` Burstable 인스턴스 CPU 크레딧 고갈** | `CPUCreditBalance` 0 도달 (Standard 모드 시 성능 제한, Unlimited 모드 시 추가 과금!) | 상시 CPU 사용률 40% 이상이면 **`m7g` / `c7g` 고정 성능 인스턴스**로 전환 |
| **Aurora MySQL Read Replica 복제 지연 (`AuroraReplicaLag`)** | Replica Lag > 수백 ms | Replica가 쓰기 노드와 동일/유사 인스턴스 크기인지 확인, **Aurora Serverless v2 최소 ACU 상향** 또는 **Aurora Limitless / 샤딩** 검토 |
| **ElastiCache (Redis/Valkey) `SwapUsage` 및 `Evictions` 급증** | 메모리 부족으로 캐시 키 강제 축출 | `maxmemory-policy` (`allkeys-lru` vs `volatile-lru`) 점검, **Cluster Mode Enabled (샤딩)** 로 쓰기/메모리 수평 확장 |
| **Amazon EFS 처리량 한계로 컨테이너 I/O 지연** | `PercentIOLimit` 100% 또는 Burst 크레딧 소진 | **Elastic Throughput 모드**로 전환 (사전 프로비저닝 없이 워크로드에 맞춰 자동 확장) |

### 6.3 엔터프라이즈 FinOps 심화: CUR 2.0 + Athena 단위 원가(Unit Economics) SQL Lab

클라우드 비용을 단순히 "월 1억 원 나왔다"가 아니라 **"고객(Tenant) 1명당, API 100만 건당 원가가 얼마인가"** 로 추적해야 진정한 아키텍처 비용 최적화가 가능합니다.

```sql
-- [Athena + CUR 2.0] 태그(CostCenter, TenantId) 및 서비스별 월간 실제 순수 비용(Net Amortized Cost) 집계
SELECT
  line_item_usage_account_id AS account_id,
  product_servicecode AS service,
  COALESCE(resource_tags['user_tenant_id'], 'untagged') AS tenant_id,
  ROUND(SUM(line_item_net_unblended_cost), 2) AS net_cost_usd
FROM cur_2_0_exports
WHERE billing_period = '2026-12'
  AND line_item_line_item_type IN ('Usage', 'SavingsPlanCoveredUsage', 'DiscountedUsage')
GROUP BY 1, 2, 3
ORDER BY net_cost_usd DESC
LIMIT 50;
```

### 6.4 AWS Organizations Tag Policies + SCP 결합 태그 강제 패턴
1. **Tag Policy**: `Environment` 태그의 허용 값을 `["prod", "staging", "dev"]` 로 대소문자까지 엄격히 표준화 (오타 `Prod`, `PROD` 방지).
2. **SCP Tag Enforcement**: `ec2:RunInstances` 호출 시 `aws:RequestTag/CostCenter` 와 `aws:RequestTag/Owner` 가 없으면 **인스턴스 생성 자체를 API 단에서 거부** → 미태깅(Untagged) 비용 0% 달성!

### 6.5 AWS Trusted Advisor · Resilience Hub · Well-Architected Tool 통합 거버넌스
- **AWS Trusted Advisor (Enterprise Support)**: 115개 이상 모범 사례 자동 점검 (오래된 IAM 액세스 키, 루트 MFA 미설정, 유휴 Load Balancer, 미사용 EBS, S3 퍼블릭 버킷) + EventBridge 연동으로 주간 자동 정리.
- **AWS Resilience Hub**: 프로덕션 애플리케이션(CloudFormation/Terraform/EKS/ECS)을 등록해 설정한 목표 RTO/RPO(예: RTO 5분, RPO 1분) 대비 **Resiliency Score** 를 산출하고, 미흡한 부분(예: DynamoDB PITR 미활성화, Multi-AZ 누락)을 구체적 코드/FIS 실험으로 제안합니다.


---

## 7. 엔터프라이즈 운영 우수성 · 성능 · FinOps 고급 실전 플레이북 (30,000자+ 완결)

### 7.1 AWS Service Catalog + Organizations + Terraform/CloudFormation 셀프 서비스 거버넌스

대규모 엔터프라이즈에서 개발팀에게 무제한 AWS 콘솔 권한을 주면 보안 사고와 비용 폭탄이 발생하고, 반대로 인프라팀이 모든 티켓을 수동 처리하면 병목이 생깁니다. **AWS Service Catalog** 는 이 딜레마를 해결합니다.

```
[중앙 플랫폼 팀] ──▶ 검증된 Product 등록 (예: "보안 강화된 EKS + Aurora 패키지")
       │                 └── Launch Constraint Role: iam-service-catalog-launcher (고권한)
       ▼
[개발자 (최소 권한)] ──▶ Service Catalog 포털/CLI에서 파라미터(앱명, 환경)만 입력해 실행
                             └── 개발자에게는 EC2/RDS/IAM 생성 권한이 0개여도 안전하게 배포됨!
```

* **핵심 포인트**:
  - **Portfolio Sharing**: Hub 계정에서 만든 Portfolio를 **AWS Organizations 단위(OU)** 로 공유하면 수백 개 계정에서 동일한 표준 아키텍처 카탈로그를 즉시 사용할 수 있습니다.
  - **Terraform Engine for Service Catalog**: 기존에 CloudFormation만 지원하던 Service Catalog가 **Terraform Open Source / HCP Terraform** 구성까지 네이티브 제품으로 감싸서 배포할 수 있습니다.

### 7.2 대규모 로깅 · 감사 · SIEM 파이프라인 비용 및 성능 최적화

수백 개 계정에서 쏟아지는 VPC Flow Logs, CloudTrail, ALB Access Logs, EKS Control Plane Logs를 무작정 CloudWatch Logs에 쌓으면 **월 수천만 원의 수집·저장 비용**이 발생합니다.

| 로그 유형 | 비효율적 구성 (비용 폭증) | 엔터프라이즈 최적화 아키텍처 |
| :--- | :--- | :--- |
| **VPC Flow Logs** | 모든 서브넷 → CloudWatch Logs (`Never Expire`) | **S3 직접 전송 (Apache Parquet 포맷 + 10분 집계)** → **80%+ 비용 절감** + Athena 즉시 쿼리 |
| **실시간 알람 불필요 앱 디버그 로그** | CloudWatch Logs Standard 클래스 | **CloudWatch Logs Infrequent Access** 클래스 (수집 비용 **50% 절감**, Logs Insights 쿼리 가능) |
| **보안팀 외부 SIEM (Splunk/Datadog) 연동** | 계정마다 개별 HTTP Forwarder Lambda 운영 | **Organization CloudTrail / Security Hub → Central Log Account → Data Firehose → Splunk/S3** |
| **S3 대용량 서버 액세스 로그 분석** | 수백만 개 소형 텍스트 파일 직접 Athena 스캔 | **Glue / Lambda로 일별 Parquet 병합 + Partition Projection** 설정 |

### 7.3 데이터베이스 & 마이크로서비스 고부하 장애 복구 플레이북

1. **Connection Storm (연결 폭풍) 복구**:
   - 현상: 장애 복구 직후 수천 개 ECS 태스크/Lambda가 동시에 RDS에 재연결 시도 → DB CPU 100%로 재다운(Cascading Failure).
   - 해법: **Amazon RDS Proxy** 도입 + 애플리케이션에 **Exponential Backoff with Full Jitter** 재시도 로직 적용 + Circuit Breaker 패턴.
2. **Thundering Herd (캐시 쇄도 / Cache Stampede) 방어**:
   - 현상: ElastiCache(Redis)의 인기 키(예: 메인 배너/상품 목록) TTL이 만료되는 순간 수만 건의 요청이 동시에 DB로 직행.
   - 해법: **Probabilistic Early Expiration(만료 전 확률적 선갱신)**, 백그라운드 비동기 워커 갱신, 또는 **Distributed Lock (Redlock)** 으로 단 1개 요청만 DB를 조회해 캐시를 채우도록 제어.
3. **DynamoDB Hot Partition & Burst Capacity 고갈 해결**:
   - 현상: 특정 파티션 키(`status = "ACTIVE"`)를 GSI 파티션 키로 잡아 모든 쓰기가 단일 물리 파티션에 몰려 `ProvisionedThroughputExceededException` 발생.
   - 해법: **Adaptive Capacity** 가 자동 분산해 주지만, 단일 파티션 물리 한계(1,000 WCU / 3,000 RCU) 초과 시 반드시 **Write Sharding (`ACTIVE#0`..`#19`)** 또는 카디널리티가 높은 복합 키로 재설계해야 합니다.

### 7.4 FinOps 거버넌스: Compute Optimizer · Budgets · Cost Anomaly Detection 자동화

```bash
# 1. Compute Optimizer로 조직 전체 과잉 프로비저닝 EC2/EBS/Lambda 추천 일괄 조회
aws compute-optimizer get-ec2-instance-recommendations \
  --filters Name=Finding,Values=OVER_PROVISIONED \
  --region ap-northeast-2

# 2. Cost Anomaly Detection: 평소 추세 대비 급격한 비용 이상 징후(예: $500 이상 스파이크) 즉시 SNS/Slack 경보
aws ce create-anomaly-monitor \
  --anomaly-monitor '{"MonitorName":"OrgServiceMonitor","MonitorType":"DIMENSIONAL","MonitorDimension":"SERVICE"}'
```

* **AWS Budgets Actions 자동 방어**:
  - Sandbox/Dev 계정의 월 예산이 **100%** 에 도달하면 AWS Budgets Action이 자동으로 해당 계정의 개발자 Role에 **`Deny ec2:RunInstances, rds:CreateDBInstance` IAM 정책을 부착**하거나, 실행 중인 비핵심 EC2/RDS를 **자동 중지(Stop)** 해 과금 폭탄을 원천 차단합니다!

### 7.5 지속가능성(Sustainability Pillar) 아키텍처 최적화 원칙
1. **지역 선택**: 동일한 워크로드라도 탄소 집약도가 낮은 리전(재생 에너지 비율이 높은 리전) 우선 배치.
2. **하드웨어 효율**: x86 대비 와트당 성능이 최대 60% 높은 **AWS Graviton4 (ARM64)** 및 AI 추론 전용 **Inferentia2** 채택.
3. **유휴 자원 제거**: `Scale-to-Zero` 서버리스(Lambda, Aurora Serverless v2, Fargate) 및 사용하지 않는 데이터(S3 Lifecycle 만료 삭제) 정리로 스토리지·전력 낭비 최소화 (**AWS Customer Carbon Footprint Tool** 로 월별 탄소 배출량 추적).


---

## 8. 엔터프라이즈 운영 우수성 · 성능 · 비용 최적화 종합 사례 연구 (Case Study)

### 8.1 대규모 운영 장애 대응 자동화(AIOps & Self-Healing) 3대 아키텍처

1. **EC2 Auto Scaling + Lifecycle Hook + SSM Automation (우아한 종료 & 로그 수집)**:
   - Scale-in 또는 장애 인스턴스 종료 전 `EC2_INSTANCE_TERMINATING` **Lifecycle Hook** 을 걸어, 인스턴스가 종료되기 전에 SSM Automation이 로컬 메모리 덤프와 미전송 로그를 S3로 안전하게 백업한 뒤 `CompleteLifecycleAction` 을 호출합니다.
2. **RDS / Aurora 성능 저하 자동 진단(Performance Insights + CloudWatch Anomaly Detection)**:
   - 정적 CPU > 80% 알람 대신 **CloudWatch Anomaly Detection** 으로 요일/시간대별 정상 트래픽 밴드를 학습하고, `DatabaseConnections` 또는 `DBLoad` 이상 급증 시 Performance Insights Top SQL을 추출해 Slack/PagerDuty로 자동 전송합니다.
3. **CloudFront Origin Failover + S3 Static Fallback**:
   - 동적 API/웹 오리진(ALB)이 `500/502/503/504` 응답을 반환하면 CloudFront **Origin Group** 이 1초 만에 보조 S3 정적 버킷(또는 보조 리전 ALB)으로 자동 페일오버하여 사용자에게 에러 화면 대신 캐시된/안내 페이지를 제공합니다.

### 8.2 대규모 스토리지 · 데이터 웨어하우스 FinOps 심층 사례

| 과제 | AS-IS (비효율 상태) | TO-BE (최적화 후) | 기대 절감률 |
| :--- | :--- | :--- | :---: |
| **1. S3 데이터 레이크에 100TB 비정형 JSON + 5년 전 구버전 300TB 방치** | 전부 S3 Standard (버전 만료 규칙 없음) | Parquet 변환 + **S3 Lifecycle (`NoncurrentVersionExpiration: 30일`)** + `Intelligent-Tiering` | **65~80%** |
| **2. Amazon Redshift `dc2.8xlarge` 8노드 상시 가동 (주간 업무시간만 쿼리 집중)** | 24/7 프로비저닝 클러스터 | **Redshift Serverless** (유휴 시 0원, 피크 시 RPU 자동 확장) 또는 **RA3 Pause & Resume** | **55~70%** |
| **3. 다중 리전 EC2가 매일 50TB 데이터를 타 리전 S3에서 다운로드** | 매번 Cross-Region Data Transfer (\$0.02/GB) 발생 | 대상 리전 버킷으로 **1회 복제(S3 CRR)** 후 동일 리전 S3 엔드포인트(무료)에서 반복 읽기 | **85%+** |
| **4. 200개 계정에서 미사용 NAT Gateway, 유휴 ALB, 고아 EBS 볼륨 방치** | 수동 월말 점검 | **AWS Trusted Advisor + EventBridge + Lambda/SSM** 으로 매주 일요일 자동 탐지·알림·스냅샷 후 삭제 | **25~35%** |

### 8.3 Well-Architected Pillar 간 트레이드오프 의사결정 매트릭스

`SAP-C03`에서는 두 가지 원칙이 충돌할 때 지문의 우선순위를 읽어야 합니다.
- **신뢰성(Reliability) vs 비용(Cost)**: `"미션 크리티컬 결제"` → Multi-AZ/Multi-Region 우선 / `"내부 배치/개발 환경"` → Single-AZ + Spot/Scheduled Stop 우선.
- **성능(Performance) vs 운영 우수성(Operational Excellence)**: `"극한의 마이크로초 C++ 커널 튜닝"` → EC2 Cluster Placement + EFA / `"최소 운영 부담"` → 서버리스(Lambda/Fargate/Aurora Serverless v2).
- **보안(Security) vs 성능(Performance)**: `"규제 환경 전송/저장 암호화 필수"` → KMS CMK + TLS 1.3 + MACsec (성능 약간 희생되더라도 보안 타협 불가!).


---

## 9. SAP-C03 Domain 3 운영 · 성능 · FinOps 실전 자동화 코드 & 최종 점검 (30,000자+ 완결)

### 9.1 EventBridge + Lambda/SSM 기반 유휴 리소스 & 비용 누수 자동 차단 파이프라인

대규모 엔터프라이즈에서는 사람이 매달 수동으로 미사용 리소스를 지우지 않고 **Trusted Advisor / Config / Cost Anomaly Detection 이벤트를 EventBridge로 받아 자동 정리**합니다.

```json
// EventBridge Event Pattern: Trusted Advisor가 'Underutilized Amazon EBS Volumes' 또는 'Idle Load Balancers' 탐지 시 자동 알림/태그
{
  "source": ["aws.trustedadvisor"],
  "detail-type": ["Trusted Advisor Check Item Refresh Notification"],
  "detail": {
    "status": ["WARN", "ERROR"],
    "check-name": [
      "Underutilized Amazon EBS Volumes",
      "Idle Load Balancers",
      "Amazon RDS Idle DB Instances",
      "Unassociated Elastic IP Addresses"
    ]
  }
}
```

### 9.2 Amazon CloudWatch Logs 데이터 보호(Data Protection) & Live Tail
- **CloudWatch Logs Data Protection Policies**: 애플리케이션이 실수로 로그에 **주민번호, 신용카드 번호, AWS Secret Key, 이메일** 을 출력하더라도 로그 그룹 수준에서 실시간 패턴 매칭으로 **자동 마스킹(`*****`)** 하여 S3/SIEM으로 PII가 유출되는 것을 원천 차단합니다.
- **Subscription Filters**: 특정 에러 패턴(`ERROR`, `OutOfMemory`)만 실시간으로 Kinesis Data Firehose 또는 OpenSearch로 스트리밍해 불필요한 인덱싱 비용을 줄입니다.

### 9.3 고성능 캐싱 전략 4대 패턴 정밀 비교 (ElastiCache Valkey / Redis)

| 캐싱 패턴 | 동작 방식 (Read / Write) | 장점 & 단점 | 적합 워크로드 |
| :--- | :--- | :--- | :--- |
| **Lazy Loading (Cache-Aside)** | 읽기 시 캐시 미스면 DB 조회 후 캐시 적재 | 요청된 데이터만 캐싱(메모리 효율↑), 장애 시 DB로 우회 가능 / 초기 미스 지연 & 구데이터 위험 | **대부분의 읽기 집중 웹/API (기본 표준)** |
| **Write-Through** | DB에 쓸 때마다 캐시도 동기 업데이트 | 캐시가 항상 최신 상태 유지 / 안 읽히는 데이터까지 캐시 점유(TTL 필수!) | **실시간 재고·가격·권한 캐시** |
| **Write-Behind (Write-Back)** | 캐시에만 먼저 쓰고 비동기로 DB 배치 반영 | 극한의 쓰기 성능 / 캐시 장애 시 미반영 데이터 유실 위험 | **IoT 카운터, 게임 점수, 조회수 집계** |
| **TTL + Jitter** | 만료 시간에 무작위 난수(`300s + rand(0..60s)`) 추가 | **Thundering Herd(동시 만료 DB 폭주) 완벽 방지** | 모든 프로덕션 캐시 키 표준 |

### 9.4 FinOps 약정 관리(Savings Plans / RI) 실무 운영 4대 원칙
1. **계단식 약정(Laddering)**: 한 번에 100% 3년 약정을 사지 말고, 변동성이 큰 베이스라인의 60~70%만 1년/3년 약정으로 채워 워크로드 축소 시 과잉 약정(Over-commitment)을 방지합니다.
2. **Compute Savings Plans 우선**: EC2 → Fargate → Lambda 현대화 계획이 있다면 EC2 Instance SP(72%)보다 유연한 **Compute SP(66%)** 를 선택합니다.
3. **비-EC2 관리형 서비스는 RI**: RDS, Aurora, ElastiCache, OpenSearch, Redshift는 반드시 **Reserved Instances** 로 할인받습니다.
4. **Utilization & Coverage 모니터링**: Cost Explorer에서 Savings Plans Utilization(95%+ 목표)과 Coverage(70~80%+ 목표)를 주간 단위로 추적합니다.

### 9.5 Domain 3 최종 합격 체크리스트
- [ ] **조직 전체 표준 스택 자동 배포** → `CloudFormation StackSets (SERVICE_MANAGED + AutoDeployment)`
- [ ] **무단 설정 변경 3초 내 자동 복구** → `AWS Config Rule` + `SSM Automation Remediation`
- [ ] **폐쇄망 EC2 SSH 없는 접속** → `SSM Session Manager` + 3대 VPC Endpoint (`ssm`, `ssmmessages`, `ec2messages`)
- [ ] **Lambda → RDS 연결 폭주** → `Amazon RDS Proxy`
- [ ] **부서 간 약정 할인 격리** → Management Account Billing `Discount Sharing` 비활성화/그룹 제한
