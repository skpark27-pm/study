# 📖 Databricks Data Engineer 대백과 용어사전

### Liquid Clustering (`CLUSTER BY AUTO`)
고정 파티셔닝과 Z-Order를 대체하는 Delta Lake 차세대 레이아웃 최적화. 증분 클러스터링을 지원하며 클러스터 키 변경 시 기존 데이터를 재작성할 필요가 없습니다.

### Deletion Vectors (Merge-on-Read)
`DELETE`/`UPDATE`/`MERGE` 시 Parquet 파일 전체를 복사-재작성(CoW)하지 않고 삭제된 행의 위치만 비트맵으로 기록해 쓰기 성능을 비약적으로 높이는 기능입니다.

### Auto Loader (`cloudFiles`)
Structured Streaming 기반으로 클라우드 스토리지의 신규 파일을 수백만 개 규모까지 확장성 있게 증분 적재하고 스키마 진화를 자동 처리하는 수집 엔진입니다.

### Unity Catalog & ABAC
계정(Account) 레벨 3단계 네임스페이스(`catalog.schema.table`) 통합 거버넌스. Governed Tags 기반 ABAC으로 행 필터·컬럼 마스킹을 자동 일괄 적용합니다.

### Lakeflow Declarative Pipelines (구 DLT)
Streaming Table, Materialized View, Expectations(품질 게이트), AUTO CDC(SCD Type 1/2)를 선언적으로 정의해 자동 오케스트레이션하는 파이프라인 프레임워크입니다.
