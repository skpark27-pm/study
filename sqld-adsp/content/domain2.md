# Domain 2: SQL 기본, 조인 및 서브쿼리 (30%)

> SQLD 2과목의 전반부 핵심으로, SQL 논리적 실행 순서, `JOIN` 과 `OUTER JOIN` 필터링 위치 함정, `NOT IN` + `NULL` 함정, 집합 연산자, DML/DDL/TCL 트랜잭션 제어를 다룹니다.

---

## 1. SQL 논리적 실행 순서 (Logical Query Processing)

SQL은 작성 순서(`SELECT` 가 맨 위)와 실제 DBMS 엔진의 **논리적 실행 순서**가 다릅니다. 이 순서를 모르면 `WHERE` 와 `HAVING`, `ORDER BY` 별칭(Alias) 문제를 반드시 틀립니다.

$$\text{FROM} \;\rightarrow\; \text{JOIN / ON} \;\rightarrow\; \text{WHERE} \;\rightarrow\; \text{GROUP BY} \;\rightarrow\; \text{HAVING} \;\rightarrow\; \text{SELECT} \;\rightarrow\; \text{DISTINCT} \;\rightarrow\; \text{ORDER BY}$$

- **`WHERE` vs `HAVING`**: `WHERE` 는 그룹화 전 개별 행을 필터링(집계 함수 사용 불가)하고, `HAVING` 은 `GROUP BY` 후 그룹을 필터링(집계 함수 사용 가능)합니다.
- **Alias(별칭) 사용**: `SELECT` 에서 정의한 컬럼 별칭은 **`ORDER BY` 에서만 사용 가능**하며 `WHERE`, `GROUP BY`, `HAVING` 에서는 사용할 수 없습니다(단, Oracle 기준; 일부 DB 예외 제외).

---

## 2. `OUTER JOIN` 의 `ON` vs `WHERE` 함정 (최고 빈출!)

`LEFT OUTER JOIN` 에서 우측 테이블(`B`)에 대한 필터 조건을 **`ON` 절에 쓰느냐 `WHERE` 절에 쓰느냐**에 따라 결과가 완전히 달라집니다.

```sql
-- [Case 1] ON 절에 필터: 조인 조건 자체에 포함 -> 매칭 안 되어도 왼쪽(A) 행은 NULL로 살아남음!
SELECT A.dept_id, A.dept_name, B.emp_name
FROM dept A
LEFT OUTER JOIN emp B
  ON A.dept_id = B.dept_id
 AND B.salary >= 5000;

-- [Case 2] WHERE 절에 필터: LEFT JOIN 후 B.salary가 NULL인 미매칭 행까지 전부 탈락 -> 사실상 INNER JOIN화!
SELECT A.dept_id, A.dept_name, B.emp_name
FROM dept A
LEFT OUTER JOIN emp B
  ON A.dept_id = B.dept_id
WHERE B.salary >= 5000;
```

> **🎯 실전/시험 함정**: `LEFT OUTER JOIN` 을 작성해 놓고 `WHERE` 절에 우측 테이블 컬럼 조건(`WHERE B.col = 'X'`)을 주면 `B.col` 이 `NULL` 인 행이 `UNKNOWN` 처리되어 제거되므로 **결국 `INNER JOIN` 과 동일한 결과**가 나옵니다!

---

## 3. 서브쿼리 & `NOT IN` + `NULL` 함정

| 서브쿼리 유형 | 반환 형태 | 사용 가능 연산자 및 주의사항 |
| :--- | :--- | :--- |
| **스칼라 서브쿼리** | **1행 1컬럼** (단일값) | `SELECT` 절, `WHERE` 비교 연산자(`=`, `>`)에 사용. 2행 이상 반환 시 에러! |
| **인라인 뷰 (Inline View)** | 다중 행/열 (가상 테이블) | `FROM` 절에 위치. 동적 조인이나 Top-N 필터링(`ROWNUM`)에 필수 |
| **중첩 서브쿼리** | 단일/다중 행 | `WHERE` / `HAVING` 절. 다중 행 시 `IN`, `ANY`, `ALL`, `EXISTS` 사용 |

### `NOT IN` vs `NOT EXISTS` (치명적 NULL 함정)

```sql
-- 만약 emp 테이블의 mgr_id 중 NULL이 단 1건이라도 존재한다면?
-- x NOT IN (10, 20, NULL)  ==>  x != 10 AND x != 20 AND x != NULL(UNKNOWN)  ==>  결과 0건!!
SELECT emp_name FROM emp
WHERE emp_id NOT IN (SELECT mgr_id FROM emp);

-- 안전한 대안 1: 서브쿼리에서 NULL 명시적 제거
SELECT emp_name FROM emp
WHERE emp_id NOT IN (SELECT mgr_id FROM emp WHERE mgr_id IS NOT NULL);

-- 안전한 대안 2: NOT EXISTS 사용 (NULL과 무관하게 항상 정확히 동작)
SELECT e.emp_name FROM emp e
WHERE NOT EXISTS (SELECT 1 FROM emp m WHERE m.mgr_id = e.emp_id);
```

---

## 4. 집합 연산자, DML/DDL/TCL 및 주요 함수

### 집합 연산자 4종 비교

- **`UNION`**: 합집합 + **중복 제거 + 내부 정렬(Sort)** 발생 (성능 저하 가능).
- **`UNION ALL`**: 합집합 + **중복 허용 + 정렬 안 함** (가장 빠름).
- **`INTERSECT`**: 교집합 (중복 제거).
- **`MINUS` (Oracle) / `EXCEPT` (ANSI/PostgreSQL)**: 차집합 (중복 제거).
- *주의*: 모든 집합 연산자는 컬럼 개수와 데이터 타입이 일치해야 하며, `ORDER BY` 는 맨 마지막 쿼리에만 1번 작성합니다.

### `DELETE` vs `TRUNCATE` vs `DROP`

| 구분 | 명령어 분류 | 삭제 범위 | 롤백(ROLLBACK) | 실행 속도 / 로그 |
| :--- | :---: | :--- | :---: | :--- |
| **`DELETE`** | **DML** | `WHERE` 조건에 맞는 행만 삭제 (전체 가능) | **가능** | 느림 (행 단위 Undo/Redo 로그 기록) |
| **`TRUNCATE`** | **DDL** | 테이블 **전체 행** 삭제 (구조·인덱스 유지) | **불가** (Auto Commit) | 매우 빠름 (스토리지 익스텐트 초기화) |
| **`DROP`** | **DDL** | 테이블 데이터 + **구조·정의·제약조건 전체 삭제** | **불가** (Auto Commit) | 즉시 삭제 |

- **Oracle DDL과 트랜잭션 주의**: Oracle에서는 `CREATE`, `ALTER`, `DROP`, `TRUNCATE` 같은 DDL을 실행하면 **그 직전까지 수행했던 미커밋 DML(`INSERT/UPDATE/DELETE`)도 자동으로 `COMMIT`** 되어 롤백할 수 없게 됩니다! (SQL Server/PostgreSQL은 트랜잭션 내 DDL 롤백 가능).


---

## 5. 실전 SQLD · ADsP 핸즈온 Lab: 윈도우 함수 · 계층형 쿼리 · 통계 검정

```sql
-- 1. SQLD 최고 빈출: PARTITION BY + ORDER BY + ROWS/RANGE 프레임 차이!
SELECT
    dept_id,
    emp_name,
    salary,
    RANK()       OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk,        -- 1, 2, 2, 4
    DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS dense_rnk,  -- 1, 2, 2, 3
    ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS row_num,    -- 1, 2, 3, 4
    -- 누적 합계: ORDER BY만 쓰면 기본값이 RANGE UNBOUNDED PRECEDING (동점자 합산!)
    SUM(salary)  OVER (PARTITION BY dept_id ORDER BY salary DESC
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_sum
FROM employees;

-- 2. ROLLUP vs CUBE vs GROUPING SETS (집계 행 수 비교!)
-- ROLLUP(A, B): (A,B), (A), () -> N+1 = 3개 조합
-- CUBE(A, B):   (A,B), (A), (B), () -> 2^N = 4개 조합
SELECT dept_id, job_id, SUM(salary), GROUPING(dept_id) AS is_total
FROM employees
GROUP BY ROLLUP(dept_id, job_id);
```

### ADsP 통계 · 데이터 마이닝 핵심 판별표
| 분석 목적 | 데이터 척도 / 조건 | 선택 통계/마이닝 기법 |
| :--- | :--- | :--- |
| **두 범주형 변수의 독립성 검정** | 명목척도 × 명목척도 (교차표) | **카이제곱 검정 ($\chi^2$ Test)** |
| **3개 이상 집단 평균 비교** | 범주형(독립) × 연속형(종속) | **일원분산분석 (One-way ANOVA)** → 사후검정(Tukey/Scheffe) |
| **차원 축소 (다중공선성 제거)** | 연속형 변수들 간의 선형 결합 | **주성분 분석 (PCA)** (비지도 학습, 분산 최대화 직교축) |
| **불균형 이진 분류 모델 평가** | 양성 비율이 극히 낮음 (예: 사기 1%) | **F1-Score, PR-AUC, ROC-AUC** (단순 Accuracy 함정 주의!) |


---

## 6. 실전 SQLD 서브쿼리 · 조인(JOIN) 5종 · 집합 연산자 정밀 비교

| 조인 / 연산자 | 동작 원리 & 결과 건수 | 시험 핵심 함정 |
| :--- | :--- | :--- |
| **`INNER JOIN`** | 양쪽 테이블 조건 일치 행만 반환 | `NULL` 값은 조인 조건(`=`)에서 절대 매칭되지 않음! |
| **`LEFT OUTER JOIN`** | 왼쪽 테이블은 모두 출력, 오른쪽 미일치 시 `NULL` | `WHERE 오른쪽컬럼 = 'A'` 를 쓰면 `NULL`이 걸러져 **`INNER JOIN`으로 변질됨** → 오른쪽 테이블 필터는 반드시 **`ON` 절**에 작성! |
| **`NATURAL JOIN` / `USING`** | 동일 이름 컬럼 자동/지정 동등 조인 | **조인 컬럼에 테이블 별칭(`A.dept_id`)을 붙이면 SQL 문법 오류!** |
| **`UNION` vs `UNION ALL`** | `UNION`: 중복 제거 + 정렬(성능 저하) / `UNION ALL`: **중복 허용, 정렬 없음(고속)** | 두 SELECT 절의 컬럼 수·데이터 타입 일치 필수 |
| **`NOT IN` vs `NOT EXISTS`** | `NOT IN` 서브쿼리 결과에 **`NULL`이 단 1건이라도 포함되면 전체 결과가 0건(공집합)!** | NULL 안전성이 필요할 때는 반드시 **`NOT EXISTS`** 또는 `IS NOT NULL` 조건 추가! |
