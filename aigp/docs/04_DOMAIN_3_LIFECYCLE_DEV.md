# 🔄 Domain 3. AI 제품 수명주기 거버넌스 & 설계 내재화 (Governing AI Development — Shift-Left)

> **학습 목표**: 기획 → 데이터 → 모델 학습·평가 → 투명성 문서화에 이르는 전 개발 수명주기에서 **편향·프라이버시·환각·보안 리스크를 사전에 측정하고 완화하는 실무 파이프라인**을 설계할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/04-ai-lifecycle-gates.svg" alt="AI 제품 수명주기 5단계 거버넌스 관문(Envision, Data, Build & Eval, Deploy, Monitor & Retire)과 산출물(AIA, Datasheet, Model Card) 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4] AI 제품 수명주기 5단계 거버넌스 관문 (Shift-Left Lifecycle Gates)</strong> — 각 관문 통과 시 산출물(AIA, Datasheet, Model Card, Red-Team 리포트)을 남겨야 규제 감사와 사후 추적이 가능합니다.</figcaption>
</figure>

---

## 3.1 데이터 거버넌스 & 프라이버시 강화 기술 (PETs)

1. **데이터 계보 (Data Lineage & Provenance)**: 원천 데이터 수집 시점부터 정제, 라벨링, 증강, 학습 버전까지 모든 변환 이력을 추적해 오염·저작권 분쟁·삭제 요청(Right to Erasure) 발생 시 영향 모델을 즉시 특정합니다.
2. **프라이버시 강화 기술 (PETs — Privacy-Enhancing Technologies)**:
   * **익명화(Anonymization) vs 가명화(Pseudonymization)**: 가명화는 추가 키와 결합 시 재식별 가능하므로 **여전히 GDPR/PIPA상 개인정보 규제 대상**입니다. 진정한 익명화만 규제 범위 밖입니다.
   * **차등 프라이버시 (Differential Privacy)**: 학습 과정이나 통계 질의에 수학적으로 보정된 무작위 노이즈($\epsilon$-privacy budget)를 주입해 특정 개인의 레코드가 데이터셋에 포함되었는지 역추론(**Membership Inference**)하는 공격을 방어합니다.
   * **연합 학습 (Federated Learning)**: 병원·지점의 민감 원본 데이터를 중앙 서버로 모으지 않고 로컬에서 학습한 **가중치 기울기(Gradients)** 만 중앙으로 집계합니다.
   * **합성 데이터 (Synthetic Data)**: 원본 통계 분포를 유지하면서 실제 개인 식별자를 포함하지 않는 인공 데이터를 생성해 데이터 부족과 프라이버시 위험을 완화합니다(단, 과적합 시 원본 암기 유출 주의!).

---

## 3.2 알고리즘 공정성(Fairness) 측정 · 편향 완화 · 설명가능성(XAI)

<figure class="textbook-figure">
  <img src="./assets/images/05-fairness-xai-hitl.svg" alt="공정성 3대 지표(Demographic Parity, Equal Opportunity, Equalized Odds), 편향 완화 3단계, SHAP/LIME XAI, HITL 자동화 편향 방어 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5] 알고리즘 공정성 · 설명가능성(XAI) · 인간 감독(HITL) 설계 구조</strong> — 민감 변수를 단순 삭제하는 착시(Fairness Through Unawareness)를 피하고, 수학적 지표 측정과 3단계 완화·로컬 설명가능성을 결합합니다.</figcaption>
</figure>

### 1. 공정성 착시 함정: `Fairness Through Unawareness`
* 성별·인종·연령 컬럼만 데이터셋에서 지우면 공정해질 것이라는 믿음은 **치명적 오답**입니다. 우편번호(`Zip Code`), 출신 학교, 소비 시간대 같은 **대리 변수(Proxy Variables)** 가 민감 속성과 강하게 상관되어 차별(**Redlining**)이 그대로 재현됩니다.
* 오히려 합법적 근거 하에 민감 속성을 활용해 **사전/사후 편향 지표(Disparate Impact)를 정량 감사**하는 것이 EU AI Act(제10조 5항 예외 허용)와 NIST의 권장 원칙입니다.

### 2. 공정성 3대 수학적 지표 (불가능성 정리: 세 지표를 동시에 100% 만족할 수 없으므로 도메인에 맞는 지표를 PM이 선택!)
* **Demographic Parity (인구통계학적 동등성)**: 집단 간 긍정 예측 비율($P(\hat{Y}=1|A)$) 자체를 동일하게 맞춤 (마케팅 노출 등).
* **Equal Opportunity (기회 균등)**: 실제 자격이 있는 사람($Y=1$)이 긍정 판정받을 확률(**진양성률 TPR**)을 집단 간 동일하게 보장 (**채용·대출 승인 실무 1순위 지표**).
* **Equalized Odds (균등화된 오즈)**: **TPR**과 **오탐율(FPR)** 을 모두 집단 간 동일하게 맞춤 (형사 사법·고위험 의료).

### 3. 편향 완화 3단계 개입
* **Pre-processing (전처리)**: 학습 전 데이터 리샘플링(`SMOTE`), 가중치 재조정(`Reweighing`).
* **In-processing (인프로세싱)**: 학습 손실 함수에 공정성 페널티(`Fairness Regularization`) 삽입, 적대적 디바이어싱.
* **Post-processing (후처리)**: 이미 학습된 블랙박스/서드파티 모델의 출력 확률에 대해 집단별 보정된 결정 임계치(`Calibrated Threshold`) 조정. *(단, 실제 자격을 무시한 임의 50:50 강제 할당은 역차별 오답!)*

### 4. 설명가능성 (XAI): Global vs Local & White-Box
* **Global Explainability**: 모델 전체가 어떤 피처를 중요하게 보는지 파악 (임원진·감사 대응).
* **Local Explainability (`SHAP` / `LIME` / `Counterfactuals`)**: **"왜 특정 고객 홍길동의 대출이 거절되었는가?"** 개별 건별 변수 기여도 설명 (금융/의료 이의제기 대응 필수!).
* **White-Box (Glass-Box) 모델 선택 원칙**: 법적으로 추론 경로의 완전한 투명성이 강제되는 신용/보험 영역에서는 블랙박스 딥러닝보다 **의사결정트리, 로지스틱 회귀, GAM** 등 본질적 해석 가능 모델이 정답입니다.

---

## 3.3 AI Red Teaming (적대적 모의 해킹) & 투명성 문서화

* **AI Red Teaming**: 보안·법무·도메인·윤리 전문가(및 자동화 공격 에이전트)가 출시 전 의도적으로 탈옥(Jailbreak), 편향 유도, 유해 콘텐츠 생성, 기밀 추출을 시도해 취약점을 사전 패치하는 활동.
* **핵심 문서화 3종**:
  * **Datasheet for Datasets**: 데이터의 출처, 수집 맥락, 결측/편향, 라이선스 기록.
  * **Model Card / System Card**: 모델의 의도된 사용 범위(Intended Use), 금지된 오용(Out-of-Scope), 하위 집단별 성능 지표, 알려진 한계 명시.
  * **영향평가 (DPIA / AIA / FRIA)**: 개인정보(DPIA), 알고리즘 전반(AIA), 기본권 영향(FRIA — EU AI Act 고위험 의무).


---

## 5. 실전 AI 공정성(Fairness) 수학적 지표 & 설명 가능성(XAI) 기법 비교

| 공정성 지표 | 수학적 정의 | 상충 관계 및 적용 시나리오 |
| :--- | :--- | :--- |
| **Demographic Parity (Statistical Parity)** | 보호 속성(성별/인종)에 무관하게 양성 예측 비율($P(\hat{Y}=1|A=0) = P(\hat{Y}=1|A=1)$) 동일 | 채용 1차 서류 통과율 균등화 |
| **Equal Opportunity** | 실제 양성($Y=1$)인 그룹 간 재현율(TPR) 동일 | **대출 승인·장학금 선정** (자격 있는 지원자가 성별/인종 때문에 불이익 받지 않도록) |
| **Equalized Odds** | TPR과 FPR(위양성률) 모두 그룹 간 동일 | **재범 예측·사기 탐지** (Chouldechova 정리: 기저율이 다르면 Calibration과 동시 달성 불가!) |

- **XAI 도구 선택**: 모델 내부 구조를 몰라도 되는 전역/국소 설명(**SHAP**, **LIME**) vs 신경망 이미지/텍스트 기울기 시각화(**Integrated Gradients / Grad-CAM**) vs 사용자에게 실행 가능한 대안 제시(**Counterfactual Explanations**: `"연소득이 500만 원 높았다면 승인되었을 것"`).
