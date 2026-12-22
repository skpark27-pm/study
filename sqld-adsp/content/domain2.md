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
