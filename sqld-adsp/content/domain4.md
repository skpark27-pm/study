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


---

## 5. 실전 ADsP 데이터 분석 기획 · CRISP-DM · 빅데이터 거버넌스 심화

### 5.1 분석 방법론 3대 비교 (KDD · CRISP-DM · 빅데이터 분석 방법론)
| 방법론 | 핵심 단계 순서 | 시험 출제 포인트 |
| :--- | :--- | :--- |
| **KDD (Fayyad)** | 데이터 선택 → 전처리 → 변환 → **데이터 마이닝** → 해석/평가 | 초기 학술적 데이터 마이닝 프로세스 |
| **CRISP-DM** | **업무 이해 ↔ 데이터 이해 → 데이터 준비 ↔ 모델링 → 평가 → 전개(Deployment)** | 계층적 4레벨 구조, **반복적 피드백 루프(Iterative)** 가장 중요! |
| **빅데이터 분석 방법론** | 분석 기획 → 데이터 준비 → **데이터 분석** → 시스템 구현 → 평가 및 전개 | 한국데이터산업진흥원(Kdata) 표준 |

### 5.2 분석 과제 발굴: 하향식(Top-Down) vs 상향식(Bottom-Up)
- **하향식 접근법**: 문제가 명확히 정의된 상태에서 해법 탐색 (**문제 탐색 → 문제 정의 → 해결방안 탐색 → 타당성 검토**).
- **상향식 접근법**: 사물이 정의되지 않은 상태에서 데이터 자체에서 인사이트를 도출 (**비지도 학습**, 디자인 사고의 **발산(Divergence)** 단계와 결합하여 **프로토타이핑**으로 검증).


---

## 5. 실전 SQLD 계층형 질의 · PIVOT · 정규표현식 & ADsP R/Python 데이터 전처리

```sql
-- Oracle 계층형 질의(Hierarchical Query) 핵심 키워드 5종
SELECT
    LEVEL AS depth,
    LPAD(' ', (LEVEL - 1) * 2) || emp_name AS org_chart,
    CONNECT_BY_ROOT emp_name AS ceo_name,       -- 최상위 루트 행 값
    CONNECT_BY_ISLEAF AS is_leaf,               -- 말단 노드 여부 (1 or 0)
    SYS_CONNECT_BY_PATH(emp_name, ' > ') AS path
FROM employees
START WITH manager_id IS NULL                   -- 루트 조건
CONNECT BY PRIOR emp_id = manager_id            -- PRIOR 자식 = 부모 (순방향: Top-Down!)
ORDER SIBLINGS BY salary DESC;                  -- 계층 트리 구조를 깨지 않고 형제 노드만 정렬!
```

### ADsP 결측치(Missing Value) & 이상치(Outlier) 처리 4대 기법
- **결측치**: 단순 삭제(Listwise/Pairwise — 데이터 손실 주의), 평균/중앙값/최빈값 대체(이상치 많으면 **중앙값**), 회귀/KNN/MICE 다중 대치(Multiple Imputation).
- **이상치**: **ESD (평균 $\pm 3\sigma$)**, **IQR (사분위수 범위: $Q_1 - 1.5 \times IQR$ 미만 또는 $Q_3 + 1.5 \times IQR$ 초과)**, **군집/밀도 기반(DBSCAN 노이즈)**.

---

## 6. ADsP 1·2과목 핵심: 데이터의 이해, 분석 성숙도, 거버넌스 & 마스터 플랜

### 6.1 데이터 유형(정형·반정형·비정형) & 데이터베이스 활용(ERP·CRM·SCM·BI)

- **데이터 유형 3분류**:
  - **정형 데이터**: 고정된 스키마(행/열)에 저장되는 데이터(RDBMS 테이블, CSV, 스프레드시트).
  - **반정형 데이터**: 스키마(메타데이터) 정보를 데이터 자체 내에 포함하는 데이터(JSON, XML, HTML, YAML, 센서 로그).
  - **비정형 데이터**: 정해진 구조 없이 형태가 비규칙적인 데이터(영상, 음성, 이미지, 자연어 텍스트, PDF).
- **기업 내부 DB 시스템 4대 축**: **OLTP**(실시간 거래 처리) vs **OLAP**(다차원 의사결정 분석 — Roll-up/Drill-down/Slice/Dice/Pivot), **CRM**(고객 관계 관리), **SCM**(공급망 관리), **ERP**(전사적 자원 관리).

### 6.2 분석 조직 구조 3유형 & 분석 준비도 / 성숙도 모델

| 조직 구조 | 특징 | 장점 | 단점 |
| :--- | :--- | :--- | :--- |
| **집중형 (Centralized)** | 전사 분석 전담 부서(CoE)가 모든 현업 과제를 수행 | 전사 표준화·전문성 축적, 중복 투자 방지 | 현업 부서와의 소통 지연 및 우선순위 갈등 |
| **기능형 (Decentralized / Functional)** | 각 현업 부서(마케팅·재무) 내부에 분석가 배치 | 현업 도메인 이해도·대응 속도 최상 | 부서 간 데이터 사일로(Silo), 핵심 분석 역량 분산 |
| **분산형 / 혼합형 (Federated)** | 중앙 CoE 조직 + 현업 부서 파견 분석가의 하이브리드 | 표준 거버넌스와 현업 민첩성의 균형 (**대기업 권장**) | 이중 보고 체계에 따른 조율 필요 |

- **분석 성숙도 4단계 (CMMI 기반)**: **도입** → **활용** → **확산** → **최적화** (비즈니스·조직/역량·IT 인프라 3개 영역 평가).
- **분석 준비도(Readiness) vs 성숙도(Maturity) 사분면**: 준비도↑/성숙도↑ → **확산형** / 준비도↓/성숙도↓ → **정착형(준비형)** / 준비도↑/성숙도↓ → **도입형** / 준비도↓/성숙도↑ → **준비형**.

---

## 7. 기초 통계 심화: 확률분포 · 중심극한정리 · 비모수 검정 · 분산분석(ANOVA)

### 7.1 이산형/연속형 확률분포 & 중심극한정리(CLT)

1. **이산형 확률분포**:
   - **베르누이 / 이항분포 $B(n, p)$**: $n$번 독립 시행 중 성공 횟수(평균 $np$, 분산 $np(1-p)$).
   - **포아송 분포 $\text{Poisson}(\lambda)$**: 단위 시간/공간 내 희귀 사건 발생 횟수(콜센터 1시간당 인입 건수 — 평균 = 분산 = $\lambda$).
   - **기하 / 초기하 분포**: 첫 성공까지의 시행 횟수(기하) vs 비복원 추출 성공 횟수(초기하).
2. **연속형 확률분포**:
   - **정규분포 $N(\mu, \sigma^2)$ & 표준정규분포 $N(0, 1)$**: $Z = \frac{X - \mu}{\sigma}$ ($68\% \text{ in } \pm 1\sigma$, $95\% \text{ in } \pm 1.96\sigma$, $99\% \text{ in } \pm 2.58\sigma$).
   - **$t$-분포**: 모분산($\sigma^2$)을 모를 때 표본이 작으면($n < 30$) 사용, 자유도가 커질수록 표준정규분포에 수렴.
   - **$\chi^2$ (카이제곱) 분포**: 분산 추론, 적합도·독립성·동질성 검정(범주형).
   - **$F$-분포**: 두 집단 분산비 비교 및 **분산분석(ANOVA)** (오른쪽 꼬리가 긴 비대칭 분포).
3. **중심극한정리 (Central Limit Theorem)**: 모집단 분포가 무엇이든 표본 크기 $n$이 충분히 크면($n \ge 30$), 표본평균 $\bar{X}$ 의 분포는 평균 $\mu$, 분산 $\frac{\sigma^2}{n}$ 인 **정규분포에 근사**합니다!

### 7.2 통계 검정 방법 선택 의사결정 매트릭스 (모수 vs 비모수)

| 분석 목적 | 모수 검정 (정규성 만족) | 비모수 검정 (정규성 위배 / 순위 척도) |
| :--- | :--- | :--- |
| **단일 집단 평균 vs 기준값** | One-sample $t$-test | 부호 검정 / Wilcoxon Signed-Rank Test |
| **대응 표본 (전/후 비교)** | Paired $t$-test | **Wilcoxon Signed-Rank Test** |
| **독립 두 집단 평균 비교** | Independent 2-sample $t$-test *(등분산 확인: Levene/F검정)* | **Mann-Whitney U Test (Wilcoxon Rank-Sum)** |
| **3개 이상 집단 평균 비교** | **One-way ANOVA** *(사후: Tukey, Scheffe, Duncan)* | **Kruskal-Wallis Test** |
| **두 연속형 변수 선형 상관** | **Pearson 상관계수** ($-1 \le r \le 1$) | **Spearman 순위상관계수** / Kendall's Tau |

---

## 8. 머신러닝 고급: 회귀 변수선택 · 로지스틱 · 의사결정나무 · 군집화 · MDS

### 8.1 다중회귀 변수 선택법 & 모형 평가 지표

- **변수 선택 3가지**: **전진 선택법**(변수 0개에서 유의한 것 추가), **후진 제거법**(전체 변수에서 불필요한 것 제거), **단계적 선택법(Stepwise)**(추가와 제거를 매 단계 반복, 실무/시험 최빈출).
- **모형 비교 기준**: **AIC / BIC** 는 작을수록 우수(변수가 많아질수록 벌점을 주어 과적합 방지; BIC가 AIC보다 변수 수 페널티가 큼). **수정된 결정계수($R^2_{adj}$)** 는 불필요한 변수를 넣어도 무조건 커지는 $R^2$ 의 단점을 보완합니다.
- **회귀 모델 오차 지표**: $\text{MAE} = \frac{1}{n}\sum|y_i - \hat{y}_i|$, $\text{RMSE} = \sqrt{\frac{1}{n}\sum(y_i - \hat{y}_i)^2}$ (이상치에 더 민감!), $\text{MAPE}$.

### 8.2 로지스틱 회귀(Odds Ratio) · 의사결정나무 · SVM · 인공신경망

- **로지스틱 회귀**: 종속변수가 범주형(0/1)일 때 오즈(Odds $= \frac{p}{1-p}$)에 자연로그를 취한 **로짓 변환 $\ln\left(\frac{p}{1-p}\right) = \beta_0 + \beta_1 x$** 를 선형 결합으로 모델링합니다. **오즈비(Odds Ratio) $= e^{\beta_1}$** 는 $x$ 가 1단위 증가할 때 성공 확률 오즈가 몇 배 변하는지를 뜻합니다.
- **의사결정나무 불순도 지수 (분류 vs 회귀)**:
  - **CART**: 분류 시 **Gini 지수**($1 - \sum p_i^2$, 작을수록 순수), 회귀 시 분산 감소량.
  - **C4.5 / ID3**: **엔트로피($-\sum p_i \log_2 p_i$) 및 정보 이득(Information Gain)** 최대화.
  - **CHAID**: 카이제곱 통계량 기반 분지(이산형 타겟) 또는 $F$-검정(연속형).
  - **과적합 방지**: **가지치기(Pruning)** (Pre-pruning 최대 깊이 제한 / Post-pruning 비용-복잡도 가지치기).
- **SVM (Support Vector Machine)**: 두 클래스 사이의 **마진(Margin)을 최대화**하는 초평면 탐색. 비선형 데이터는 **커널 트릭(RBF, Polynomial)** 으로 고차원 사상하여 분리, 허용 오차 제어는 `C` 파라미터.

### 8.3 다차원 척도법(MDS) & 군집 평가 지표

- **MDS (Multidimensional Scaling)**: 객체 간 유사성/비유사성(거리 행렬)을 2차원/3차원 공간에 점으로 시각화하여 숨겨진 구조를 파악. 적합도 지표는 **Stress 값** 이며 **`0.05` 이하(매우 좋음), `0.15` 이상(부적합)** 으로 작을수록 우수합니다!
- **군집 평가 지표**: **실루엣 계수(Silhouette Coefficient)** 는 `-1` ~ `+1` 사이이며 `1` 에 가까울수록 군집 내 응집도(a)는 높고 타 군집과의 분리도(b)가 큼(보통 `0.5` 이상이면 타당).

---

## 9. ADsP 실전 R & Python 분석 Lab (검정 · 회귀 · 분류 · 군집)

```r
# [R 실전 시험 코드 판독] ADsP에서 R 출력 결과(summary, ANOVA, 시계열) 해석 문항 빈출!
# 1. 다중선형회귀 및 VIF(다중공선성) / 단계적 변수선택
model <- lm(y ~ x1 + x2 + x3, data = df)
summary(model)                     # Estimate(회귀계수), Pr(>|t|)(p-value < 0.05 유의!), Adjusted R-squared
step_model <- step(model, direction = "both") # AIC 최소화 기반 Stepwise 변수 선택

# 2. 카이제곱 독립성 검정 & 일원분산분석(ANOVA) + 사후검정
chisq.test(table(df$gender, df$purchased))    # p < 0.05 이면 두 변수는 독립이 아님(연관 있음!)
aov_res <- aov(score ~ group, data = df)
summary(aov_res)                              # F value, Pr(>F) < 0.05 이면 최소 한 집단 평균 다름
TukeyHSD(aov_res)                             # 어떤 집단 쌍이 다른지 사후검정
```

```python
# [Python scikit-learn 실전 파이프라인] 데이터 누수(Data Leakage) 없는 K-Fold 교차검증 표준
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier

pipe = Pipeline([
    ("scaler", StandardScaler()),            # 반드시 각 Fold 내부에서만 fit_transform!
    ("clf", GradientBoostingClassifier(n_estimators=200, learning_rate=0.05, random_state=42)),
])
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X, y, cv=cv, scoring="roc_auc")
print(f"5-Fold Mean ROC-AUC: {scores.mean():.4f} (+/- {scores.std():.4f})")
```

> **🎯 실전/시험 함정**: ADsP 시험에서 R `summary(lm(...))` 결과표를 주고 ① 유의한 독립변수 개수 찾기(`Pr(>|t|) < 0.05` 인 행 세기, **단 `(Intercept)` 절편 행은 제외!**), ② 모형 전체 유의성 판단(`F-statistic` 의 `p-value < 0.05`), ③ 결정계수(`Multiple R-squared` vs `Adjusted R-squared`) 해석을 묻는 문항이 매우 자주 출제됩니다. 반드시 `(Intercept)` 를 독립변수 개수에서 제외하세요!

---

## 10. ADsP 데이터 전처리(척도·표준화·정규화) & R 기초 문법 완전 정복

### 10.1 데이터의 4가지 척도(Scale)와 허용 연산 (ADsP 단골 1순위)

| 척도 구분 | 특징 (크기·간격·절대0점) | 예시 | 가능한 통계량 / 그래프 |
| :--- | :--- | :--- | :--- |
| **명목척도 (Nominal)** | 단순 범주 구분 (서열 없음) | 성별, 혈액형, 우편번호, 등번호 | 빈도, 최빈값(Mode), 카이제곱($\chi^2$) |
| **서열척도 (Ordinal)** | 순서·대소 비교 가능 (**간격 불균등**) | 학점(A/B/C), 만족도(5점 척도), 등수 | 중앙값(Median), 사분위수, Spearman |
| **구간/등간척도 (Interval)** | 간격 동일 (덧셈·뺄셈 가능, **절대 0점 없음 → 곱셈/비율 불가!**) | 섭씨온도($20^\circ\text{C}$가 $10^\circ\text{C}$의 2배 아님), IQ, 연도 | 평균, 표준편차, $t$-검정, 피어슨 상관 |
| **비율척도 (Ratio)** | **절대 0점 존재** (사칙연산 및 비율 배수 모두 가능) | 키, 몸무게, 매출액, 나이, 절대온도(K) | 기하평균, 변동계수(CV), 모든 통계 기법 |

### 10.2 변수 변환: 표준화(Standardization) vs 정규화(Min-Max Scaling) vs 로그 변환

- **Z-score 표준화 ($z = \frac{x - \mu}{\sigma}$)**: 평균 0, 표준편차 1로 변환 — **PCA, K-Means, SVM, 로지스틱 회귀** 전처리 필수(이상치 영향을 덜 받음).
- **Min-Max 정규화 ($x' = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$)**: 모든 값을 `[0, 1]` 범위로 압축 — 이미지 픽셀이나 신경망 입력에 적합하나 **극단적 이상치(Outlier) 1개에 전체 구간이 찌그러지는 단점** 있음.
- **로그 변환 ($\ln(x)$) / Box-Cox 변환**: 한쪽으로 심하게 치우친(Right-skewed) 소득·매출 분포를 정규분포에 가깝게 펴주고 등분산성을 확보할 때 사용.

### 10.3 R 데이터 구조 5종 및 `apply` 계열 함수 판별표

| R 객체 | 차원 | 데이터 타입 허용 | 시험 핵심 특징 |
| :--- | :---: | :---: | :--- |
| **Vector** | 1차원 | **단일 타입만** | `c(1, 'a')` 실행 시 숫자가 문자로 자동 형변환(`"1"`, `"a"`)! |
| **Matrix** | 2차원 | **단일 타입만** | `matrix(1:6, nrow=2, byrow=TRUE)` (기본값 `byrow=FALSE` 는 열 우선 채움!) |
| **Array** | $N$차원 | **단일 타입만** | 3차원 이상의 다차원 행렬 |
| **Data Frame** | 2차원 | **열별 서로 다른 타입 허용** | 테이블 형태 분석 기본 객체 (`str()`, `summary()`, `subset()`) |
| **List** | 다중/중첩 | **모든 객체 혼합 허용** | 벡터·행렬·데이터프레임까지 원소로 담는 해시/딕셔너리형 구조 |

- **`apply` 계열 4총사**: `apply(X, margin, fun)`(행렬의 행 `1`/열 `2` 적용) · `lapply(X, fun)`(결과를 **List** 로 반환) · `sapply(X, fun)`(가능하면 **Vector/Matrix** 로 단순화 반환) · `tapply(X, index, fun)`(그룹별 집계).

---

## 11. 딥러닝 · 텍스트 마이닝 · Apriori & ADsP 실전 계산 문제 마스터

### 11.1 혼동행렬 · 연관규칙 · 시계열 직접 계산 기출 연습

1. **혼동행렬 계산**: `TP=40, FN=10, FP=20, TN=130` 일 때:
   - $\text{Accuracy} = \frac{40+130}{200} = 0.85$ (85%)
   - $\text{Precision} = \frac{40}{40+20} = 0.667$ / $\text{Recall} = \frac{40}{40+10} = 0.80$
   - $\text{F1-Score} = 2 \times \frac{0.667 \times 0.80}{0.667 + 0.80} \approx 0.727$
   - $\text{Error Rate} = 1 - \text{Accuracy} = 0.15$
2. **연관규칙 계산**: 전체 영수증 100건 중 빵 포함 40건, 우유 포함 50건, 빵+우유 동시 포함 30건일 때 규칙 `{빵} -> {우유}` 의 지표는?
   - **지지도(Support)** $= \frac{30}{100} = 0.30$
   - **신뢰도(Confidence)** $= \frac{P(\text{빵}\cap\text{우유})}{P(\text{빵})} = \frac{0.30}{0.40} = 0.75$
   - **향상도(Lift)** $= \frac{\text{Confidence}}{P(\text{우유})} = \frac{0.75}{0.50} = \mathbf{1.5} > 1$ (강한 양의 연관성!)
3. **딥러닝 역전파 & 과적합 규제**:
   - **역전파(Backpropagation)**: 손실함수 오차를 출력층에서 입력층 방향으로 연쇄 법칙(Chain Rule)으로 전파해 가중치 경사하강법(SGD, Adam) 업데이트.
   - **과적합 방지 4대 기법**: **Dropout**(학습 시 무작위 뉴런 비활성화), **Early Stopping**(검증 오차 상승 시 학습 조기 종료), **L1/L2 Weight Decay**, **Data Augmentation / Batch Normalization**.
   - **텍스트 마이닝 TF-IDF**: 특정 문서 내 단어 빈도(**TF**)가 높고 전체 문서 집합에서 흔히 등장하지 않는 희귀 단어(**IDF** 높음)일수록 가중치가 커져 핵심 키워드를 잘 포착합니다(`불용어(Stopwords)` 는 제거 대상!).
4. **빅데이터 윤리 & 개인정보 비식별 조치 5대 기법**: **가명처리**(홍길동 → 임꺽정), **총계처리**(합계/평균만 공개), **데이터 삭제**(주민번호 뒷자리/식별자 제거), **데이터 범주화**(34세 → 30대), **데이터 마스킹**(`010-****-1234`). (참고: **K-익명성**은 동일 조합 레코드가 최소 $k$개 이상 존재하게 하여 식별 위험 방지!)
5. **신뢰구간(Confidence Interval) & 표본크기 해석**: 95% 신뢰구간 $(\bar{X} - 1.96\frac{\sigma}{\sqrt{n}}, \; \bar{X} + 1.96\frac{\sigma}{\sqrt{n}})$ 에서 **신뢰수준이 높아질수록(95% → 99%) 구간 폭은 넓어지고**, **표본 크기 $n$ 이 커질수록 구간 폭은 좁아집니다(정밀도 증가)**. 단, "95% 신뢰구간에 모평균 $\mu$ 가 포함될 확률이 95%다"라고 해석하는 것은 엄밀히 오답이며, 정확한 빈도주의 해석은 **"동일 방법으로 표본을 100번 추출해 100개의 신뢰구간을 만들면 그중 약 95개가 실제 모평균을 포함한다"** 입니다!
6. **군집 분석 거리 측도 4종**: 연속형 변수의 **유클리드 거리**(직선 거리, 스케일 민감), **맨해튼 거리**(격자 이동 거리 $|\Delta x|+|\Delta y|$), **마할라노비스 거리**(변수 간 **상관관계와 분산 공분산 행렬**을 반영한 통계적 거리 — 다변량 이상치 탐지 최적!), 범주형/이진 변수의 **자카드(Jaccard) 유사도** 및 **코사인(Cosine) 유사도**(문서 벡터 방향 비교).
