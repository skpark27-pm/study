# 🧠 Domain 4: Vertex AI · 데이터 파이프라인 & 2026 공식 사례 연구 4종

> **Google Cloud의 진짜 무기는 데이터와 AI의 매끄러운 결합 — 그리고 PCA 시험의 20–30%를 차지하는 4대 최신 공식 사례 연구 완전 해부**  
> 공식 참조: [Vertex AI](https://cloud.google.com/vertex-ai/docs) · [BigQuery ML](https://cloud.google.com/bigquery/docs/bqml-introduction) · [GKE AI/ML](https://cloud.google.com/kubernetes-engine/docs/concepts/ai-ml-overview) · [PCA Exam Guide](https://cloud.google.com/learn/certification/guides/cloud-architect)

---

## 1. Google Cloud 데이터 & Vertex AI 통합 아키텍처

<figure class="textbook-figure">
  <img src="./assets/images/04_gcp_vertex_ai_data_lakehouse.svg" alt="Google Cloud 실시간 데이터 파이프라인 및 Vertex AI 아키텍처" />
  <figcaption><strong>[그림 4]</strong> Pub/Sub → Cloud Dataflow(Apache Beam) → BigQuery/BigQuery ML → Vertex AI(Model Garden · Agent Builder · Model Armor · GKE TPU) 엔드투엔드 파이프라인</figcaption>
</figure>

### 1.1 Vertex AI & BigQuery ML 실무 선택 공식
- **BigQuery ML**: 이미 페타바이트급 데이터가 BigQuery에 있고 SQL 분석가 팀이 데이터를 밖으로 옮기지 않고 빠르게 예측/분류/LLM 추론을 실행해야 할 때 1순위.
- **Vertex AI Model Garden & Agent Builder**: Gemini, Gemma, Claude, Llama 등 멀티 모델 비교·파인튜닝, RAG/검색 에이전트 구축, **Model Armor**(프롬프트 인젝션·유해 방어), **Google Search Grounding**이 필요할 때 1순위.
- **GKE + GPUs / Cloud TPUs (AI Hypercomputer)**: 대규모 커스텀 파운데이션 모델 분산 학습 및 초고처리량 서빙(Kueue/KubeRay 스케줄링 + Cloud Storage FUSE).

---

## 2. 2025–2026 PCA 공식 사례 연구 4종 아키텍처 청사진

| 공식 사례 연구 | 핵심 비즈니스 과제 | 정답 GCP 아키텍처 청사진 |
| :--- | :--- | :--- |
| **1. Altostrat Media** *(신규)* | 글로벌 미디어 스트리밍 현대화, 대용량 영상 처리, GenAI 콘텐츠 분석·개인화 추천 | **GKE Autopilot/Standard** 마이크로서비스 + **Global External ALB + Cloud CDN + Cloud Armor** + **Cloud Storage** 영상 파이프라인 + **Vertex AI (Gemini/Agent Builder)** 메타데이터 분석·추천 |
| **2. Cymbal Retail** *(신규)* | 온프레미스 레거시 + 클라우드 옴니채널 리테일 현대화, 전국 POS 실시간 재고 동기화·분석 | **Partner/Dedicated Interconnect** + **Cloud Spanner** (글로벌/전국 강한 일관성 재고) + **Pub/Sub → Dataflow → BigQuery** 실시간 매출/재고 분석 + **Cloud Run** 옴니채널 API |
| **3. EHR Healthcare** *(유지)* | 전자의무기록(EMR) 엄격한 **HIPAA** 규제 준수, 멀티리전 DR, 레거시 컨테이너·DB 현대화 | **VPC Service Controls + CMEK + Sensitive Data Protection + HIPAA BAA** + **Cloud SQL/AlloyDB/Spanner** Multi-Region DR + **GKE** + **Cloud Logging** 감사 추적 |
| **4. KnightMotives Automotive** *(신규)* | 수백만 대 커넥티드카 실시간 텔레메트리 수집, 하이브리드 연결, 고장 예측 정비 AI | **Pub/Sub** (글로벌 차량 이벤트 수집) → **Cloud Dataflow** (실시간 스트리밍 변환) → **Cloud Bigtable** (<10ms 시계열 저장) + **BigQuery / Vertex AI** (예측 정비 ML 모델 학습·추론) |
