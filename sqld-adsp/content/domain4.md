# Domain 4: ADsP 분석 기획, 통계 및 머신러닝 (30%)

> ADsP(데이터분석 준전문가) 1·2·3과목의 핵심 출제 영역입니다. CRISP-DM 분석 방법론, 표본 추출, 가설검정($\alpha, \beta$, p-value), 회귀/시계열, 비지도학습, 앙상블 머신러닝 및 혼동행렬 평가를 다룹니다.

![ADsP Analytics & ML](images/02_adsp_analytics_ml.svg)

---

## 1. 분석 방법론: KDD & CRISP-DM 6단계

- **CRISP-DM (Cross-Industry Standard Process for Data Mining)** 6단계 순환 구조:
  1. **업무 이해 (Business Understanding)**: 비즈니스 목적 파악, 프로젝트 계획 수립
  2. **데이터 이해 (Data Understanding)**: 초기 데이터 수집, EDA, 데이터 품질 확인
  3. **데이터 준비 (Data Preparation)**: 결측치/이상치 처리, 변수 선택, 파생변수 생성 (**전체 시간의 60~80% 소요**)
  4. **모델링 (Modeling)**: 알고리즘 선택(분류/회귀/군집), 하이퍼파라미터 튜닝
  5. **평가 (Evaluation)**: 모델 성능 평가뿐 아니라 **비즈니스 목표 달성 여부(ROI)** 최종 검토
  6. **전개 (Deployment)**: 실무 시스템 적용, 모니터링, 보고서 작성
- **과제 발굴 2대 접근법**: **하향식(Top-Down)**(문제 탐색→문제 정의→해결방안→타당성 검토, 정형화된 문제) vs **상향식(Bottom-Up)**(데이터 기반 인사이트 도출, 프로토타이핑 반복, 비지도학습 활용).

---

## 2. 기초 통계, 표본 추출 & 가설검정

### 표본 추출 방법 4가지

- **단순 무작위 추출**: 모든 원소에 동일한 확률 부여.
- **계통 추출 (Systematic)**: 정렬 후 $k$번째 간격으로 추출.
- **층화 추출 (Stratified)**: 이질적인 모집단을 동질적인 **층(Strata, 예: 성별/연령대)** 으로 나눈 뒤 각 층에서 비율대로 추출 (**집단 내 동질, 집단 간 이질**).
- **군집 추출 (Cluster)**: 지역·학교 등 **집단(Cluster) 자체를 무작위 선택**하여 전수/표본 조사 (**집단 내 이질, 집단 간 동질** — 층화 추출과 정반대!).

### 가설검정 오류표 & `p-value`

| 실제 \ 판정 | $H_0$ 채택 (유지) | $H_0$ 기각 ($H_1$ 채택) |
| :--- | :---: | :---: |
| **$H_0$ 가 참 (정상)** | 옳은 결정 ($1 - \alpha$, 신뢰수준) | **제1종 오류 ($\alpha$, 유의수준)** — 거짓 양성 |
| **$H_0$ 가 거짓 (이상)** | **제2종 오류 ($\beta$)** — 거짓 음성 | 옳은 결정 (**$1 - \beta$, 검정력 Power**) |

- **판정 규칙**: **`p-value < α` (유의수준, 보통 0.05) 이면 귀무가설($H_0$)을 기각**하고 대립가설($H_1$)을 채택합니다.
- **정규성 검정**: **Shapiro-Wilk 검정** (표본 50개 미만 적합), **Kolmogorov-Smirnov 검정** ($H_0$: 정규분포를 따른다 → `p > 0.05` 여야 정규성 만족!).

---

## 3. 회귀분석 · 시계열 · 비지도학습

- **선형 회귀 가정 (선형성·독립성·등분산성·정규성)**:
  - **다중공선성 (Multicollinearity)**: 독립변수 간 강한 상관관계 존재 시 발생 → **VIF(분산팽창지수) $\ge 10$** 이면 의심(변수 제거 또는 Ridge/PCA).
  - **더빈-왓슨 (Durbin-Watson) 통계량**: 잔차의 자기상관(독립성) 검정 — **`2` 에 가까우면 독립**, `0` 이면 양의 자기상관, `4` 이면 음의 자기상관.
  - **규제 회귀**: **Ridge (L2 규제)** 는 계수를 0에 가깝게 축소, **Lasso (L1 규제)** 는 불필요한 변수의 계수를 **정확히 `0` 으로 만들어 변수 선택 효과** 제공.
- **시계열 정상성 (Stationarity)**: 평균·분산·자기공분산이 시간에 따라 일정해야 함(차분으로 추세 제거). **ARIMA(p, d, q)** 에서 $p$=AR 차수, $d$=차분 횟수, $q$=MA 차수.
- **연관규칙 (장바구니 분석)**:
  - **지지도(Support)**: $P(A \cap B)$ / **신뢰도(Confidence)**: $P(B|A)$ / **향상도(Lift)**: $\frac{P(B|A)}{P(B)}$ (**Lift > 1** 이어야 양의 상관관계!).

---

## 4. 앙상블 머신러닝 & 분류 모델 평가 (혼동행렬)

### Bagging vs Boosting

| 구분 | **Bagging** (Bootstrap Aggregating) | **Boosting** |
| :--- | :--- | :--- |
| **대표 알고리즘** | **Random Forest** | **AdaBoost, GBM, XGBoost, LightGBM** |
| **학습 방식** | 복원추출(Bootstrap) 샘플로 **병렬** 독립 학습 후 투표/평균 | 이전 모델의 **오분류/잔차에 가중치**를 부여해 **순차(Sequential)** 학습 |
| **주요 개선 효과** | **분산(Variance) 감소** → 과적합(Overfitting) 방지 | **편향(Bias) 감소** → 높은 예측 정확도 (과적합 주의) |

### 혼동행렬(Confusion Matrix) 핵심 지표

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}, \quad \text{Precision(정밀도)} = \frac{TP}{TP + FP}, \quad \text{Recall(재현율/민감도)} = \frac{TP}{TP + FN}$$
$$\text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}, \quad \text{Specificity(특이도)} = \frac{TN}{TN + FP}$$

> **🎯 실전/시험 함정**: 사기 탐지(FDS)나 암 진단처럼 **실제 양성(환자/사기)을 놓치면(FN) 치명적인 불균형 데이터**에서는 Accuracy 착시를 배제하고 **재현율(Recall)** 을 최우선으로 보아야 합니다. 반면 스팸 메일 필터처럼 정상 메일을 스팸으로 잘못 분류(FP)하면 안 될 때는 **정밀도(Precision)** 가 중요합니다. 임계값 변화에 무관한 종합 성능 비교는 **ROC-AUC** 를 사용합니다.
