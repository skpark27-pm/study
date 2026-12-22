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


---

## 6. SageMaker Clarify & Amazon A2I 실전 Python/JSON Lab

책임 있는 AI(Responsible AI)는 구호가 아니라 **측정 가능한 코드(Clarify)** 와 **인간 개입 워크플로우(A2I)** 로 구현되어야 합니다.

### 6.1 SageMaker Clarify 편향 탐지 & SHAP 설명 가능성 설정 패턴

```python
from sagemaker import clarify

clarify_processor = clarify.SageMakerClarifyProcessor(
    role="arn:aws:iam::111122223333:role/SageMakerClarifyExecRole",
    instance_count=1,
    instance_type="ml.m5.xlarge",
)

# 1. 데이터 설정: 보호 속성(facet_name)과 긍정 결과 레이블 명시
data_config = clarify.DataConfig(
    s3_data_input_path="s3://corp-ml-data/loan/train_with_demographics.csv",
    s3_output_path="s3://corp-ml-audit/clarify-report/",
    label="loan_approved",
    headers=["age_group", "gender", "income", "credit_score", "debt_ratio", "loan_approved"],
    dataset_type="text/csv",
)

# 2. 편향 설정: 학습 전(CI, DPL) + 학습 후(DI, DPPL, Recall Difference) 지표 산출
bias_config = clarify.BiasConfig(
    label_values_or_threshold=[1],
    facet_name="gender",
    facet_values_or_threshold=[0],  # 소수/보호 집단 기준값
)

# 3. SHAP 설명 가능성 설정: 전역(Global) + 개별(Local) 변수 기여도 계산
shap_config = clarify.SHAPConfig(
    baseline=[[35, 1, 55000000, 720, 0.25]],
    num_samples=100,
    agg_method="mean_abs",
)

clarify_processor.run_bias_and_explainability(
    data_config=data_config,
    model_config=clarify.ModelConfig(
        model_name="loan-approval-xgb-v3",
        instance_type="ml.m5.xlarge",
        instance_count=1,
        accept_type="text/csv",
    ),
    model_predicted_label_config=clarify.ModelPredictedLabelConfig(probability_threshold=0.5),
    bias_config=bias_config,
    explainability_config=shap_config,
)
```

> **핵심 지표 해독법**:
> - **Pre-training `CI` (Class Imbalance)**: 데이터셋 내 보호 집단의 샘플 수가 불균형한지 (`-1 ~ +1`, `0`이 이상적).
> - **Pre-training `DPL` (Difference in Positive Proportions in Labels)**: 학습 데이터 정답 자체에 역사적 차별이 묻어 있는지 (`0`이 이상적).
> - **Post-training `DI` (Disparate Impact)**: 보호 집단 승인율 / 비보호 집단 승인율 비율 (미국 고용평등 80% 룰 기준 **`0.8 ~ 1.25`** 범위 권장).

### 6.2 Amazon A2I (Human-in-the-Loop) 신뢰도 기반 인간 검토 라우팅

```python
import boto3
import json

sagemaker = boto3.client("sagemaker", region_name="ap-northeast-2")
a2i_runtime = boto3.client("sagemaker-a2i-runtime", region_name="ap-northeast-2")

# 1. Flow Definition 생성: Textract/Rekognition 또는 커스텀 모델의 저신뢰 예측을 사내 검토 팀에 라우팅
sagemaker.create_flow_definition(
    FlowDefinitionName="insurance-claim-low-confidence-review",
    HumanLoopConfig={
        "WorkteamArn": "arn:aws:sagemaker:ap-northeast-2:111122223333:workteam/private-crowd/claims-sme",
        "HumanTaskUiArn": "arn:aws:sagemaker:ap-northeast-2:111122223333:human-task-ui/claim-audit-ui",
        "TaskTitle": "보험 청구서 추출 금액 인간 검수 요청",
        "TaskDescription": "AI 신뢰도가 85% 미만인 청구 금액 항목을 확인해 주세요.",
        "TaskCount": 1,
    },
    OutputConfig={"S3OutputPath": "s3://corp-a2i-reviews/output/"},
    RoleArn="arn:aws:iam::111122223333:role/A2IExecutionRole",
)

# 2. 커스텀 ML/FM 추론 후 신뢰도 < 0.85 이면 Human Loop 시작
confidence_score = 0.72
if confidence_score < 0.85:
    a2i_runtime.start_human_loop(
        HumanLoopName="claim-hl-20261222-0041",
        FlowDefinitionArn="arn:aws:sagemaker:ap-northeast-2:111122223333:flow-definition/insurance-claim-low-confidence-review",
        HumanLoopInput={
            "InputContent": json.dumps({
                "claim_id": "CLM-8821",
                "ai_extracted_amount": 1250000,
                "confidence": confidence_score,
                "shap_top_reason": "handwritten_digit_blur",
            })
        },
    )
```

---

## 7. 공정성 지표 수학적 트레이드오프 & 편향 완화 3단계

### 7.1 공정성 정의 선택 매트릭스 (Chouldechova / Kleinberg 불가능성 정리)

수학적으로 기저율(Base Rate, 예: 집단별 실제 연체율)이 다르면 **Demographic Parity**, **Equalized Odds**, **Calibration** 세 지표를 동시에 100% 만족시킬 수 없습니다. 따라서 AI PM은 비즈니스 도메인에 맞는 공정성 지표를 명시적으로 선택하고 근거를 문서화해야 합니다.

| 공정성 지표 | 수학적 의미 | 언제 선택하는가? | 주의할 부작용 |
| :--- | :--- | :--- | :--- |
| **Demographic Parity** | $P(\hat{Y}=1 \mid A=0) = P(\hat{Y}=1 \mid A=1)$ (집단별 긍정 비율 자체 일치) | 마케팅 광고 노출, 1차 광범위 장학 기회 부여 | 자격 요건이 다른 경우 역차별 또는 저자격자 과다 선발 위험 |
| **Equal Opportunity** | $P(\hat{Y}=1 \mid Y=1, A=0) = P(\hat{Y}=1 \mid Y=1, A=1)$ (**TPR 일치**) | **채용, 대출 승인, 대학 입학** (실제 자격 있는 사람이 차별받지 않도록 보장) | 오탐률(FPR) 차이는 별도 통제되지 않음 |
| **Equalized Odds** | **TPR과 FPR 모두** 집단 간 동일 | **신용 사기 차단, 의료 진단, 형사 사법** (혜택과 오탐 피해를 동시에 균등화) | 기저율 차이가 클 때 전체 예측 확률 보정(Calibration)과 충돌 가능 |

### 7.2 편향 완화(Bias Mitigation) 3단계 개입 전략

1. **Pre-processing (학습 전 데이터 개입)**:
   - 소수 집단 샘플 오버샘플링(SMOTE), 학습 샘플 가중치 재조정(Reweighing), 대리 변수(Proxy Variable: 우편번호·출신학교 등) 상관관계 제거.
   - *장점*: 어떤 ML 알고리즘에도 모델 무관하게 적용 가능.
2. **In-processing (학습 중 알고리즘 개입)**:
   - 목적 함수에 공정성 페널티 항 추가(Fairness-aware Regularization), 적대적 디바이어싱(Adversarial Debiasing).
   - *장점*: 정확도와 공정성 파레토 프론티어가 가장 우수. *단점*: 모델 코드/학습 파이프라인 접근 권한 필요(클로즈드 서드파티 API 불가).
3. **Post-processing (추론 후 출력 개입)**:
   - 이미 학습된 모델의 예측 확률에 대해 집단별 보정 임계치(Calibrated Threshold)를 조정하거나 거부 옵션 분류(Reject Option Classification) 적용.
   - *장점*: 가중치를 수정할 수 없는 **서드파티 블랙박스 모델** 에도 즉시 적용 가능.

---

## 8. 투명성 아티팩트(Model Cards vs AI Service Cards) & Model Monitor 4대 드리프트 대응

### 8.1 투명성 문서화 표준 비교

| 구분 | Amazon SageMaker Model Cards | AWS AI Service Cards | Datasheet for Datasets |
| :--- | :--- | :--- | :--- |
| **작성 책임자** | **고객사 (ML 엔지니어 · AI PM)** | **AWS 공식 제공** | **데이터 수집·큐레이션 팀** |
| **대상 범위** | 기업 내부에서 학습·튜닝한 커스텀 ML/FM 모델 | Rekognition, Textract, Comprehend, Amazon Nova 등 관리형 서비스 | 학습 및 RAG 지식 베이스에 사용된 원천 데이터셋 |
| **핵심 필수 항목** | 의도된 용도(Intended Use), 금지 용도(Out-of-Scope), Clarify 편향/SHAP 리포트, Model Monitor 링크, 리스크 등급 | 서비스 작동 원리, 대표적 한계(조명·언어·해상도), 책임 사용 체크리스트, 금지 시나리오 | 수집 목적, 인구통계 분포, 결측/노이즈 특성, 라이선스·동의 범위 |

### 8.2 SageMaker Model Monitor 4대 드리프트 & 대응 자동화

1. **Data Quality Drift**: 추론 입력 데이터의 통계 분포(평균·표준편차·결측치 비율·카테고리 신규 값)가 학습 베이스라인에서 벗어남 → *조치*: 업스트림 ETL 스키마 버그 점검 또는 최신 데이터 재학습.
2. **Model Quality Drift**: 실제 사후 정답(Ground Truth, 예: 30일 후 실제 대출 상환 여부)과 과거 예측값을 조인해 F1·AUC·RMSE 하락 탐지 → *조치*: Concept Drift 판단 후 SageMaker Pipelines 재학습 실행.
3. **Bias Drift**: 시간 경과에 따라 특정 연령/성별 집단에 대한 승인율 격차(`DI`)가 허용선(`0.8`) 밖으로 악화 → *조치*: Clarify 리포트 정밀 감사 및 임계치/모델 재조정.
4. **Feature Attribution Drift**: 모델이 예측에 사용하는 **SHAP 중요도 순위** 가 급변함 (예: 원래 `credit_score`가 1위였는데 갑자기 `zip_code`가 1위로 올라옴) → *조치*: 대리 변수 의존성 및 데이터 파이프라인 오염 즉시 조사.

---

## 9. Domain 4 트러블슈팅 플레이북 & 책임 있는 AI 시험 함정

### 9.1 Responsible AI 트러블슈팅 플레이북

| 발생 문제 | 근본 원인 | 진단 및 검증 | 해결 방안 |
| :--- | :--- | :--- | :--- |
| **성별 컬럼을 지우고 학습했는데 여성 지원자 탈락률이 여전히 2배 높음** | **Fairness Through Unawareness** — 경력 단절 기간, 전공, 거주지 등 대리 변수가 성별을 재구성 | **SageMaker Clarify** 로 보호 속성 포함 사후 `DI` 지표 산출 | 단순 컬럼 삭제 중단; 감사 목적으로 보호 속성을 안전하게 활용해 Pre/In-processing 디바이어싱 수행 |
| **인간 검토(A2I) 도입 후에도 AI 오판이 그대로 통과됨** | **Automation Bias & Rubber-Stamping** (검토자가 AI 결과만 믿고 1초 만에 승인) | 검토 소요 시간 로그 및 블라인드 오답 샘플 통과율 점검 | A2I Worker UI에 **SHAP 근거 요약·원문 하이라이트** 표시, AI 확신도 숨김, 무작위 블라인드 감사 샘플 삽입 |
| **Guardrails 적용 후 정상 고객의 의료/보험 질문까지 전부 차단됨** | **Over-refusal** (유해 필터/금지 주제 임계치 과잉 설정) | 차단 로그 분석 및 False Positive Rate 계산 | Content Filter 강도를 `HIGH` → `MEDIUM` 조정 및 Denied Topics 예시 문구 정교화 |
| **고객이 "왜 내 대출이 거절됐는지" 민원 제기 시 답변 불가** | 전역(Global) 피처 중요도만 보관하고 개별 사유 미생성 | 개별 추론 ID별 설명 로그 유무 확인 | **SageMaker Clarify Local SHAP** 또는 반사실적 설명(Counterfactuals)을 추론 시 함께 로깅 |

### 9.2 AIF-C01 Domain 4 시험 단골 함정

1. **함정 1 — "고객이 직접 학습한 커스텀 모델의 투명성 문서를 위해 AWS AI Service Cards를 작성한다"**:
   - **AWS AI Service Cards** 는 AWS가 자사 관리형 서비스에 대해 발행해 둔 문서입니다. 고객이 직접 만든 모델 문서화는 **Amazon SageMaker Model Cards** 가 정답입니다.
2. **함정 2 — "편향을 없애기 위해 학습 데이터에서 성별·인종 컬럼을 무조건 삭제한다"**:
   - **Fairness Through Unawareness** 함정! 대리 변수 때문에 차별은 남고 오히려 감사(Clarify)만 불가능해집니다.
3. **함정 3 — "개인 예측 1건의 거절 사유를 설명하기 위해 Global Feature Importance를 제시한다"**:
   - 개별 결정 설명에는 **Local Explainability (Local SHAP / LIME)** 가 필요하며, Global은 모델 전체의 평균 경향만 보여줍니다.
4. **함정 4 — "AI가 내린 100% 모든 결정을 인간이 수동 검토하는 것이 Amazon A2I의 목적이다"**:
   - 전수 수동 검토는 확장성이 없습니다. **신뢰도 임계치 미만(예: `< 85%`)** 이거나 **무작위 감사 샘플(예: 5%)** 만 인간에게 라우팅하는 것이 A2I의 핵심 설계입니다.
5. **함정 5 — "운영 중 입력 데이터의 통계적 분포 변화를 감지하기 위해 Model Quality Monitor만 설정한다"**:
   - Ground Truth(실제 정답)가 즉시 수집되지 않는 환경에서도 입력 분포 변화는 즉시 감지해야 하므로 **Data Quality Monitor** 가 선행되어야 합니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 고위험 금융/채용 AI의 Responsible AI 감사 패키지

### 10.1 시나리오 요구사항
- **도메인**: 대출 심사 보조 및 채용 1차 서류 스크리닝 AI 시스템.
- **요구사항**: ① 성별·연령·지역에 따른 차별이 없음을 수치로 증명할 것, ② 부적격/보류 판정 시 인간 담당자가 최종 검토할 것, ③ 규제 기관 감사 시 모델 개발·편향 검증·운영 드리프트 이력을 단일 문서 패키지로 제출할 것.

### 10.2 AWS Responsible AI 5종 통합 패키지

| 감사 요구사항 | 구현 AWS 서비스 | 제출 증적(Artifact) 및 운영 기준 |
| :--- | :--- | :--- |
| **1. 데이터 및 학습 전 편향 감사** | **SageMaker Clarify** (`Pre-training Bias`) | 클래스 불균형(`CI`) 및 과거 레이블 편향(`DPL`) 리포트, 대리 변수(우편번호 등) 상관관계 제거 이력 |
| **2. 모델 성능·편향·개별 사유** | **SageMaker Clarify** (`Post-training Bias + SHAP`) | `Disparate Impact (0.8~1.25)` 통과 증적 + 모든 거절 건에 대한 **Local SHAP** 상위 3개 변수 기여도 로그 |
| **3. 인간 감독 (HITL) 루프** | **Amazon A2I (Augmented AI)** | AI 예측 확률 `0.40 ~ 0.75` 경계 구간 및 무작위 5% 샘플을 사내 전문 심사역 UI로 라우팅 (원문 근거 하이라이트로 Automation Bias 차단) |
| **4. 공식 모델 거버넌스 문서** | **SageMaker Model Cards** | 의도된 용도, 금지 용도(단독 자동 최종 해고 금지), Clarify/Evaluate 결과 자동 스냅샷 PDF 내보내기 |
| **5. 배포 후 상시 모니터링** | **SageMaker Model Monitor** | 주간 **Bias Drift** 및 **Feature Attribution Drift** 스케줄 실행 → 임계치 이탈 시 CloudWatch 알람 및 파이프라인 보류 |

### 10.3 AIF-C01 Domain 4 실전 점검 체크리스트 (Self-Check)

- [ ] **AWS Responsible AI 8대 차원** 중 두 차원이 충돌하는 트레이드오프(예: 공정성 vs 정확도, 안전성 vs Over-refusal)를 설명할 수 있는가?
- [ ] **SageMaker Model Cards(고객 커스텀 모델)** 와 **AWS AI Service Cards(AWS 관리형 AI 서비스)** 의 작성 주체와 용도를 구분하는가?
- [ ] **Data / Model / Bias / Feature Attribution Drift** 4가지 Model Monitor 알람의 차이를 구별할 수 있는가?


### 10.4 AWS CLI & Python 책임 있는 AI 증적 조회 스니펫

```bash
# 1. SageMaker Model Card 목록 및 최신 버전 조회
aws sagemaker list-model-cards --model-card-status Approved \
  --query "ModelCardSummaries[*].[ModelCardName,ModelCardStatus,LastModifiedTime]" --output table

# 2. 특정 Model Card 내보내기 작업(PDF 감사 보고서 생성) 실행
aws sagemaker create-model-card-export-job \
  --model-card-name credit-scoring-xgb-v3 \
  --model-card-version 1 \
  --model-card-export-job-name credit-card-audit-2026q4 \
  --output-config S3OutputPath=s3://corp-compliance-artifacts/model-cards/

# 3. Amazon A2I 미완료/검토 대기 중인 Human Loop 상태 점검
aws sagemaker-a2i-runtime list-human-loops \
  --flow-definition-arn arn:aws:sagemaker:ap-northeast-2:111122223333:flow-definition/insurance-claim-low-confidence-review \
  --max-results 10
```

> **감사 대응 팁**: Model Card는 모델 학습 시점에 한 번만 쓰고 방치하는 정적 문서가 아닙니다. **Model Monitor** 가 월간 Bias Drift를 보고하거나 **A2I** 에서 오탐률이 상승할 때마다 신규 버전을 발행해야 ISO 42001 및 EU AI Act 수명주기 추적 요건을 충족합니다.

---

## 11. Bedrock Automated Reasoning Checks (형식 논리 검증) & Contextual Grounding 심화 Lab

생성형 AI에서 가장 위험한 실패는 **유창하지만 규정과 논리에 어긋나는 답변**입니다. AWS는 이를 확률적 감지가 아닌 **수학적 증명**과 **출처 대조**로 차단하는 이중 검증 계층을 제공합니다.

### 11.1 Contextual Grounding vs Automated Reasoning Checks 정밀 비교

| 검증 차원 | Contextual Grounding Check | **Automated Reasoning Checks** |
| :--- | :--- | :--- |
| **핵심 질문** | *"LLM의 답변이 RAG로 검색된 참조 문서(Source)에 근거하고 있는가?"* | *"LLM의 답변이 기업의 공식 규정/약관/법규와 논리적으로 모순되지 않는가?"* |
| **검증 메커니즘** | 의미적 수반(Entailment) 및 관련성 점수 (`GROUNDING` / `RELEVANCE`, `0.0~1.0`) | 규정 문서를 변수·논리 규칙(Automated Reasoning Policy)으로 컴파일해 **SMT Solver 형식 논리 검증** |
| **탐지 가능한 오류** | 검색 문서에 없는 허위 사실 지어내기(Hallucination), 질문 이탈 | *"근속 1년 이상만 가능"* 규정을 *"1년 미만도 예외 가능"* 으로 **조건/부등호 왜곡** |
| **출력 결과** | `GroundingScore`, `RelevanceScore` 및 임계치 미달 시 차단 | `VALID`, `INVALID`, `SATISFIABLE`, `IMPOSSIBLE`, `TRANSLATION_AMBIGUOUS` + 구체적 논리 반례 |

### 11.2 실전 Boto3: Automated Reasoning Policy & Contextual Grounding 적용

```python
import boto3

bedrock = boto3.client("bedrock", region_name="us-east-1")
brt = boto3.client("bedrock-runtime", region_name="us-east-1")

# 1. 사내 규정 PDF로부터 추출/검증된 Automated Reasoning Policy가 포함된 Guardrail 생성
guardrail = bedrock.create_guardrail(
    name="hr-policy-formal-verification-guardrail",
    blockedInputMessaging="질문이 사내 정책 보안 기준에 부합하지 않습니다.",
    blockedOutputsMessaging="사내 공식 인사 규정과 논리적으로 상충하거나 근거가 부족한 응답이 감지되어 차단되었습니다.",
    contextualGroundingPolicyConfig={
        "filtersConfig": [
            {"type": "GROUNDING", "threshold": 0.80},   # 출처 근거성 0.80 미만 차단
            {"type": "RELEVANCE", "threshold": 0.70},   # 질문 관련성 0.70 미만 차단
        ]
    },
    automatedReasoningPolicyConfig={
        "policies": [
            "arn:aws:bedrock:us-east-1:111122223333:automated-reasoning-policy/hr-leave-policy-v2"
        ],
        "confidenceThreshold": 0.85,
    },
)

# 2. ApplyGuardrail API 호출 시 source / query / target을 명시해 환각 및 논리 모순 동시 검증
check_resp = brt.apply_guardrail(
    guardrailIdentifier=guardrail["guardrailId"],
    guardrailVersion="DRAFT",
    source="OUTPUT",
    content=[
        {"text": {"text": "근속 6개월 이상 정규직은 매년 유급 휴가 15일을 즉시 사용할 수 있습니다.", "qualifiers": ["guard_content"]}},
        {"text": {"text": "사내 규정 제4조: 입사 1년 미만 직원은 월 1일씩 최대 11일의 유급 휴가가 발생한다.", "qualifiers": ["grounding_source"]}},
        {"text": {"text": "입사 6개월 된 정규직의 유급 휴가 일수는?", "qualifiers": ["query"]}},
    ],
)
print("판정 조치:", check_resp["action"])  # GUARDRAIL_INTERVENED
```

> **실무 활용 핵심**: `TRANSLATION_AMBIGUOUS` 또는 `SATISFIABLE` 판정이 나오면 사용자의 질문이나 모델의 답변에 조건(예: 정규직/계약직 여부)이 빠져 있다는 뜻이므로, 시스템이 자동으로 추가 확인 질문을 던져 오답을 원천 차단할 수 있습니다.

---

## 12. SageMaker Clarify Bias/SHAP Boto3 AnalysisConfig & Amazon A2I FlowDefinition 실전 Lab

전통적 ML(신용평가·채용·보험 언더라이팅)에서 설명 가능성과 인간 개입(HITL)은 선택이 아니라 규제 준수의 필수 요건입니다.

### 12.1 SageMaker Clarify `DataConfig` / `BiasConfig` / `SHAPConfig` 정밀 구조

```python
from sagemaker import clarify

clarify_processor = clarify.SageMakerClarifyProcessor(
    role="arn:aws:iam::111122223333:role/SageMakerClarifyRole",
    instance_count=1,
    instance_type="ml.m5.xlarge",
)

# 1. DataConfig: 보호 대상 속성(Facet)과 긍정 예측 레이블 정의
data_config = clarify.DataConfig(
    s3_data_input_path="s3://corp-ml-audit/loan_eval_dataset.csv",
    s3_output_path="s3://corp-ml-audit/clarify-report/",
    label="loan_approved",
    headers=["age_group", "gender", "income", "debt_ratio", "credit_score", "loan_approved"],
    dataset_type="text/csv",
)

# 2. BiasConfig: 사전 편향(CI, DPL) 및 사후 편향(DI, DPPL, RD, CDDPL) 계산 대상 지정
bias_config = clarify.BiasConfig(
    label_values_or_threshold=[1],     # 긍정 결과값(승인=1)
    facet_name="age_group",
    facet_values_or_threshold=["under_25", "over_60"],  # 불이익을 받을 수 있는 보호 그룹
    group_name="gender",               # 교차 편향(Conditional Demographic Disparity) 분석용
)

# 3. SHAPConfig: Kernel SHAP 기반 전역(Global) + 개별(Local) 변수 기여도 산출
shap_config = clarify.SHAPConfig(
    baseline=[["35_49", "M", 65000, 0.25, 720]],  # 기준 레코드(보통 학습 데이터 평균/최빈값)
    num_samples=150,
    agg_method="mean_abs",
    save_local_shap_values=True,       # 개별 신청자별 거절 사유 설명 감사 증적 저장!
)

model_config = clarify.ModelConfig(
    model_name="loan-approval-xgb-v3",
    instance_type="ml.m5.xlarge",
    instance_count=1,
    accept_type="text/csv",
)

# 학습 전·후 편향 + SHAP 설명 가능성 통합 실행
clarify_processor.run_bias_and_explainability(
    data_config=data_config,
    model_config=model_config,
    predictions_config=clarify.ModelPredictedLabelConfig(probability_threshold=0.5),
    bias_config=bias_config,
    explainability_config=shap_config,
)
```

### 12.2 Amazon A2I (Augmented AI) `create_flow_definition` 실전 Boto3 패턴

A2I는 **Amazon Textract**, **Amazon Rekognition**, 또는 **커스텀 ML/Bedrock 모델**의 예측 신뢰도가 임계치 미만일 때만 사람을 호출해 검토 비용을 최소화합니다.

```python
import boto3

sagemaker_client = boto3.client("sagemaker", region_name="ap-northeast-2")

# 1. Textract 문서 추출에서 핵심 필드 신뢰도 < 85% 이면 사내 Private Workforce로 전송하는 Flow Definition
flow_resp = sagemaker_client.create_flow_definition(
    FlowDefinitionName="insurance-claim-textract-hitl",
    RoleArn="arn:aws:iam::111122223333:role/A2IExecutionRole",
    HumanLoopRequestSource={"AwsManagedHumanLoopRequestSource": "AWS/Textract/AnalyzeDocument/Forms/V1"},
    HumanLoopActivationConfig={
        "HumanLoopActivationConditionsConfig": {
            "HumanLoopActivationConditions": (
                '{"Conditions": [{"ConditionType": "ImportantFormKeyConfidenceCheck", '
                '"ConditionParameters": {"ImportantFormKey": "청구금액", "ImportantFormKeyAliases": ["TotalAmount"], '
                '"KeyValueBlockConfidenceLessThan": 85}}]}'
            )
        }
    },
    HumanLoopConfig={
        "WorkteamArn": "arn:aws:sagemaker:ap-northeast-2:111122223333:workteam/private-crowd/claims-review-team",
        "HumanTaskUiArn": "arn:aws:sagemaker:ap-northeast-2:111122223333:human-task-ui/textract-kv-template",
        "TaskTitle": "저신뢰 보험 청구금액 검증 요청",
        "TaskDescription": "OCR 신뢰도가 85% 미만인 청구금액 필드를 원본 스캔과 대조해 확정하세요.",
        "TaskCount": 2,  # 동일 건을 2명이 교차 검증(Consensus)
    },
    OutputConfig={"S3OutputPath": "s3://corp-a2i-human-reviews/claims/"},
)
```

---

## 13. AI 투명성 거버넌스 감사 매트릭스 (Model Cards · AI Service Cards · C2PA 워터마킹)

Responsible AI의 **투명성(Transparency)** 과 **설명 책임(Accountability)** 은 단일 문서로 해결되지 않으며, 모델 계층(자체 개발 vs AWS 관리형 vs 멀티모달 생성물)에 따라 적합한 도구를 조합해야 합니다.

### 13.1 3대 투명성 아티팩트 & 감사 증적 매트릭스

| 비교 항목 | **SageMaker Model Cards** | **AWS AI Service Cards** | **Watermarking & C2PA Provenance** |
| :--- | :--- | :--- | :--- |
| **작성 주체** | **고객 (ML 엔지니어 · 거버넌스 팀)** | **AWS (서비스 제공자)** | **생성형 모델 런타임 (Nova Canvas/Reel 등)** |
| **적용 대상** | 고객이 직접 학습/파인튜닝/호스팅한 SageMaker 커스텀 모델 | Rekognition, Textract, Transcribe, Comprehend, Titan/Nova 등 관리형 서비스 | AI가 생성한 이미지·비디오·오디오 콘텐츠 파일 자체 |
| **핵심 포함 내용** | 학습 데이터셋 출처, 목적함수, 평가 지표, Clarify 편향 결과, 의도된 용도/금지 용도, 위험 완화 조치 | 서비스 동작 원리, 주요 설계 한계(예: 악천후·저조도 인식 저하), 프라이버시 및 공정성 설계 원칙 | 암호화 서명(Content Credentials) 및 변조 내성 비가시성 워터마크 페이로드 |
| **생명주기 관리** | 버전 관리(`v1, v2...`), **PDF 감사 보고서 내보내기** 지원 | AWS 콘솔/문서에서 상시 최신본 열람 | 파일 배포 후 외부 검증기 및 Bedrock 탐지 API로 생성 출처 사후 확인 |
| **대응 규제 요건** | EU AI Act 기술 문서(Annex IV), ISO/IEC 42001 수명주기 기록 | 제3자 공급망(Third-Party AI) 실사 및 투명성 고지 증적 | EU AI Act Art. 50(AI 생성물 표시 의무), 딥페이크/저작권 분쟁 방어 |

### 13.2 투명성 거버넌스 실무 체크포인트

- **내부 개발 모델과 AWS API를 결합한 하이브리드 파이프라인**에서는 두 카드가 모두 필요합니다. 예를 들어 *Textract(AI Service Card)* 로 문서를 추출하고 *자체 XGBoost 모델(SageMaker Model Card)* 로 대출을 심사한 뒤 *A2I* 로 저신뢰 건을 검수하는 흐름을 하나의 감사 패키지로 묶어야 합니다.
- **비가시성 워터마크 vs EXIF 메타데이터**: EXIF 텍스트 메타데이터는 이미지 리사이징이나 스크린샷으로 즉시 소실되므로, 신뢰할 수 있는 출처 증명은 반드시 픽셀/주파수 영역에 삽입되는 **Invisible Watermark** 기반이어야 합니다.

---

## 14. Domain 4 고난도 사례 분석 & 책임 있는 AI 시험 함정 정복

### 14.1 고난도 복합 사례 분석: 의료 영상 AI + 생성형 판독문 요약 시스템

**시나리오**: 한 대학병원이 흉부 X-ray 폐렴 탐지 커스텀 비전 모델(SageMaker)과 판독 소견서 초안 생성 LLM(Bedrock)을 결합한 진단 보조 시스템을 구축하려 합니다.
1. **임상 안전 및 인간 감독**: AI 예측 확률이 0.60~0.85 구간인 경계 사례는 영상의학과 전문의 2명이 교차 검증한 뒤 최종 소견을 확정해야 함 → **Amazon A2I (`TaskCount=2`, Private Workforce)**.
2. **인구통계 편향 제거**: 특정 연령대/성별 환자군에서 위음성(병변 미탐지) 비율이 높아지지 않는지 검증 → **SageMaker Clarify (`Recall Difference` / Equal Opportunity 중심 모니터링)**.
3. **생성 소견서 왜곡 방지**: X-ray 판독 수치와 병원 임상 가이드라인 규정을 LLM이 반대로 서술하지 않는지 검증 → **Bedrock Guardrails (`Contextual Grounding` + `Automated Reasoning Checks`)**.
4. **배포 후 지속 감시**: 장비 교체로 X-ray 영상 밝기/대비 분포가 변하거나 계절성 폐렴 유행으로 성능이 하락하는지 감시 → **SageMaker Model Monitor (Data Quality + Model Quality + Bias Drift)**.

### 14.2 Domain 4 추가 빈출 시험 함정 6선

5. **함정 5 — "불균형 데이터나 고위험 의료/사기 모델에서 모든 집단의 Accuracy만 같으면 공정한(Fair) 모델이다"**:
   - **오답**입니다. Chouldechova/Kleinberg 불가능성 정리에 따라 기저율(Base Rate)이 다르면 모든 공정성 지표를 동시에 만족할 수 없으며, 의료 진단처럼 미탐이 치명적인 경우 **Recall Difference (Equal Opportunity)** 나 **False Negative Rate 차이**를 최우선 공정성 지표로 삼아야 합니다.
6. **함정 6 — "Model Cards는 AWS가 자사 Bedrock 및 Rekognition 모델의 한계를 설명하기 위해 미리 작성해 제공하는 문서이다"**:
   - AWS 관리형 서비스에 대해 AWS가 제공하는 문서는 **AWS AI Service Cards** 이며, 고객의 커스텀 모델을 문서화하는 것은 **SageMaker Model Cards** 입니다.
7. **함정 7 — "Amazon A2I는 모든 추론 요청의 100%를 반드시 인간에게 전달해 승인받도록 강제한다"**:
   - **오답**입니다. A2I의 핵심 가치는 설정한 신뢰도 임계치(`Confidence < 0.85` 등)나 무작위 감사 샘플링 조건에 해당하는 **불확실한 건만 선별적으로 라우팅**해 정확도와 인건비의 균형을 맞추는 것입니다.
8. **함정 8 — "SHAP 설명 가능성에서 Global SHAP 값만 확인하면 개별 고객에게 '왜 당신의 대출이 거절되었는지' 설명할 수 있다"**:
   - Global SHAP은 전체 모델의 평균 피처 중요도입니다. 개별 고객 맞춤형 사유 고지(Right to Explanation)는 반드시 **Local SHAP** 값을 산출해야 합니다.
9. **함정 9 — "RAG 답변이 사내 약관의 숫자 조건('1년 이상' vs '1년 미만')을 반대로 말했을 때 Contextual Grounding 임계치만 높이면 100% 수학적으로 증명된다"**:
   - Contextual Grounding은 의미적 유사/수반 확률 점수이며, 규정 내 조건·수식의 **형식 논리적 모순 증명과 반례 제시**는 **Automated Reasoning Checks** 가 담당합니다.
10. **함정 10 — "Proxy Attribute(우편번호 등)로 인한 간접 편향은 데이터셋에서 성별/인종 컬럼만 삭제(Fairness Through Unawareness)하면 완전히 해결된다"**:
    - 우편번호·학교·소비 패턴 같은 대리 변수(Proxy Variable)가 민감 속성과 강하게 상관되어 있으므로, 단순 컬럼 삭제만으로는 편향이 사라지지 않습니다. **SageMaker Clarify** 로 보호 그룹별 사후 편향 지표(`DI`, `DPPL`)를 직접 측정해야 합니다.

### 14.3 Responsible AI 운영 감사 체크리스트 & 워터마크 탐지 검증 CLI

고위험 AI 시스템이 정기 감사(ISO/IEC 42001, EU AI Act)나 내부 모델 리스크 위원회(MRC) 심사를 통과하려면 다음 증적 산출물이 최신 상태로 유지되어야 합니다.

1. **데이터·모델 편향 증적**: SageMaker Clarify JSON/HTML 리포트 (`CI`, `DPL`, `DI`, `Recall Difference`) 및 **Local SHAP** 개별 설명 로그.
2. **투명성 문서화**: 자체 모델용 **SageMaker Model Card (PDF Export)** + 연동된 관리형 서비스용 **AWS AI Service Cards** 링크 패키지.
3. **인간 감독(HITL) 기록**: **Amazon A2I** Human Loop 완료 건수, 합의율(Inter-annotator Agreement), 저신뢰 구간 재검토 비율.
4. **생성물 출처 및 논리 검증**: **Nova Canvas/Reel 비가시성 워터마크** 검증 로그 및 **Automated Reasoning Checks** 정책 테스트 통과율.

```bash
# SageMaker Model Monitor 4종(DataQuality/ModelQuality/ModelBias/ModelExplainability) 스케줄 통합 상태 점검
aws sagemaker list-monitoring-schedules \
  --endpoint-name loan-approval-prod-endpoint \
  --query "MonitoringScheduleSummaries[*].{Name:MonitoringScheduleName,Type:MonitoringType,Status:MonitoringScheduleStatus}" \
  --output table
```
