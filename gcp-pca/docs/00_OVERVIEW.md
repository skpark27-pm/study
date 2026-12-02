# 🟢 Google Cloud 아키텍처 심층 학습 가이드 개요 (GCP PCA · Vertex AI · BigQuery)

> **AWS 중심 시야를 멀티클라우드 아키텍트로 확장 — Google Cloud의 글로벌 VPC · Cloud Spanner(99.999%) · BigQuery ML · GKE Autopilot · Vertex AI(Gemini/TPU)를 실무 사례 중심으로 마스터하기 위한 단행본 교재 개요**  
> **4대 핵심 영역 심층 교재** · **텍스트 선택 가능 인라인 SVG 도해 6종** · **2026 최신 공식 사례 연구 4종(Altostrat · Cymbal · EHR · KnightMotives)** · **100문항 시나리오 CBT** · **하단 GCP PCA 공식 자격증 안내**

---

## 1. 왜 Google Cloud 아키텍처를 멀티클라우드 관점으로 공부해야 하는가?

글로벌 빅테크와 데이터·AI 중심 스타트업에서 Google Cloud(GCP)가 선택되는 이유는 명확합니다. **AWS와 설계 철학 자체가 다른 4가지 차별화 무기**를 이해하면 멀티클라우드 아키텍처 리뷰에서 압도적 시야를 확보할 수 있습니다.

1. **글로벌 네트워킹 우선 철학**: AWS VPC는 리전(Regional) 단위지만, **GCP VPC는 글로벌(Global)**이며 **Global External ALB**는 단일 글로벌 Anycast IP로 전 세계 리전 자동 페일오버와 Cloud Armor(WAF/DDoS)·Cloud CDN을 한 번에 통합합니다.
2. **데이터·AI 플랫폼의 압도적 일관성**: `Pub/Sub → Dataflow(Apache Beam) → BigQuery(서버리스 DWH + BigQuery ML) → Vertex AI(Gemini · Agent Builder · Feature Store)` 및 **Cloud Spanner(99.999% 글로벌 ACID)**, **GKE + Cloud TPU(AI Hypercomputer)** 생태계는 대규모 AI/데이터 제품에 독보적입니다.
3. **2025–2026 최신 PCA 공식 사례 연구 4종 완벽 반영**: 구형 사례(Mountkirk/TerramEarth/HRL)를 대체한 **Altostrat Media**, **Cymbal Retail**, **EHR Healthcare**, **KnightMotives Automotive**의 실무 아키텍처 패턴을 해부합니다.
4. **원클릭 전체 교재 PDF & 텍스트 선택 도해**: 우측 상단 **`🖨️ 전체 교재 PDF`**로 단행본 PDF 저장이 가능하며, 모든 SVG 도해 텍스트를 직접 드래그·복사·검색할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/01_gcp_pca_curriculum_cases.svg" alt="Google Cloud PCA 6대 출제 영역 및 2026 공식 사례 연구 4종" />
  <figcaption><strong>[그림 1]</strong> Google Cloud Professional Cloud Architect (PCA) 6대 영역 비중과 2025–2026 최신 4대 공식 사례 연구(Altostrat · Cymbal · EHR · KnightMotives)</figcaption>
</figure>

---

## 2. AWS ↔ Google Cloud 1:1 아키텍처 매핑 한눈에 보기

<figure class="textbook-figure">
  <img src="./assets/images/05_aws_to_gcp_architecture_map.svg" alt="AWS와 Google Cloud 1:1 서비스 및 설계 철학 매핑" />
  <figcaption><strong>[그림 5]</strong> 기존 AWS SAA/SAP 아키텍처 지식을 Google Cloud PCA 서비스와 차별화 포인트로 즉시 전환하는 1:1 비교 매핑표</figcaption>
</figure>

---

## 3. 4대 핵심 학습 영역 커리큘럼 지도

| 영역 | 핵심 학습 주제 | 실무·AI PM 의사결정 포인트 |
| :--- | :--- | :--- |
| **Domain 1. 리소스 계층 · 글로벌 VPC & 하이브리드** | Org→Folders→Projects, Global VPC & Shared VPC, Global External ALB + Cloud Armor, Dedicated/Partner Interconnect vs HA VPN(99.99% SLA), Cloud NAT, Private Google Access | 멀티 리전 단일 IP 페일오버, Shared VPC 중앙 네트워크 통제 |
| **Domain 2. 컴퓨트 · DB & 스토리지 선택** | GCE(Live Migration), GKE Autopilot vs Standard, Cloud Run & Cloud Run functions, Cloud SQL / AlloyDB(HTAP 99.99%) / Cloud Spanner(99.999% ACID), Firestore / Bigtable / BigQuery, GCS 4대 클래스 | 글로벌 ACID(Spanner) vs 초저지연 IoT 시계열(Bigtable) vs 서버리스 컨테이너(Cloud Run) |
| **Domain 3. 보안 · SRE 관측성 & FinOps** | VPC Service Controls(데이터 반출 차단), IAP, Workload Identity Federation, Binary Authorization, Model Armor, Cloud Logging/Monitoring/Trace/SLO, CUDs(최대 70%↓) & Spot VMs(최대 91%↓) | 자격 증명 탈취에도 데이터 유출 막는 VPC-SC, SRE Error Budget, FinOps CUD 전략 |
| **Domain 4. 데이터 파이프라인 · Vertex AI & 4대 사례** | Pub/Sub → Dataflow(Beam) → BigQuery ML → Vertex AI(Model Garden · Gemini · Agent Builder · Feature Store) · GKE TPU/GPU + 4대 공식 사례 연구 해부 | 스트리밍/배치 통합 Dataflow, SQL 기반 BigQuery ML, 4대 산업군 아키텍처 청사진 |

---

## 4. (선택 목표) Google Cloud Professional Cloud Architect (PCA) 공식 자격증 안내

| 항목 | 공식 기준 (Google Cloud Certification) |
| :--- | :--- |
| **자격증 명칭** | **Google Cloud Professional Cloud Architect (PCA)** |
| **문항 수 & 시간** | **50–60문항** (사례 연구 연계 문항 20–30%, 분할 화면 제공) · **120분 (2시간)** |
| **응시료 / 유효기간** | **\$200 USD** (부가세 별도) · 유효기간 **2년** |
| **공식 안내 링크** | [GCP PCA 공식 페이지](https://cloud.google.com/learn/certification/cloud-architect) · [공식 시험 가이드](https://cloud.google.com/learn/certification/guides/cloud-architect) · [AWS/Azure ↔ GCP 비교 가이드](https://cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison) |
