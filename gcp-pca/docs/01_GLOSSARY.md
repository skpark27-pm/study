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
