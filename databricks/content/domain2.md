# Domain 2: Delta Lake 3.x 내부 구조 및 성능 최적화 (25%)

- **Liquid Clustering (`CLUSTER BY AUTO`)**: 기존 `PARTITIONED BY` + `ZORDER BY`를 대체하는 2026 표준. 증분 클러스터링 및 키 변경 시 전체 테이블 재작성 불필요.
- **Deletion Vectors (Merge-on-Read)**: 1행 `DELETE`/`UPDATE`/`MERGE` 시 Parquet 파일 전체를 다시 쓰지 않고 삭제 비트맵만 마킹해 쓰기 대폭 가속.
- **`VACUUM` 기본 7일(168시간)**: 실행 후 보존 기간 이전 버전으로 **Time Travel 복구 불가**.
