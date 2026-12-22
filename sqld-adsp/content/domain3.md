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

---

## 12. 윈도우 함수 Default Frame 함정 · 분석 함수 정밀 수치 추적(Trace) Lab

### 12.1 `ORDER BY` 유무에 따른 Default Window Frame 결정적 차이

윈도우 함수의 `OVER (...)` 절 안에서 `ROWS` 나 `RANGE` 프레임을 명시하지 않았을 때, **`ORDER BY` 절이 있는지 없는지에 따라 기본 프레임(Default Frame)이 완전히 달라집니다.** 이 규칙을 모르면 `SUM()`, `AVG()`, `LAST_VALUE()` 결과 예측 문제에서 반드시 오답을 고르게 됩니다.

| `OVER (...)` 작성 형태 | 암시적 기본 프레임 (Default Frame) | 계산 결과 및 핵심 함정 |
| :--- | :--- | :--- |
| `SUM(sal) OVER (PARTITION BY dept)` | 프레임 전체 (`UNBOUNDED PRECEDING` ~ `UNBOUNDED FOLLOWING`) | 파티션 내 **전체 행의 합계**가 모든 행에 동일하게 출력됨 |
| `SUM(sal) OVER (PARTITION BY dept ORDER BY sal)` | **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`** | 현재 행까지의 누적합! 단, **`RANGE` 이므로 `sal` 이 같은 동점자(Peer) 행들은 한꺼번에 묶여서 동일 누적합**으로 계산됨! |
| `SUM(sal) OVER (PARTITION BY dept ORDER BY sal ROWS UNBOUNDED PRECEDING)` | `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` | 물리적 행 기준 1행씩 순차 누적합! 동점자가 있어도 행마다 다른 누적값이 출력됨 |
| `LAST_VALUE(ename) OVER (PARTITION BY dept ORDER BY sal)` | **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`** | **치명적 함정!** 파티션의 진짜 마지막 값이 아니라 **현재 행(또는 동점자 중 마지막)의 값**이 나옴! |

```sql
-- [실전 정석] 파티션 내 최고 급여자 이름(LAST_VALUE)을 모든 행에 정확히 출력하려면?
SELECT ename, sal,
       LAST_VALUE(ename) OVER (
           PARTITION BY deptno ORDER BY sal
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING -- 끝까지 프레임 확장 필수!
       ) AS top_earner_in_dept
FROM emp;
```

### 12.2 `RANGE BETWEEN` 숫자 오프셋 · `INTERVAL` 오프셋 정밀 Trace

`ROWS` 는 물리적 행 개수(`N PRECEDING`)를 세지만, `RANGE` 는 **`ORDER BY` 기준 컬럼의 논리적 값 차이**로 범위를 잡습니다.

- **숫자형 오프셋**: `SUM(sal) OVER (ORDER BY sal RANGE BETWEEN 500 PRECEDING AND 500 FOLLOWING)` 은 현재 행 급여가 `2000` 이라면 급여가 `[1500, 2500]` 구간에 속하는 모든 행을 합산합니다.
- **날짜/시간형 오프셋 (`INTERVAL`)**: `AVG(amt) OVER (ORDER BY order_dt RANGE BETWEEN INTERVAL '7' DAY PRECEDING AND CURRENT ROW)` 는 중간에 매출이 `0` 인 날짜가 빠져 행 수가 일정하지 않아도 정확히 **최근 7일 이동평균**을 계산합니다(`ROWS 6 PRECEDING` 은 결측일 시 7일 이전 행까지 잘못 끌고 오는 오류 발생!).
- **제약 조건**: `RANGE BETWEEN 값 PRECEDING` 처럼 숫자/시간 간격을 지정할 때는 `ORDER BY` 절에 **반드시 1개의 숫자형 또는 날짜형 컬럼만** 와야 합니다(문자열이나 복수 컬럼 시 문법 오류!).

### 12.3 비율 · 위치 · 분위수 함수 정밀 수치 Trace 테이블

부서 `D10` 에 5명의 사원 급여가 정렬된 상태로 `[100, 200, 200, 300, 400]`(총합 `1200`)일 때, 각 분석 함수의 정확한 반환값을 행 단위로 추적해 봅시다.

| 행 | `sal` | `RANK()` | `DENSE_RANK()` | `ROW_NUMBER()` | `PERCENT_RANK()`<br>`(rank-1)/(N-1)` | `CUME_DIST()`<br>`cnt(<=cur)/N` | `RATIO_TO_REPORT(sal)`<br>`sal/SUM(sal)` | `NTILE(3)` | `NTH_VALUE(sal, 2)`<br>(전체 프레임 기준) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `100` | `1` | `1` | `1` | `0 / 4 = 0.00` | `1 / 5 = 0.20` | `100 / 1200 = 0.0833` | **`1`** | `200` |
| 2 | `200` | `2` | `2` | `2` | `1 / 4 = 0.25` | **`3 / 5 = 0.60`** | `200 / 1200 = 0.1667` | **`1`** | `200` |
| 3 | `200` | `2` | `2` | `3` | `1 / 4 = 0.25` | **`3 / 5 = 0.60`** | `200 / 1200 = 0.1667` | **`2`** | `200` |
| 4 | `300` | `4` | `3` | `4` | `3 / 4 = 0.75` | `4 / 5 = 0.80` | `300 / 1200 = 0.2500` | **`2`** | `200` |
| 5 | `400` | `5` | `4` | `5` | `4 / 4 = 1.00` | `5 / 5 = 1.00` | `400 / 1200 = 0.3333` | **`3`** | `200` |

> **[수치 Trace 4대 시험 포인트]**
> 1. **`PERCENT_RANK()`**: 첫 행은 항상 `0` (`(1-1)/(N-1)`), 마지막 행(단독 1위 아닌 꼴찌)은 `1`. 단, 총 1행뿐이면 `0` 반환. 분모는 **`N - 1`**!
> 2. **`CUME_DIST()`**: 현재 행 이하(`<=`)의 누적 건수 비율이므로 `0` 이 절대 나오지 않고(`> 0`), 마지막 행은 항상 `1.0`. 특히 **2행과 3행이 동점(`200`)이면 둘 다 `3 / 5 = 0.60`** 으로 나옵니다!
> 3. **`NTILE(K)`**: 전체 `N = 5` 행을 `K = 3` 개 버킷으로 나눌 때 몫 `1`, 나머지 `2` 이므로 **앞쪽 2개 버킷에 1건씩 더 배정**(`2개, 2개, 1개`)됩니다.
> 4. **`RATIO_TO_REPORT(col)`**: **Oracle 전용** 함수로 `OVER` 절 안에 **`ORDER BY` 를 쓸 수 없으며**, `PARTITION BY` 만 허용됩니다! (SQL Server/ANSI에서는 `sal / SUM(sal) OVER (PARTITION BY ...)` 로 대체)

---

## 13. 재귀 CTE(Recursive WITH) vs Oracle `CONNECT BY` 계층형 질의 완전 해부

### 13.1 ANSI 표준 Recursive CTE (`WITH` Anchor + `UNION ALL` + Recursive Member)

Oracle 11gR2+, SQL Server, PostgreSQL 등 모든 현대 DBMS에서 계층 트리를 전개하는 ANSI 표준 구문입니다.

```sql
WITH emp_tree (empno, ename, mgr, lvl, path_str) AS (
    -- 1. Anchor Member (비재귀/루트 시작점): CONNECT BY의 START WITH 역할
    SELECT empno, ename, mgr, 1 AS lvl, CAST(ename AS VARCHAR2(200))
    FROM emp
    WHERE mgr IS NULL
    UNION ALL   -- 반드시 UNION ALL 사용! (SQL Server/ANSI는 UNION 금지)
    -- 2. Recursive Member (재귀 호출부): 부모(emp_tree)와 자식(emp) 조인
    SELECT c.empno, c.ename, c.mgr, p.lvl + 1, p.path_str || '/' || c.ename
    FROM emp_tree p
    JOIN emp c ON c.mgr = p.empno
)
SEARCH DEPTH FIRST BY empno SET sort_seq   -- 깊이 우선 탐색 순서 부여 (ANSI/Oracle)
CYCLE empno SET is_cycle TO 'Y' DEFAULT 'N' -- 순환 참조 무한루프 방지!
SELECT lvl, LPAD(' ', (lvl - 1) * 2) || ename AS tree_view, path_str, is_cycle
FROM emp_tree
ORDER BY sort_seq;
```

- **SQL Server 주의**: SQL Server에서는 `SEARCH DEPTH FIRST` 나 `CYCLE` 절 대신 `MAXRECURSION 100` 옵션(`OPTION (MAXRECURSION 50)`)으로 무한 루프를 제한합니다(기본 최대 100단계, `0` 은 무제한).

### 13.2 Oracle `CONNECT BY` 계층형 질의 6대 핵심 키워드 & 가지치기(Pruning) 순서

Oracle 계층형 질의의 가장 큰 오답 함정은 **`START WITH / CONNECT BY` 와 `WHERE` 절의 실행 순서**입니다.

1. **실행 순서 3단계**: ① `FROM`(조인 포함) → ② `START WITH` & `CONNECT BY`(계층 트리 전개) → ③ **`WHERE` 절 필터링**!
2. **가지치기(Pruning)의 결정적 차이**:
   - **`CONNECT BY` 절 안에 조건 추가**: `CONNECT BY PRIOR empno = mgr AND deptno = 10` → 트리 전개 도중에 `deptno != 10` 인 노드를 만나면 **그 노드와 그 아래 모든 자식·손자 서브트리 전체를 아예 전개하지 않고 잘라버립니다(Pruning)**.
   - **`WHERE` 절 안에 조건 추가**: `CONNECT BY PRIOR empno = mgr WHERE deptno = 10` → 전체 트리를 끝까지 다 전개해 놓은 뒤, 마지막에 `deptno != 10` 인 행만 쏙 골라내어 버립니다! 따라서 중간 상사가 `deptno = 20` 이고 그 부하 직원이 `deptno = 10` 이라면, **상사는 사라지고 부하 직원은 결과에 살아남습니다**!
3. **`PRIOR` 위치 공식**:
   - **순방향 (Top-Down, 부모 → 자식)**: `CONNECT BY PRIOR 자식조인될_부모PK = 자식의FK` → 예: `CONNECT BY PRIOR empno = mgr` (`PRIOR` 가 붙은 `empno` 가 이전 행=부모의 값!)
   - **역방향 (Bottom-Up, 자식 → 부모)**: `CONNECT BY empno = PRIOR mgr` (`PRIOR mgr` 즉 이전 행=자식의 상사번호가 다음 행의 사원번호와 같음!)
4. **핵심 의사컬럼 & 함수**:
   - `LEVEL`: 루트 `1`, 자식 `2`, 손자 `3` ...
   - `CONNECT_BY_ROOT col`: 현재 행이 속한 최상위 루트 행의 컬럼값 반환.
   - `SYS_CONNECT_BY_PATH(col, '구분자')`: 루트부터 현재 노드까지 경로 문자열 연결(항상 선두에 구분자가 붙음).
   - `CONNECT_BY_ISLEAF`: 하위 자식이 없는 최하단 말단 노드면 `1`, 자식이 있으면 `0`.
   - `NOCYCLE` & `CONNECT_BY_ISCYCLE`: 순환 데이터(`A → B → A`)로 인한 `ORA-01436` 에러를 막기 위해 `CONNECT BY NOCYCLE PRIOR ...` 를 지정하면 순환 직전에 멈추고 해당 행의 `CONNECT_BY_ISCYCLE` 을 `1` 로 표시합니다.

---

## 14. SQLD 2과목 고난도 Trace 실전 모의고사 5선 (`ROLLUP` · `GROUPING_ID` · Top-N)

### 문제 1. `ROLLUP` 내 괄호 결합 컬럼 `ROLLUP(A, (B, C))` 소계 행 수 계산
> **[상황]** `SALES` 테이블에 `A`(연도: 2종류), `B`(지역: 3종류), `C`(상품군: 4종류)가 모든 조합(`2 × 3 × 4 = 24행`)으로 들어있다. 다음 두 쿼리의 출력 행 수 차이는?
> - 쿼리 1: `SELECT A, B, C, SUM(amt) FROM SALES GROUP BY ROLLUP(A, B, C);`
> - 쿼리 2: `SELECT A, B, C, SUM(amt) FROM SALES GROUP BY ROLLUP(A, (B, C));`

- **Trace 분석**:
  - **쿼리 1 (`ROLLUP(A, B, C)`)**: 4가지 그룹핑 수준을 생성합니다 → `(A, B, C)` `[24행]` + `(A, B)` `[2×3=6행]` + `(A)` `[2행]` + `()` `[1행]` = **총 `33` 행**.
  - **쿼리 2 (`ROLLUP(A, (B, C))`)**: `(B, C)` 가 괄호로 묶여 **하나의 단일 단위**로 취급되므로 `A` 별 `B` 소계가 생성되지 않습니다! 생성되는 그룹핑 수준은 3가지입니다 → `(A, B, C)` `[24행]` + `(A)` `[2행]` + `()` `[1행]` = **총 `27` 행**.
- **정답 및 해설**: `33 - 27 = 6행` 차이! (실전에서는 `ROLLUP(A, (B, C))` 가 `GROUPING SETS((A, B, C), (A), ())` 와 완전히 동일함을 기억하면 절대 틀리지 않습니다.)

### 문제 2. `GROUPING_ID(dept, job)` 비트마스크 계산 Trace
> **[상황]** 아래 쿼리 실행 시 `(dept = 'IT', job = NULL [소계행])` 행과 `(dept = NULL, job = NULL [총계행])` 행의 `gid` 값과 출력 라벨은?
> ```sql
> SELECT dept, job, GROUPING_ID(dept, job) AS gid, SUM(sal)
> FROM emp GROUP BY CUBE(dept, job);
> ```

- **Trace 분석**:
  - `GROUPING(col)` 은 해당 컬럼이 집계(`ROLLUP/CUBE`)로 묶여 `NULL` 이 되었으면 **`1`**, 일반 데이터 행이면 **`0`** 을 반환합니다.
  - `GROUPING_ID(c1, c2)` 는 각 인자의 `GROUPING()` 값을 **왼쪽부터 2진수 비트**로 이어 붙여 10진수로 변환합니다 (`2^1 × GROUPING(c1) + 2^0 × GROUPING(c2)`):
    - `(dept='IT', job='DEV')` 상세 행: 이진수 `00₂` → **`0`**
    - `(dept='IT', job=NULL)` 부서 소계: `dept` 는 참여(`0`), `job` 은 집계(`1`) → 이진수 `01₂` → **`1`**
    - `(dept=NULL, job='DEV')` 직무 소계: `dept` 는 집계(`1`), `job` 은 참여(`0`) → 이진수 `10₂` → **`2`**
    - `(dept=NULL, job=NULL)` 전체 총계: 둘 다 집계(`1`) → 이진수 `11₂` → **`3`**
- **핵심 활용**: `HAVING GROUPING_ID(dept, job) IN (1, 3)` 처럼 원하는 소계·총계 레벨만 골라낼 수 있습니다!

### 문제 3. `FETCH FIRST N ROWS WITH TIES` vs `ROWNUM` Top-N 결과 비교
> **[상황]** `SCORE` 테이블의 점수 6건이 `[95, 90, 90, 85, 85, 80]` 이다. 다음 두 쿼리의 반환 행 수와 마지막 행 점수는?
> - 쿼리 A: `SELECT * FROM (SELECT score FROM SCORE ORDER BY score DESC) WHERE ROWNUM <= 3;`
> - 쿼리 B: `SELECT score FROM SCORE ORDER BY score DESC FETCH FIRST 3 ROWS WITH TIES;`

- **Trace 분석**:
  - **쿼리 A**: 정렬된 6행 `[95, 90, 90, 85, 85, 80]` 에서 물리적으로 위에서 3행만 자르므로 `[95, 90, 90]` **3행** 반환.
  - **쿼리 B**: `ORDER BY score DESC` 기준 상위 3번째 행의 값이 **`90`** 이며, `WITH TIES` 는 3번째 행과 동점인 행을 모두 포함합니다. 여기서는 2등(`90`), 3등(`90`)까지가 동점이고 4번째(`85`)는 동점이 아니므로 역시 **3행**입니다.
  - **반전 변형**: 만약 점수가 `[95, 90, 85, 85, 85, 80]` 이었다면? `ROWNUM <= 3` 은 `[95, 90, 85]` **3행**, 반면 `FETCH FIRST 3 ROWS WITH TIES` 는 3번째 값 `85` 와 동점인 4·5번째 행까지 모두 포함해 **`[95, 90, 85, 85, 85]` 5행**을 반환합니다! (`OFFSET 2 ROWS FETCH NEXT 3 ROWS ONLY` 구문과도 결합 출제됨.)

### 문제 4. `SUM(sal) OVER (ORDER BY sal)` 동점자 누적합 함정
> **[상황]** `T_SAL` 테이블에 4명의 급여가 `[100, 200, 200, 300]` 일 때, `SELECT sal, SUM(sal) OVER (ORDER BY sal) AS r_sum, SUM(sal) OVER (ORDER BY sal ROWS UNBOUNDED PRECEDING) AS row_sum FROM T_SAL;` 실행 결과는?

- **Trace 분석**:
  - `r_sum`: `ROWS/RANGE` 생략 + `ORDER BY` 존재 → 기본 프레임은 **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`**!
    - `100` 행: `100`
    - 첫 번째 `200` 행: `sal <= 200` 인 행이 3개(`100, 200, 200`)이므로 **`500`**!
    - 두 번째 `200` 행: 동일하게 **`500`**!
    - `300` 행: `800`
  - `row_sum`: 명시적으로 `ROWS` 를 지정했으므로 물리적 행 순서대로 `100`, **`300`**, **`500`**, `800` 이 출력됩니다!

### 문제 5. `CONNECT BY` 에서 `WHERE` vs `CONNECT BY` 내 조건 가지치기
> **[상황]** 조직도 `ORG` 가 `1(대표) → 2(개발본부, 제외대상 'X') → 3(백엔드팀) → 4(데이터파트)` 와 `1(대표) → 5(영업본부) → 6(법인영업팀)` 구조일 때:
> - 쿼리 1: `SELECT org_id FROM ORG START WITH parent_id IS NULL CONNECT BY PRIOR org_id = parent_id AND org_id <> 2;`
> - 쿼리 2: `SELECT org_id FROM ORG WHERE org_id <> 2 START WITH parent_id IS NULL CONNECT BY PRIOR org_id = parent_id;`

- **Trace 분석**:
  - **쿼리 1**: `CONNECT BY` 절에 `org_id <> 2` 가 있으므로 `1` 에서 `2` 로 내려갈 때 연결이 끊깁니다! 그 결과 `2` 뿐만 아니라 `2` 의 자식인 **`3`, `4` 까지 통째로 전개되지 않아** 출력은 `{1, 5, 6}` (3행)!
  - **쿼리 2**: 먼저 전체 트리 `{1, 2, 3, 4, 5, 6}` 를 끝까지 전개한 다음, 마지막 `WHERE org_id <> 2` 로 `2` 번 행만 걸러내므로 출력은 **`{1, 3, 4, 5, 6}` (5행)** 입니다! (단, 만약 `START WITH org_id <> 2` 였고 `2` 가 루트였다면 시작부터 제외되어 하위 노드도 안 나옴에 유의.)

### 14.1 윈도우 함수 · 계층형 · 옵티마이저 실전 함정 8대 체크리스트

1. **`GROUPING SETS` 내 괄호 결합 `GROUPING SETS((A, B), C, ())`**:
   - `(A, B)` 는 한 묶음의 단일 그룹 조합이므로 `A` 별 `B` 집계를 1회 수행하고, `C` 단독 집계를 1회, 전체 총계 `()` 를 1회 수행해 총 3가지 그룹핑 수준을 합칩니다 (`GROUP BY A, B UNION ALL GROUP BY C UNION ALL ...` 과 등가).
2. **`LAG(col, offset, default)` & `LEAD(col, offset, default)`**:
   - 2번째 인자(`offset`) 생략 시 기본값 `1`, 3번째 인자(`default`) 생략 시 기본값 `NULL` 입니다. 예를 들어 `LAG(sal, 2, 0) OVER (ORDER BY empno)` 는 파티션 첫 번째·두 번째 행처럼 2칸 앞 행이 없으면 `NULL` 대신 **`0`** 을 반환합니다.
3. **계층형 더미 숫자/날짜 생성 트릭 (`CONNECT BY LEVEL <= N`)**:
   - `SELECT LEVEL AS num FROM DUAL CONNECT BY LEVEL <= 12;` 는 `START WITH` 없이도 `1` 부터 `12` 까지 12행의 연속 숫자를 생성합니다. (단, 테이블이 1행인 `DUAL` 이 아닌 다중 행 테이블에 `PRIOR` 없이 `CONNECT BY LEVEL <= 3` 을 쓰면 행 수가 $M^1 + M^2 + M^3$ 으로 기하급수 폭발하는 치명적 함정이 있습니다!)
4. **Oracle 집계 극값 추출 `KEEP (DENSE_RANK FIRST/LAST ORDER BY ...)`**:
   - `SELECT deptno, MAX(ename) KEEP (DENSE_RANK FIRST ORDER BY sal DESC) AS top_ename FROM emp GROUP BY deptno;` 는 별도의 윈도우 함수 인라인 뷰 없이도 부서별 최고 급여자의 이름(동점 시 `MAX(ename)`)을 `GROUP BY` 한 번에 추출하는 고난도 문법입니다.
5. **실행계획 `Index Range Scan` vs `Index Full Scan` vs `Index Fast Full Scan`**:
   - **Index Range Scan**: 선두 인덱스 컬럼이 `WHERE` 조건(`=`, `BETWEEN`, `LIKE 'A%'`)에 걸렸을 때 필요한 범위만 수직+수평 탐색(정렬 보장).
   - **Index Full Scan**: 조건에 선두 컬럼이 없지만 조회 컬럼이 모두 인덱스에 있을 때 리프 블록을 처음부터 끝까지 단일 블록 I/O로 스캔(정렬 보장).
   - **Index Fast Full Scan**: `SORT` 가 필요 없을 때 멀티 블록 I/O로 인덱스 세그먼트 전체를 병렬 스캔(최빠르나 정렬 순서 미보장!).
6. **`PIVOT` 절의 컬럼명 자동 규칙**:
   - `PIVOT (SUM(amt) FOR mth IN ('01' AS M01, '02' AS M02))` 에서 별칭을 주지 않으면 `'01'`, `'02'` 가 따옴표 포함 식별자 명으로 생성되며, `PIVOT` 의 대상 테이블로 인라인 뷰를 감싸 필요한 컬럼만 넘겨야 불필요한 컬럼이 `GROUP BY` 기준에 섞여 행이 쪼개지는 현상을 막을 수 있습니다!
7. **결합 인덱스(Composite Index `(A, B)`) 선두 컬럼 누락**:
   - 인덱스가 `(deptno, job)` 순으로 생성되었을 때 `WHERE job = 'CLERK'` 만 주면 원칙적으로 **Index Range Scan 이 불가능**하고 Table Full Scan 또는 Index Skip Scan 으로 동작합니다.
8. **윈도우 함수 내 `NULL` 정렬 제어**:
   - `RANK() OVER (ORDER BY comm DESC NULLS LAST)` 처럼 `OVER` 내부 `ORDER BY` 에서도 `NULLS FIRST / LAST` 를 쓸 수 있어, 커미션이 `NULL` 인 사원이 `1위` 를 차지하는 Oracle 특유의 사고를 막을 수 있습니다.
