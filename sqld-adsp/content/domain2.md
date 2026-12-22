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

---

## 7. SQL 내장 함수(문자·숫자·날짜·변환·CASE) 및 Oracle vs ANSI SQL 함정

### 7.1 SQLD 실무·시험 고빈출 단일행 함수 비교표

| 구분 | Oracle 문법 | SQL Server / ANSI 표준 | 핵심 동작 및 함정 포인트 |
| :--- | :--- | :--- | :--- |
| **문자열 결합** | `'A' \|\| 'B'` 또는 `CONCAT('A', 'B')` *(2개 인자만!)* | `'A' + 'B'` (SQL Server) / `CONCAT('A','B','C')` | Oracle `CONCAT` 은 인자를 **2개만** 받음! 3개 이상은 `\|\|` 또는 중첩 `CONCAT` 필수 |
| **부분 문자열** | `SUBSTR('ABCDEF', 2, 3)` → `'BCD'` | `SUBSTRING('ABCDEF', 2, 3)` | **SQL 인덱스는 `0` 이 아니라 `1` 부터 시작!** 음수(`-2`)는 뒤에서 2번째부터 |
| **공백/문자 제거** | `TRIM('  hi  ')`, `LTRIM('xxhi', 'x')` → `'hi'` | `TRIM(...)`, `LTRIM(...)`, `RTRIM(...)` | `TRIM('x' FROM 'xxhixx')` = `'hi'`. `LTRIM('abbc', 'ab')` 는 `'a'` 와 `'b'` 를 집합으로 제거해 `'c'` 반환! |
| **반올림 / 버림** | `ROUND(123.456, 1)` → `123.5`, `TRUNC(123.456, -1)` → `120` | `ROUND(...)`, `FLOOR(...)`, `CEIL(...)` | **`CEIL(-3.7)` = `-3`**, **`FLOOR(-3.7)` = `-4`** (음수 올림/내림 부호 함정 단골!) |
| **날짜 연산** | `SYSDATE + 1` (+1일), `SYSDATE + 1/24` (+1시간) | `DATEADD(DAY, 1, GETDATE())` | Oracle `DATE + 숫자` 는 **일(Day) 단위**, `ADD_MONTHS(dt, 1)` 은 월 단위 |
| **NULL 처리** | `NVL(a, b)`, `NVL2(a, b, c)` | `ISNULL(a, b)`, **`COALESCE(a, b, c)`** | `COALESCE` 는 인자 중 최초의 `NOT NULL` 반환 (ANSI 표준), `NULLIF(a, b)` 는 같으면 `NULL` |

### 7.2 `CASE` 표현식 vs `DECODE` & 조건 평가 순서

```sql
-- Simple CASE vs Searched CASE: 첫 번째 참(TRUE) 조건을 만나면 즉시 평가 종료!
SELECT emp_name, salary,
       CASE
           WHEN salary >= 8000 THEN 'S'
           WHEN salary >= 5000 THEN 'A'
           ELSE 'B'                    -- ELSE 생략 시 매칭 없으면 NULL 반환!
       END AS grade,
       DECODE(dept_id, 10, '개발', 20, '영업', '기타') AS dept_nm -- Oracle 전용 동등 비교
FROM employees;
```

- **Oracle 빈 문자열(`''`)의 비밀**: Oracle에서 `''` (길이 0 문자열)은 **`NULL` 로 취급**됩니다! (`'' IS NULL` 이 `TRUE`!). 반면 SQL Server / PostgreSQL에서는 `''` 와 `NULL` 이 서로 다릅니다.

---

## 8. 조인 수행 원리(NL · Sort Merge · Hash Join) & 옵티마이저 실행계획

SQLD 2과목 후반 및 실무 튜닝에서 빠지지 않는 조인 알고리즘 3종 비교입니다.

| 조인 방식 | 동작 메커니즘 | 인덱스 활용 | 유리한 상황 및 핵심 특징 |
| :--- | :--- | :---: | :--- |
| **Nested Loop (NL) Join** | 선행(Driving/Outer) 테이블에서 조건에 맞는 행을 1건씩 읽어 후행(Driven/Inner) 테이블을 랜덤 액세스 | **후행 테이블 조인 키 인덱스 필수** | **소량 데이터(OLTP)**, 부분 범위 처리(첫 $N$건 즉시 반환)에 최적. 대용량 시 랜덤 I/O 폭증 |
| **Sort Merge Join** | 양쪽 테이블을 조인 키 기준으로 각각 정렬(Sort)한 뒤 순차 병합(Merge) | 인덱스 불필요 (이미 정렬된 인덱스면 Sort 생략 가능) | **비동등 조인(`>`, `<`, `BETWEEN`)** 도 가능! 정렬 부하(Temp 영역 사용) 발생 |
| **Hash Join** | 둘 중 **작은 테이블(Build Input)** 을 읽어 메모리에 해시 테이블을 만들고, 큰 테이블(Probe Input)을 스캔하며 해시 버킷 매칭 | 인덱스 불필요 | **대용량 배치 조인(DW/OLAP)** 에서 압도적 고속! 단, **동등 조인(`=`)에서만 사용 가능** |

> **🎯 실전/시험 함정**: **`Hash Join` 은 해시 함수 특성상 `=` (동등 조인)에서만 동작**합니다! `WHERE A.dt BETWEEN B.start_dt AND B.end_dt` 같은 범위/부등호 조인에서는 Hash Join을 쓸 수 없으며 Nested Loop 또는 Sort Merge Join을 사용해야 합니다. 또한 Hash Join에서는 **행 수가 적은(작은) 테이블을 선행(Build Input)으로 잡아야** 메모리 효율이 극대화됩니다.

---

## 9. DML · DDL · DCL · TCL 트랜잭션 격리 수준 & `NATURAL JOIN`/`USING` 함정

### 9.1 트랜잭션 ACID & 4단계 격리 수준(Isolation Level) 이상 현상

| 격리 수준 (낮음 → 높음) | Dirty Read (미커밋 읽기) | Non-Repeatable Read (반복 읽기 불일치) | Phantom Read (유령 행 발생) | 비고 |
| :--- | :---: | :---: | :---: | :--- |
| **READ UNCOMMITTED** | 발생 | 발생 | 발생 | 롤백될 더티 데이터 읽음 |
| **READ COMMITTED** *(Oracle/PG 기본)* | 차단 | **발생** | **발생** | 커밋된 데이터만 읽음(같은 쿼리 재실행 시 타인 커밋으로 값 변경 가능) |
| **REPEATABLE READ** *(MySQL InnoDB 기본)* | 차단 | 차단 | **발생** *(표준 기준)* | 트랜잭션 내 동일 행 재조회 시 항상 같은 값 보장 |
| **SERIALIZABLE** | 차단 | 차단 | 차단 | 완벽한 직렬 실행 효과(동시성 최저) |

### 9.2 Oracle `MERGE` (Upsert) & `NATURAL JOIN` / `USING` / `CROSS JOIN` Lab

```sql
-- 1. Oracle MERGE INTO (Upsert + 조건부 DELETE)
MERGE INTO target_emp t
USING staging_emp s
   ON (t.emp_id = s.emp_id)
WHEN MATCHED THEN
    UPDATE SET t.salary = s.salary, t.dept_id = s.dept_id
    DELETE WHERE t.salary <= 0               -- UPDATE 이후 조건 만족 행 삭제 가능
WHEN NOT MATCHED THEN
    INSERT (t.emp_id, t.emp_name, t.salary, t.dept_id)
    VALUES (s.emp_id, s.emp_name, s.salary, s.dept_id);

-- 2. USING 절 조인 시 주의: 조인 컬럼(dept_id)에는 절대 테이블 별칭을 붙이지 말 것!
SELECT e.emp_name, dept_id, d.dept_name      -- e.dept_id 또는 d.dept_id 라고 쓰면 ORA-25154 에러!
FROM emp e
JOIN dept d USING (dept_id);
```

### 9.3 `GROUP BY` & `HAVING` 5대 문법 함정

1. `SELECT` 절에는 `GROUP BY` 에 명시된 컬럼과 집계 함수(`SUM`, `COUNT` 등)만 올 수 있습니다(단, `GROUP BY dept_id` 일 때 `SELECT emp_name` 은 오류!).
2. `WHERE` 절에는 집계 함수(`WHERE COUNT(*) > 3`)를 절대 쓸 수 없습니다(`HAVING` 에 작성).
3. `GROUP BY` 없이 테이블 전체를 집계하는 `SELECT COUNT(*) FROM emp WHERE 1=2;` 의 결과는 **"0건(No rows)"이 아니라 `0` 이라는 숫자 1행이 출력**됩니다! 단, `SELECT MAX(sal) FROM emp WHERE 1=2;` 는 **`NULL` 1행**이 출력되며, 여기에 `GROUP BY dept_id` 를 붙이면 그제야 **0행(No rows)** 이 됩니다!
4. `ORDER BY` 절의 `NULL` 정렬 위치: **Oracle에서는 `NULL` 을 가장 큰 값으로 취급**해 `ASC` 시 맨 뒤, `DESC` 시 맨 앞에 오지만, **SQL Server에서는 `NULL` 을 가장 작은 값**으로 취급합니다(`NULLS FIRST` / `NULLS LAST` 로 명시 제어 가능).
5. **스칼라 서브쿼리와 `OUTER JOIN`**: `SELECT e.name, (SELECT d.dname FROM dept d WHERE d.deptno = e.deptno) FROM emp e` 처럼 `SELECT` 절의 스칼라 서브쿼리는 매칭 행이 없으면 에러가 아니라 `NULL` 을 반환하므로 **`LEFT OUTER JOIN` 과 동일한 효과**를 냅니다(단, 2건 이상 매칭 시 런타임 에러!).

---

## 10. Domain 2 실전 SQL 결과 예측 연습 (기출 변형 3문항)

```sql
-- [문제 A] 테이블 T1(col1: 1, 2, NULL, 2), T2(col1: 2, 3, NULL) 일 때 각 조인 결과 건수는?
-- 1) INNER JOIN ON T1.col1 = T2.col1        -> (2,2), (2,2) = 2건 (NULL은 = 매칭 불가!)
-- 2) LEFT OUTER JOIN ON T1.col1 = T2.col1   -> (1,NULL), (2,2), (2,2), (NULL,NULL) = 4건
-- 3) FULL OUTER JOIN ON T1.col1 = T2.col1   -> 위 4건 + T2의 (NULL,3), (NULL,NULL) = 6건!
-- 4) CROSS JOIN (카테시안 곱)               -> 4 * 3 = 12건

-- [문제 B] TBL(a: 10, 20, NULL, 30) 에 대해 아래 두 쿼리의 결과 차이는?
SELECT SUM(a) / COUNT(*) AS r1,   -- (10+20+30) / 4 = 15
       SUM(a) / COUNT(a) AS r2,   -- (10+20+30) / 3 = 20
       AVG(a)            AS r3    -- (10+20+30) / 3 = 20 (NULL 제외 평균!)
FROM TBL;
```

- **시험 실전 팁**: `JOIN` 결과 건수 문제는 항상 ① `NULL` 은 `=` 에서 절대 매칭되지 않음, ② 중복 키(`2` 가 2개 × `2` 가 1개 = 2건)는 곱하기($M \times N$), ③ `LEFT/RIGHT/FULL OUTER` 는 매칭 실패 행을 `NULL` 과 짝지어 1건씩 보존함, 이 3가지 규칙만 종이에 그려서 세면 100% 맞힐 수 있습니다.

---

## 11. 상관 서브쿼리 · 다중 컬럼 서브쿼리 & `EXISTS` Semi-Join 심화 Lab

### 11.1 비상관(Uncorrelated) vs 상관(Correlated) 서브쿼리 동작 원리

- **비상관 서브쿼리**: 서브쿼리가 메인 쿼리의 컬럼을 참조하지 않아 **단독으로 먼저 1번 실행**된 뒤 그 결과 집합을 메인 쿼리에 전달합니다.
- **상관 서브쿼리**: 서브쿼리 내부 `WHERE` 절에서 메인 쿼리 테이블의 컬럼을 참조합니다. 논리적으로는 메인 쿼리의 각 행을 1건씩 꺼내 서브쿼리에 대입해 참/거짓을 판별합니다(단, 옵티마이저가 상황에 따라 Semi-Join / Unnesting 으로 최적화함).

```sql
-- 1. 상관 서브쿼리 예시: 자신이 속한 부서의 평균 급여보다 많이 받는 사원 조회
SELECT e.dept_id, e.emp_name, e.salary
FROM employees e
WHERE e.salary > (
    SELECT AVG(s.salary)
    FROM employees s
    WHERE s.dept_id = e.dept_id  -- 메인 쿼리 e.dept_id 참조!
);

-- 2. 다중 컬럼(Multi-Column) 서브쿼리: 부서별 최고 급여자 전체 조회
SELECT dept_id, emp_name, salary
FROM employees
WHERE (dept_id, salary) IN (
    SELECT dept_id, MAX(salary)
    FROM employees
    GROUP BY dept_id
);

-- 3. EXISTS vs IN: EXISTS는 조건 만족 행이 1건만 발견되면 즉시 TRUE 반환 후 탐색 중단 (Short-circuit!)
SELECT d.dept_id, d.dept_name
FROM departments d
WHERE EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id AND e.salary >= 9000
);
```

### 11.2 `ANY` / `SOME` vs `ALL` 다중행 비교 연산자 치환 규칙

| 연산자 표현 | 동등한 의미 (숫자 집합 `S = {10, 20, 30}` 가정) | 시험 함정 포인트 |
| :--- | :--- | :--- |
| `x > ANY (S)` / `x > SOME (S)` | `x > MIN(S)` (`10` 보다만 크면 참) | `= ANY (S)` 는 **`IN (S)` 와 완전히 동일**! |
| `x > ALL (S)` | `x > MAX(S)` (`30` 보다 커야 참) | `S` 에 `NULL` 이 있으면 `x > NULL` 이 `UNKNOWN` 이 되어 **전체 결과 0건** |
| `x < ALL (S)` | `x < MIN(S)` (`10` 보다 작아야 참) | `!= ALL (S)` 는 **`NOT IN (S)` 와 동일** (`NULL` 주의!) |

---

## 12. DDL 제약조건 · 뷰(View) 특성 & DML/TCL 실전 트러블슈팅

### 12.1 뷰(View)의 3대 장점과 갱신 제약

- **장점**: **독립성**(기본 테이블 구조가 바뀌어도 뷰를 쓰는 앱 코드 보호), **편리성**(복잡한 다중 조인·집계 SQL을 단순 `SELECT * FROM v_sales` 로 재사용), **보안성**(민감 컬럼인 급여/주민번호를 제외한 뷰만 사용자에게 `GRANT SELECT` 부여).
- **제약**: 뷰 내부에 `DISTINCT`, `GROUP BY`, 집계 함수, `UNION`, 조인이 포함된 복합 뷰는 원칙적으로 `INSERT / UPDATE / DELETE` 가 불가능합니다. 또한 뷰는 데이터를 물리적으로 복제 저장하지 않고 쿼리 정의(`SELECT`)만 딕셔너리에 저장합니다(단, Materialized View 제외).

### 12.2 SQLD 2과목 실전 오답 노트 (트랜잭션 · `LIKE` · `ORDER BY`)

1. **`LIKE` 이스케이프(`ESCAPE`)**: 문자열 안에 실제 `_` 나 `%` 문자가 포함된 데이터를 검색하려면 `WHERE col LIKE 'A\_%' ESCAPE '\'` 처럼 `ESCAPE` 문자를 지정해야 합니다 (`_` 만 쓰면 임의의 1문자로 해석되어 오답!).
2. **`BETWEEN a AND b` 경계값**: `a <= col AND col <= b` 와 동일하게 **양쪽 경계값을 모두 포함(Inclusive)** 합니다. 단, 날짜 타입(`DATE`)에 `WHERE dt BETWEEN '2026-10-01' AND '2026-10-31'` 을 쓰면 `2026-10-31 00:00:00` 까지만 포함되어 `10월 31일 오후 2시` 데이터는 누락되는 실무 함정에 주의하세요!
3. **`COMMIT` 과 `ROLLBACK` 이후 상태**: Oracle에서 `INSERT` → `SAVEPOINT A` → `UPDATE` → `SAVEPOINT B` → `DELETE` → `ROLLBACK TO A` 를 실행하면 `UPDATE` 와 `DELETE` 는 모두 취소되고 **`INSERT` 만 남으며, `SAVEPOINT B` 도 함께 소멸**합니다(이후 `ROLLBACK TO B` 실행 시 에러!).
4. **`SELF JOIN` 활용**: 한 테이블 안에 사원번호(`emp_id`)와 상사번호(`mgr_id`)가 같이 있을 때 사원명과 상사명을 나란히 출력하려면 `FROM emp e LEFT JOIN emp m ON e.mgr_id = m.emp_id` 처럼 동일 테이블에 다른 별칭을 붙여 조인합니다.
5. **서브쿼리 내 `ORDER BY` 제한**: 일반 중첩 서브쿼리(`WHERE id IN (SELECT id FROM t ORDER BY sal DESC)`) 내부에서는 `ORDER BY` 를 쓸 수 없으며, 오직 **`FROM` 절 인라인 뷰(Top-N 정렬 목적)나 `SELECT` 절** 등 결과 순서가 의미를 가지는 경우에만 허용됩니다.
6. **묵시적 `COMMIT` 과 `AUTOCOMMIT` 함정**: SQL Server는 기본적으로 매 DML 문장마다 자동 커밋(`AUTOCOMMIT = ON`)되지만 `BEGIN TRAN` 으로 명시적 트랜잭션을 시작하면 `COMMIT/ROLLBACK` 전까지 보류됩니다. 반면 Oracle은 `BEGIN` 없이도 첫 DML 시 트랜잭션이 시작되나, 중간에 `CREATE TABLE` 이나 `TRUNCATE` 같은 **DDL 또는 정상 `EXIT` 를 만나면 이전 DML이 즉시 자동 `COMMIT`** 됩니다!
7. **차집합(`MINUS` / `EXCEPT`)과 `NOT EXISTS` 등가성**: `SELECT col FROM A MINUS SELECT col FROM B` 는 결과에서 중복을 자동 제거하고 정렬까지 수행합니다. 중복을 유지한 채 `B` 에 없는 `A` 의 모든 행을 성능 좋게 찾으려면 `NOT EXISTS` 를 쓰는 것이 정석입니다.

---

## 13. Oracle vs SQL Server (T-SQL) 핵심 문법 방언(Dialect) 완전 대조 매트릭스

SQLD 2과목은 ANSI 표준 SQL을 기본으로 하되, **Oracle** 과 **SQL Server(T-SQL)** 의 문법 및 동작 차이를 대조해 빈칸이나 결과값을 묻는 문제가 매 회차 3~5문항 이상 출제됩니다.

### 13.1 NULL · 조건 분기 · 문자열 · 날짜 · 형변환 함수 대조표

| 기능 범주 | Oracle 문법 | SQL Server (T-SQL) 문법 | ANSI 표준 / 시험 핵심 함정 |
| :--- | :--- | :--- | :--- |
| **NULL 치환** | `NVL(expr1, expr2)` / `NVL2(e1, e2, e3)` | `ISNULL(expr1, expr2)` | 표준은 `COALESCE(e1, e2, ...)` (`ISNULL` 은 인자 2개만 허용, `NVL2` 는 SQL Server에 없음) |
| **동등 분기** | `DECODE(col, v1, r1, v2, r2, def)` | 지원 안 함 (`CASE` 사용) | `DECODE` 는 내부적으로 `NULL = NULL` 을 **참(일치)** 으로 취급하지만, Simple `CASE col WHEN NULL` 은 **거짓(UNKNOWN)** 처리! |
| **문자열 결합** | `col1 \|\| col2` 또는 `CONCAT(a, b)` (2인자만!) | `col1 + col2` 또는 `CONCAT(a, b, c)` | Oracle `CONCAT` 은 인자 **2개 제한**(`CONCAT(a,b,c)` 에러!), SQL Server `+` 는 한쪽이 `NULL` 이면 전체가 `NULL` (단, `CONCAT()` 은 `NULL` 을 빈문자열로 무시) |
| **문자열 길이** | `LENGTH(str)` (문자 수), `LENGTHB(str)` (바이트) | `LEN(str)` (뒤 공백 제외!), `DATALENGTH(str)` | SQL Server `LEN('ABC  ')` 는 뒤쪽 공백을 무시하고 `3` 을 반환하지만, Oracle `LENGTH('ABC  ')` 는 `5` 를 반환! |
| **부분 문자열** | `SUBSTR(str, start, len)` | `SUBSTRING(str, start, len)` (3인자 필수!) | Oracle `SUBSTR(s, 3)` 은 3번째 인자 생략 가능하나 SQL Server `SUBSTRING` 은 길이 생략 불가. 음수 시작 위치(`SUBSTR('ABCD', -2)`)는 Oracle만 지원 |
| **문자 위치** | `INSTR(str, sub, [pos], [nth])` | `CHARINDEX(sub, str, [start])` | **인자 순서가 정반대!** (`INSTR(대상, 찾을문자)` vs `CHARINDEX(찾을문자, 대상)`) |
| **현재 시각** | `SYSDATE`, `SYSTIMESTAMP` | `GETDATE()`, `CURRENT_TIMESTAMP` | Oracle `SYSDATE + 1` 은 **1일 후**, `SYSDATE + 1/24` 는 **1시간 후**. SQL Server는 `DATEADD(day, 1, GETDATE())` 사용 |
| **형변환** | `TO_CHAR()`, `TO_NUMBER()`, `TO_DATE()` | `CONVERT(type, expr, [style])`, `CAST()` | 표준은 `CAST(expr AS type)` |
| **올림 / 내림** | `CEIL(n)`, `FLOOR(n)`, `TRUNC(n, m)` | `CEILING(n)`, `FLOOR(n)` (`TRUNC` 없음) | Oracle `CEIL` vs SQL Server `CEILING` 철자 차이 주의! |

### 13.2 Top-N 제한 · 외부 조인(`(+)`) · 차집합 연산자 대조

1. **Top-N 행 수 제한**:
   - **Oracle (구형)**: `WHERE ROWNUM <= 5` (반드시 정렬된 인라인 뷰 바깥에서 잘라야 하며 `ROWNUM = 2` 또는 `ROWNUM > 3` 은 항상 0건 반환!).
   - **SQL Server**: `SELECT TOP(5) [PERCENT] [WITH TIES] col ... ORDER BY sal DESC` (`ORDER BY` 와 함께 쓰면 정렬 후 상위 N건 추출, `WITH TIES` 는 마지막 순위 동점자 포함!).
   - **ANSI 표준 (Oracle 12c+ / SQL Server 2012+)**: `ORDER BY sal DESC FETCH FIRST 5 ROWS ONLY` (또는 `WITH TIES`).
2. **Oracle 전용 외부 조인 기호 `(+)` 의 4대 제약 (시험 단골!)**:
   - `WHERE e.deptno(+) = d.deptno` 처럼 **데이터가 부족해 NULL로 채워져야 하는 쪽**에 `(+)` 를 붙입니다 (위 식은 `d RIGHT OUTER JOIN e` 가 아니라 **`d LEFT OUTER JOIN e`** 와 동일!).
   - 양쪽 테이블 모두에 동시에 `(+)` 를 붙일 수 없습니다(FULL OUTER JOIN 불가 → ANSI `FULL OUTER JOIN` 사용).
   - `(+)` 가 붙은 조건절에 **`OR` 나 `IN` 연산자**를 함께 쓰면 `ORA-01719` 에러가 발생합니다 (단, `IN` 안에 단일 값 1개만 있으면 동작하는 예외 존재).
   - `(+)` 조인 테이블의 다른 일반 조건에도 `(+)` 를 빠뜨리면(예: `e.job(+) = 'CLERK'` 대신 `e.job = 'CLERK'`) Outer Join이 **자동으로 Inner Join으로 변질**됩니다!
3. **차집합 연산자**: Oracle은 **`MINUS`**, SQL Server 및 ANSI SQL 표준은 **`EXCEPT`** 를 사용합니다. 두 연산자 모두 중복 제거 + 정렬 결과를 반환합니다.

### 13.3 빈 문자열 `''` 의 `NULL` 취급 결정적 차이

```sql
-- Oracle vs SQL Server에서 아래 INSERT와 SELECT의 결과는 완전히 다릅니다!
CREATE TABLE T_STR (id NUMBER, txt VARCHAR2(10)); -- SQL Server는 INT, VARCHAR(10)
INSERT INTO T_STR VALUES (1, '');
INSERT INTO T_STR VALUES (2, NULL);

-- [Oracle 실행 결과]
SELECT COUNT(*), COUNT(txt) FROM T_STR;          --> 2, 0   (Oracle은 '' 을 NULL로 저장!)
SELECT * FROM T_STR WHERE txt IS NULL;           --> 1번, 2번 행 모두 조회!
SELECT * FROM T_STR WHERE txt = '';              --> 0행! ('' = NULL 비교이므로 UNKNOWN)

-- [SQL Server 실행 결과]
SELECT COUNT(*), COUNT(txt) FROM T_STR;          --> 2, 1   (SQL Server는 '' 을 길이 0 문자열로 취급!)
SELECT * FROM T_STR WHERE txt IS NULL;           --> 2번 행만 조회!
SELECT * FROM T_STR WHERE txt = '';              --> 1번 행 조회!
```

---

## 14. NULL · 공집합 집계 · GROUP BY / HAVING / ORDER BY 엣지 케이스 심화 Lab

### 14.1 빈 테이블(0행) vs 전체 NULL 테이블 집계 함수 결과 Trace

집계 함수(`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`)는 `NULL` 을 제외하고 연산하지만, **대상 집합이 0건(공집합)일 때**와 **`GROUP BY` 절 유무**에 따라 출력 행 수 자체가 달라집니다! 이 표는 SQLD 시험에서 가장 높은 오답률을 기록하는 핵심 영역입니다.

| 입력 테이블 상태 | 쿼리 형태 | `COUNT(*)` | `COUNT(col)` | `SUM(col)` / `AVG(col)` / `MAX(col)` | 반환 행 수 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **빈 테이블 (0행)** | `SELECT COUNT(*), COUNT(col), SUM(col) FROM T;` (`GROUP BY` 없음) | **`0`** | **`0`** | **`NULL`** | **1행!** |
| **빈 테이블 (0행)** | `SELECT dept, COUNT(*), SUM(col) FROM T GROUP BY dept;` (`GROUP BY` 있음) | *(출력 안 됨)* | *(출력 안 됨)* | *(출력 안 됨)* | **0행 (Empty)**! |
| **전체 행의 `col` 이 `NULL` (3행)** | `SELECT COUNT(*), COUNT(col), SUM(col) FROM T;` | **`3`** | **`0`** | **`NULL`** | **1행** |
| **`WHERE 1 = 0` 으로 0행 필터링** | `SELECT NVL(MAX(sal), 0) FROM emp WHERE 1 = 0;` | - | - | `MAX(sal)` 이 `NULL` 1행이므로 `NVL` 이 **`0`** 반환! | **1행 (`0`)** |
| **`WHERE 1 = 0` + `GROUP BY`** | `SELECT NVL(MAX(sal), 0) FROM emp WHERE 1 = 0 GROUP BY deptno;` | - | - | `GROUP BY` 결과 자체가 **0행**이므로 `NVL` 도 실행되지 않음! | **0행 (Empty)**! |

> **[핵심 암기 공식]** `GROUP BY` 가 없는 전체 집계 쿼리는 `WHERE` 조건을 만족하는 행이 **단 1건도 없어도 무조건 1행을 반환**하며(`COUNT`는 `0`, 나머지는 `NULL`), 반대로 `GROUP BY` 가 있는 쿼리는 그룹화할 행이 없으면 **0행(No Data Found)** 을 반환하므로 바깥에 `NVL` 을 씌워도 `0` 이 나오지 않습니다!

### 14.2 `ORDER BY` 별칭 · 컬럼 순번 · `NULL` 정렬 방향 (`NULLS FIRST / LAST`)

1. **`ORDER BY` 실행 순서 특권**: 논리적 실행 순서(`FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY`)상 `ORDER BY` 는 `SELECT` 이후에 실행되므로, `SELECT` 절에 정의한 **별칭(Alias)** 과 **출력 컬럼 순번(1, 2, ...)** 을 모두 사용할 수 있습니다.
   - 단, `SELECT` 에 `DISTINCT` 가 있으면 `ORDER BY` 에는 반드시 `SELECT` 목록에 포함된 컬럼이나 표현식만 지정할 수 있습니다.
   - `GROUP BY` 가 사용된 쿼리에서 `ORDER BY` 는 `GROUP BY` 컬럼 또는 집계 함수(`ORDER BY SUM(sal) DESC`)만 참조할 수 있으며, 그룹화되지 않은 일반 컬럼(`ORDER BY empno`)은 에러입니다.
2. **DBMS별 `NULL` 정렬 기본값 정반대 함정**:
   - **Oracle**: `NULL` 을 **가장 큰 값**으로 취급합니다. 따라서 `ORDER BY sal ASC` 는 `NULL` 이 **맨 마지막(`NULLS LAST`)**, `ORDER BY sal DESC` 는 `NULL` 이 **맨 처음(`NULLS FIRST`)** 에 출력됩니다.
   - **SQL Server / MySQL**: `NULL` 을 **가장 작은 값**으로 취급합니다. 따라서 `ORDER BY sal ASC` 는 `NULL` 이 **맨 앞**, `ORDER BY sal DESC` 는 `NULL` 이 **맨 뒤**에 출력됩니다.
   - **명시적 제어 (Oracle / PostgreSQL / ANSI)**: `ORDER BY sal DESC NULLS LAST` 처럼 `NULLS FIRST` / `NULLS LAST` 옵션을 붙이면 DBMS와 무관하게 `NULL` 위치를 고정할 수 있습니다.

### 14.3 `CASE` 표현식: Simple CASE vs Searched CASE & `NULL` 함정

```sql
-- [Case A: Simple CASE의 치명적 NULL 함정]
SELECT ename,
       CASE comm
            WHEN NULL THEN 0         -- 내부적으로 comm = NULL 평가 -> 항상 UNKNOWN(거짓)!
            ELSE comm
       END AS fixed_comm_wrong
FROM emp;
-- 결과: comm이 NULL인 사원은 WHEN NULL에 매칭되지 못하고 ELSE로 빠져 그대로 NULL 출력!

-- [Case B: Searched CASE로 올바르게 작성]
SELECT ename,
       CASE WHEN comm IS NULL THEN 0 -- IS NULL 연산자를 직접 쓸 수 있는 Searched CASE 필수!
            ELSE comm
       END AS fixed_comm_ok
FROM emp;

-- [Case C: ELSE 생략 시 기본 반환값]
SELECT CASE WHEN 1 = 2 THEN 'A' END AS result FROM DUAL;
-- 결과: 조건을 만족하는 WHEN이 없고 ELSE를 생략하면 에러가 아니라 NULL을 반환!
```

---

## 15. MERGE · 다중 테이블 INSERT · 트랜잭션 동시성 & ANSI 조인 함정 심화

### 15.1 Oracle `MERGE` & 다중 테이블 `INSERT ALL / INSERT FIRST` 정밀 해부

1. **`MERGE` 문 핵심 동작 규칙**:
   ```sql
   MERGE INTO emp_target t
   USING emp_source s
      ON (t.empno = s.empno)
    WHEN MATCHED THEN
         UPDATE SET t.sal = s.sal, t.deptno = s.deptno
         DELETE WHERE t.sal = 0          -- UPDATE 된 결과 행 중 조건에 맞는 행만 삭제!
    WHEN NOT MATCHED THEN
         INSERT (t.empno, t.ename, t.sal) VALUES (s.empno, s.ename, s.sal)
         WHERE s.sal > 0;                -- 조건부 INSERT 가능
   ```
   - **함정 1 (`ORA-38104`)**: `ON (t.empno = s.empno)` 절에 사용된 조인 키 컬럼(`t.empno`)은 `WHEN MATCHED THEN UPDATE SET t.empno = ...` 로 **수정할 수 없습니다**.
   - **함정 2 (`ORA-30926`)**: `USING` 소스 테이블(`s`)에서 동일한 조인 키 행이 **2건 이상 중복**되어 타겟 1행과 1:M 매칭되면 한 행을 여러 번 갱신하려다 에러가 발생합니다.
   - **함정 3 (`DELETE WHERE` 순서)**: `WHEN MATCHED` 내부의 `DELETE WHERE` 는 **`UPDATE` 가 먼저 반영된 이후의 값**을 기준으로 평가하며, 원래 타겟에만 있던 미매칭 행이나 `WHEN NOT MATCHED` 로 새로 `INSERT` 된 행에는 적용되지 않습니다.

2. **다중 테이블 `INSERT ALL` vs `INSERT FIRST`**:
   - **`INSERT ALL`**: `WHEN 조건1 THEN INTO T1 ... WHEN 조건2 THEN INTO T2 ...` 에서 각 `WHEN` 절을 **모두 독립적으로 평가**하여 조건에 맞는 모든 테이블에 전부 삽입합니다.
   - **`INSERT FIRST`**: 위에서부터 차례로 평가해 **가장 먼저 참이 되는 첫 번째 `THEN INTO` 테이블 1곳에만 삽입**하고, 나머지 아래 조건은 아예 평가하지 않습니다(실행 중단). `ELSE INTO T_ETC` 는 앞선 모든 `WHEN` 이 거짓일 때 실행됩니다.

### 15.2 Oracle 자동 커밋 DDL vs SQL Server 트랜잭션 DDL & 문장 수준 롤백

| 비교 항목 | Oracle 동작 방식 | SQL Server 동작 방식 |
| :--- | :--- | :--- |
| **기본 DML 커밋** | 수동 커밋 (첫 DML 시 자동 트랜잭션 시작, 명시적 `COMMIT` 필요) | 기본 `AUTOCOMMIT = ON` (단, `BEGIN TRAN` 선언 시 수동 커밋 전환) |
| **DDL(`CREATE`, `ALTER`, `TRUNCATE`) 실행 시** | **DDL 실행 직전·직후에 암시적 `COMMIT` 발생!** 즉, 이전의 모든 미확정 `INSERT/UPDATE` 도 함께 영구 반영되며 DDL 자체도 롤백 불가 | `BEGIN TRAN` 내부에서 `CREATE TABLE`, `TRUNCATE TABLE` 등 DDL을 실행해도 **`ROLLBACK TRAN` 으로 DDL까지 원상 복구 가능!** (단, 일부 DB/파일 변경 구문 제외) |
| **세션 정상/비정상 종료** | SQL*Plus 정상 `EXIT` 시 자동 `COMMIT`, 강제 비정상 종료 시 자동 `ROLLBACK` | 연결 끊김/비정상 종료 시 미완료 트랜잭션 자동 `ROLLBACK` |
| **문장 수준 롤백 (Statement-Level Rollback)** | 3개 문장 실행 중 3번째 `INSERT` (100행 중 50번째 행 PK 중복 에러) 실패 시 → **3번째 문장 전체만 자동 롤백**되고, 앞선 1·2번째 성공 문장은 트랜잭션에 그대로 남아 있음! | 동일(기본 설정 기준 3번째 문장 실패 시 해당 문장만 취소). 단, `SET XACT_ABORT ON` 설정 시 에러 즉시 전체 트랜잭션 일괄 롤백 |

### 15.3 `CROSS JOIN` · `SELF JOIN` · `NATURAL JOIN` & `USING` 식별자 제약 Trace

```sql
-- [1] NATURAL JOIN: 양쪽 테이블에서 이름과 타입이 같은 '모든' 컬럼을 자동 동등 조인
SELECT deptno, empno, ename, dname
FROM emp NATURAL JOIN dept;
-- 주의: SELECT e.deptno FROM emp e NATURAL JOIN dept d;  --> ORA-25155 에러!
-- 조인 기준 컬럼(deptno)에는 절대 테이블 별칭(e. / d.)을 붙일 수 없으며, ON 절도 쓸 수 없음!

-- [2] JOIN ... USING (컬럼명): 공통 컬럼이 여러 개일 때 특정 컬럼만 골라 동등 조인
SELECT deptno, e.ename, d.dname
FROM emp e JOIN dept d USING (deptno);
-- 주의: USING(deptno) 역시 조인 컬럼 deptno에는 테이블 별칭(e.deptno) 금지!
-- (그러나 조인에 쓰이지 않은 나머지 컬럼 e.ename, d.dname에는 별칭 사용 가능)

-- [3] CROSS JOIN (Cartesian Product): ON 절 없이 M * N 모든 행 조합 생성
SELECT e.ename, d.dname
FROM emp e CROSS JOIN dept d;
-- emp 14행, dept 4행 -> 14 * 4 = 56행 생성 (구형 문법 FROM emp, dept WHERE 절 누락과 동일)
```

- **최종 점검**: 만약 `emp` 와 `dept` 테이블에 `deptno` 외에 `created_at` 이라는 공통 컬럼이 우연히 하나 더 들어있다면, `NATURAL JOIN` 은 **`deptno` 와 `created_at` 두 개를 모두 `AND` 조건으로 조인**해버려 원하는 결과가 전혀 나오지 않는 실무 장애를 유발합니다. 따라서 실무와 시험 풀이에서는 공통 컬럼을 명시할 수 있는 `JOIN ... ON` 또는 `JOIN ... USING` 과 `NATURAL JOIN` 의 결과 행 수 차이를 반드시 구별해야 합니다!

### 15.4 SQLD 2과목 실전 함정 Trace 미니 Lab 5선

1. **`AVG(col)` vs `AVG(NVL(col, 0))` 분모 함정**:
   - 4명의 커미션이 `[100, 200, NULL, NULL]` 일 때 `AVG(comm)` 은 `NULL` 2건을 분모에서 제외해 `(100 + 200) / 2 = 150` 을 반환합니다. 반면 `AVG(NVL(comm, 0))` 은 4명 전체 평균인 `(100 + 200 + 0 + 0) / 4 = 75` 를 반환합니다! `SUM(comm) / COUNT(*)` 도 역시 `75` 입니다.
2. **`LEFT OUTER JOIN` 후 `WHERE` 절 우측 컬럼 필터링의 역설**:
   - `FROM dept d LEFT OUTER JOIN emp e ON d.deptno = e.deptno WHERE e.sal >= 3000;` 을 실행하면, 사원이 없어 `e.sal` 이 `NULL` 인 부서(40번 부서)는 `WHERE NULL >= 3000` 에서 `UNKNOWN` 으로 탈락하여 결과적으로 **INNER JOIN 과 똑같은 결과**가 됩니다! 사원이 없는 부서도 살리려면 반드시 `ON d.deptno = e.deptno AND e.sal >= 3000` 처럼 **`ON` 절 내부에 조건을 넣어야** 합니다.
3. **비상관 `IN` vs `NOT IN` 내 `NULL` 포함 3치 논리 전개**:
   - `WHERE deptno IN (10, NULL)` 은 `(deptno = 10) OR (deptno = NULL)` 이므로 `deptno = 10` 인 행은 `TRUE OR UNKNOWN → TRUE` 가 되어 **정상 출력**됩니다!
   - 반대로 `WHERE deptno NOT IN (10, NULL)` 은 `(deptno <> 10) AND (deptno <> NULL)` 이므로 `deptno = 20` 인 행도 `TRUE AND UNKNOWN → UNKNOWN` 이 되어 **단 1건도 출력되지 않습니다**!
4. **Oracle `TRUNCATE` 후 `ROLLBACK` 시도**:
   - `INSERT INTO T VALUES (1);` → `COMMIT;` → `DELETE FROM T;` → `ROLLBACK;` 은 데이터가 다시 복구됩니다. 그러나 `TRUNCATE TABLE T;` 를 실행한 직후 `ROLLBACK;` 을 해도 `TRUNCATE` 는 DDL이므로 **즉시 자동 커밋되어 데이터가 영구 삭제**됩니다(단, 테이블 구조와 인덱스·제약조건 정의는 살아남고, `DROP TABLE T` 만 구조까지 삭제).
5. **단일 행 연산자(`=`, `>`)에 다중 행 서브쿼리 사용 & 스칼라 서브쿼리 `NULL` 반환**:
   - `WHERE sal = (SELECT sal FROM emp WHERE deptno = 10)` 에서 10번 부서 사원이 2명 이상이면 `ORA-01427` 에러가 발생합니다. 반면 `SELECT 절` 에 쓰는 **스칼라 서브쿼리**가 조건에 맞는 행을 0건 찾았을 때는 에러가 아니라 **`NULL` 을 반환**하며, 2건 이상 찾으면 동일하게 단일행 초과 에러를 발생시킵니다!
6. **ANSI `ON` vs `USING` vs `WHERE` 3단 조인 필터링 실무 공식**:
   - `INNER JOIN` 에서는 조건을 `ON` 에 적으나 `WHERE` 에 적으나 결과 행이 완전히 동일하지만, **`OUTER JOIN(LEFT/RIGHT/FULL)`** 에서는 **기준 테이블 외의 부가 테이블 필터 조건을 반드시 `ON` 절에 넣어야** 기준 테이블의 미매칭 행(`NULL` 패딩 행)이 유지됩니다. `WHERE` 절에 `e.job = 'MANAGER'` 를 쓰면 `NULL = 'MANAGER'` 가 `UNKNOWN` 이 되어 기준 테이블 행까지 통째로 날아갑니다!
