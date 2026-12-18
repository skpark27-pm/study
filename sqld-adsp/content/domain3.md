# Domain 3: 윈도우 함수, 그룹함수 및 계층형 질의 (20%)

> SQLD 2과목 후반부의 고난도 킬러 문항이 집중되는 영역입니다. 윈도우 함수의 `ROWS` vs `RANGE` 프레임 차이, `ROLLUP/CUBE/GROUPING SETS`, 계층형 질의(`CONNECT BY`), 그리고 Top-N 쿼리를 다룹니다.

---

## 1. 윈도우 함수 (Window Functions) & 순위 함수 3종

윈도우 함수는 `GROUP BY` 와 달리 행 수를 줄이지 않고 각 행마다 집계·순위·행 간 비교 값을 계산합니다.

$$\text{함수명(인자) OVER ( [PARTITION BY 컬럼] [ORDER BY 컬럼] [ROWS | RANGE 프레임] )}$$

### 동점 데이터 `(100, 100, 90, 80)` 기준 순위 함수 비교

| 함수 | 결과 (`100, 100, 90, 80`) | 특징 |
| :--- | :---: | :--- |
| **`RANK()`** | **`1, 1, 3, 4`** | 동일 값에 같은 순위, 다음 순위는 건너뜀 (2등 없음) |
| **`DENSE_RANK()`** | **`1, 1, 2, 3`** | 동일 값에 같은 순위, 다음 순위를 건너뛰지 않음 (연속 순위) |
| **`ROW_NUMBER()`** | **`1, 2, 3, 4`** | 동일 값이라도 무조건 고유한 연속 번호 부여 |

### `ROWS` vs `RANGE` 프레임 (시험 최고 난도!)

`ORDER BY` 가 지정되었을 때 **윈도우 프레임 기본값은 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`** 입니다! 동점(Tie)이 있을 때 `ROWS` 와 `RANGE` 의 결과가 완전히 달라집니다.

```sql
-- 점수 데이터: (A: 100), (B: 100), (C: 90)
SELECT name, score,
  SUM(score) OVER (ORDER BY score DESC ROWS  BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS rows_sum,
  SUM(score) OVER (ORDER BY score DESC RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS range_sum
FROM scores;
-- 결과:
-- A (100): rows_sum = 100, range_sum = 200  (RANGE는 동점인 B의 100까지 논리적 묶음으로 합산!)
-- B (100): rows_sum = 200, range_sum = 200
-- C ( 90): rows_sum = 290, range_sum = 290
```

> **🎯 실전/시험 함정**: `SUM(sal) OVER (ORDER BY sal)` 처럼 프레임을 생략하면 `ROWS` 가 아니라 **`RANGE`** 가 기본 적용됩니다. 따라서 동점자가 있는 행에서 누적 합계가 예상보다 크게 나올 수 있다는 점을 반드시 기억하세요.

- **행 간 이동 & 비율 함수**: `LAG(col, n, default)`(이전 행), `LEAD(col, n, default)`(다음 행), `FIRST_VALUE`, `LAST_VALUE` (주의: `LAST_VALUE` 는 기본 프레임이 `CURRENT ROW` 까지이므로 전체 마지막 값을 보려면 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` 지정 필수!), `RATIO_TO_REPORT(col)`(Oracle 전체 대비 비율).

---

## 2. 그룹 함수: `ROLLUP` · `CUBE` · `GROUPING SETS`

| 그룹 함수 | 생성되는 소계 조합 (`A, B` 2개 컬럼 기준) | 총 조합 수 ($N$개 컬럼) | 인수 순서 민감성 |
| :--- | :--- | :---: | :---: |
| **`ROLLUP(A, B)`** | `(A, B)`, **`(A)`**, `()` | $N + 1$ 개 | **순서 중요!** (`ROLLUP(B, A)` 는 `(B)` 소계 생성) |
| **`CUBE(A, B)`** | `(A, B)`, `(A)`, `(B)`, `()` | **$2^N$ 개** (모든 부분집합) | 순서 무관 |
| **`GROUPING SETS(A, B)`** | `(A)`, `(B)` *(원하는 그룹만 명시)* | 지정한 개수 | 순서 무관 |

- **`GROUPING(col)` 함수**: 소계/총계로 인해 해당 컬럼이 `NULL` 로 표시된 경우 **`1`** 을 반환하고, 일반 데이터 행이면 **`0`** 을 반환합니다(원래 데이터 자체가 `NULL` 인 경우와 소계 `NULL` 을 구분할 때 필수!).
- **괄호 결합**: `ROLLUP(A, (B, C))` 처럼 `(B, C)` 를 괄호로 묶으면 하나의 단위로 취급되어 `(A, B, C)`, `(A)`, `()` **3가지**만 생성됩니다.

---

## 3. 계층형 질의 (`CONNECT BY`) & Top-N 쿼리

### Oracle 계층형 질의 핵심 키워드

```sql
-- 조직도 순방향 전개 (사장 -> 팀원)
SELECT LEVEL, LPAD(' ', (LEVEL-1)*2) || emp_name AS tree, emp_id, mgr_id,
       CONNECT_BY_ROOT emp_name AS root_ceo,
       CONNECT_BY_ISLEAF AS is_leaf
FROM emp
START WITH mgr_id IS NULL          -- 루트 노드 지정
CONNECT BY PRIOR emp_id = mgr_id    -- 부모(PRIOR emp_id) -> 자식(mgr_id) 순방향
ORDER SIBLINGS BY emp_name;         -- 동일 레벨(형제) 간에만 정렬 유지
```

> **🎯 실전/시험 함정**: **`PRIOR` 키워드의 위치**가 전개 방향을 결정합니다!
> - `CONNECT BY PRIOR 자식컬럼(PK) = 부모컬럼(FK)` → `PRIOR emp_id = mgr_id` : **순방향(Top-Down)**
> - `CONNECT BY PRIOR 부모컬럼(FK) = 자식컬럼(PK)` → `PRIOR mgr_id = emp_id` : **역방향(Bottom-Up)**

### Top-N 쿼리: `ROWNUM` 함정 vs `FETCH FIRST` / `ROW_NUMBER()`

Oracle에서 `WHERE ROWNUM <= 5 ORDER BY sal DESC` 를 쓰면 **`ORDER BY` 보다 `WHERE ROWNUM` 이 먼저 실행**되어 정렬 전 임의의 5건을 먼저 뽑은 뒤 정렬하는 오답이 됩니다! 반드시 인라인 뷰로 정렬을 먼저 수행하거나, ANSI 표준 `ORDER BY sal DESC FETCH FIRST 5 ROWS ONLY` (또는 `WITH TIES`)를 사용해야 합니다.


---

## 5. 실전 SQLD · ADsP 오답 함정 총정리 (시험 직전 필수 암기 10선)

| # | 혼동 개념 | 시험에서 무조건 나오는 정답/함정 포인트 |
| :---: | :--- | :--- |
| **1** | **NULL 연산 & 집계 함수** | `NULL + 100 = NULL`, `NULL = NULL`은 `UNKNOWN(거짓)`. 단, `SUM/AVG/COUNT(컬럼)` 은 **NULL 제외**하고 계산, `COUNT(*)`만 NULL 행 포함! |
| **2** | **SQL 논리 실행 순서** | `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY` (따라서 `WHERE`에서 `SELECT` 별칭 사용 불가, `ORDER BY`에서는 가능!) |
| **3** | **DELETE vs TRUNCATE vs DROP** | `DELETE`: DML(로그 기록, `WHERE` 가능, **ROLLBACK 가능**) / `TRUNCATE`: DDL(구조 유지·전체 행 삭제, **ROLLBACK 불가**) / `DROP`: DDL(테이블 자체 삭제) |
| **4** | **제1·2·3정규형(1NF·2NF·3NF)** | 1NF: 원자값(반복 속성 제거) → 2NF: **부분 함수 종속 제거**(복합키 일부에만 종속 분리) → 3NF: **이행 함수 종속 제거**($A \to B \to C$ 분리) → BCNF: 모든 결정자가 후보키 |
| **5** | **식별 관계 vs 비식별 관계** | 식별(실선): 부모 PK가 자식 **PK**에 포함 / 비식별(점선): 부모 PK가 자식의 **일반 FK**로 편입 |
| **6** | **계층형 쿼리 (`CONNECT BY`)** | `START WITH`(루트 조건), `CONNECT BY PRIOR 자식 = 부모`(순방향: 루트→리프), `ORDER SIBLINGS BY`(계층 유지 정렬) |
| **7** | **유의확률 ($p$-value) 해석** | **$p$-value < 유의수준 $\alpha$ (0.05)** 이면 **귀무가설($H_0$) 기각**, 대립가설($H_1$) 채택! (제1종 오류 $\alpha$: 참인 $H_0$ 기각) |
| **8** | **다중회귀 & 다중공선성** | 독립변수 간 상관관계가 높으면 분산팽창요인(**VIF > 10**) 발생 → 변수 제거, **Ridge(L2) / Lasso(L1)** 정규화, 또는 **PCA** 적용 |
| **9** | **군집 분석 (K-Means vs DBSCAN)** | `K-Means`: 구형 군집, $K$ 사전 지정, 이상치 민감 / `DBSCAN`: 밀도 기반, $K$ 불필요, 비선형 군집 & **노이즈(이상치) 자동 분리** |
| **10** | **연관규칙 3대 지표** | **지지도(Support)**: $P(A \cap B)$ / **신뢰도(Confidence)**: $P(B|A)$ / **향상도(Lift)**: $P(B|A)/P(B)$ (**Lift > 1** 이면 양의 상관!) |
