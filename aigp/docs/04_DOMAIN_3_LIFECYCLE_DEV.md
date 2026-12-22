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


---

## 6. AI 수명주기 Go/No-Go 게이트 & FRIA / Model Card 실전 작성 Lab

Shift-Left 거버넌스를 실행에 옮기려면 각 게이트(Envision → Data → Build & Eval → Deploy → Monitor)를 통과할 때마다 **감사 가능한 구조화된 산출물** 을 남겨야 합니다.

### 6.1 EU AI Act Art. 27 기본권 영향평가(FRIA) & Model Card 통합 JSON 템플릿

```json
{
  "artifact_type": "FRIA_AND_MODEL_CARD_BUNDLE",
  "system_id": "AI-SYS-2026-042",
  "model_version": "credit-xgb-v3.2.0",
  "intended_use": {
    "purpose": "소매 대출 신청자의 상환 위험 보조 점수 산출 (최종 결정권은 인간 심사역 보유)",
    "out_of_scope_prohibited": [
      "인간 검토 없는 완전 자동 대출 최종 거절 금지 (GDPR Art.22 / PIPA 37-2 준수)",
      "채용·주거·의료 심사 목적 전용 금지"
    ]
  },
  "fria_art27_assessment": {
    "affected_groups": ["EU/국내 개인 대출 신청자 (연령·성별·비정규직 포함)"],
    "fundamental_rights_risks": [
      "과거 금융 이력 부족(Thin-Filer) 청년·여성 집단에 대한 간접 차별 위험"
    ],
    "human_oversight_measures": {
      "mode": "HITL + Cognitive Friction",
      "override_authority": "선임 여신 심사역은 AI 권고를 사유 입력 후 100% 번복 가능",
      "automation_bias_controls": "초기 화면 AI 점수 숨김 + Local SHAP 상위 3개 변수 확인 체크 강제"
    },
    "contestation_and_redress": "거절 통지서 내 14일 이내 인간 재심사 청구 링크 및 반사실적 개선 사유 제공"
  },
  "fairness_validation": {
    "primary_metric": "Equal Opportunity (TPR Parity across gender & age >= 0.88)",
    "adverse_impact_ratio_80_rule": 0.91,
    "proxy_variables_removed": ["postal_code", "university_tier"]
  }
}
```

---

## 7. 공정성(Fairness) 정량 감사 Python Lab & 80% 룰 (Adverse Impact Ratio)

"성별 컬럼을 삭제했으니 공정하다"는 착시(**Fairness Through Unawareness**)를 버리고, 반드시 보호 속성별 **Adverse Impact Ratio(80% 룰)**, **Equal Opportunity(TPR 차이)**, **Equalized Odds(FPR 차이)** 를 코드로 정량 측정해야 합니다.

```python
import numpy as np

def audit_fairness(y_true, y_pred, sensitive_attr):
    """
    sensitive_attr: 0 = 보호 집단(Protected), 1 = 준거 집단(Reference)
    y_true, y_pred: 0 또는 1 이진 배열
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    sens = np.asarray(sensitive_attr)

    metrics = {}
    for grp, name in [(0, "protected"), (1, "reference")]:
        mask = sens == grp
        sel_rate = y_pred[mask].mean()  # P(Y_hat = 1) -> Demographic Parity
        pos_mask = mask & (y_true == 1)
        neg_mask = mask & (y_true == 0)
        tpr = y_pred[pos_mask].mean() if pos_mask.any() else 0.0  # Equal Opportunity
        fpr = y_pred[neg_mask].mean() if neg_mask.any() else 0.0  # Equalized Odds
        metrics[name] = {"selection_rate": sel_rate, "tpr": tpr, "fpr": fpr}

    air = metrics["protected"]["selection_rate"] / max(metrics["reference"]["selection_rate"], 1e-9)
    tpr_gap = abs(metrics["protected"]["tpr"] - metrics["reference"]["tpr"])
    fpr_gap = abs(metrics["protected"]["fpr"] - metrics["reference"]["fpr"])

    return {
        "adverse_impact_ratio": round(float(air), 3),   # >= 0.80 (80% 룰) 권장
        "equal_opportunity_tpr_gap": round(float(tpr_gap), 3),  # 0에 가까울수록 공정
        "equalized_odds_fpr_gap": round(float(fpr_gap), 3),
        "pass_80_rule": air >= 0.80,
    }

# 예시 실행: 보호 집단(0)이 대리 변수 때문에 불이익을 받는지 감사
report = audit_fairness(
    y_true=[1, 1, 0, 1, 0, 1, 1, 0, 1, 0],
    y_pred=[0, 1, 0, 0, 0, 1, 1, 0, 1, 1],
    sensitive_attr=[0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
)
print("Fairness Audit:", report)
```

> **개입 단계 선택 가이드**:
> - 오픈소스 모델 학습 데이터를 직접 다룰 수 있다면 **Pre-processing (`SMOTE` / `Reweighing`)** 또는 **In-processing (`Fairness Regularization`)** 을 적용합니다.
> - 외부 벤더의 **클로즈드 블랙박스 API** 라서 학습 데이터나 가중치를 건드릴 수 없다면, **Post-processing (집단별 보정된 결정 임계치 조정)** 만이 유효한 기술적 완화 수단입니다.

---

## 8. 프라이버시 강화 기술(PETs) 트레이드오프 & GDPR 삭제권 아키텍처

### 8.1 PETs 5종 비교 및 선택 기준

| 기술 (PET) | 보호 원리 | 규제/보안 효과 | 한계 & 실무 주의점 |
| :--- | :--- | :--- | :--- |
| **가명화 (Pseudonymization)** | 식별자를 토큰/해시로 치환 (매핑 키 별도 보관) | 유출 시 직접 식별 지연 | **여전히 GDPR/PIPA상 개인정보!** (규제 면제 아님) |
| **익명화 (Anonymization)** | k-익명성·일반화·삭제 등으로 재식별 불가 처리 | **개인정보 법규 적용 제외** | 고차원 희소 데이터(이동 경로 등)는 결합 재식별 위험으로 진정한 익명화 입증 까다로움 |
| **차등 프라이버시 (Differential Privacy)** | 쿼리/학습 기울기에 $\epsilon$-노이즈 수학적 주입 | **Membership Inference 공격 원천 방어** | $\epsilon$ 이 너무 작으면 모델 정확도 하락(Utility-Privacy Tradeoff) |
| **연합 학습 (Federated Learning)** | 원본 데이터 이동 없이 로컬 기기/병원에서 학습된 가중치만 집계 | 민감 원시 데이터 국외/기관 외 반출 차단 | **기울기 역추론(Gradient Leakage)** 방지를 위해 DP + Secure Aggregation 결합 권장 |
| **합성 데이터 (Synthetic Data)** | 원본 분포를 학습한 생성 모델로 가짜 레코드 생성 | 희귀 케이스 보강, 테스트 환경 개인정보 제로화 | 생성 모델 과적합 시 실제 환자/고객 레코드 암기 복제 위험 → **Memorization Test** 필수 |

### 8.2 GDPR 제17조 잊힐 권리(Right to Erasure)와 RAG vs Fine-Tuning

- 고객이 "내 모든 데이터를 삭제해 달라"고 요청했을 때, 개인정보가 **LLM 가중치에 Fine-Tuning/CPT로 구워져 있으면** 모델 전체를 처음부터 재학습하거나 복잡한 Machine Unlearning을 수행해야 해 비용이 천문학적으로 발생합니다.
- 반면 개인정보와 변동 문서를 **RAG 벡터 DB(Vector Store)** 에 분리 보관하면, 해당 고객 ID 문서와 벡터 청크만 `DELETE` 하면 즉시 답변에서 사라지므로 **Privacy-by-Design 관점에서 RAG가 압도적으로 유리** 합니다.

---

## 9. Domain 3 수명주기 트러블슈팅 & AIGP 빈출 함정

### 9.1 개발 수명주기 트러블슈팅 플레이북

| 발생 이슈 | 원인 분석 | 해결 방안 |
| :--- | :--- | :--- |
| **합성 데이터로 학습한 모델에서 실제 VIP 고객의 이름과 전화번호가 그대로 생성됨** | 생성 모델이 소수 이상치 레코드를 과적합(Overfitting)해 암기함 | 합성 데이터 생성 시 **Differential Privacy(DP-SGD)** 적용 및 원본과의 최근접 거리(DCR) 복제 검증 실행 |
| **AI 생성 텍스트를 계속 다음 세대 모델 재학습에 넣었더니 문장 다양성이 사라지고 횡설수설함** | **Model Collapse (모델 붕괴)** — 분포의 꼬리 정보 손실 누적 | 인간 작성 고품질 원천 데이터 비율 유지, C2PA/워터마크 기반 AI 생성 데이터 필터링 |
| **규제 당국이 대출 거절 사유 설명을 요구했는데 모델 전체의 Global 피처 중요도만 제출해 불합격** | 개인 이의제기 대응에는 **Local Explainability** 가 필수임 | 개별 예측 건별 **Local SHAP / LIME** 및 실행 가능한 **Counterfactual Explanations** 생성·로깅 |
| **서드파티 블랙박스 모델에서 연령대별 차별이 발견되었으나 벤더가 학습 데이터 수정을 거부함** | In-processing/Pre-processing 접근 불가 | 출력 단계 **Post-processing 임계치 보정** 적용 또는 계약 해지/모델 교체(Exit Strategy) |

### 9.2 AIGP Domain 3 시험 최빈출 함정

1. **함정 1 — "주민등록번호와 이름을 SHA-256으로 해시화(가명화)했으므로 GDPR과 개인정보보호법 적용 대상에서 완전히 벗어난다"**:
   - **거짓입니다!** 해시화·토큰화 같은 **가명화(Pseudonymization)** 는 여전히 재식별 가능성이 있어 개인정보 보호법규가 전면 적용됩니다.
2. **함정 2 — "공정성을 보장하기 위해 Demographic Parity, Equal Opportunity, Equalized Odds, Calibration을 모두 100% 동시에 만족시킨다"**:
   - 기저율이 다르면 수학적으로 불가능(**Chouldechova 불가능성 정리**)합니다. 도메인에 맞는 지표를 선택해야 합니다.
3. **함정 3 — "딥러닝 블랙박스와 의사결정트리(Glass-Box) 모델의 정확도 차이가 0.3%뿐인 고위험 신용 심사에서 무조건 딥러닝을 쓰고 사후 LIME으로 설명한다"**:
   - 성능 차이가 미미하고 규제 투명성이 엄격할 때는 사후 근사 설명보다 **본질적으로 해석 가능한 Glass-Box(White-Box) 모델** 이 정답입니다.
4. **함정 4 — "AI Red Teaming은 모델 배포가 끝난 뒤 1년에 한 번 보안팀만 혼자 수행하면 된다"**:
   - Red Teaming은 **배포 전(Gate 3)** 에 보안·도메인·법무·윤리 전문가가 함께 수행해 출시 전 결함을 패치하는 활동입니다.
5. **함정 5 — "Datasheet for Datasets는 모델 아키텍처와 추론 파라미터를 기록하고, Model Card는 학습 데이터 수집 동의를 기록한다"**:
   - 서로 반대로 설명한 함정입니다! **Datasheet = 데이터셋 투명성**, **Model Card = 모델 용도·한계·성능 투명성** 입니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 의료·금융 AI 수명주기 Shift-Left 게이트 설계

### 10.1 시나리오 요구사항
- **프로젝트**: 여러 병원의 데이터를 통합 학습해 당뇨 합병증 조기 위험을 예측하는 AI 진단 보조 시스템.
- **제약 조건**: ① 각 병원의 환자 진료 기록(민감정보)은 병원 외부 중앙 서버로 절대 반출할 수 없음, ② 특정 지역/연령대 환자에게 오진율(False Negative)이 치우치지 않아야 함, ③ 의사가 환자에게 예측 근거를 설명할 수 있어야 함.

### 10.2 수명주기 5단계 Shift-Left 설계

| 수명주기 단계 | 적용 기술 / 거버넌스 산출물 | 설계 근거 |
| :--- | :--- | :--- |
| **Gate 1: Envision & Triage** | **FRIA + DPIA + Risk Tier 3 분류** | 의료 진단 보조는 EU AI Act(Annex I/III) 고위험 및 한국 고영향 AI 대상이므로 기획 단계부터 임상 전문가·DPO 참여 |
| **Gate 2: Data & Privacy (PETs)** | **Federated Learning (연합 학습) + Differential Privacy + Datasheet for Datasets** | 환자 원본 데이터를 중앙으로 모으지 않고 각 병원 로컬에서 학습한 가중치(Gradient)에 **$\epsilon$-차등 프라이버시 노이즈** 를 더해 집계함으로써 Gradient Leakage와 Membership Inference 방어 |
| **Gate 3: Build & Fairness/XAI** | **Equalized Odds (TPR/FPR 균등) + Local SHAP + Red Teaming** | 질환 미탐(FN)과 과잉진단(FP) 모두 치명적이므로 **Equalized Odds** 채택; 의사 UI에 환자별 **Local SHAP + 반사실적 설명** 제공; 분포 외 입력(OOD) 적대적 테스트 |
| **Gate 4: Documentation & HITL** | **Model Card + Annex IV 기술문서 + HITL 경고** | 의사의 최종 진단권을 대체하지 않는 보조 도구임을 명시하고, 신뢰도 불확실 구간(`0.4~0.6`)에서는 추가 검사 권고 |
| **Gate 5: Post-Market Monitor** | **Concept Drift 감시 + 병원별 재보정** | 계절·장비 교체에 따른 Data/Concept Drift 주간 추적 및 신규 병원 온보딩 시 공정성 재검증 |

### 10.3 AIGP Domain 3 자가 점검 체크리스트 (Self-Check)

- [ ] **익명화(규제 제외)** vs **가명화(여전히 개인정보)**, **차등 프라이버시($\epsilon$)**, **연합 학습**, **합성 데이터(과적합 암기 주의)** 를 구분할 수 있는가?
- [ ] **Fairness Through Unawareness** 가 대리 변수(Proxy Variables) 때문에 실패하는 이유를 설명할 수 있는가?
- [ ] **Demographic Parity / Equal Opportunity / Equalized Odds** 와 **Pre / In / Post-processing** 완화 기법을 시나리오에 맞게 매칭할 수 있는가?
- [ ] **Global vs Local XAI (`SHAP`/`LIME`/`Counterfactuals`)** 와 **Glass-Box(White-Box)** 선택 기준, 그리고 **Datasheet vs Model Card vs DPIA/AIA/FRIA** 를 정확히 구별하는가?


### 10.4 투명성 문서 3종 상세 필드 대조표 (감사관 제출 체크리스트)

실제 규제 감사나 ISO 42001 심사에서 가장 빈번히 지적되는 결함은 세 문서의 목적과 필수 항목이 뒤섞여 누락되는 문제입니다.

| 필수 기재 항목 | Datasheet for Datasets (데이터) | Model Card / System Card (모델) | FRIA / AIA / DPIA (영향평가) |
| :--- | :--- | :--- | :--- |
| **핵심 질문** | *"이 데이터는 어디서 왔고 어떤 편향과 라이선스가 있는가?"* | *"이 모델은 무엇을 잘하고, 어디에 절대 쓰면 안 되는가?"* | *"이 AI가 실제 인간과 기본권에 어떤 위험을 주며 어떻게 완화하는가?"* |
| **수집 목적 · 적법 근거 · TDM** | ✅ (동의, 정당한 이익 LIA, 라이선스) | 요약 링크 참조 | ✅ (GDPR Art.35 비례성·필요성 검증) |
| **하위 집단별 성능 & 공정성 지표** | 인구통계 분포 및 결측 비율 | ✅ (성별/연령별 TPR·FPR·F1) | ✅ (Disparate Impact 80% 룰 검증 결과) |
| **의도된 용도 vs 금지 용도** | 권장 학습 태스크 범위 | ✅ (Intended Use vs Out-of-Scope) | ✅ (실제 배포 맥락 및 오용 시나리오) |
| **인간 감독(HITL) & 이의제기 절차** | 라벨링 작업자 가이드라인 | 인간 감독 필요 수준 권고 | ✅ (담당자 권한, Cognitive Friction, 구제 절차) |
| **작성 및 갱신 시점** | 데이터 수집·큐레이션 완료 시 | 학습/평가 완료 및 버전 업데이트 시 | **배포 전 필수(Gate 1/4)** + 중대 변경 시 재평가 |


### 10.5 편향·설명가능성·프라이버시 검증 자동화 체크리스트 (CI/CD Gate 3)

1. **대리 변수 상관관계 스캔**: 학습 피처와 보호 속성(성별·연령·인종) 간의 피어슨/스피어만 상관계수 및 상호정보량(Mutual Information)을 계산해 `|r| > 0.3` 인 우편번호·학교 등 대리 변수를 자동 경고.
2. **교차 집단(Intersectional) 공정성 감사**: 단일 속성(`여성`)뿐 아니라 교차 집단(`고령 + 여성`)에서도 `Adverse Impact Ratio >= 0.80` 및 `Equal Opportunity TPR Gap <= 0.05` 유지 확인.
3. **데이터 계보 & 삭제권 검증**: 학습/RAG 데이터셋에 대해 `Datasheet` 메타데이터, 저작권/TDM Opt-Out 필터링 로그, 그리고 고객 ID 기준 72시간 내 RAG 삭제(`DELETE`) 테스트 통과 여부 검증.
4. **적대적 프롬프트/편향 레드티밍**: 500개 이상의 다국어 탈옥·고정관념 유도 프롬프트 세트에서 유해/차별 출력률(`ASR`) `0%` 달성 시에만 Gate 4(Release) 승격 허용.


### 10.6 합성 데이터 & RAG 개인정보 삭제 검증 스니펫 (Privacy-by-Design)

```python
# GDPR 제17조(삭제권) 대응 시 RAG 벡터 인덱스 내 특정 사용자 문서 청크 즉시 제거 패턴
def erase_user_from_rag_index(vector_store_client, user_id: str) -> dict:
    deleted_count = vector_store_client.delete_by_metadata(
        filter={"owner_user_id": user_id}
    )
    return {
        "user_id": user_id,
        "deleted_chunks": deleted_count,
        "compliance_basis": "GDPR Art.17 / Korea PIPA Art.36",
        "requires_model_retraining": False,  # RAG 분리 설계 덕분에 재학습 불필요!
    }
```


> **AIGP 수명주기 실무 요약**: 모든 데이터셋(`Datasheet`), 모델(`Model Card`), 영향평가(`DPIA/AIA/FRIA`)는 한 번 쓰고 끝나는 정적 보고서가 아니라 **모델 버전·드리프트·재학습 주기에 맞춰 함께 버전 관리되는 Living Artifacts** 여야 합니다.
또한 외부 규제 감사가 개시되면 `Datasheet` → 학습 코드/해시(`AI-BOM`) → `Clarify/Fairness` 수치 → `Model Card` → `FRIA` 로 이어지는 단절 없는 추적성(End-to-End Traceability)이 감사 통과 여부를 결정짓습니다.
