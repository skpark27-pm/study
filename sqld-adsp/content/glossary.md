# 📖 SQLD & ADsP 대백과 용어사전

### BCNF (Boyce-Codd Normal Form)
제3정규형(3NF)을 만족하면서 테이블 내 모든 결정자(Determinant)가 후보키(Candidate Key)가 되도록 분해하는 강화된 정규형입니다.

### `NOT IN` + NULL 함정
SQL의 3치 논리상 `x NOT IN (1, NULL)`은 `x != 1 AND x != NULL(UNKNOWN)`이 되어 모든 행이 탈락(0건)하므로 `NOT EXISTS`가 안전합니다.

### `ROWS` vs `RANGE` (Window Frame)
윈도우 함수에서 `ROWS`는 물리적 행 개수를 기준으로 프레임을 지정하고, `RANGE`는 `ORDER BY` 컬럼의 논리적 값 범위(동일 값 묶음)를 기준으로 합니다.

### 제1종 오류($\alpha$) vs 제2종 오류($\beta$)
제1종 오류는 참인 귀무가설을 기각하는 오류(유의수준 $\alpha$), 제2종 오류는 거짓인 귀무가설을 채택하는 오류($1-\beta$ = 검정력)입니다.

### Bagging vs Boosting
Bagging(Random Forest)은 복원추출 병렬 학습으로 분산(Variance)을 줄이고, Boosting(XGBoost/LightGBM)은 오분류 가중 순차 학습으로 편향(Bias)을 줄입니다.
