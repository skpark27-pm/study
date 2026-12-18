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
