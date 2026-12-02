# Domain 3: Lakeflow 파이프라인, Jobs 및 DABs CI/CD (25%)

- **Streaming Table**(Append-only 증분 스트리밍, Exactly-Once) vs **Materialized View**(Gold 집계·조인 자동 재계산).
- **Expectations 3단계**: `EXPECT`(통과+경고) / `EXPECT OR DROP`(위반 행 드롭) / `EXPECT OR FAIL`(파이프라인 즉시 중단).
- **AUTO CDC (`APPLY CHANGES INTO`)**: `STORED AS SCD TYPE 1`(최신 덮어쓰기) vs `TYPE 2`(`__START_AT`/`__END_AT` 이력 보존).
