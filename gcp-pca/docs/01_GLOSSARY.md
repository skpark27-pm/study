# 📖 Google Cloud 아키텍처 대백과 용어사전 (GCP PCA)

> **글로벌 VPC · Shared VPC · VPC-SC · GKE Autopilot · Cloud Spanner · Bigtable · BigQuery · Vertex AI 36개 핵심 개념 심층 사전**

---

## 제1장. 리소스 계층 · 네트워킹 · 보안 (Domain 1 & 3)

### 1.1 Resource Hierarchy (Organization → Folders → Projects → Resources)
- **핵심 정의**: GCP의 모든 리소스는 반드시 하나의 **Project**(과금·쿼터·API 격리 경계)에 속하며, IAM Allow 정책은 상위에서 하위로 상속됩니다.
- **동작 원리**: 부서/환경(Prod/Dev)별로 **Folder**를 나누고, 최상위 Organization 또는 Folder에 **Organization Policy**(`constraints/compute.vmExternalIpAccess` 등)를 걸어 리전 제한·외부 IP 금지를 강제합니다.
- **실전/시험 함정**: 하위 Project의 Owner라도 상위 Organization/Folder에서 상속된 `Deny` 또는 **Organization Policy** 제약은 절대 우회할 수 없습니다.

### 1.2 Global VPC & Shared VPC
- **핵심 정의**: 단일 VPC가 전 세계 모든 리전에 걸쳐 존재하며(서브넷만 리전 단위), 리전 간 별도 Peering 없이 사설 IP로 통신합니다.
- **동작 원리**: **Shared VPC**는 중앙 네트워크/보안 팀이 **Host Project**에서 VPC·서브넷·방화벽을 관리하고, 각 앱 팀의 **Service Project**가 권한을 부여받은 서브넷에 GKE/GCE 워크로드만 배치하는 엔터프라이즈 표준입니다.
- **실전/시험 함정**: VPC Peering은 **비전이적(Non-transitive)** 이므로 A-B, B-C가 피어링되어도 A-C는 통신 불가! 전사 허브-스포크가 필요하면 **Shared VPC** 또는 **NCC(Network Connectivity Center)** 를 사용하세요.

### 1.3 VPC Service Controls (VPC-SC)
- **핵심 정의**: BigQuery, Cloud Storage, Vertex AI 등 관리형 API 주변에 컨텍스트 인식 **보안 경계(Security Perimeter)** 를 설정하는 데이터 유출(Exfiltration) 방어선입니다.
- **동작 원리**: 설령 IAM 권한이 있는 공격자가 내부자 키를 탈취해 외부 개인 GCP 프로젝트의 버킷으로 `bq extract`나 `gsutil cp`를 시도해도, 경계(Perimeter) 밖 요청을 API 레벨에서 원천 차단합니다.
- **실전/시험 함정**: "IAM 권한은 정상이지만 승인되지 않은 외부 프로젝트로의 데이터 반출을 막아라" → 정답은 무조건 **VPC Service Controls** (방화벽이나 Cloud Armor가 아님).

### 1.4 Cloud Armor & Identity-Aware Proxy (IAP)
- **핵심 정의**: **Cloud Armor**는 Global External ALB 앞단의 L7 WAF·DDoS(OWASP Top 10, Adaptive Protection) 방어막이며, **IAP**는 VPN 없이 사용자 ID·디바이스 상태로 사내 HTTPS 앱 및 VM SSH(`--tunnel-through-iap`)를 보호하는 Zero-Trust 프록시입니다.
- **실전/시험 함정**: 인터넷에 공개된 웹 API의 SQL Injection / 국가별 IP 차단은 `Cloud Armor`, 사내 임직원의 내부 어드민/VM SSH 무VPN 접속은 `IAP`입니다.

### 1.5 Workload Identity Federation & GKE Workload Identity
- **핵심 정의**: AWS, Azure, GitHub Actions, 온프레미스 환경에서 **장기 Service Account JSON 키를 발급·저장하지 않고** 단기 OIDC/SAML 토큰으로 GCP IAM 권한을 얻는 키리스 인증 표준입니다.
- **동작 원리**: GKE 내부 Pod가 Cloud Storage/BigQuery에 접근할 때도 K8s ServiceAccount를 GCP ServiceAccount에 매핑하는 **Workload Identity**를 사용합니다.
- **실전/시험 함정**: JSON 키 파일 다운로드 방식은 유출 위험 때문에 시험에서 100% 감점/오답 처리됩니다.

### 1.6 Cloud Interconnect (Dedicated vs Partner) & HA VPN
- **핵심 정의**: 온프레미스와 GCP VPC를 사설 연결하는 하이브리드 네트워크 옵션입니다.
- **동작 원리**: **Dedicated Interconnect**는 코로케이션 물리 직결(10/100 Gbps, 최저 지연), **Partner Interconnect**는 통신사 경유(50 Mbps~50 Gbps, 코로케이션 불필요), **HA VPN**은 공용 인터넷 IPsec 이중 터널 + Cloud Router(BGP)로 **99.99% SLA**를 보장합니다.
- **실전/시험 함정**: 단일 터널 Classic VPN이 아니라 BGP + 2개 인터페이스 구성의 **HA VPN**만이 99.99% SLA를 제공합니다.

### 1.7 Private Google Access vs Private Service Connect (PSC)
- **핵심 정의**: 외부 공인 IP가 없는 VM이 `storage.googleapis.com` 등에 접근하는 **Private Google Access**와, Google/타사 관리형 서비스(Cloud SQL, 파트너 SaaS)를 내 VPC 내부 사설 IP 엔드포인트로 끌어오는 **PSC**입니다.
- **실전/시험 함정**: VPC Peering 기반 Private Services Access는 IP 대역 충돌과 전이성 한계가 있어, 대규모 멀티테넌트/SaaS 연동에는 **Private Service Connect(PSC)** 가 최신 표준입니다.

### 1.8 Cloud KMS · CMEK · EKM · Confidential Computing
- **핵심 정의**: 고객이 키 순환 주기를 제어하는 **CMEK(Customer-Managed Encryption Keys)**, 키 자체를 외부 HSM/KMS(Thales, Fortanix)에 보관하는 **EKM(External Key Manager)**, 그리고 실행 중(In-Use) 메모리까지 AMD SEV/Intel TDX로 암호화하는 **Confidential VM/GKE**입니다.
- **실전/시험 함정**: "금융 규제상 Google 직원이 데이터는 물론 메모리와 암호화 키에도 절대 접근할 수 없어야 한다" → **EKM + Confidential Computing**.

### 1.9 Cloud NAT & Cloud DNS (Peering / Forwarding)
- **핵심 정의**: 외부 IP 없는 프라이빗 VM이 OS 패치 등을 위해 아웃바운드 인터넷 통신만 허용할 때 쓰는 **Cloud NAT**(인바운드 연결 불가), 그리고 사내 온프레미스 DNS와 조건부 포워딩을 연결하는 **Cloud DNS**입니다.

### 1.10 Binary Authorization & Artifact Registry
- **핵심 정의**: 취약점 스캔 및 CI/CD 서명(Attestation)을 통과한 검증된 컨테이너 이미지만 GKE/Cloud Run에 배포되도록 강제하는 공급망 보안 게이트(**Binary Authorization**)와 통합 패키지·이미지 저장소(**Artifact Registry**)입니다.

---

## 제2장. 컴퓨트 · 스토리지 · 데이터베이스 (Domain 2)

### 2.1 Compute Engine (GCE) & Sustained/Committed Use Discounts
- **핵심 정의**: 커스텀 vCPU/RAM 조합, 호스트 유지보수 시 **무중단 Live Migration**, 그리고 MIG(Managed Instance Groups) 기반 자동 확장을 제공하는 IaaS입니다.
- **비용 최적화**: 24/7 상시 워크로드는 1년/3년 약정(**CUD**, 최대 57~70% 할인), 결함 허용 배치/ML 학습은 **Spot VM**(최대 91% 할인, 선점 가능)을 사용합니다.

### 2.2 GKE (Autopilot vs Standard) & Gateway API
- **핵심 정의**: Google이 노드·보안·업그레이드·스케일링을 완전 관리하며 **실행 중인 Pod 리소스(vCPU/RAM/스토리지) 단위로만 과금**하는 **GKE Autopilot**과, 노드풀·커널·특수 GPU 구성을 직접 제어하는 **GKE Standard**입니다.
- **실전/시험 함정**: 운영 인력을 최소화하고 K8s 보안 모범 사례를 자동 적용하려면 `GKE Autopilot`, 데몬셋 특권 컨테이너나 특수 커널 튜닝이 필요하면 `GKE Standard`입니다.

### 2.3 Cloud Run & Eventarc
- **핵심 정의**: 상태 비저장(Stateless) HTTP/gRPC 컨테이너를 요청이 없을 때 **0으로 자동 축소(Scale-to-Zero)** 하고 GPU까지 지원하는 서버리스 컨테이너 플랫폼입니다. **Eventarc**를 통해 Pub/Sub, Cloud Storage, Audit Log 이벤트를 Cloud Run으로 라우팅합니다.
- **실전/시험 함정**: 컨테이너 패키징 유연성 + 서버리스 자동 확장 + 트래픽 분할(Canary)이 필요하면 GKE보다 **Cloud Run**이 압도적으로 단순하고 저렴합니다.

### 2.4 Cloud Storage 클래스 & Autoclass
- **핵심 정의**: 객체 스토리지 접근 빈도별 4대 클래스(**Standard** · **Nearline**(월 1회, 30일 최소 보관) · **Coldline**(분기 1회, 90일) · **Archive**(연 1회, 365일))와, 접근 패턴을 자동 분석해 클래스를 오르내리는 **Autoclass**입니다.
- **실전/시험 함정**: 모든 클래스가 동일한 **밀리초(ms) 단위 즉시 접근 지연시간**을 가지며(S3 Glacier와 다름!), 차이점은 오직 **최소 보관 기간과 조회 요금**입니다.

### 2.5 Persistent Disk · Hyperdisk · Cloud Filestore
- **핵심 정의**: GCE/GKE용 블록 스토리지(**Persistent Disk**, **Hyperdisk Extreme/Balanced** — IOPS·처리량 독립 프로비저닝)와 다중 노드 `ReadWriteMany(RWX)` 공유 파일 시스템(**Filestore** NFS)입니다.

### 2.6 Cloud SQL vs AlloyDB for PostgreSQL
- **핵심 정의**: 단일 리전 관리형 MySQL/PostgreSQL/SQL Server(<64TB)인 **Cloud SQL**과, 스토리지·컴퓨팅 분리 아키텍처로 **99.99% SLA(유지보수 다운타임 <60초)** 및 표준 PostgreSQL 대비 4배 트랜잭션·100배 분석(HTAP Columnar Engine) 성능을 내는 **AlloyDB**입니다.

### 2.7 Cloud Spanner (글로벌 분산 RDBMS)
- **핵심 정의**: **TrueTime(원자시계 + GPS)** 동기화로 전 세계 다중 리전/대륙에 걸쳐 **수평 확장(무제한 Scale-out) + 99.999% SLA + 강한 ACID 일관성(External Consistency)** 을 동시에 제공하는 유일한 분산 SQL 데이터베이스입니다.
- **실전/시험 함정**: 단순 리전 내 SQL 요구사항에는 과도하므로, **"글로벌 멀티 리전 동시 쓰기 + 강한 일관성 + 수십 TB 이상 RDBMS"** 키워드가 나올 때만 선택하세요.

### 2.8 Cloud Bigtable (초저지연 Wide-Column NoSQL)
- **핵심 정의**: HBase 호환 페타바이트급 NoSQL로, IoT 시계열·금융 틱 데이터·추천 피처 스토어 등에서 **한 자릿수 밀리초(1~6ms) 지연과 초당 수백만 건 쓰기/읽기**를 처리합니다.
- **실전/시험 함정**: SQL JOIN이나 ACID 다중 행 트랜잭션이 필요하면 Bigtable이 아니라 Spanner/Cloud SQL을 써야 하며, Bigtable에서는 **Hotspotting을 막는 Row Key 설계(역순 타임스탬프, 해시 프리픽스)** 가 핵심입니다.

### 2.9 Firestore (Native vs Datastore Mode) & Memorystore
- **핵심 정의**: 모바일·웹 실시간 동기화와 오프라인 캐싱을 지원하는 서버리스 문서 DB **Firestore**, 그리고 초저지연 인메모리 캐시(Redis Cluster / Valkey / Memcached)인 **Memorystore**입니다.

---

## 제3장. 데이터 엔지니어링 · 분석 · Vertex AI (Domain 4)

### 3.1 BigQuery (Serverless Data Warehouse & BQML)
- **핵심 정의**: 스토리지와 컴퓨팅이 분리된 페타바이트급 서버리스 DW로, **Capacitor 컬럼형 저장** + Dremel 실행 엔진을 사용합니다. **BigQuery ML(BQML)** 로 SQL만으로 회귀·분류·시계열·원격 LLM(`ML.GENERATE_TEXT`)을 실행하며, **BigLake**로 GCS/AWS S3 위 Iceberg/Parquet 데이터를 통합 쿼리합니다.
- **비용/성능 최적화**: **Partitioning**(날짜/정수 범위 분할로 스캔 바이트 절감) + **Clustering**(정렬 저장) + 예측 가능 대용량은 **Editions(Slots 예약)** 사용.

### 3.2 Cloud Pub/Sub & Dataflow (Apache Beam)
- **핵심 정의**: 글로벌 비동기 메시징 백본 **Pub/Sub**(최소 1회 전달 At-least-once, Exactly-once 옵션, Dead Letter Topic)과, 배치/스트리밍을 단일 코드로 처리하는 서버리스 **Dataflow**(Apache Beam: Windowing, Watermark, Late Data 처리)입니다.

### 3.3 Dataproc & Cloud Composer (Apache Airflow)
- **핵심 정의**: 기존 온프레미스 Hadoop/Spark/Hive 클러스터를 최소 변경으로 리프트앤시프트하는 **Dataproc**(작업 완료 후 자동 삭제되는 Ephemeral 클러스터 + GCS 저장 권장)과, DAG 기반 파이프라인 오케스트레이터 **Cloud Composer**(관리형 Airflow)입니다.

### 3.4 Dataplex & Cloud Data Fusion
- **핵심 정의**: 데이터 레이크하우스 전체의 메타데이터 계보(Lineage)·데이터 품질·통합 거버넌스를 관리하는 **Dataplex**와, 코드 없는 시각적 ETL 파이프라인 도구 **Cloud Data Fusion**입니다.

### 3.5 Vertex AI Platform & Model Garden
- **핵심 정의**: 데이터 준비·커스텀 학습·하이퍼파라미터 튜닝·엔드포인트 서빙·모니터링(Feature Drift/Skew)을 통합한 엔드투엔드 MLOps 플랫폼입니다. **Model Garden**에서 Gemini, Gemma, Llama 등 파운데이션 모델을 즉시 배포합니다.

### 3.6 Vertex AI Pipelines (Kubeflow) & Feature Store
- **핵심 정의**: ML 학습·평가·배포 워크플로우를 재현 가능하게 자동화하는 **Vertex AI Pipelines**와, 온라인(초저지연 서빙) 및 오프라인(학습용) 피처를 일관되게 제공해 Training-Serving Skew를 막는 **Vertex AI Feature Store**입니다.

### 3.7 Vertex AI Vector Search & RAG Engine
- **핵심 정의**: ScaNN 알고리즘 기반으로 수십억 개 임베딩 벡터를 밀리초 단위로 근사 최근접 이웃(ANN) 검색하는 **Vertex AI Vector Search**와, 문서 파싱·청킹·그라운딩을 결합한 엔터프라이즈 RAG 아키텍처입니다.

### 3.8 Model Armor & Sensitive Data Protection (Cloud DLP)
- **핵심 정의**: LLM 입출력 단계에서 프롬프트 인젝션·탈옥·유해 콘텐츠를 실시간 필터링하는 **Model Armor**와, 텍스트/BigQuery/GCS 내 주민번호·카드번호 등 PII를 자동 탐지·마스킹·토큰화하는 **Cloud DLP**입니다.

---

## 제4장. 운영 우수성 · 마이그레이션 · 사례 연구 (Domain 3 & 4)

### 4.1 Cloud Monitoring · Cloud Logging · Cloud Trace
- **핵심 정의**: Google Cloud Observability 핵심 3축으로, 시계열 메트릭·SLI/SLO 알람(**Monitoring**), 로그 라우터(BigQuery/GCS/Pub/Sub) 및 30~400일 보관(**Logging**), 분산 마이크로서비스 지연 병목 추적(**Trace**)을 제공합니다.

### 4.2 Cloud Audit Logs (Admin Activity vs Data Access)
- **핵심 정의**: "누가, 언제, 어디서, 무엇을 했는가"를 기록하는 감사 로그입니다. **Admin Activity**(리소스 생성/권한 변경)는 항상 무료 자동 활성화되며, **Data Access**(BigQuery 쿼리, GCS 객체 읽기)는 기본 비활성화(비용 고려해 필요 프로젝트만 활성화)입니다.

### 4.3 Database Migration Service (DMS) & Migrate to Virtual Machines
- **핵심 정의**: 온프레미스/타 클라우드 MySQL·PostgreSQL·Oracle을 Cloud SQL/AlloyDB로 CDC 무중단 이전하는 **DMS**와, VMware/EC2/Azure VM을 GCE로 블록 복제 이전하는 **Migrate to Virtual Machines**입니다.

### 4.4 Storage Transfer Service & Transfer Appliance
- **핵심 정의**: AWS S3, Azure Blob, HTTP 서버 또는 온프레미스 NAS에서 GCS로 온라인 병렬 전송하는 **Storage Transfer Service**와, 수백 TB~PB 오프라인 데이터를 물리 어플라이언스로 운송하는 **Transfer Appliance**입니다.

### 4.5 Cloud Build · Cloud Deploy · Config Sync
- **핵심 정의**: 서버리스 CI 빌드/테스트(**Cloud Build**), 승인 게이트와 카나리 롤아웃을 지원하는 CD 파이프라인(**Cloud Deploy**), GKE 멀티 클러스터 GitOps 동기화(**Config Sync**) 조합입니다.

### 4.6 Deployment Strategies (Blue/Green · Canary · Rolling)
- **핵심 정의**: 무중단 배포 및 위험 완화 패턴입니다. **Blue/Green**은 두 환경을 유지해 즉시 롤백 가능(비용 2배), **Canary**는 Cloud Run/Load Balancer 트래픽 분할(5% → 25% → 100%)로 점진 검증, **Rolling**은 인스턴스를 순차 교체합니다.

### 4.7 SRE Principles (SLI · SLO · Error Budget)
- **핵심 정의**: 사용자 체감 지표(**SLI**, 예: 99.9% 요청이 200ms 이하), 내부 목표치(**SLO**, SLA보다 엄격하게 설정), 그리고 `100% - SLO`로 허용된 실패 여유분(**Error Budget**)입니다. Error Budget이 소진되면 신규 기능 배포를 멈추고 안정화 작업에 집중합니다.

### 4.8 FinOps & Cost Optimization (Labels · Budgets · Recommender)
- **핵심 정의**: Billing Export to BigQuery로 부서/서비스별 원가를 시각화하고, **Active Assist Recommender**로 유휴 VM·과다 할당 디스크를 자동 축소하며, Budget Alerts(Pub/Sub 연동)로 예산 초과를 조기 경보합니다.

### 4.9 PCA 4대 공식 사례 연구 (Case Studies) 핵심 포인트
- **핵심 정의**: 시험에 반복 출제되는 가상 기업 시나리오입니다.
  - **Mountkirk Games**: 글로벌 모바일 게임 백엔드 → **GKE + Cloud Spanner/Memorystore + BigQuery**
  - **TerramEarth**: 전 세계 중장비 IoT 텔레메트리 → **Pub/Sub + Dataflow + BigQuery + BQML**
  - **Helicopter Racing League (HRL)**: 실시간 레이싱 영상 AI 예측 → **Vertex AI + Cloud Run + Global ALB**
  - **Ehrlichkeit / FinTech / Healthcare**: 엄격한 규제·하이브리드 → **VPC-SC + CMEK/EKM + Dedicated Interconnect + Shared VPC**

---

## 제5장. 심화 아키텍처 & 실무 엔지니어링 용어 28선

### 5.1 Organization Policy Service (Boolean/List Constraints & Tag-based Conditions)
- **정의**: Organization, Folder, Project 계층에 리소스 생성 규칙(리전 제한, 외부 IP 차단, SA 키 발급 금지 등)을 강제하는 중앙 거버넌스 가드레일입니다.
- **동작 메커니즘**: Boolean(단일 on/off) 또는 List(허용/거부 목록) 제약조건이 하향 상속되며, **Org Policy v2**에서는 Resource Manager **Tag**를 조건식(`resource.matchTag(...)`)으로 걸어 특정 Sandbox 프로젝트만 예외 허용할 수 있습니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud org-policies enable-enforce iam.disableServiceAccountKeyCreation --organization=123456789012
  gcloud org-policies enable-enforce compute.vmExternalIpAccess --organization=123456789012
  ```
- **시험 함정**: 하위 Project의 `Owner`라도 상위 Organization/Folder에서 상속된 Organization Policy 제약을 절대 우회하거나 삭제할 수 없습니다.

### 5.2 IAM Deny Policies & Principal Access Boundary (PAB)
- **정의**: **IAM Deny Policy**는 특정 Principal의 특정 Permission 실행을 조직/폴더/프로젝트 수준에서 무조건 거부하는 정책이며, **PAB**는 Principal이 접근할 수 있는 최대 리소스 경계를 고정하는 정책입니다.
- **동작 메커니즘**: IAM 정책 평가 시 **Deny Policy가 모든 Allow Policy보다 최우선** 적용됩니다(단, 비상용 `exceptionPrincipals` 지정 가능). PAB는 실수로 타 부서 프로젝트의 Allow 권한을 받더라도 경계 밖 접근을 막아줍니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud iam policies create deny-kms-destroy \
    --attachment-point=cloudresourcemanager.googleapis.com/organizations/123456789012 \
    --kind=denypolicies --policy-file=deny-kms.json
  ```
- **시험 함정**: IAM Allow만으로는 "모든 관리자 포함 예외 없이 특정 API 호출 금지"를 보장할 수 없으므로 반드시 **IAM Deny Policy**를 사용해야 합니다.

### 5.3 IAM Conditions (CEL 기반 시간·리소스·태그 조건부 접근 제어)
- **정의**: **Common Expression Language (CEL)** 표현식을 IAM Role 바인딩에 첨부해 요청 시간, 리소스 이름 접두사, 리소스 태그, 액세스 레벨이 일치할 때만 권한을 활성화하는 메커니즘입니다.
- **동작 메커니즘**: 인증된 Principal이 API를 호출할 때마다 IAM 엔진이 CEL 조건식을 실시간 평가하여 `true`일 때만 권한을 승인하며, 만료 시간이 지나면 별도 회수 작업 없이 권한이 자동 소멸합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud projects add-iam-policy-binding prod-proj \
    --member="user:ops@example.com" --role="roles/compute.admin" \
    --condition="expression=request.time < timestamp('2026-12-31T09:00:00Z'),title=jit-window"
  ```
- **시험 함정**: 상시 권한(Standing Privileges)을 줄이고 외주/임시 점검 인력에게 정해진 시간만 권한을 주라는 문제에서는 **IAM Conditions(`request.time`)** 또는 **PAM(Privileged Access Manager)** 이 정답입니다.

### 5.4 Network Connectivity Center (NCC) & VPC Spoke / Hybrid Spoke
- **정의**: 다수의 VPC, Cloud Interconnect VLAN Attachment, HA VPN, SD-WAN 라우터 어플라이언스를 중앙 **Hub**에 **Spoke**로 연결해 글로벌 메시/허브-스포크 라우팅을 제공하는 관리형 오케스트레이터입니다.
- **동작 메커니즘**: 기존 VPC Peering의 비전이적(Non-transitive) 한계와 25개 피어링 제한을 극복하여, Hub에 등록된 **VPC Spokes 간 전이적 사설 통신**과 온프렘-클라우드 간 **Site-to-Site Data Transfer**를 Google 글로벌 백본 위에서 수행합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud network-connectivity hubs create global-enterprise-hub
  gcloud network-connectivity spokes linked-vpc-network create spoke-prod \
    --hub=global-enterprise-hub --vpc-network=projects/host-proj/global/networks/vpc-prod --global
  ```
- **시험 함정**: NCC Hub 내 모든 VPC Spoke의 서브넷 CIDR은 **절대 중복될 수 없으며**, 2개 이상의 독립 Org 간 소규모 1:1 연결은 VPC Peering이, 10개 이상 VPC/하이브리드 전이 통신은 **NCC**가 정답입니다.

### 5.5 Cloud Router & BGP Custom Route Advertisement (MED · ASN · Graceful Restart)
- **정의**: VPC와 온프레미스 라우터 간에 BGP(Border Gateway Protocol)로 서브넷 경로를 동적 교환하는 완전 관리형 분산 소프트웨어 라우터입니다.
- **동작 메커니즘**: **MED(Advertised Route Priority)** 값이 낮을수록 우선 경로로 선택되며, **Custom Route Advertisement**를 통해 기본 서브넷 외에 `199.36.153.4/30`(Restricted Google APIs) 같은 특수 VIP 대역을 온프레미스에 광고할 수 있습니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud compute routers update cr-seoul --region=asia-northeast3 \
    --advertisement-mode=CUSTOM \
    --set-advertisement-ranges=199.36.153.4/30="RestrictedVIP",35.199.192.0/19="CloudDNS"
  ```
- **시험 함정**: Cloud Router는 컨트롤 플레인 BGP 경로 교환만 담당하며 실제 패킷 포워딩 병목이 되지 않습니다. 또한 타 리전 서브넷까지 광고하려면 VPC의 `bgp-routing-mode`가 반드시 **`GLOBAL`** 이어야 합니다.

### 5.6 Cloud CDN & Media CDN (Cache Mode · Signed Cookies · Negative Caching)
- **정의**: Google 글로벌 에지 POP(100+ 도시)에서 웹 정적 자산(**Cloud CDN**) 또는 대용량 4K/라이브 스트리밍 미디어(**Media CDN**)를 캐싱해 오리진 부하와 Egress 비용을 줄이는 서비스입니다.
- **동작 메커니즘**: `CACHE_ALL_STATIC` vs `FORCE_CACHE_ALL` 모드를 지원하며, 유료 구독자 전용 콘텐츠 보호 시 **Signed URL / Signed Cookies**로 시간·IP 제한 서명을 검증하고, 오리진 404/500 폭주를 막는 **Negative Caching**을 제공합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud compute backend-buckets create static-cdn-backend \
    --gcs-bucket-name=my-web-assets --enable-cdn --cache-mode=CACHE_ALL_STATIC
  ```
- **시험 함정**: Cloud CDN은 **Global External Application LB** 또는 **Classic Application LB**와만 통합되며, 대규모 영상/게임 패치 배포 등 초고대역폭 미디어 스트리밍은 **Media CDN**이 표준입니다.

### 5.7 Network Intelligence Center (Connectivity Tests · Network Topology · Flow Logs)
- **정의**: GCP 네트워크의 가시성·진단·성능 모니터링을 통합 제공하는 관제 스위트입니다.
- **동작 메커니즘**: **Connectivity Tests**는 실제 패킷을 보내지 않고 VPC 방화벽, 라우팅 테이블, BGP, PSC, Peering 구성을 정적 분석해 어느 홉에서 패킷이 Drop되는지 즉시 시각화하며, **Performance Dashboard**는 리전 간 패킷 손실/RTT를 실시간 보여줍니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud network-management connectivity-tests create test-vm-to-onprem \
    --source-instance=projects/p1/zones/asia-northeast3-a/instances/app-1 \
    --destination-ip-address=10.200.5.10 --destination-port=5432 --protocol=TCP
  ```
- **시험 함정**: VM 간 연결이 안 될 때 SSH로 들어가 `tcpdump`를 뜨기 전(특히 공인 IP가 없거나 관리형 DB일 때), **Connectivity Tests**와 **Firewall Rules Logging**이 시험 정답으로 가장 빈출됩니다.

### 5.8 Packet Mirroring & Cloud IDS (Intrusion Detection System)
- **정의**: **Packet Mirroring**은 특정 서브넷/태그 VM의 인바운드·아웃바운드 전체 패킷(헤더+페이로드)을 복제해 보안 분석기(Collector ILB)로 보내는 기능이며, **Cloud IDS**는 Palo Alto Networks 엔진 기반 관리형 L7 침입 탐지 서비스입니다.
- **동작 메커니즘**: Packet Mirroring은 프로덕션 트래픽 지연 없이 비동기 복제본을 Collector로 전송하고, Cloud IDS는 VPC 내부 트래픽(East-West)과 인바운드의 악성코드·스파이웨어·C2 통신을 실시간 탐지해 Logging/SCC로 경보합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud compute packet-mirrorings create mirror-prod-app \
    --region=asia-northeast3 --network=shared-vpc-prod \
    --collector-ilb=sec-collector-ilb --mirrored-subnets=prod-app-subnet
  ```
- **시험 함정**: **VPC Flow Logs**는 메타데이터(5-tuple, 바이트/패킷 수)만 샘플링 기록하지만, 페이로드 수준 L7 심층 패킷 검사(DPI) 및 침입 탐지(IDS)가 필요하면 **Packet Mirroring + Cloud IDS**를 선택합니다.

### 5.9 VPC-Native GKE Cluster (Alias IP Ranges) & Private Cluster
- **정의**: VPC 서브넷의 **Secondary IP Ranges(Alias IP)** 를 사용해 Pod와 Service에 VPC 네이티브 사설 IP를 직접 할당하는 GKE 네트워크 모드입니다.
- **동작 메커니즘**: VPC 라우팅 테이블에 노드별 정적 라우트를 추가하는 구형(Route-based) 방식과 달리, Alias IP는 VPC 내에서 1급 라우팅 대상으로 취급되어 **Container-native Load Balancing(NEG)**, PSC, Cloud SQL Private IP 직접 연동이 가능합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud container clusters create priv-gke --region=asia-northeast3 \
    --enable-ip-alias --enable-private-nodes --master-ipv4-cidr=172.16.0.0/28 \
    --enable-master-authorized-networks --master-authorized-networks=203.0.113.0/24
  ```
- **시험 함정**: Private Cluster에서 노드 외부 인터넷 접속(이미지 Pull 등)이 막혔을 때는 **Cloud NAT**을, Control Plane 접근이 막혔을 때는 **Master Authorized Networks**에 접속 출발지 IP(또는 IAP Bastion)를 추가해야 합니다.

### 5.10 GKE Gateway API vs Ingress & Multi-Cluster Gateway (MCG)
- **정의**: 쿠버네티스 표준 차세대 L7 트래픽 라우팅 API로, 인프라 관리자용 `GatewayClass`/`Gateway`와 앱 개발자용 `HTTPRoute` 역할을 분리하며, **Multi-Cluster Gateway**로 다중 리전 GKE 클러스터 간 글로벌 트래픽을 분산합니다.
- **동작 메커니즘**: GKE Fleet(Hub)에 여러 리전의 GKE 클러스터를 등록하고 `MultiClusterService`를 선언하면, `gke-l7-global-external-managed-mc` 컨트롤러가 단일 Global External ALB를 자동 프로비저닝해 지역 장애 시 자동 페일오버합니다.
- **실전 CLI/설정 예시**:
  ```yaml
  apiVersion: gateway.networking.k8s.io/v1beta1
  kind: Gateway
  metadata:
    name: external-http
  spec:
    gatewayClassName: gke-l7-global-external-managed-mc
    listeners:
      - name: https
        protocol: HTTPS
        port: 443
  ```
- **시험 함정**: 기존 `Ingress` 오브젝트는 단일 클러스터 범위이며 Canary 가중치 분할이나 멀티클러스터 페일오버가 어렵습니다. **멀티 리전 GKE 클러스터 간 단일 IP 자동 페일오버** 키워드에는 **Multi-Cluster Gateway (MCG)** 가 정답입니다.

### 5.11 GKE Node Auto-Provisioning (NAP) & HPA / VPA
- **정의**: **NAP**는 Pending 상태의 Pod가 요구하는 CPU/RAM/GPU 스펙에 딱 맞는 **신규 Node Pool 자체를 자동으로 생성·삭제**하는 기능이며, **HPA**는 Pod 복제본 수를, **VPA**는 Pod의 CPU/Memory Requests 값을 자동 조정합니다.
- **동작 메커니즘**: Cluster Autoscaler가 기존에 정의된 Node Pool 크기만 늘리는 반면, NAP는 워크로드에 최적화된 머신 타입(예: `n2-highmem-16` 또는 T4 GPU 노드풀)을 동적으로 만들어 리소스 낭비를 제거합니다(Autopilot에서는 기본 내장).
- **실전 CLI/설정 예시**:
  ```bash
  gcloud container clusters update prod-gke --region=asia-northeast3 \
    --enable-autoprovisioning --min-cpu=4 --max-cpu=200 --min-memory=16 --max-memory=800
  ```
- **시험 함정**: **HPA와 VPA를 동시에 CPU/Memory 기준으로 설정하면 서로 충돌(Thrashing)** 합니다! VPA는 주로 단일/소수 Stateful Pod에 쓰거나, HPA와 함께 쓸 때는 HPA를 Custom Metrics(QPS)로, VPA를 CPU/Mem Recommendation 모드로 분리합니다.

### 5.12 Cloud Run Direct VPC Egress vs Serverless VPC Access Connector
- **정의**: 서버리스 Cloud Run 컨테이너가 사내 VPC 내부의 Cloud SQL, Memorystore, Private GKE 서비스에 사설 IP로 접근할 수 있게 연결하는 아키텍처입니다.
- **동작 메커니즘**: 구형 **Serverless VPC Access Connector**는 별도 `e2-micro`/`f1-micro` VM 프록시 인스턴스(최소 2대 상시 과금!)를 유지해야 했으나, 최신 **Direct VPC Egress**는 별도 프록시 VM 없이 **컨테이너에 VPC 서브넷 IP를 직접 바인딩**해 지연시간과 비용을 모두 제거합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud run deploy api-svc --image=gcr.io/p/api:1 \
    --network=shared-vpc-prod --subnet=run-subnet --vpc-egress=private-ranges-only
  ```
- **시험 함정**: 대량 트래픽에서 VPC Connector 인스턴스 병목이나 상시 VM 비용을 없애려면 **Direct VPC Egress**가 최신 표준이며, 인터넷 트래픽까지 사내 고정 IP(Cloud NAT)를 타게 하려면 `--vpc-egress=all-traffic`을 지정합니다.

### 5.13 Cloud Batch & Sole-Tenant Nodes (BYOL · 물리 격리)
- **정의**: **Cloud Batch**는 대규모 병렬 HPC/ML/렌더링 배치 작업을 스케줄링해 완료 시 VM을 자동 반납하는 완전 관리형 배치 서비스이며, **Sole-Tenant Nodes**는 물리 호스트 전체를 단일 고객에게 독점 할당하는 GCE 옵션입니다.
- **동작 메커니즘**: Cloud Batch는 작업 큐와 Spot VM 재시도, GCS FUSE 마운트를 자동화합니다. Sole-Tenant Nodes는 물리 코어 수 기반 기존 상용 SW(Windows/Oracle/SQL Server)의 **BYOL(Bring Your Own License)** 규정과 금융/국방의 물리적 서버 격리 요건을 충족합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud compute sole-tenancy node-groups create oracle-byol-grp \
    --zone=asia-northeast3-a --node-template=n2-node-tpl --target-size=2 \
    --maintenance-policy=restart-in-place
  ```
- **시험 함정**: 기존 데이터센터의 **코어 기반 Windows/Oracle 영구 라이선스(BYOL)** 를 클라우드에서 그대로 쓰고 싶다면 일반 공유 호스트 VM이 아닌 **Sole-Tenant Nodes**를 사용해야 라이선스 감사를 통과합니다.

### 5.14 Cloud Spanner TrueTime · Interleaved Tables · Bit-Reversed Sequence
- **정의**: **TrueTime**은 원자시계+GPS로 분산 노드 간 절대 시간 오차를 수 ms 내로 묶는 API이며, **Interleaved Tables**는 부모-자식 행을 디스크 내 물리적으로 인접 저장해 JOIN을 가속하는 스키마 기법입니다.
- **동작 메커니즘**: Spanner의 키 범위는 **Split** 단위로 서버에 분산되는데, 순차 증가 PK(`1, 2, 3...` 또는 `TIMESTAMP`)를 쓰면 마지막 Split에 쓰기가 집중되어 Hotspotting이 발생합니다. **`bit_reversed_positive` 시퀀스**나 **UUIDv4**를 쓰면 키 값이 전체 Split에 균등 분산됩니다.
- **실전 CLI/설정 예시**:
  ```sql
  CREATE SEQUENCE order_seq OPTIONS (sequence_kind = 'bit_reversed_positive');
  CREATE TABLE Orders (
    OrderId INT64 DEFAULT (GET_NEXT_SEQUENCE_VALUE(SEQUENCE order_seq))
  ) PRIMARY KEY (OrderId);
  ```
- **시험 함정**: PK를 UUIDv4로 잘 설계했더라도 **보조 인덱스(Secondary Index)의 첫 번째 컬럼이 `CreatedAt TIMESTAMP` 단조 증가 컬럼**이면 인덱스 테이블에서 똑같이 Hotspotting이 발생합니다!

### 5.15 Cloud Spanner Multi-Region Configurations (`nam3` vs `nam-eur-asia1` & Read-Only Replicas)
- **정의**: Spanner 인스턴스 생성 시 리전 토폴로지를 결정하는 구성으로, 대륙 내 고가용성(`nam3`, `eur3`)과 대륙 간 글로벌 분산(`nam-eur-asia1`)을 선택할 수 있습니다.
- **동작 메커니즘**: 쓰기(Read-Write) 트랜잭션은 **Paxos Voting Replicas**의 과반수 합의를 거쳐야 하므로 리전 간 거리가 멀수록 쓰기 지연이 증가합니다. 반면, 사용자 가까운 리전에 **Read-Only Replica**를 두고 **`Stale Read` (`Exact Staleness 15s`)** 를 호출하면 Lock 및 Paxos 왕복 없이 로컬에서 즉시 읽을 수 있습니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud spanner instances create global-game-db \
    --config=nam-eur-asia1 --description="Global Inventory" --processing-units=1000
  ```
- **시험 함정**: `nam3`는 단일 리전 전체가 다운되어도 **RPO=0, RTO < 1분(99.999% SLA)** 로 자동 무중단 서비스되지만, 글로벌 유저 읽기 지연까지 줄여야 하면 Read-Only Replica + Stale Read 조합을 선택합니다.

### 5.16 Cloud Storage Dual-Region & Turbo Replication (RPO 15분)
- **정의**: 사용자가 명시적으로 지정한 **2개의 특정 리전**(예: 서울 `asia-northeast3` + 도쿄 `asia-northeast1`)에 객체를 저장·복제하는 스토리지 위치 유형과 고속 비동기 복제 옵션입니다.
- **동작 메커니즘**: 일반 Multi-Region(`ASIA`)이나 기본 Dual-Region은 비동기 복제 완료 시간(RPO)을 수치로 보장하지 않지만, **Turbo Replication**을 켜면 새로 기록된 객체의 99.9%가 **15분 이내(RPO ≤ 15분)** 에 보조 리전으로 복제됨을 SLA로 보장합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud storage buckets create gs://fin-dr-vault \
    --location=asia --placement=asia-northeast3,asia-northeast1 --rpo=ASYNC_TURBO
  ```
- **시험 함정**: "데이터 주권상 반드시 지정된 두 도시(예: 프랑크푸르트와 벨기에)에만 데이터를 보관하면서 RPO 15분 이내 복구를 보장하라" → Multi-Region `EU`가 아니라 **Configurable Dual-Region + Turbo Replication (`--rpo=ASYNC_TURBO`)**!

### 5.17 Cloud Storage Object Lifecycle Management · Retention Policy · Bucket Lock
- **정의**: 객체의 나이·버전 수에 따라 스토리지 클래스를 자동 전환/삭제하는 **Lifecycle**과, 지정된 기간 동안 객체 삭제·수정을 강제 차단(WORM)하는 **Retention Policy Lock**입니다.
- **동작 메커니즘**: Lifecycle 규칙으로 `30일 경과 시 Nearline`, `90일 경과 시 Coldline`, `비최신 버전 3개 초과 시 삭제`를 자동화할 수 있습니다. Retention Policy에 **`lock-retention-policy`** 를 실행하면 만료 전까지 삭제가 영구 차단됩니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud storage buckets update gs://audit-archive --lifecycle-file=lifecycle.json
  gcloud storage buckets update gs://audit-archive --retention-period=315360000s
  gcloud storage buckets lock-retention-policy gs://audit-archive
  ```
- **시험 함정**: **Bucket Lock은 비가역적(Irreversible)** 이므로 Lock 후에는 프로젝트 Owner나 Google도 보존 기간을 줄이거나 버킷/프로젝트를 삭제할 수 없습니다(테스트 시 주의!).

### 5.18 BigQuery BigLake · Apache Iceberg · Storage Write API
- **정의**: **BigLake**는 GCS, AWS S3, Azure ADLS에 저장된 오픈 포맷(Parquet, **Apache Iceberg**) 데이터를 BigQuery 내부로 복사하지 않고 통합 쿼리·거버넌스를 적용하는 스토리지 엔진입니다.
- **동작 메커니즘**: BigLake Connection(Service Account)을 통해 외부 오브젝트에 접근하므로, 데이터 레이크 사용자에게 원천 GCS 버킷 읽기 권한을 주지 않고도 **BigQuery의 Row-Level Security / Column Policy Tags**를 강제합니다. **Storage Write API**는 gRPC 스트리밍으로 구식 `insertAll` 대비 비용 50% 절감 + **Exactly-once** 적재를 제공합니다.
- **실전 CLI/설정 예시**:
  ```sql
  CREATE EXTERNAL TABLE `lakehouse.sales_iceberg`
  WITH CONNECTION `asia-northeast3.biglake-conn`
  OPTIONS (format = 'ICEBERG', uris = ['gs://lake-bucket/sales/metadata/v2.metadata.json']);
  ```
- **시험 함정**: "GCS에 Parquet/Iceberg 오픈 데이터 레이크를 유지하면서, BigQuery 사용자마다 민감 컬럼 마스킹과 행 수준 접근 제어를 동시에 적용하라" → 기존 External Table(권한 위임 불가)이 아니라 **BigLake Table**이 정답입니다.

### 5.19 BigQuery Materialized Views · BI Engine · Reservations (Slots)
- **정의**: 반복되는 집계 쿼리를 자동 증분 갱신해 미리 저장하는 **Materialized View(MV)**, Sub-second 대시보드 응답을 위한 인메모리 분석 캐시 **BI Engine**, 그리고 컴퓨팅 슬롯 예약 모델인 **BigQuery Editions/Reservations**입니다.
- **동작 메커니즘**: 사용자가 원천 테이블을 조회하더라도 **Smart Tuning** 기능이 자동으로 MV에서 결과를 읽어 스캔 바이트와 지연시간을 90%+ 줄입니다. **Editions(Enterprise)** 는 유휴 슬롯을 타 워크로드와 공유(Idle Slot Sharing)하고 스파이크 시 100 슬롯 단위로 자동 확장합니다.
- **실전 CLI/설정 예시**:
  ```sql
  CREATE MATERIALIZED VIEW `dw.daily_revenue_mv`
  OPTIONS (enable_refresh = true, refresh_interval_minutes = 30) AS
  SELECT DATE(ts) AS dt, country, SUM(amount) AS total_rev FROM `dw.orders` GROUP BY 1, 2;
  ```
- **시험 함정**: Looker Studio 대시보드 100명이 동시에 접속할 때 쿼리 지연(<1초)과 On-Demand 요금 폭탄을 동시에 막으려면 **Materialized View + BI Engine** 조합이 정석입니다.

### 5.20 BigQuery Authorized Views · Row-Level Security · Dataplex Policy Tags
- **정의**: 원천 테이블 접근 권한 없이 특정 필터링/집계 결과만 공유하는 **Authorized View**, 테이블 행 단위 필터를 거는 **Row-Level Security**, 컬럼 단위 민감 정보 마스킹/차단을 적용하는 **Dataplex Policy Tags**입니다.
- **동작 메커니즘**: Authorized View/Dataset을 사용하면 분석가에게 원천 데이터셋 권한(`dataViewer`)을 주지 않고도 View가 속한 별도 데이터셋을 통해 제한된 결과만 노출합니다. Column Policy Tags는 `Fine-Grained Reader` 역할이 없는 사용자에게 `SELECT *` 실행 자체를 막거나 마스킹된 값(`****`)을 반환합니다.
- **실전 CLI/설정 예시**:
  ```sql
  CREATE ROW ACCESS POLICY apac_filter ON `dw.customers`
  GRANT TO ('group:apac-analysts@corp.com') FILTER USING (region = 'APAC');
  ```
- **시험 함정**: "외부 파트너에게 BigQuery 원본 테이블 권한을 주지 않고 집계된 특정 컬럼만 SQL로 조회하게 하라" → **Authorized View (또는 Authorized Dataset)** 가 가장 간단하고 표준적인 해법입니다.

### 5.21 Cloud Pub/Sub Dead-Letter Topic · Exactly-Once Delivery · Schema Validation
- **정의**: 처리 실패 반복 메시지(Poison Pill)를 별도 토픽으로 우회시키는 **Dead-Letter Topic(DLT)**, Ack 기반 중복 수신을 막는 **Exactly-Once Delivery**, 발행 시점에 메시지 포맷을 검증하는 **Pub/Sub Schema**입니다.
- **동작 메커니즘**: Pull 구독에서 `max-delivery-attempts`(5~100회)를 초과해 Nack/Ack 만료된 메시지는 자동으로 DLT로 이동하며, Schema(Avro/Protobuf)가 연결된 토픽은 규격에 어긋난 JSON/바이너리 발행을 브로커 단에서 즉시 거부(`INVALID_ARGUMENT`)합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud pubsub subscriptions create orders-sub --topic=orders-topic \
    --enable-exactly-once-delivery --dead-letter-topic=orders-dlt --max-delivery-attempts=5
  ```
- **시험 함정**: Pub/Sub에서 **Dead-Letter Topic 사용 시 Pub/Sub Service Agent에게 원본 구독의 `subscriber` 권한과 DLT 토픽의 `publisher` 권한을 모두 부여**해야 메시지가 DLT로 정상 이동합니다!

### 5.22 Cloud Dataflow Watermark · Allowed Lateness · Side Output (Dead-Letter)
- **정의**: 스트리밍 파이프라인에서 이벤트 시간(Event Time) 진행도를 추정하는 **Watermark**, 워터마크 이후 도착 데이터를 허용하는 **Allowed Lateness**, 그리고 파싱 오류 레코드를 분리하는 **TupleTag Side Output**입니다.
- **동작 메커니즘**: 모바일/IoT 환경에서 오프라인 지연 데이터가 도착하면 `allowedLateness` 기간 내에서는 해당 Window 상태를 유지해 재집계합니다. JSON 파싱 예외가 발생할 때는 전체 파이프라인 재시도 루프를 막기 위해 **`try-catch` 후 `TupleTag` Side Output**으로 불량 레코드만 GCS/BigQuery 오류 테이블로 분기합니다.
- **실전 CLI/설정 예시**:
  ```python
  # Apache Beam Python SDK: 10분 Fixed Window + 2시간 지연 데이터 허용 + Side Output 분기
  windowed = events | beam.WindowInto(
      beam.window.FixedWindows(600),
      allowed_lateness=7200,
      accumulation_mode=beam.trigger.AccumulationMode.ACCUMULATING
  )
  ```
- **시험 함정**: Dataflow 스트리밍 작업에서 "스키마 오류 레코드 1건 때문에 워커가 무한 재시도하며 전체 지연이 쌓인다" → **`ParDo`에서 `TupleTag` Side Output을 이용한 Dead-Letter 패턴** 구현!

### 5.23 Security Command Center (SCC) Premium (ETD · CTD · Attack Path Simulation)
- **정의**: GCP 조직 전체의 자산 취약점, 잘못된 설정, 실시간 위협(Event/Container/VM Threat Detection)을 탐지하고 공격 경로를 시뮬레이션하는 중앙 보안 관제 플랫폼(CNAPP)입니다.
- **동작 메커니즘**: 에이전트 없이 Control Plane Audit Logs를 분석하는 **Event Threat Detection(ETD)** 과 GKE 노드 커널 eBPF 기반으로 런타임 악성 셸·바이너리를 탐지하는 **Container Threat Detection(CTD)** 이 결합되어, 발견된 고위험 Finding을 **Pub/Sub → Cloud Run** 자동 대응 파이프라인으로 연결합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud scc notifications create critical-findings-notify \
    --organization=123456789012 --pubsub-topic=projects/sec-proj/topics/scc-alerts \
    --filter='severity="HIGH" OR severity="CRITICAL"'
  ```
- **시험 함정**: GKE 컨테이너 내부에 실행 시점에 몰래 주입된 악성 바이너리나 리버스 셸을 탐지하려면 정적 취약점 스캔(Artifact Analysis)만으로는 불가하며 **SCC Premium의 Container Threat Detection**이 필요합니다.

### 5.24 Secret Manager (자동 순환 · CMEK · Cross-Project Access)
- **정의**: API 키, DB 비밀번호, TLS 인증서, OAuth 시크릿을 안전하게 저장·버전 관리·감사 추적하는 완전 관리형 비밀 저장소입니다.
- **동작 메커니즘**: 각 비밀은 **버전(`latest` 또는 명시적 버전 번호)** 으로 관리되며, `rotation-period`가 도래하면 Pub/Sub 토픽으로 이벤트를 발행해 Cloud Run Functions가 DB 비밀번호를 자동 교체하고 새 버전을 등록합니다. Cloud Run/GKE에 환경 변수 또는 볼륨 마운트로 안전하게 주입됩니다.
- **실전 CLI/설정 예시**:
  ```bash
  echo -n "s3cr3t-db-pass" | gcloud secrets create prod-db-pwd --data-file=- \
    --replication-policy=user-managed --locations=asia-northeast3,asia-northeast1
  ```
- **시험 함정**: 환경 변수(`ENV`) 평문 저장이나 KMS로 직접 암복호화 코드를 짜는 것보다, **DB 비밀번호/API 키 관리 문제에서는 항상 `Secret Manager` + 최소 권한 `roles/secretmanager.secretAccessor`** 가 정답입니다.

### 5.25 Cloud Profiler & Cloud Error Reporting
- **정의**: **Cloud Profiler**는 상시 실행 중인 프로덕션 앱의 CPU 및 메모리 힙 소비를 플레임 그래프(Flame Graph)로 분석하는 저오버헤드 프로파일러이며, **Cloud Error Reporting**은 분산 앱의 예외 스택 트레이스를 자동 집계하는 오류 추적기입니다.
- **동작 메커니즘**: Cloud Profiler는 통계적 샘플링을 사용해 CPU/메모리 오버헤드를 **0.5% 미만**으로 유지하므로 프로덕션에 상시 활성화할 수 있습니다. Error Reporting은 Cloud Logging의 스택 트레이스를 파싱해 중복 오류를 하나로 묶고 신규 오류 발생 시 즉시 알람을 보냅니다.
- **실전 CLI/설정 예시**:
  ```bash
  # GKE/Cloud Run 앱에서 Profiler 에이전트 활성화 후 Cloud Trace/Profiler API 켜기
  gcloud services enable cloudprofiler.googleapis.com clouderrorreporting.googleapis.com
  ```
- **시험 함정**: "마이크로서비스 간 네트워크/RPC 호출 지연 구간 찾기"는 **Cloud Trace**, "단일 서비스 프로세스 내부에서 CPU를 가장 많이 태우는 특정 함수/메모리 누수 코드 라인 찾기"는 **Cloud Profiler**입니다!

### 5.26 Apigee API Management & API Gateway
- **정의**: **Apigee**는 엔터프라이즈 풀 라이프사이클 API 관리(수익화, 개발자 포털, OAuth2/SAML 변환, 복합 Rate Limit/Quota, GraphQL/SOAP-to-REST 변환, 분석) 플랫폼이며, **API Gateway**는 Cloud Run/Functions 앞단의 경량 서버리스 프록시입니다.
- **동작 메커니즘**: 외부 파트너·딜러·모바일 앱 트래픽이 들어올 때 Apigee가 인증·인가·트래픽 쉐이핑(Spike Arrest)·PII 마스킹을 엣지/리전 게이트웨이에서 일괄 처리한 뒤 백엔드(GKE/Cloud Run/온프렘)로 라우팅합니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud api-gateway api-configs create v1-cfg --api=partner-api --openapi-spec=openapi.yaml
  ```
- **시험 함정**: 단순 JWT 인증 + Cloud Run 라우팅과 저비용 서버리스가 목표면 **API Gateway**, B2B 파트너 포털·API 수익화·레거시 XML/SOAP 변환·고급 보안 정책이 요구되면 **Apigee**가 정답입니다.

### 5.27 Cloud Endpoints & Service Directory
- **정의**: **Cloud Endpoints**는 컨테이너 사이드카(ESP/ESPv2) 기반 분산 API 게이트웨이이며, **Service Directory**는 GCP(GKE/GCE/Cloud Run)와 온프레미스·타 클라우드에 흩어진 모든 서비스 엔드포인트를 단일 레지스트리로 등록·조회하는 서비스 디스커버리입니다.
- **동작 메커니즘**: Service Directory는 Cloud DNS와 통합되어 사설 DNS 조회만으로 온프레미스나 타 VPC의 동적 IP/포트를 즉시 찾을 수 있고, GKE 서비스 변경 시 자동 동기화됩니다.
- **실전 CLI/설정 예시**:
  ```bash
  gcloud service-directory namespaces create prod-ns --location=asia-northeast3
  gcloud service-directory services create billing-svc --namespace=prod-ns --location=asia-northeast3
  ```
- **시험 함정**: 멀티 클라우드/하이브리드 환경에서 수백 개 마이크로서비스의 위치(IP:Port)와 메타데이터를 중앙 카탈로그로 관리하려면 **Service Directory**를 선택합니다.

### 5.28 FinOps CUD (Resource-based vs Spend-based) & CUD Sharing
- **정의**: 1년 또는 3년 사용 약정을 통해 클라우드 단가를 대폭 할인받는 **Committed Use Discounts (CUD)** 모델입니다.
- **동작 메커니즘**: **Resource-based CUD**는 특정 리전의 머신 패밀리 vCPU/RAM을 약정해 최대 57~70% 할인받으며, **Spend-based (Flexible) CUD**는 머신/리전 제약 없이 시간당 지출 금액을 약정해 Compute/GKE/Cloud Run/AlloyDB/Spanner 등에 유연하게 적용됩니다. Billing Account에서 **CUD Sharing**을 켜면 한 프로젝트에서 남는 약정을 다른 프로젝트 워크로드가 자동 흡수합니다.
- **실전 CLI/설정 예시**:
  ```bash
  # Active Assist Recommender로 최적 CUD 구매 추천 목록 조회
  gcloud recommender recommendations list \
    --project=billing-admin-proj --location=asia-northeast3 \
    --recommender=google.compute.commitment.UsageCommitmentRecommender
  ```
- **시험 함정**: "여러 부서 프로젝트가 동일한 N2 머신 패밀리를 쓰지만 각 프로젝트 사용량이 시간에 따라 변할 때 전사 할인율을 극대화하라" → **Billing Account 레벨에서 CUD 구매 + CUD Sharing 활성화**!
---

## 제6장. GCP PCA 엔터프라이즈 네트워킹 · 보안 · AI · 사례 심화 용어 30선

### 6.1 Hierarchical Firewall Policies
- **핵심 정의**: Organization 또는 Folder 계층에 정의하여 하위 모든 프로젝트와 VPC에 자동 상속·우선 적용되는 중앙 집중식 방화벽 정책입니다.
- **시험 / 실무 함정**: 하위 프로젝트 관리자가 VPC 방화벽을 임의로 열어도 상위 정책이 차단하며, 하위 규칙에 평가를 넘기려면 `goto_next` 액션을 지정해야 합니다.

### 6.2 Cloud NGFW (Next-Generation Firewall) Enterprise
- **핵심 정의**: VPC 네트워크 내부 트래픽에 대해 Palo Alto Networks 위협 인텔리전스 기반 L7 침입 방지(IPS), 시그니처 탐지, TLS 검사를 완전 관리형으로 제공하는 서비스입니다.
- **시험 / 실무 함정**: 별도 서드파티 방화벽 VM과 복잡한 UDR/라우팅 체이닝 없이 East-West/North-South L7 패킷 검사를 수행할 때 선택합니다.

### 6.3 Cloud Service Mesh (구 Traffic Director)
- **핵심 정의**: GKE와 GCE 마이크로서비스 간 Envoy 프록시 기반 mTLS 암호화, 가중치 카나리 트래픽 분할, 서킷 브레이커, 멀티 클러스터 서비스 디스커버리를 제공하는 관리형 메시 컨트롤 플레인입니다.
- **시험 / 실무 함정**: 제로 트러스트 원칙상 VPC 내부 파드 간 통신까지 상호 TLS(mTLS) 인증과 L7 트래픽 정책이 필요할 때 정답입니다.

### 6.4 Cross-Region Internal Application Load Balancer
- **핵심 정의**: 여러 리전에 분산 배치된 프라이빗 백엔드(GKE/MIG)를 단일 내부 IP로 묶어 근접 리전 라우팅과 자동 리전 간 장애 조치를 제공하는 내부 L7 로드밸런서입니다.
- **시험 / 실무 함정**: 사내 전용 API의 다중 리전 Active-Active 내부 로드밸런싱 및 무중단 리전 페일오버 문제에서 사용합니다.

### 6.5 Global vs Regional Network Tier (Premium vs Standard)
- **핵심 정의**: 전 세계 사용자 트래픽을 가장 가까운 Google PoP에서 받아 전용 글로벌 백본 망으로 전송하는 **Premium Tier(기본)** 와, 공용 인터넷(ISP)을 통해 백엔드 리전 근처까지 온 뒤 GCP로 진입해 송신 비용을 낮추는 **Standard Tier**입니다.
- **시험 / 실무 함정**: 글로벌 단일 Anycast VIP와 최저 지연시간은 **Premium Tier**, 단일 리전 대상 비용 절감형 트래픽은 **Standard Tier**입니다.

### 6.6 Private Service Connect (PSC) vs Private Services Access (PSA)
- **핵심 정의**: VPC Peering 기반으로 IP 대역 충돌과 전이성 한계가 있는 구형 **PSA**와 달리, Producer와 Consumer VPC 간 NAT 매핑으로 단일 사설 IP 엔드포인트만 연결하는 최신 표준 **PSC**입니다.
- **시험 / 실무 함정**: 서로 IP 대역(`10.0.0.0/16`)이 겹치는 여러 고객/파트너 프로젝트 간 사설 API 연동 문제에서는 무조건 **PSC**가 정답입니다.

### 6.7 Cloud Armor Adaptive Protection
- **핵심 정의**: 머신러닝 모델을 통해 정상 트래픽 기준선을 학습하고 대규모 L7 DDoS 공격 징후를 실시간 탐지해 자동 WAF 방어 규칙(Signature)을 제안·차단하는 Cloud Armor 기능입니다.
- **시험 / 실무 함정**: IP Rate Limiting이나 정적 OWASP 규칙만으로 막기 힘든 지능형 L7 봇/HTTP Flood 공격 방어 시 활성화합니다.

### 6.8 Workforce Identity Federation vs Workload Identity Federation
- **핵심 정의**: 임직원(Human Users)이 Okta/Entra ID 등 외부 IdP 계정으로 GCP 콘솔과 CLI에 로그인하는 **Workforce Identity Federation**과, 외부 클라우드/CI 워크로드(AWS/GitHub Actions)가 JSON 키 없이 단기 토큰으로 GCP API를 호출하는 **Workload Identity Federation**입니다.
- **시험 / 실무 함정**: 사람(SSO 로그인)은 Workforce, 기계/앱(CI/CD·타 클라우드)은 Workload입니다.

### 6.9 Assured Workloads
- **핵심 정의**: FedRAMP, HIPAA, CJIS, EU Data Boundary, 한국 데이터 레지던시 등 규제 요구사항에 맞는 폴더/프로젝트를 생성하고 리전 제한·CMEK·지원 인력 제한을 자동 강제하는 컴플라이언스 서비스입니다.
- **시험 / 실무 함정**: 규제 산업 고객이 *"모든 데이터와 백업, 지원 접근이 특정 국가/규정 경계를 절대 벗어나지 않도록 강제하라"*고 할 때 핵심 출발점입니다.

### 6.10 Access Transparency & Access Approval
- **핵심 정의**: Google Cloud 지원 엔지니어가 고객 시스템 유지보수/장애 대응 중 데이터에 접근할 때마다 불변 감사 로그를 남기는 **Access Transparency**와, 고객 관리자가 사전에 직접 승인해야만 접근이 허용되는 **Access Approval**입니다.
- **시험 / 실무 함정**: 금융/의료 규제에서 클라우드 제공자 내부 인력의 무단 접근 통제 요구 시 CMEK/EKM과 함께 반드시 선택합니다.

### 6.11 Confidential Space
- **핵심 정의**: 서로 원시 데이터를 공유할 수 없는 복수 조직이 하드웨어 격리(TEE) 클린룸 내에서 검증된 워크로드 코드만 실행해 합산 데이터 분석/AI 추론을 수행하는 기밀 컴퓨팅 서비스입니다.
- **시험 / 실무 함정**: 두 기업이 서로의 고객 개인정보를 노출하지 않고 공동 사기 탐지 모델을 돌려야 할 때 사용합니다.

### 6.12 SLSA (Supply-chain Levels for Software Artifacts) & Cloud Build
- **핵심 정의**: 소스에서 빌드·아티팩트 서명·배포까지 소프트웨어 공급망 변조를 방지하는 보안 프레임워크로, Cloud Build + Artifact Registry + Binary Authorization 조합으로 **SLSA Level 3** 준수를 자동화합니다.
- **시험 / 실무 함정**: 컨테이너 이미지 취약점 스캔 및 CI 서명 검증 없이 GKE 배포를 차단하는 요구사항의 표준 조합입니다.

### 6.13 Regional Persistent Disk & Hyperdisk Balanced High Availability
- **핵심 정의**: 단일 리전 내 서로 다른 두 가용 영역(Zone) 간에 데이터를 동기식(Synchronous)으로 복제하여 단일 Zone 장애 시에도 자동 재연결되는 블록 스토리지입니다.
- **시험 / 실무 함정**: GKE StatefulSet이나 단일 VM 기반 레거시 DB가 Zone 장애 시에도 데이터 손실 0건(RPO 0)으로 다른 Zone에서 재기동되어야 할 때 사용합니다.

### 6.14 Cloud Run Jobs vs Cloud Run Services
- **핵심 정의**: HTTP/gRPC 요청에 응답하며 상시 대기/스케일투제로하는 **Cloud Run Services**와, 완료될 때까지 실행되고 종료 코드(Exit Code)를 반환한 뒤 멈추는 배치·스크립트·DB 마이그레이션 전용 **Cloud Run Jobs**입니다.
- **시험 / 실무 함정**: 10분 이상 걸리는 야간 배치 작업이나 병렬 태스크(Array Jobs)를 서버리스 컨테이너로 돌릴 때 Jobs를 선택합니다.

### 6.15 GKE Backup for GKE
- **핵심 정의**: GKE 클러스터의 Kubernetes 리소스 매니페스트(Deployment, ConfigMap, Secret)와 연결된 PersistentVolume 스냅샷을 함께 스케줄 백업하고 타 클러스터/타 리전으로 복원하는 관리형 서비스입니다.
- **시험 / 실무 함정**: 단순 디스크 스냅샷만으로는 K8s CRD/매니페스트와 볼륨 정합성이 깨지므로 GKE DR 시 필수입니다.

### 6.16 Datastream (Serverless CDC)
- **핵심 정의**: Oracle, MySQL, PostgreSQL, SQL Server 운영 DB의 변경 데이터(CDC)를 지연 없이 BigQuery 또는 Cloud Storage로 실시간 스트리밍 복제하는 서버리스 서비스입니다.
- **시험 / 실무 함정**: 데이터베이스 자체를 GCP로 영구 이전하는 **DMS(Database Migration Service)** 와 달리, 운영 DB는 유지하면서 실시간 분석 데이터를 BigQuery로 동기화할 때 **Datastream**을 씁니다.

### 6.17 Spanner Change Streams
- **핵심 정의**: Cloud Spanner 데이터베이스에서 발생하는 Insert/Update/Delete 변경분을 거의 실시간으로 캡처해 Dataflow를 통해 BigQuery, Pub/Sub, GCS로 전달하는 내장 기능입니다.
- **시험 / 실무 함정**: 글로벌 트랜잭션 DB(Spanner)의 변경 이벤트를 마이크로서비스나 분석 DW로 비동기 팬아웃할 때 씁니다.

### 6.18 BigQuery Editions (Standard · Enterprise · Enterprise Plus) & Slot Autoscaling
- **핵심 정의**: On-Demand(스캔 TB당 과금) 대신 컴퓨팅 용량(Slots)을 베이스라인 + 자동 확장(Autoscaling)으로 예약해 대규모 분석 비용을 예측 가능하게 줄이고 CMEK/VPC-SC/Cross-Region 복제 같은 고급 거버넌스를 제공하는 요금 모델입니다.
- **시험 / 실무 함정**: 스캔량이 방대하고 예측 가능한 엔터프라이즈 분석 환경에서는 On-Demand보다 Editions Slot 예약 + Autoscaling이 훨씬 저렴합니다.

### 6.19 BigQuery Partitioning vs Clustering
- **핵심 정의**: 날짜/정수 범위 단위로 물리적 세그먼트를 쪼개 쿼리 스캔 바이트와 비용을 직접 절감하는 **Partitioning**과, 파티션 내부 데이터를 지정 컬럼(최대 4개) 순으로 정렬 저장해 필터/집계 속도를 높이는 **Clustering**입니다.
- **시험 / 실무 함정**: `require_partition_filter = true`를 설정하면 `WHERE` 절에 파티션 조건 없이 전체 테이블을 스캔하는 실수 쿼리를 사전에 차단할 수 있습니다.

### 6.20 BigQuery Data Masking & Column-Level Security (Policy Tags)
- **핵심 정의**: Dataplex Taxonomy의 Policy Tag를 BigQuery 컬럼(예: `ssn`, `salary`)에 부착해 권한이 없는 분석가에게는 컬럼 접근을 차단하거나 SHA-256 해시/부분 마스킹된 값(`***-**-1234`)만 반환하는 세밀한 데이터 거버넌스입니다.
- **시험 / 실무 함정**: 행(Row) 단위는 **Row-Level Access Policy**, 열(Column) 단위는 **Policy Tags + Dynamic Data Masking**을 사용합니다.

### 6.21 Dataproc Serverless vs Ephemeral Dataproc on GCE
- **핵심 정의**: 클러스터 프로비저닝이나 마스터/워커 노드 관리 없이 PySpark/Spark SQL 배치 잡을 제출하면 Google이 자동으로 컨테이너를 스케일링해 실행하는 **Dataproc Serverless**와, GCE 위 클러스터를 작업 직전 생성하고 GCS 입출력 후 즉시 삭제하는 **Ephemeral Dataproc**입니다.
- **시험 / 실무 함정**: HDFS에 영구 데이터를 두는 24/7 상시 클러스터는 안티패턴이며, 반드시 **GCS 분리 저장 + Serverless/Ephemeral 패턴**을 선택합니다.

### 6.22 Cloud Logging Aggregated Sink & Log Exclusion Filters
- **핵심 정의**: Organization 또는 Folder 레벨에서 하위 수백 개 프로젝트의 모든 감사 로그를 단일 중앙 보안 프로젝트의 BigQuery/GCS/Pub/Sub으로 일괄 수집하는 **Aggregated Sink**와, 불필요한 헬스체크/디버그 로그의 수집 비용을 0원으로 막는 **Exclusion Filter**입니다.
- **시험 / 실무 함정**: `_Required` 버킷(Admin Activity Audit Log 등)은 무료이고 끌 수 없지만, `_Default` 버킷과 사용자 로그에는 Exclusion Filter로 대폭 비용 절감이 가능합니다.

### 6.23 Google Cloud Managed Service for Prometheus (GMP)
- **핵심 정의**: GKE 및 GCE 워크로드에서 오픈소스 Prometheus 메트릭 스크래핑과 PromQL 쿼리·알림 규칙을 그대로 사용하면서, 메트릭 저장소 운영과 고가용성을 Google이 완전 관리하는 서비스입니다.
- **시험 / 실무 함정**: 기존 K8s Prometheus/Grafana 생태계를 유지하면서 자체 Prometheus 서버의 메모리/디스크 병목과 유지보수를 없애고 싶을 때 정답입니다.

### 6.24 Cloud Monitoring Multi-Window Multi-Burn-Rate SLO Alerting
- **핵심 정의**: Error Budget(1 - SLO)이 정상 속도보다 수 배 빠르게 소진되는 추세를 짧은 시간 창(예: 5분/1시간)과 긴 시간 창(예: 6시간/24시간)으로 동시 감시해 거짓 경보 없이 장애를 조기 탐지하는 Google SRE 표준 경보 기법입니다.
- **시험 / 실무 함정**: 단순 CPU/메모리 임계치 알람 대신 사용자 체감 SLI/SLO 소진율 기반 경보 설계가 SRE 모범 답안입니다.

### 6.25 Vertex AI Feature Store
- **핵심 정의**: ML 학습용 오프라인 배치 피처와 실시간 온라인 추론용 초저지연 피처를 단일 저장소에서 일관되게 서빙하여 Training-Serving Skew(학습-서빙 간 피처 불일치)를 제거하는 관리형 플랫폼입니다.
- **시험 / 실무 함정**: 여러 팀이 중복 피처 엔지니어링 파이프라인을 만들고 실시간 예측 정확도가 떨어질 때 도입합니다.

### 6.26 Vertex AI Model Monitoring (Skew & Drift Detection)
- **핵심 정의**: 프로덕션 모델 엔드포인트로 들어오는 실시간 입력 피처의 통계 분포를 학습 데이터 기준선(Training-Serving Skew) 또는 과거 추론 데이터(Prediction Drift)와 비교해 성능 저하를 자동 경보하는 기능입니다.
- **시험 / 실무 함정**: 계절 변화나 사용자 행동 급변으로 모델 정확도가 서서히 떨어지는 현상을 감지하고 파이프라인 재학습을 트리거할 때 사용합니다.

### 6.27 Vertex AI Agent Engine & Grounding
- **핵심 정의**: 사내 API(Tool Calling), 메모리, RAG 검색을 결합한 자율형 AI 에이전트를 프로덕션 스케일로 배포·관측하는 **Agent Engine**과, 모델 응답을 Google Search 또는 기업 데이터에 근거해 검증함으로써 환각을 차단하는 **Grounding**입니다.
- **시험 / 실무 함정**: 최신 사내 규정/주문 DB와 연동되는 엔터프라이즈 챗봇에서 모델 파인튜닝 대신 우선 검토하는 정답 조합은 **RAG + Grounding**입니다.

### 6.28 Altostrat Media (2025–2026 PCA Case Study)
- **핵심 정의**: 글로벌 미디어 스트리밍 및 대용량 영상 아카이브 기업 사례로, **Media CDN + Cloud Storage Autoclass + Transcoder API + Vertex AI Multimodal RAG**를 결합해 초저지연 스트리밍과 영상 장면 자연어 검색을 구현합니다.
- **시험 / 실무 함정**: 대용량 미디어 전송 최적화는 일반 Cloud CDN보다 **Media CDN**과 **Signed Cookies** 조합을 선택합니다.

### 6.29 Cymbal Retail (2025–2026 PCA Case Study)
- **핵심 정의**: 글로벌 옴니채널 이커머스 기업 사례로, 블랙프라이데이 트래픽 폭주와 재고 정합성을 위해 **Cloud Spanner + Memorystore + GKE Autopilot + BigQuery(BigLake) + Vertex AI Search for Retail**을 조합하고 **VPC-SC/Cloud DLP**로 PCI-DSS를 준수합니다.
- **시험 / 실무 함정**: 글로벌 재고 동시성(Overselling 방지) 요구사항에서 Cloud SQL이 아니라 **Cloud Spanner**를 고르는 것이 핵심입니다.

### 6.30 KnightMotives Automotive (2025–2026 PCA Case Study)
- **핵심 정의**: 수백만 대 커넥티드 카의 텔레메트리와 OTA, 예지 정비를 다루는 자동차 사례(TerramEarth 진화형)로, **Pub/Sub → Dataflow(Allowed Lateness) → Bigtable + BigQuery Iceberg → Vertex AI Pipelines**와 **Media CDN OTA**를 구축합니다.
- **시험 / 실무 함정**: 차량 터널/음영 지역 통과 후 뒤늦게 유입되는 센서 데이터를 누락 없이 처리하려면 Dataflow의 **Watermark & Allowed Lateness** 설정이 필수입니다.
