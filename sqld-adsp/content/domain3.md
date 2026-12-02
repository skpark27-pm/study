# Domain 3: 윈도우 함수, 그룹함수 및 계층형 질의 (20%)

- **동점 순위(100, 100, 90)**: `RANK()` = `1, 1, 3` / `DENSE_RANK()` = `1, 1, 2` / `ROW_NUMBER()` = `1, 2, 3`.
- **`ROWS` vs `RANGE`**: `ROWS`는 물리적 행 수, `RANGE`는 `ORDER BY` 동일 값 묶음(기본값).
- **`ROLLUP(A,B)`**: `(A,B), (A), ()` (인수 순서 중요) / **`CUBE(A,B)`**: `(A,B), (A), (B), ()` / **`GROUPING SETS(A,B)`**: `(A), (B)`.
