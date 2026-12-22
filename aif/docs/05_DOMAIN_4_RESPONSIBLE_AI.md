# ⚖️ Domain 4: 책임 있는 AI (Responsible AI)와 설명 가능성 (14%)

> **고성능 AI가 비즈니스를 망치는 가장 빠른 길은 '편향·불투명·통제 불능' 상태로 배포하는 것이다**  
> **Task 4.1** 책임 있는 AI 시스템 개발 · **Task 4.2** 투명하고 설명 가능한 모델의 중요성  
> 공식 참조: [AWS Responsible AI](https://aws.amazon.com/ai/responsible-ai/) · [Responsible AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/responsible-ai-lens/responsible-ai-lens.html) · [SageMaker Clarify](https://docs.aws.amazon.com/sagemaker/latest/dg/clarify-fairness-and-explainability.html)

---

## 1. AWS Responsible AI 8대 핵심 차원 & 실무 트레이드오프

<figure class="textbook-figure">
  <img src="./assets/images/07_responsible_ai_8_dimensions.svg" alt="AWS Responsible AI 8대 핵심 차원 및 거버넌스 도구 매핑" />
  <figcaption><strong>[그림 7]</strong> AWS 공식 Responsible AI 8대 핵심 차원(공정성·설명가능성·프라이버시·안전성·제어가능성·진실성·거버넌스·투명성)과 대응 AWS 도구 매핑</figcaption>
</figure>

### 1.1 AI PM이 반드시 협상해야 하는 8대 차원 트레이드오프

| 차원 (Dimension) | 공식 정의 | 실무 핵심 트레이드오프 (시험·현업 핵심!) |
| :--- | :--- | :--- |
| **1. 공정성 (Fairness)** | 다양한 이해관계자 집단에 차별·불평등 대우가 발생하지 않도록 보장 | **공정성 vs 전체 정확도**: 소수 집단 편향 제거 시 다수 집단 평균 정확도가 소폭 하락할 수 있음 |
| **2. 설명 가능성 (Explainability)** | AI가 왜 특정 예측/결정을 내렸는지 이해·평가 가능 | **설명 가능성 vs 모델 복잡도**: 딥러닝·FM은 정확도가 높지만 블랙박스이며, SHAP 계산은 지연·비용 추가 |
| **3. 프라이버시 & 보안** | 데이터·모델의 무단 접근·유출·추출 차단 | **프라이버시 vs 개인화/유용성**: 강력한 익명화·PII 마스킹은 개인화 정확도를 낮출 수 있음 |
| **4. 안전성 (Safety)** | 유해·폭력·혐오·위험 출력과 오용 방지 | **안전성 vs 유용성 (Over-refusal)**: 필터 강도 `HIGH` 설정 시 정상 의료/보안 질문까지 과도하게 거절 가능 |
| **5. 제어 가능성 (Controllability)** | AI 동작을 모니터링·조향·중단·인간 개입(HITL)으로 통제 | **제어 가능성 vs 자율성/속도**: 가드레일·승인 루프 추가 시 응답 지연과 운영 비용 증가 |
| **6. 진실성 & 견고성 (Veracity)** | 사실적 출력(환각 억제) 및 예상치 못한/적대적 입력에도 일관 유지 | **진실성 vs 창의성**: 엄격한 RAG Grounding 강제 시 개방형 창작력과 응답률(Recall) 제한 |
| **7. 거버넌스 (Governance)** | AI 공급망(제공자·개발자·배포자) 전반의 정책·감사·책임 내재화 | **거버넌스 vs 출시 속도**: 영향평가·승인 게이트는 초기 속도를 늦추지만 규제 과징금·재작업 예방 |
| **8. 투명성 (Transparency)** | AI 사용 여부·작동 방식·한계를 이해관계자에게 공개 | **투명성 vs 보안/IP 보호**: 시스템 프롬프트·아키텍처 과다 공개 시 탈옥·모델 추출 공격에 악용 가능 |

---

## 2. AWS 책임 있는 AI 4대 핵심 도구 실전 가이드

### 2.1 Amazon SageMaker Clarify (편향 탐지 & SHAP 설명 가능성)
- **학습 전(Pre-training) 편향 탐지**: 데이터셋 자체의 클래스 불균형(Class Imbalance, `CI`)이나 보호 속성(성별·연령) 간 레이블 비율 차이(`DPL`)를 학습 전에 포착.
- **학습 후(Post-training) 편향 탐지**: 모델 배포 전 예측 결과에서 특정 집단의 거짓 음성률/승인률 격차를 측정.
- **SHAP (SHapley Additive exPlanations) 설명 가능성**:
  - **로컬 설명 (Local)**: *"왜 고객 A의 대출이 거절되었는가?"* — 개별 예측에 각 피처가 기여한 점수 제공.
  - **글로벌 설명 (Global)**: *"모델 전체가 어떤 변수를 가장 중요하게 보는가?"* — 전체 피처 중요도 순위 제공.

### 2.2 SageMaker Model Cards vs AWS AI Service Cards (단골 구분 문제!)

| 구분 | Amazon SageMaker Model Cards | AWS AI Service Cards |
| :--- | :--- | :--- |
| **작성 주체** | **고객 (기업 ML/AI PM 팀)** | **AWS 공식 작성** |
| **대상 모델** | 고객이 직접 구축·학습한 **커스텀 SageMaker 모델** | AWS 관리형 AI 서비스 (**Rekognition, Textract, Amazon Nova** 등) |
| **포함 내용** | 의도된 용도, 위험 등급, 학습 데이터, Clarify/Monitor 평가 리포트 자동 연동 | 서비스 작동 원리, 권장/금지 용도, 성능 한계, 책임 사용 가이드 |

### 2.3 Amazon Augmented AI (Amazon A2I) — Human-in-the-Loop (HITL)
- **언제 쓰는가?**: AI 예측 신뢰도가 낮을 때(예: Textract 보험 청구서 추출 신뢰도 `< 85%`) 또는 무작위 컴플라이언스 감사 샘플을 **인간 검토자**에게 자동 라우팅할 때 사용합니다 ([Docs](https://docs.aws.amazon.com/sagemaker/latest/dg/a2i-use-augmented-ai-a2i-human-review-loops.html)).
- **핵심 구성요소 (Flow Definition)**: ① **Activation Conditions**(신뢰도 임계치/무작위 샘플링), ② **Workforce**(사내 Private 팀, Mechanical Turk, AWS Marketplace 벤더), ③ **Worker Task Template**(검토 UI HTML), ④ **S3 출력 저장소**.

### 2.4 Amazon SageMaker Model Monitor (운영 중 4대 드리프트 감시)
모델은 배포 후 현실 세계가 변하면 성능이 서서히 무너집니다. Model Monitor는 캡처된 실시간 데이터를 베이스라인과 비교해 CloudWatch 경보를 발생시킵니다:
1. **Data Quality Drift**: 입력 피처의 분포·스키마·결측치 변화 (예: 경기 침체로 소득 분포 급변).
2. **Model Quality Drift**: 실제 정답(Ground Truth) 확보 후 정확도·F1·RMSE 하락 감지.
3. **Bias Drift**: 시간 경과에 따른 공정성 편향 지표 악화 (Clarify 연동).
4. **Feature Attribution Drift**: 모델 예측에 영향을 미치는 SHAP 피처 중요도 순위 변화 (Clarify 연동).


---

## 5. 실전 책임 있는 AI (Responsible AI) 편향 탐지 · SHAP 설명 가능성 & SageMaker Clarify

### 5.1 AI 편향(Bias)의 4가지 주요 원인과 완화 기법
1. **Selection / Sampling Bias**: 학습 데이터가 실제 모집단을 대표하지 못함 (예: 특정 연령대/지역 데이터만 수집) → 층화 샘플링(Stratified Sampling) 및 데이터 증강.
2. **Historical Bias**: 과거 사회의 불평등이 데이터에 그대로 반영됨 → **SageMaker Clarify** 로 사전 학습 편향(Pre-training Bias: `CI`, `DPL`) 및 사후 편향(Post-training Bias: `DPPL`, `DI`) 정량 측정.
3. **Measurement Bias**: 부정확한 대리 변수(Proxy Variable, 예: 우편번호가 인종/소득의 대리 변수로 작동) 사용 → 민감 속성 및 대리 피처 제거/공정성 제약 적용.
4. **Confirmation / Automation Bias**: 인간 검토자가 AI 예측을 무비판적으로 수용함 → **Amazon A2I** 에서 신뢰도 점수와 SHAP 설명 근거를 함께 제시해 비판적 검토 유도.
