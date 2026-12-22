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
