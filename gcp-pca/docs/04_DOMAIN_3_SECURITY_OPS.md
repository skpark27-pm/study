# 🛡️ Domain 3: 보안 컴플라이언스 · SRE 관측성 · FinOps 및 CI/CD (25%)

> **핵심 목표**: Google Cloud의 SRE 문화(**SLI/SLO/Error Budget**), Observability 3축, **CMEK/EKM/Confidential Computing**, **Binary Authorization** 공급망 보안, 무중단 배포(**Cloud Deploy**), 그리고 **FinOps** 비용 최적화 전략을 실전 수준으로 마스터합니다.

<figure class="textbook-figure">
  <img src="./assets/images/06_gcp_observability_finops.svg" alt="Google Cloud Observability (SRE/SLO) 및 FinOps 비용 최적화" />
  <figcaption><strong>[그림 4]</strong> Google Cloud Observability(Monitoring/Logging/Trace), SRE Error Budget, Binary Authorization 및 FinOps 비용 거버넌스 파이프라인</figcaption>
</figure>

---

## 1. SRE 원칙: SLI · SLO · SLA · Error Budget

| 개념 | 정의 | 실무 및 시험 적용 |
| :--- | :--- | :--- |
| **SLI (Service Level Indicator)** | 서비스 품질을 측정하는 **정량적 지표** | 예: `HTTP 200 응답 비율`, `P99 지연시간 < 250ms` |
| **SLO (Service Level Objective)** | 내부 엔지니어링 팀이 지향하는 **목표 달성치** | 예: `30일간 99.95% 가용성` (**항상 외부 SLA보다 엄격!**) |
| **SLA (Service Level Agreement)** | 고객과 맺은 **법적/금전적 배상 기준 계약** | 예: `99.9% 미만 시 크레딧 환불` |
| **Error Budget (오류 예산)** | `100% - SLO`로 허용된 실패 여유분 | 99.95% SLO면 0.05%(월 ~21.6분) 실패 허용. **예산 소진 시 신규 기능 배포 동결(Freeze)하고 안정화 작업만 수행!** |

---

## 2. Cloud Observability · Audit Logs · 암호화(CMEK/EKM)

### 2.1 Cloud Logging & Audit Logs
* **Admin Activity Logs**: 리소스 생성/삭제, IAM 정책 변경 기록 — **항상 활성화, 무료, 400일 보관**.
* **Data Access Logs**: BigQuery 쿼리, GCS 객체 읽기(`storage.objects.get`) 기록 — **기본 비활성화(BigQuery만 예외로 일부 활성)**, 활성화 시 대용량 로그 비용 발생 주의!
* **Log Router (Sinks)**: 규제상 7년 장기 보관이 필요하면 **Cloud Storage(Archive Class + Bucket Lock)** 로, 보안/BI SQL 분석은 **BigQuery**로, 외부 SIEM(Splunk/Datadog) 연동은 **Pub/Sub**으로 라우팅합니다.

### 2.2 데이터 암호화 4단계 & Confidential Computing
1. **Google-managed keys (GMEK)**: 기본 자동 암호화 (AES-256).
2. **CMEK (Customer-Managed Encryption Keys)**: Cloud KMS에서 키 생성·순환 주기·폐기 권한을 고객이 직접 제어.
3. **CSEK (Customer-Supplied Encryption Keys)**: 고객이 온프렘에 키를 보유하고 API 호출 시마다 전달 (GCE/GCS 한정).
4. **Cloud EKM (External Key Manager)**: 키 물질 자체가 외부 서드파티 KMS(Thales, Fortanix)에 있어 Google 인프라 내부에 키가 절대 저장되지 않음.
5. **Confidential Computing (Confidential VM / GKE)**: 저장(At-rest)·전송(In-transit)을 넘어 **메모리 실행 중(In-use)** 데이터까지 AMD SEV / Intel TDX 하드웨어 암호화로 보호.

---

## 3. CI/CD 공급망 보안 & 무중단 배포 아키텍처

```
[Git Push] ──▶ [Cloud Build] ──▶ [Artifact Registry] ──▶ [Vulnerability Scan]
                                                                 │ (통과 시 서명)
                                                                 ▼
[GKE / Cloud Run] ◀── [Cloud Deploy (Canary 10%→100%)] ◀── [Binary Authorization Attestor]
```

* **Binary Authorization**: GKE/Cloud Run 배포 직전 Admission Controller에서 **신뢰할 수 있는 서명(Attestation)** 이 없는 이미지나 치명적 CVE가 있는 이미지의 실행을 차단합니다.
* **Cloud Deploy**: 개발 → 스테이징 → 프로덕션 승격(Promotion), 수동 승인 게이트, 그리고 **Canary / Blue-Green 롤아웃**을 선언적으로 관리합니다.

---

## 4. FinOps 비용 최적화 & 마이그레이션 도구

| 최적화 영역 | 핵심 도구 / 전략 | 절감 효과 및 시험 함정 |
| :--- | :--- | :--- |
| **컴퓨트 약정** | **Committed Use Discounts (CUD)**: Resource-based(vCPU/RAM) vs Spend-based(Cloud Run/AlloyDB) | 1년/3년 약정으로 **최대 57~70% 절감**. 비정규 배치는 **Spot VM (최대 91% 절감)** |
| **빅데이터 쿼리** | **BigQuery Partitioning + Clustering** + **Slots(Editions)** | `SELECT *` 금지! 날짜 파티션 필터링 + 필요한 컬럼만 조회해 스캔 바이트 90%+ 절감 |
| **스토리지/네트워크** | **GCS Autoclass**, 동일 리전 내 VM-GCS 통신 (무료), NAT 대신 Private Google Access | **Cross-Region Egress**와 Cloud NAT 대용량 트래픽 비용 주의! |
| **사전/자동 통제** | **Billing Export to BigQuery** + Budget Alerts(Pub/Sub → Cloud Run 자동 차단) + **Recommender** | 유휴 VM·과다 할당 디스크·미사용 IP는 Active Assist Recommender로 자동 식별 |


---

## 5. 실전 보안 컴플라이언스 · SRE · FinOps 심화 플레이북

### 5.1 Cloud Logging Sink 라우팅 & 로그 제외(Exclusion) 비용 최적화

```bash
# 1. 보안 감사 로그만 중앙 Archive 프로젝트의 BigQuery로 실시간 라우팅
gcloud logging sinks create org-audit-to-bq \
  bigquery.googleapis.com/projects/sec-audit-prod/datasets/org_audit_logs \
  --organization=123456789012 \
  --include-children \
  --log-filter='logName:"cloudaudit.googleapis.com"'

# 2. 대용량 Health Check / 200 OK 로드밸런서 디버그 로그 비용 절감용 Exclusion Filter
gcloud logging exclusions create drop-lb-healthcheck \
  --project=app-prod \
  --log-filter='resource.type="http_load_balancer" AND httpRequest.requestUrl:"/healthz" AND httpRequest.status=200'
```

### 5.2 GCP 마이그레이션 4대 서비스 선택 매트릭스

| 이관 대상 | 소스 환경 | 최적 GCP 서비스 | 핵심 동작 및 주의점 |
| :--- | :--- | :--- | :--- |
| **VM 서버 (Lift & Shift)** | VMware vSphere, AWS EC2, Azure VM | **Migrate to Virtual Machines** | 에이전트리스/블록 복제 스트리밍 → 테스트 클론 검증 후 Cutover |
| **관계형 DB (MySQL/PG/Oracle)** | 온프렘, AWS RDS/Aurora | **Database Migration Service (DMS)** | 초기 스냅샷 + **CDC(Change Data Capture)** 무중단 복제 (Oracle → AlloyDB/Cloud SQL PG 변환 포함) |
| **온라인 대용량 파일/객체** | AWS S3, Azure Blob, HTTP, 온프렘 NAS | **Storage Transfer Service** | 다중 에이전트 병렬 전송, 스케줄링, 체크섬 무결성 검증 |
| **오프라인 수백 TB~PB 데이터** | 저속 회선(<1Gbps) 또는 에어갭 데이터센터 | **Transfer Appliance** | 40TB~300TB 암호화 물리 장비 배송 → Google 데이터센터 직결 적재 |

### 5.3 Org Policy & Security Command Center (SCC) Premium 자동 대응
- **Security Command Center (SCC) Premium**: Event Threat Detection(크립토마이닝, IAM 비정상 권한 상승, 데이터 유출 시도) + Container Threat Detection(GKE 런타임 악성 바이너리 실행) + Vulnerability Assessment(Web Security Scanner)를 통합 탐지하고, **Pub/Sub → Cloud Run**으로 비준수 리소스(예: `0.0.0.0/0` SSH 오픈)를 자동 차단합니다.


---

## 6. 실전 GCP SRE · Terraform/Config Controller IaC · FinOps 자동화

```yaml
# Cloud Deploy Canary 파이프라인 예시 (clouddeploy.yaml): 25% -> 100% 검증 배포
apiVersion: deploy.cloud.google.com/v1
kind: DeliveryPipeline
metadata:
  name: payment-gke-pipeline
serialPipeline:
  stages:
    - targetId: staging
    - targetId: prod
      strategy:
        canary:
          runtimeConfig:
            kubernetes:
              gatewayServiceMesh:
                httpRoute: payment-route
                service: payment-svc
          canaryDeployment:
            percentages: [25]
            verify: true
```

### GCP FinOps 5대 핵심 체크리스트
1. **Billing Export to BigQuery** + Looker Studio로 프로젝트/라벨(`env`, `team`)별 일일 비용 시각화.
2. **Resource-based CUD vs Spend-based CUD**: GCE/GKE는 Resource CUD(vCPU/RAM), Cloud Run/AlloyDB/Spanner는 Spend-based CUD(시간당 약정).
3. **Cloud Storage Autoclass**: 접근 빈도 불명확 시 자동 티어링 (30일 미접근 → Nearline → 90일 Coldline → 365일 Archive).
4. **BigQuery Slots Autoscaling (Editions)**: 간헐적 분석 스파이크는 On-Demand 대신 Enterprise Edition + Baseline 0 / Max Slots Autoscaling 적용.
5. **Active Assist Recommender**: 유휴 IP, 미사용 Persistent Disk 스냅샷, 과다 할당 GCE VM 자동 축소.

---

## 7. IAM 심층 평가 모델 · Deny Policies · IAM Conditions (CEL) · Keyless 인증

Google Cloud IAM은 "누가(Principal), 어떤 조건에서(Condition), 어떤 리소스(Resource)에, 무슨 권한(Role)을 행사할 수 있는가"를 계층적으로 평가합니다.

### 7.1 IAM 정책 평가 순서 (Policy Evaluation Hierarchy)
1. **IAM Deny Policies (최우선 평가)**: Organization, Folder, Project 어느 레벨에 붙어 있든 **`Allow` 정책보다 무조건 우선**합니다. 단, `exceptionPrincipals` 필드에 비상 Break-glass 관리자 계정을 예외로 등록할 수 있습니다.
2. **Principal Access Boundary (PAB) Policies**: 특정 Principal(예: 외주 파트너 또는 특정 SA)이 접근할 수 있는 최대 리소스 경계 자체를 제한해 실수로 다른 프로젝트 권한을 부여받아도 접근을 차단합니다.
3. **IAM Allow Policies (하향 누적 상속)**: Organization → Folder → Project → Resource(버킷/테이블/KMS 키) 순으로 **합집합(Union)** 상속됩니다. 따라서 최상위 Organization에 `Editor`를 주면 하위 모든 프로젝트에서 수정 가능해지므로 절대 금지합니다.

### 7.2 IAM Conditions (CEL) & Keyless Workload Identity Federation
* **IAM Conditions**: **Common Expression Language (CEL)** 를 사용해 시간 만료(Time-bound), 리소스 접두사, Tag 기반으로 **Zero Standing Privileges(상시 권한 제거)** 를 구현합니다.
* **Service Account Impersonation vs Workload Identity Federation (WIF)**:
  * **사내 개발자/CI가 GCP 권한을 임시 위임**: `roles/iam.serviceAccountTokenCreator` 권한을 주고 `gcloud ... --impersonate-service-account=...` 실행(로컬 JSON 키 생성 0개!).
  * **외부 AWS / GitHub Actions / 온프레미스 워크로드**: OIDC/AWS STS 토큰을 Google Security Token Service(STS)에 제출해 단기 GCP OAuth 토큰으로 교환하는 **Workload Identity Federation** 사용.

```bash
# 1. IAM Deny Policy 예시: Break-glass 계정 외 누구도 감사 로그나 KMS 키를 삭제하지 못하게 차단
gcloud iam policies create deny-critical-deletes \
  --attachment-point=cloudresourcemanager.googleapis.com/organizations/123456789012 \
  --kind=denypolicies \
  --policy-file=deny-policy.json

# 2. GitHub Actions OIDC용 Workload Identity Pool & Provider 구성 (JSON 키 불필요!)
gcloud iam workload-identity-pools create "github-pool" \
  --location="global" --display-name="GitHub Actions Pool"

gcloud iam workload-identity-pools providers create-oidc "github-provider" \
  --location="global" \
  --workload-identity-pool="github-pool" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository_owner == 'my-org'"
```

```json
// IAM Condition (CEL) 예시: 2026년 12월 31일까지만 특정 접두사 버킷 접근 허용
{
  "role": "roles/storage.objectAdmin",
  "members": ["user:contractor@example.com"],
  "condition": {
    "title": "temp-bucket-access",
    "expression": "request.time < timestamp('2026-12-31T23:59:59Z') && resource.name.startsWith('projects/_/buckets/partner-drop-')"
  }
}
```

> **🎯 실전/시험 함정**:
> * **`roles/iam.serviceAccountUser` vs `roles/iam.serviceAccountTokenCreator`**: VM/Cloud Run에 특정 SA를 *부착(Attach)* 하려면 `serviceAccountUser`가 필요하지만, 코드 없이 *직접 토큰을 발급받아 Impersonate* 하려면 `serviceAccountTokenCreator`가 필요합니다.
> * **Basic Roles (`Owner`, `Editor`, `Viewer`)** 는 과도한 권한을 포함하므로 프로덕션에서는 반드시 **Predefined Role** 또는 **Custom Role** 을 사용해야 합니다.

---

## 8. VPC Service Controls (VPC-SC) · Access Context Manager 심층 설계 & 트러블슈팅

방화벽이 네트워크 패킷을 통제한다면, **VPC-SC**는 Google 관리형 데이터 API(BigQuery, GCS, Spanner, Vertex AI, Secret Manager) 계층에서 **컨텍스트 인식(Context-Aware) 데이터 반출 차단**을 수행합니다.

### 8.1 Perimeter 구성 요소 & Ingress / Egress 규칙
* **Restricted VIP (`restricted.googleapis.com` = `199.36.153.4/30`)**: Private Google Access나 온프레미스 Interconnect에서 VPC-SC가 지원하는 서비스 API만 통과시키는 전용 IP 대역입니다 (`private.googleapis.com` `199.36.153.8/30`과 구분!).
* **Access Level**: 사내 공인 IP 대역, BeyondCorp Endpoint Verification(OS 패치·디스크 암호화·회사 소유 기기), 또는 특정 Service Account를 신뢰 조건으로 정의합니다.
* **Ingress Rules vs Egress Rules**:
  * **Ingress Rule**: 경계 *밖*의 신뢰할 수 있는 클라이언트/프로젝트(예: 중앙 CI/CD 프로젝트)가 경계 *안*의 리소스(예: Artifact Registry)에 접근하도록 정밀 허용.
  * **Egress Rule**: 경계 *안*의 프로젝트가 경계 *밖*의 특정 리소스(예: 공용 데이터셋 BigQuery 프로젝트)로만 제한적으로 데이터를 내보내도록 허용.
* **Perimeter Bridge vs Ingress/Egress**: Bridge는 두 경계 간 모든 자원을 양방향으로 열어버리므로 세밀한 최소 권한 통제에는 **Ingress/Egress Rules**가 표준입니다.

### 8.2 Dry-Run Mode 기반 무중단 트러블슈팅 플레이북

```bash
# 1. 운영 영향 없이 Dry-Run 경계 먼저 생성하여 위반 사항만 Audit Log로 수집
gcloud access-context-manager perimeters dry-run create prod-data-perimeter \
  --policy=987654321 \
  --resources=projects/111111111111,projects/222222222222 \
  --restricted-services=bigquery.googleapis.com,storage.googleapis.com,aiplatform.googleapis.com \
  --access-levels=accessPolicies/987654321/accessLevels/corp_managed_devices

# 2. Cloud Logging에서 Dry-Run 위반 로그 조회 후 Ingress/Egress 보완
gcloud logging read 'protoPayload.metadata.@type="type.googleapis.com/google.cloud.audit.VpcServiceControlAuditMetadata" AND protoPayload.metadata.dryRun=true' --limit=20

# 3. 이상 없음 확인 후 Enforce 모드로 승격
gcloud access-context-manager perimeters dry-run enforce prod-data-perimeter --policy=987654321
```

> **🎯 실전/시험 함정**:
> * VPC-SC 적용 직후 Cloud Build나 Dataflow, Vertex AI가 실패한다면 90% 이상 **Google-managed Service Agent**가 경계 밖 공용 이미지/패키지를 읽다가 차단된 것입니다. 로그에서 `vpcServiceControlsUniqueId`를 확인하고 해당 Identity에 대한 **Egress/Ingress Rule** 또는 **VPC Accessible Services**를 추가하세요!

---

## 9. Cloud KMS (CMEK · CSEK · Cloud EKM · Cloud HSM) · Secret Manager · SCC Premium

### 9.1 KMS 아키텍처 & 암호화 옵션 정밀 비교

| 암호화 방식 | 키 보관 위치 | 키 순환/폐기 제어권 | 핵심 사용 사례 및 제약 |
| :--- | :--- | :--- | :--- |
| **Google-managed (GMEK)** | Google 내부 KMS | Google 자동 관리 | 기본 AES-256 암호화, 별도 규제 요건 없는 일반 워크로드 |
| **CMEK (Cloud KMS)** | Google Cloud KMS | 고객 제어 (자동 순환 주기, 즉시 비활성화/폐기) | **금융/의료 기본 표준** — Cloud SQL, Spanner, BigQuery, GCS, GKE Etcd 암호화 |
| **Cloud HSM** | Google 클라우드 내 전용 물리 HSM (FIPS 140-2 Level 3) | 고객 제어 + 하드웨어 키 추출 불가 | 국가/금융 규제상 소프트웨어 키가 아닌 **물리적 HSM 인증** 요구 시 |
| **Cloud EKM** | 외부 서드파티 KMS (Thales, Fortanix, 온프렘) | **고객 전권 보유** (Google에 키 물질 미저장) | **가장 엄격한 데이터 주권** — Access Justification과 결합해 Google 접근 시 사유 검증 |
| **CSEK** | 고객 온프레미스 (API 호출 시 매번 헤더 전달) | 고객 전권 (키 분실 시 영구 복구 불가!) | **GCE Persistent Disk와 GCS 한정** 지원 (BigQuery/Spanner 미지원!) |

### 9.2 KMS 직무 분리(Separation of Duties) & CLI 예시
* 암호화 키를 관리하는 **KMS 전용 프로젝트(`sec-kms-prod`)** 를 워크로드 프로젝트와 분리해, 워크로드 프로젝트의 `Owner`라도 KMS 키를 삭제/비활성화하지 못하게 격리합니다.

```bash
# 1. 90일 자동 순환 주기를 가진 CMEK 생성
gcloud kms keyrings create prod-kr --location=asia-northeast3 --project=sec-kms-prod
gcloud kms keys create bq-cmek-key \
  --keyring=prod-kr --location=asia-northeast3 --project=sec-kms-prod \
  --purpose=encryption --rotation-period=7776000s --next-rotation-time=2027-01-01T00:00:00Z

# 2. BigQuery Service Agent에 해당 키 사용 권한만 부여 (키 관리 권한 제외!)
gcloud kms keys add-iam-policy-binding bq-cmek-key \
  --keyring=prod-kr --location=asia-northeast3 --project=sec-kms-prod \
  --member="serviceAccount:bq-111111111111@bigquery-encryption.iam.gserviceaccount.com" \
  --role="roles/cloudkms.cryptoKeyEncrypterDecrypter"
```

* **Secret Manager**: DB 비밀번호, API 토큰, TLS 인증서를 버전 관리하며 **CMEK 암호화 + IAM 조건부 접근 + 자동 순환 알림(Pub/Sub → Cloud Run Functions)** 을 제공합니다.
* **Security Command Center (SCC) Premium**:
  * **Event Threat Detection (ETD)**: Audit Logs를 실시간 분석해 크립토마이닝, 비정상적 IAM 권한 상승, 데이터 반출 시도 탐지.
  * **Container Threat Detection (CTD)**: GKE 노드 커널 레벨에서 악성 리버스 셸, 변조된 바이너리 실행을 실시간 차단/경보.
  * **Attack Path Simulation**: 외부 노출 VM → 과도한 SA 권한 → BigQuery 민감 데이터까지 이어지는 공격 경로를 그래프 기반으로 우선순위화.

---

## 10. Cloud Observability 심층: Logging Sink · Log-based Metrics · Trace · Profiler · SLO Alerting

### 10.1 Log Router & 중앙 집중식 Aggregated Sink 아키텍처
* **로그 버킷 기본 보존 기간**: `_Required`(Admin Activity, System Event, Access Transparency)는 **400일 무료·수정 불가**, `_Default`는 **30일**(커스텀 버킷으로 최대 **3,650일(10년)** 까지 설정 가능).
* **Aggregated Org Sink**: Organization 루트에 `--include-children` 옵션으로 단일 Sink를 만들면 향후 생성되는 모든 신규 폴더/프로젝트의 감사 로그가 중앙 보안 프로젝트로 자동 수집됩니다.

### 10.2 분산 관측성 도구 4총사 & SLO Burn Rate Alerting
* **Cloud Trace**: 마이크로서비스 간 HTTP/gRPC 호출의 End-to-End 지연시간 폭포수(Waterfall) 분석으로 DB 병목 구간 식별.
* **Cloud Profiler**: 프로덕션 환경에서 **CPU/메모리 힙 오버헤드 < 0.5%** 로 상시 프로파일링해 핫스팟 함수와 메모리 누수 추적.
* **Cloud Error Reporting**: GKE/Cloud Run/Compute Engine의 스택 트레이스를 자동 정규화·그룹화해 신규 예외 발생 시 즉시 알림.
* **SLO Multi-Window Burn Rate Alerting**: 단일 임계치 알람 대신 Error Budget 소진 속도를 감시합니다.
  * **Fast Burn (긴급 Pager)**: 1시간 동안 월간 Error Budget의 **2% 이상** 소진 → 즉시 온콜 엔지니어 호출.
  * **Slow Burn (티켓)**: 6시간 동안 월간 Error Budget의 **5% 이상** 소진 → 업무 시간 내 조사 티켓 발행.

---

## 11. FinOps 심층: CUD · BigQuery Editions/Slots · BI Engine · 네트워크 Egress 최적화

1. **Committed Use Discounts (CUD) 전략**:
   * **Spend-based (Flexible) CUD**: 특정 머신 타입이나 리전에 묶이지 않고 Compute Engine/GKE/Cloud Run 전체의 시간당 지출액을 약정(1년 28%, 3년 46% 할인) — 아키텍처 변화가 잦은 스타트업/현대화 단계에 최적.
   * **Resource-based CUD**: 안정적인 24/7 상시 워크로드의 특정 리전 vCPU/RAM/GPU를 약정해 **최대 57~70% 할인** 획득 (**Billing Account 수준 CUD Sharing** 활성화로 조직 전체 유휴 약정 극대화!).
2. **BigQuery & 네트워크 Egress 비용 절감**:
   * **BigQuery Editions (Enterprise)**: 예측 불가능한 피크에는 `Baseline 0 + Max Autoscaling Slots`로 유휴 비용 0원 유지 + 반복 BI 대시보드는 **BI Engine**으로 재스캔 방지.
   * **네트워크 Egress 3대 함정**: ① Zone 간 통신(\$0.01/GB)을 줄이려면 GKE Topology Aware Routing / 단일 Zone 배치(고성능 컴퓨팅) 활용 ② **Cloud CDN / Media CDN** 으로 GCS/ALB 오리진 Egress 최대 80% 절감 ③ 지연 민감도가 낮은 대용량 백업 전송은 **Network Service Tiers — Standard Tier** 선택.

---

## 12. 인시던트 대응(IR) & 재해 복구(DR) RTO/RPO 아키텍처 플레이북

### 12.1 4단계 재해 복구(DR) 패턴 매트릭스

| DR 패턴 | 백업 / 복제 구성 | 예상 RTO | 예상 RPO | 비용 수준 |
| :--- | :--- | :---: | :---: | :---: |
| **Cold (Backup & Restore)** | GCS Dual/Multi-Region(Archive) + PD/Cloud SQL 스냅샷 + Terraform 코드 | 수 시간 | 수 시간~24시간 | 최저 ($) |
| **Warm (Pilot Light)** | DR 리전에 Cloud SQL Cross-Region Read Replica 상시 유지 + MIG Min=0 대기 | 15~30분 | 수 초~수 분 | 중간 ($$) |
| **Hot Standby (Active-Passive)** | DR 리전 축소 규모 GKE/MIG 상시 가동 + Global ALB Failover Group | < 5분 | 수 초 | 높음 ($$$) |
| **Multi-Region Active-Active** | **Global ALB + Multi-Region GKE + Cloud Spanner (`nam3`) + GCS Dual-Region Turbo** | **≈ 0초** | **0 (Turbo 15분)** | 최고 ($$$$) |

### 12.2 보안 인시던트(VM 침해 / SA 키 유출) 즉각 대응 플레이북
1. **증거 보존 (포렌식)**: 침해 의심 VM을 즉시 삭제하지 말고 **Stateful Disk Snapshot 생성** 후 전용 포렌식 프로젝트로 복사 + 메모리 덤프 확보.
2. **격리 (Containment)**: VM에서 외부 IP 제거 및 **인그레스/이그레스 전체 차단 방화벽 태그** 적용(연결 즉시 절단), SA 키 유출 시 해당 키 즉시 `disable` 및 IAM Deny 적용.
3. **원인 분석 & 복구**: Cloud Audit Logs(`Data Access` 포함) + VPC Flow Logs를 BigQuery로 쿼리해 횡적 이동(Lateral Movement) 범위 파악 → 검증된 Golden Image(Artifact Registry 서명본)로 클린 재배포.
