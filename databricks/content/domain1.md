# Domain 1: 데이터 수집, Structured Streaming 및 Medallion (25%)

- **Auto Loader (`cloudFiles`)**: 수백만 파일 이상 대규모 증분 수집, 파일 알림 모드, 자동 스키마 추론·진화.
- **`COPY INTO`**: 수천 파일 이하 소규모·일회성 멱등 SQL 배치 적재.
- **`trigger(availableNow=True)`**: deprecated된 `once=True` 대체 — 가용 데이터를 여러 마이크로배치로 안전하게 나눠 처리 후 클러스터 종료.
