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

---

## 6. 윈도우 함수 심화: `FIRST_VALUE` · `LAST_VALUE` · `NTILE` · `CUME_DIST` · `PERCENT_RANK`

### 6.1 비율/분포 및 값 추출 윈도우 함수 완벽 정리

| 함수 | 계산 공식 / 동작 방식 | 시험 핵심 함정 포인트 |
| :--- | :--- | :--- |
| **`FIRST_VALUE(col)`** | 윈도우 프레임 내 가장 첫 번째 행의 값 | `ORDER BY sal DESC` 시 최고 급여자 이름 반환 |
| **`LAST_VALUE(col)`** | 윈도우 프레임 내 가장 마지막 행의 값 | **함정!** 기본 프레임이 `UNBOUNDED PRECEDING AND CURRENT ROW` 이므로 **프레임 생략 시 현재 행 자신의 값이 나옴!** 반드시 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` 명시 필요 |
| **`NTILE(n)`** | 파티션 내 정렬된 행을 $n$개의 버킷(등분)으로 나눔 | 10개 행을 `NTILE(4)` 하면 `3, 3, 2, 2` 개씩 앞 버킷부터 나머지 1개씩 배분 |
| **`PERCENT_RANK()`** | $\frac{\text{순위} - 1}{\text{전체 행 수} - 1}$ (`0` ~ `1` 사이 값) | 첫 번째 행은 항상 `0`, 동점자는 같은 값(단, 행이 1건이면 `0`) |
| **`CUME_DIST()`** | $\frac{\text{현재 값 이하(또는 이상)인 행의 누적 개수}}{\text{파티션 전체 행 수}}$ (`> 0` ~ `1`) | 첫 행도 `0` 이 아니라 `1/N` (동점자가 있으면 마지막 동점자 위치 기준으로 모두 같은 값) |
| **`RATIO_TO_REPORT(col)`** | 파티션 내 전체 합 대비 현재 행의 비율 (Oracle 전용) | `OVER (PARTITION BY dept_id)` 와 함께 사용(**`ORDER BY` 사용 불가!**) |

```sql
-- 실전 윈도우 함수 종합 Lab: 부서별 최소/최대 급여, 누적 비율, 3행 이동평균
SELECT
    dept_id,
    emp_name,
    salary,
    FIRST_VALUE(emp_name) OVER (PARTITION BY dept_id ORDER BY salary DESC) AS top_earner,
    LAST_VALUE(emp_name) OVER (
        PARTITION BY dept_id ORDER BY salary DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
    ) AS lowest_earner,
    ROUND(AVG(salary) OVER (
        PARTITION BY dept_id ORDER BY hire_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 1) AS moving_avg_3,
    ROUND(RATIO_TO_REPORT(salary) OVER (PARTITION BY dept_id), 3) AS dept_sal_share
FROM employees;
```

### 6.2 `RANGE` vs `ROWS` 수치 범위(`INTERVAL` / 숫자 오프셋) 기출 변형

```sql
-- ORDER BY salary ASC 일 때 RANGE BETWEEN 100 PRECEDING AND 100 FOLLOWING 은
-- "행 개수 ±100개"가 아니라 "현재 급여 ±100원 범위 내에 속하는 모든 사원"의 합계를 구함!
SELECT emp_name, salary,
       COUNT(*) OVER (ORDER BY salary RANGE BETWEEN 500 PRECEDING AND 500 FOLLOWING) AS similar_sal_cnt
FROM employees;
```

---

## 7. `PIVOT` / `UNPIVOT` · 정규표현식 함수 · `WITH` (CTE) 재귀 쿼리

### 7.1 행↔열 변환: `PIVOT` vs `CASE` 조건부 집계 vs `UNPIVOT`

```sql
-- 1. Oracle PIVOT: 월별(1~3월) 매출을 가로 컬럼으로 회전 (내부적으로 나머지 컬럼 기준 GROUP BY!)
SELECT *
FROM (SELECT dept_id, sales_month, amount FROM monthly_sales)
PIVOT (
    SUM(amount) FOR sales_month IN ('01' AS m01, '02' AS m02, '03' AS m03)
);

-- 2. ANSI 호환 CASE 조건부 집계 (모든 DBMS에서 동일하게 동작하는 표준 패턴)
SELECT dept_id,
       SUM(CASE WHEN sales_month = '01' THEN amount ELSE 0 END) AS m01,
       SUM(CASE WHEN sales_month = '02' THEN amount ELSE 0 END) AS m02,
       SUM(CASE WHEN sales_month = '03' THEN amount ELSE 0 END) AS m03
FROM monthly_sales
GROUP BY dept_id;

-- 3. UNPIVOT: 가로 컬럼(m01, m02, m03)을 다시 세로 행으로 전개 (기본값: EXCLUDE NULLS)
SELECT dept_id, sales_month, amount
FROM pivoted_sales
UNPIVOT INCLUDE NULLS (
    amount FOR sales_month IN (m01 AS '01', m02 AS '02', m03 AS '03')
);
```

### 7.2 Oracle / ANSI 정규표현식 4대 함수 (`REGEXP_*`)

1. **`REGEXP_LIKE(src, pattern)`**: `WHERE` 절 조건식 (예: `REGEXP_LIKE(phone, '^01[016789]-[0-9]{3,4}-[0-9]{4}$')`).
2. **`REGEXP_SUBSTR(src, pattern, pos, occurrence)`**: 패턴과 일치하는 $N$번째 부분 문자열 추출 (예: `REGEXP_SUBSTR('A,B,C', '[^,]+', 1, 2)` → `'B'`).
3. **`REGEXP_REPLACE(src, pattern, replace_str)`**: 패턴 치환/마스킹 (예: 숫자만 남기기 `REGEXP_REPLACE(tel, '[^0-9]', '')`).
4. **`REGEXP_INSTR` / `REGEXP_COUNT`**: 패턴 시작 위치(1-based) 또는 일치 횟수 반환.

- **핵심 메타문자 암기**: `^`(문자열 시작), `$`(문자열 끝), `.`(임의의 1문자), `*`(0회 이상), `+`(1회 이상), `?`(0 또는 1회), `[^abc]`(a, b, c 제외한 문자), `a|b`(OR), `(ab){2}`(그룹 2회 반복).

### 7.3 ANSI 재귀 CTE (`WITH RECURSIVE`) vs Oracle `CONNECT BY`

Oracle의 `CONNECT BY` 와 달리 ANSI SQL / PostgreSQL / SQL Server / MySQL 8+에서는 재귀 CTE(`WITH [RECURSIVE]`)로 계층형 트리를 전개합니다:

```sql
-- ANSI 표준 재귀 CTE: Anchor(루트) UNION ALL Recursive(자식 조인)
WITH RECURSIVE org_tree (emp_id, emp_name, mgr_id, lvl, path) AS (
    -- 1. Anchor Member (START WITH mgr_id IS NULL 에 해당)
    SELECT emp_id, emp_name, mgr_id, 1 AS lvl, CAST(emp_name AS VARCHAR(200))
    FROM employees
    WHERE mgr_id IS NULL
    UNION ALL
    -- 2. Recursive Member (CONNECT BY PRIOR emp_id = mgr_id 에 해당)
    SELECT e.emp_id, e.emp_name, e.mgr_id, t.lvl + 1, CONCAT(t.path, ' > ', e.emp_name)
    FROM employees e
    JOIN org_tree t ON e.mgr_id = t.emp_id
)
SELECT * FROM org_tree ORDER BY path;
```

---

## 8. SQL 성능 튜닝(인덱스 스캔 · 옵티마이저) & DCL 권한 관리(`GRANT`/`ROLE`)

### 8.1 인덱스(B-Tree) 사용 불가(Index Suppression) 5대 안티패턴

인덱스가 생성되어 있어도 `WHERE` 절을 잘못 작성하면 옵티마이저가 인덱스를 타지 못하고 **Full Table Scan** 으로 빠집니다:
1. **인덱스 컬럼 가공**: `WHERE SUBSTR(emp_no, 1, 6) = '900101'` ❌ → `WHERE emp_no LIKE '900101%'` ✅ / `WHERE sal * 12 = 6000` ❌ → `WHERE sal = 6000 / 12` ✅.
2. **묵시적 형변환 (Implicit Type Conversion)**: `VARCHAR2` 컬럼 `cust_id` 에 `WHERE cust_id = 12345` 처럼 숫자를 비교하면 Oracle이 컬럼에 `TO_NUMBER(cust_id)` 를 씌워 인덱스 무력화! 반드시 `'12345'` 따옴표 일치.
3. **부정형 조건**: `!=`, `<>`, `NOT IN`, `IS NOT NULL` 은 대부분 인덱스 범위 스캔 불가.
4. **`LIKE '%검색어'`** (선행 와일드카드 `%`): B-Tree는 왼쪽(Prefix) 기준 정렬이므로 앞이 `%` 면 인덱스 탐색 불가(`'검색어%'` 만 Index Range Scan 가능).
5. **복합 인덱스 선두 컬럼 누락**: `(dept_id, job_id)` 인덱스에서 `WHERE job_id = 'DEV'` 만 조회하면 원칙적으로 Index Range Scan 불가(단, Skip Scan 예외 존재).

### 8.2 DCL (`GRANT`, `REVOKE`, `WITH GRANT OPTION` vs `WITH ADMIN OPTION`)

| 구분 | **`WITH GRANT OPTION`** (객체 권한) | **`WITH ADMIN OPTION`** (시스템 권한 / Role) |
| :--- | :--- | :--- |
| **적용 대상** | 테이블/뷰에 대한 `SELECT`, `INSERT`, `UPDATE` 등 | `CREATE TABLE`, `CREATE SESSION` 또는 `ROLE` |
| **회수(`REVOKE`) 시 연쇄 효과** | A → B → C 로 부여 후 A가 B의 권한을 `REVOKE` 하면 **C의 권한도 함께 연쇄 회수(Cascade)!** | A → B → C 부여 후 A가 B를 `REVOKE` 해도 **C의 권한은 회수되지 않고 살아남음!** |

---

## 9. Domain 3 고난도 그룹함수 · 계층형 · Top-N 실전 기출 변형 풀이

```sql
-- [기출 1] GROUPING SETS와 ROLLUP/CUBE 등가 변환 공식 암기!
-- GROUP BY ROLLUP(A, B)         == GROUP BY GROUPING SETS((A, B), (A), ())
-- GROUP BY CUBE(A, B)           == GROUP BY GROUPING SETS((A, B), (A), (B), ())
-- GROUP BY A, ROLLUP(B, C)      == GROUP BY GROUPING SETS((A, B, C), (A, B), (A))  -- () 총계 없음!
-- GROUP BY GROUPING SETS((A, B), A, ()) == ROLLUP(A, B)

-- [기출 2] GROUPING_ID(A, B) 비트 연산: NULL(소계)=1, 일반값=0 으로 2진수 변환!
-- (A=일반값, B=일반값) -> 00(2) = 0
-- (A=일반값, B=소계NULL)-> 01(2) = 1
-- (A=소계NULL, B=일반값)-> 10(2) = 2
-- (A=총계NULL, B=총계NULL)-> 11(2) = 3

-- [기출 3] 계층형 질의에서의 무한 루프(ORA-01436) 방지 및 가지치기 순서
SELECT LEVEL, emp_id, mgr_id, CONNECT_BY_ISCYCLE
FROM emp_cycle
START WITH emp_id = 100
CONNECT BY NOCYCLE PRIOR emp_id = mgr_id;  -- NOCYCLE 로 순환 참조 오류 방지!
```

- **계층형 질의 실행 순서 함정**: `START WITH` → `CONNECT BY` (여기서 쓴 조건은 **자식 노드 전개 자체를 중단**시킴!) → **`WHERE`** (전개가 다 끝난 결과 행에서 최종 필터링만 수행, 자식 행은 살아남을 수 있음!).
- **Top-N `WITH TIES` (ANSI / Oracle 12c+)**: `ORDER BY sal DESC FETCH FIRST 3 ROWS WITH TIES` 는 3등과 동점인 급여가 더 있다면 4번째, 5번째 행까지 모두 포함해 반환합니다 (`RANK() <= 3` 과 유사!).

---

## 10. PL/SQL 절차형 SQL (프로시저 · 함수 · 트리거) & 동적 실행계획 튜닝

SQLD 2과목 마지막 단원인 **절차형 SQL(Procedural SQL)** 은 시험에서 1~2문항씩 꾸준히 출제되므로 3가지 객체의 차이를 정확히 구분해야 합니다.

| 구분 | **Stored Procedure (저장 프로시저)** | **User-Defined Function (사용자 정의 함수)** | **Trigger (트리거)** |
| :--- | :--- | :--- | :--- |
| **호출 방식** | `EXECUTE` / `CALL` 로 독립 실행 | SQL 문장(`SELECT`, `WHERE`) 내부에서 표현식으로 호출 | 특정 테이블에 `INSERT/UPDATE/DELETE` 이벤트 발생 시 **자동 실행** |
| **반환값 (`RETURN`)** | 선택적 (`OUT` 파라미터로 여러 개 반환 가능) | **반드시 단일값 `RETURN` 필수!** | 반환값 없음 |
| **트랜잭션 제어 (`COMMIT`/`ROLLBACK`)** | **가능** | 불가 (SQL 쿼리 도중 상태 변경 금지) | **원칙적 불가** (`AUTONOMOUS_TRANSACTION` 예외 외 금지) |
| **주요 활용처** | 대량 일괄 배치 처리, 다단계 비즈니스 트랜잭션 | 복잡한 세금/할인율 계산 로직 캡슐화 | 감사 로그 자동 적재, 파생 반정규화 컬럼 동기화 |

### 10.1 옵티마이저 & 인덱스 스캔 유형(Index Scan vs Table Full Scan)

1. **Index Unique Scan**: `PK` 또는 `UNIQUE` 인덱스가 걸린 컬럼을 `=` 조건으로 단 1건 조회할 때(가장 빠름).
2. **Index Range Scan**: 비고유(Non-Unique) 인덱스 `=` 조건, `LIKE 'ABC%'`, `BETWEEN` 범위 조회 시 루트 → 브랜치 → 리프 블록을 따라 수평 스캔.
3. **Index Full Scan**: 인덱스 전체를 처음부터 끝까지 읽음(`ORDER BY` 정렬 부하 제거용).
4. **Index Fast Full Scan (IFFS)**: 인덱스 리프 블록만 Multi-Block I/O로 병렬 스캔(인덱스 컬럼만으로 `COUNT(*)` 등을 처리할 때 테이블 본문 액세스 없이 초고속 처리 — 단, 정렬 순서 보장 안 됨).
5. **Table Full Scan (FTS) 이 오히려 유리한 경우**: 테이블 전체 행의 **15~20% 이상**을 읽어야 할 때는 인덱스를 경유한 랜덤 I/O(Single-Block Read)보다 테이블을 통째로 Multi-Block Read 하는 Full Scan 이 훨씬 빠릅니다!

---

## 11. Domain 3 고난도 SQL 추적 트레이스 & 결과 계산 연습 Lab

```sql
-- [실전 계산 문제 1] 아래 데이터에 대해 LEAD / LAG 및 NTILE / PERCENT_RANK 계산
-- T_SALES(dt, amt): ('01', 100), ('02', 200), ('03', 200), ('04', 400)
SELECT
    dt,
    amt,
    LAG(amt, 2, -1) OVER (ORDER BY dt)          AS lag_2,      -- 결과: -1, -1, 100, 200
    NTILE(3) OVER (ORDER BY amt ASC, dt ASC)    AS bucket,     -- 4건을 3등분 -> 2, 1, 1개 -> 1, 1, 2, 3
    CUME_DIST() OVER (ORDER BY amt ASC)         AS cume_d,     -- 100: 1/4=0.25, 200: 3/4=0.75, 200: 3/4=0.75, 400: 4/4=1.0
    PERCENT_RANK() OVER (ORDER BY amt ASC)      AS pct_rnk     -- 100: (1-1)/3=0, 200: (2-1)/3=0.333, 400: (4-1)/3=1.0
FROM t_sales;

-- [실전 계산 문제 2] GROUP BY GROUPING SETS 결과 행 수 예측하기
-- 부서(dept) 3개 × 직무(job) 4개 (모든 조합에 데이터가 있다고 가정)
-- 1) GROUP BY ROLLUP(dept, job)              -> (3*4) + 3 + 1 = 16행
-- 2) GROUP BY CUBE(dept, job)                -> (3*4) + 3 + 4 + 1 = 20행
-- 3) GROUP BY GROUPING SETS(dept, job, ())   -> 3 + 4 + 1 = 8행! ((dept, job) 상세 조합이 없음에 주의!)
```

- **시험 함정 체크**: `SELECT ... FROM emp START WITH mgr_id IS NULL CONNECT BY PRIOR emp_id = mgr_id` 에서 **`SYS_CONNECT_BY_PATH(ename, '/')`** 를 쓸 때, 루트 앞에도 구분자 `/` 가 붙어 `'/KING/JONES/SCOTT'` 형태로 출력된다는 점과, 컬럼 값 자체에 구분자 `/` 가 들어있으면 에러가 난다는 점을 반드시 기억하세요!
- **윈도우 함수 vs `GROUP BY` 실행 순서**: 윈도우 함수는 **`WHERE`, `GROUP BY`, `HAVING` 이 모두 실행된 뒤 `SELECT` 단계에서** 계산됩니다! 따라서 `WHERE ROW_NUMBER() OVER (...) = 1` 은 문법 오류이며, 반드시 인라인 뷰(`FROM (SELECT ..., ROW_NUMBER() OVER (...) AS rn FROM tbl) WHERE rn = 1`)로 감싸야 합니다!
- **Oracle `CONNECT_BY_ROOT` & `CONNECT_BY_ISLEAF`**: `CONNECT_BY_ROOT col` 은 현재 행의 최상위 루트 행 값을 반환하고, `CONNECT_BY_ISLEAF` 는 자식이 없는 말단(Leaf) 노드이면 `1`, 자식이 있으면 `0` 을 반환합니다. 반면 `ORDER BY` 를 일반 형태로 쓰면 트리 계층 순서가 망가지므로 반드시 **`ORDER SIBLINGS BY`** 를 써야 부모-자식 들여쓰기 구조를 유지한 채 같은 형제끼리만 정렬됩니다.
- **그룹별 집계 + 윈도우 함수 중첩 (`SUM(SUM(sal)) OVER (...)`)**: `GROUP BY dept_id` 로 부서별 합계 `SUM(sal)` 을 먼저 구한 쿼리에서 `SUM(SUM(sal)) OVER ()` 를 작성하면, `GROUP BY` 결과가 윈도우 함수로 넘어가 **각 부서 매출과 전체 총매출 대비 비중**을 서브쿼리 없이 단일 쿼리로 산출할 수 있습니다! (실무·시험 고난도 단골 패턴!)
