# Domain 2: SQL 기본, 조인 및 서브쿼리 (30%)

- **OUTER JOIN 함정**: `LEFT JOIN ... ON ... AND B.col = 1`은 왼쪽 행 유지 / `WHERE B.col = 1`은 미매칭 NULL 행을 제거해 `INNER JOIN`화됨.
- **`NOT IN` + NULL 함정**: 서브쿼리에 `NULL`이 1건이라도 있으면 결과 **0건** → `NOT EXISTS` 사용!
- **`DELETE` vs `TRUNCATE` vs `DROP`**: `DELETE`(DML, 롤백 가능) / `TRUNCATE`(DDL, 전체 삭제, 롤백 불가) / `DROP`(DDL, 구조까지 삭제).
