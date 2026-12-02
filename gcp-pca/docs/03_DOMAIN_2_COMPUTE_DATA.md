# ⚡ Domain 2: 컴퓨트 · 데이터베이스 & 스토리지 설계

> **PCA 시험과 실무 설계 리뷰에서 가장 빠르게 정답이 갈리는 구간: 워크로드 패턴에 따른 1:1 GCP 서비스 선택 공식**  
> 공식 참조: [GKE Autopilot](https://cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview) · [Cloud Run](https://cloud.google.com/run/docs) · [Cloud Spanner](https://cloud.google.com/spanner/docs) · [AlloyDB](https://cloud.google.com/alloydb/docs) · [Cloud Bigtable](https://cloud.google.com/bigtable/docs)

---

## 1. 컴퓨트 & 데이터베이스 선택 매트릭스

<figure class="textbook-figure">
  <img src="./assets/images/03_gcp_compute_db_decision.svg" alt="GCP 컴퓨트 및 데이터베이스 선택 매트릭스" />
  <figcaption><strong>[그림 3]</strong> GCE · GKE Autopilot/Standard · Cloud Run · Cloud Run functions 컴퓨트 선택 기준과 RDBMS(Cloud SQL/AlloyDB/Spanner) · NoSQL(Firestore/Bigtable) · BigQuery/GCS 매트릭스</figcaption>
</figure>

### 1.1 컴퓨트 선택 황금 공식
1. **상태 비저장 컨테이너 HTTP API / 마이크로서비스 + 운영 부담 최소화 + 트래픽 0일 때 비용 \$0** → **Cloud Run**
2. **GCS 업로드·Pub/Sub 메시지 같은 단순 이벤트 트리거 경량 코드** → **Cloud Run functions**
3. **Kubernetes 표준(Helm/Argo CD/서비스 메시) + 노드 관리 부담 제거** → **GKE Autopilot** (특수 커널/노드풀/GPU·TPU 미세 제어 필요 시 **GKE Standard**)
4. **레거시 모놀리스 Lift & Shift, 특수 OS, 라이선스 종속** → **Compute Engine (GCE) + Managed Instance Group (MIG)**

### 1.2 데이터베이스 선택 황금 공식 (PCA 최빈출!)

| 핵심 요구사항 | 정답 GCP DB | 이유 |
| :--- | :---: | :--- |
| **전 세계 수평 확장 + 강한 ACID 일관성 + 99.999% SLA** | **Cloud Spanner** | 금융 원장·글로벌 재고·게임 랭킹의 유일무이 글로벌 ACID SQL |
| **기존 PostgreSQL 호환 + 초고성능 HTAP(트랜잭션+분석) + 99.99% SLA** | **AlloyDB for PostgreSQL** | Cloud SQL 대비 4배 고속 트랜잭션, 100배 고속 분석, AI 벡터(`pgvector`) 내장 |
| **단일 리전 중소형 MySQL / PostgreSQL / SQL Server** | **Cloud SQL** | 가장 간편한 관리형 RDBMS (최대 64TB) |
| **초당 수백만 건 IoT/차량 텔레메트리·금융 시계열 (<10ms 쓰기, HBase 호환)** | **Cloud Bigtable** | 페타바이트급 와이드컬럼 NoSQL (키 설계 핫스팟 회피 중요) |
| **모바일·웹 앱 실시간 동기화 · 오프라인 지원 · 문서형 NoSQL** | **Firestore** | 서버리스 문서 DB, 클라이언트 SDK 실시간 리스너 |
| **페타바이트급 SQL 분석(BI/OLAP) + SQL 기반 ML 학습** | **BigQuery (+ BigQuery ML)** | 스토리지·컴퓨트 완전 분리 서버리스 데이터 웨어하우스 |

### 1.3 Cloud Storage (GCS) 4대 클래스 핵심 함정
- `Standard`(즉시), `Nearline`(최소 30일), `Coldline`(최소 90일), `Archive`(최소 365일).
- **AWS S3 Glacier와의 결정적 차이**: GCP Archive 클래스도 복원 대기(시간) 없이 **Standard와 동일한 밀리초(ms) 속도로 즉시 조회**됩니다! (단, 최소 보관 기간 미만 조기 삭제 수수료와 조회 GB당 수수료가 높음). 접근 패턴이 불명확하면 **GCS Autoclass**로 자동 티어링합니다.
