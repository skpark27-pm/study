# 📖 Google Cloud 아키텍처 대백과 용어사전 (GCP PCA)

> **글로벌 VPC · Shared VPC · VPC-SC · GKE Autopilot · Cloud Spanner · Bigtable · BigQuery · Vertex AI 50+ 핵심 개념 총정리**

---

## 제1장. 리소스 계층 · 네트워킹 · 보안

### 1.1 Resource Hierarchy (Organization → Folders → Projects → Resources)
- **정의**: GCP의 모든 리소스는 반드시 하나의 **Project**(과금·쿼터·API 격리 경계)에 속하며, IAM Allow 정책은 위에서 아래로 하향 상속됩니다. **Organization Policy**로 리전 제한·외부 IP 금지 등의 가드레일을 강제합니다.

### 1.2 Global VPC & Shared VPC
- **Global VPC**: AWS와 달리 단일 VPC가 전 세계 모든 리전에 걸쳐 존재하며(서브넷만 리전 단위), 리전 간 별도 Peering 없이 사설 통신합니다.
- **Shared VPC**: 중앙 보안/네트워크 팀이 **Host Project**에서 VPC·서브넷·방화벽을 관리하고, 각 개발팀의 **Service Project**가 워크로드만 부착하는 엔터프라이즈 표준 패턴입니다.

### 1.3 VPC Service Controls (VPC-SC)
- **정의**: BigQuery, Cloud Storage 등 관리형 API 주변에 컨텍스트 인식 **보안 경계(Security Perimeter)**를 설정해, 설령 IAM 자격 증명이 탈취되더라도 승인되지 않은 외부 프로젝트로 데이터가 반출(Exfiltration)되는 것을 원천 차단합니다.

### 1.4 Cloud Armor · IAP · Workload Identity Federation · Model Armor
- **Cloud Armor**: Global External ALB에 부착하는 글로벌 L7 WAF + DDoS 방어.
- **Identity-Aware Proxy (IAP)**: VPN 없이 사용자 ID·디바이스 컨텍스트 기반으로 사내 HTTPS 앱과 VM SSH에 Zero-Trust 접근 허용.
- **Workload Identity Federation**: AWS·Azure·GitHub Actions·온프레미스에서 장기 Service Account JSON 키 없이 단기 OIDC/SAML 토큰으로 GCP API 인증.
- **Model Armor & Sensitive Data Protection**: LLM 프롬프트 인젝션·탈옥 차단 및 PII 자동 탐지·비식별화.

### 1.5 Cloud Interconnect (Dedicated vs Partner) & HA VPN
- **Dedicated Interconnect**: 코로케이션 물리 직결(10/100 Gbps), 최저 지연.
- **Partner Interconnect**: 통신사 경유(50 Mbps~50 Gbps), 코로케이션 불필요.
- **HA VPN**: 공용 인터넷 IPsec 이중 터널로 **99.99% SLA** 보장.

---

## 제2장. 컴퓨트 · 스토리지 · 데이터베이스

### 2.1 Compute Engine (GCE) & GKE (Autopilot vs Standard)
- **GCE**: 커스텀 vCPU/RAM 조합 자유, 호스트 유지보수 시 기본 **무중단 Live Migration** 지원.
- **GKE Autopilot**: Google이 노드·보안·스케일링을 완전 관리하며 **Pod 리소스 단위 과금**(운영 부담 최소).
- **GKE Standard**: 노드풀·커널·특수 GPU/TPU 구성을 완전 제어.

### 2.2 Cloud Run & Cloud Run functions
- **Cloud Run**: 상태 비저장 컨테이너를 요청 없을 때 **0으로 자동 축소(Scale-to-Zero)**하는 서버리스 컨테이너 플랫폼(GPU 지원).
- **Cloud Run functions**: 구 Cloud Functions의 진화형 이벤트 드리븐 FaaS.

### 2.3 Cloud SQL · AlloyDB · Cloud Spanner
- **Cloud SQL**: 관리형 MySQL/PostgreSQL/SQL Server (단일 리전, <64TB).
- **AlloyDB for PostgreSQL**: 엔터프라이즈 고성능 HTAP PostgreSQL (**99.99% SLA**, 표준 PG 대비 4배 트랜잭션·100배 분석 가속).
- **Cloud Spanner**: TrueTime 원자시계 기반 글로벌 수평 확장 관계형 DB — 강한 외부 일관성(ACID)과 **99.999% SLA(멀티/듀얼 리전)**.

### 2.4 Firestore · Cloud Bigtable · BigQuery · Cloud Storage
- **Firestore**: 모바일·웹 실시간 오프라인 동기화 서버리스 문서 NoSQL.
- **Cloud Bigtable**: HBase 호환 와이드컬럼 NoSQL — 10ms 미만 초저지연·페타바이트급 IoT/커넥티드카/금융 시계열 쓰기.
- **BigQuery**: 스토리지·컴퓨트 분리 서버리스 페타바이트 DWH + SQL 기반 **BigQuery ML**.
- **Cloud Storage (GCS)**: `Standard`(즉시), `Nearline`(30일), `Coldline`(90일), `Archive`(365일) — **4개 클래스 모두 동일한 ms 응답 속도!** (Autoclass로 자동 티어링).

---

## 제3장. 데이터 · Vertex AI · Observability · FinOps

### 3.1 Pub/Sub · Cloud Dataflow · Dataproc
- **Pub/Sub**: 글로벌 서버리스 비동기 메시징.
- **Cloud Dataflow**: 완전 관리형 **Apache Beam** 기반 스트리밍+배치 통합 ETL.
- **Cloud Dataproc**: 기존 온프레미스 **Hadoop / Apache Spark** 클러스터의 Lift & Shift 마이그레이션 전용.

### 3.2 Vertex AI (Model Garden · Agent Builder · Feature Store · TPU)
- **Model Garden**: Gemini, Gemma, Claude, Llama 등 멀티 모델 탐색·커스터마이징·배포.
- **Agent Builder**: 엔터프라이즈 RAG 검색 & 대화형 에이전트 + Google Search Grounding.
- **Feature Store**: BigQuery 네이티브 기반 저지연 온라인/오프라인 ML 피처 서빙.
- **AI Hypercomputer**: GKE + Cloud TPU 슬라이스 + Kueue/KubeRay 대규모 분산 학습.

### 3.3 Cloud Observability & FinOps (CUDs · Spot VMs)
- **Cloud Logging / Monitoring / Trace / Profiler**: BigQuery Log Analytics, SRE SLI/SLO & Error Budget, 분산 지연 추적.
- **Committed Use Discounts (CUDs)**: 1/3년 리소스 또는 유연 지출 약정으로 **최대 70% 할인**.
- **Spot VMs (구 Preemptible)**: 유휴 용량 **최대 91% 할인** (중단 허용 배치·체크포인트 ML 학습 최적, CUD 중복 불가).
