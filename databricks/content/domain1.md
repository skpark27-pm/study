# Domain 1: 데이터 수집, Structured Streaming 및 Medallion (25%)

> 원천 데이터를 클라우드 스토리지(S3/ADLS/GCS)에서 Lakehouse로 안정적으로 수집(Ingestion)하고, Structured Streaming과 Medallion 아키텍처를 통해 정제·집계하는 핵심 패턴을 다룹니다.

---

## 1. 배치 및 증분 수집: Auto Loader vs `COPY INTO`

시험에서 가장 빈번하게 출제되는 선택 문제 중 하나는 **"Auto Loader(`cloudFiles`)와 `COPY INTO` 중 언제 무엇을 쓰는가"** 입니다.

| 비교 항목 | **Auto Loader (`cloudFiles`)** | **`COPY INTO`** |
| :--- | :--- | :--- |
| **엔진 기반** | **Structured Streaming** (체크포인트로 상태 추적) | **SQL Idempotent Batch** (내부 파일 목록 로그 추적) |
| **권장 파일 규모** | **수백만 ~ 수억 개 이상**의 대규모·지속적 파일 유입 | **수천 개 이하**의 소규모·간헐적 배치 적재 |
| **파일 탐지 방식** | Directory Listing 또는 **File Notification** (클라우드 이벤트/큐 구독 — 고성능) | 매 실행 시 디렉터리 스캔(대규모 폴더에서 지연) |
| **스키마 추론/진화** | **`cloudFiles.schemaLocation`** + `schemaEvolutionMode` 로 자동 추론·진화 | 기본 스키마 고정(`mergeSchema` 옵션 제한적 지원) |
| **실행 방식** | 연속 스트리밍 또는 `trigger(availableNow=True)` 로 배치처럼 실행 | `CREATE JOB` 스케줄 또는 수동 SQL 실행 |

```python
# Auto Loader (cloudFiles) 실전 PySpark 코드 — Incremental Batch 패턴
(spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", "/Volumes/prod/raw/checkpoints/events_schema")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
    .load("/Volumes/prod/raw/landing/events/")
  .writeStream
    .option("checkpointLocation", "/Volumes/prod/raw/checkpoints/events_cp")
    .option("mergeSchema", "true")
    .trigger(availableNow=True)  # 가용 데이터를 여러 마이크로배치로 안전 처리 후 종료
    .toTable("prod.bronze.events_raw"))
```

```sql
-- 소규모 일회성/간헐적 적재용 COPY INTO 예시 (멱등성 보장: 이미 적재된 파일은 자동 스킵)
COPY INTO prod.bronze.lookup_codes
FROM '/Volumes/prod/raw/landing/codes/'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');
```

> **🎯 실전/시험 함정**: `trigger(once=True)` 는 대용량 백로그 데이터를 **단 하나의 거대한 마이크로배치**로 처리하려다 OOM(Out-Of-Memory)을 유발할 수 있어 **Deprecated** 되었습니다. 시험에서 배치 비용 절감형 증분 스트리밍을 물으면 항상 **`trigger(availableNow=True)`** 가 정답입니다.

---

## 2. Structured Streaming 핵심: Output Mode · Watermark · State

### 3대 Output Mode 비교

| Output Mode | 동작 방식 | 지원 연산 | 주요 활용처 |
| :--- | :--- | :--- | :--- |
| **`append`** *(기본값)* | 마지막 트리거 이후 **새로 추가된 행만** 싱크에 기록 | 단순 변환(`select`, `filter`), Watermark가 있는 시간 윈도우 집계 | Bronze/Silver 적재, Append-only 로그 |
| **`complete`** | 매 트리거마다 **전체 집계 결과 테이블 전체**를 다시 기록 | **집계(Aggregation)** 쿼리 필수 (비집계 쿼리 불가) | 소규모 Gold 대시보드 요약 테이블 |
| **`update`** | 마지막 트리거 이후 **값이 변경된 집계 행만** 출력 | 집계 및 상태 저장 연산 (`MERGE` 싱크와 결합) | `foreachBatch` + Delta `MERGE` Upsert |

### Watermarking (지연 데이터 처리와 상태 메모리 정리)

무한 스트림에서 `groupBy(window("event_time", "10 minutes"))` 같은 상태 저장(Stateful) 집계를 수행하면, 무한정 메모리가 증가합니다. **`withWatermark("event_time", "30 minutes")`** 를 지정하면:
- 현재까지 관측된 최대 `event_time - 30분` 보다 **늦게 도착한(Late-arriving)** 데이터는 폐기(Drop)하고,
- 해당 윈도우의 상태(State Store)를 메모리에서 안전하게 정리(Eviction)합니다.

---

## 3. Medallion Architecture (Bronze → Silver → Gold)

| 계층 | 역할 및 설계 원칙 | 주요 변환 작업 | 데이터 보존 / 품질 |
| :--- | :--- | :--- | :--- |
| **Bronze (Raw)** | 원천 시스템의 **원본 데이터 무손실(Append-Only)** 보존 | 메타데이터 추가(`_ingested_at`, `_metadata.file_path`), 최소한의 타입 보존 | 원천 감사 추적 및 언제든 재처리(Replay) 가능 |
| **Silver (Cleansed / Conformed)** | 정제, 중복 제거, 스키마 표준화 및 엔티티 조인 | `DROP_DUPLICATES`, NULL 처리, `MERGE` Upsert, CDC(SCD 1/2), 데이터 품질 검증 | 전사 분석가·ML 엔지니어가 신뢰하는 **Single Source of Truth** |
| **Gold (Curated / Business)** | 비즈니스 도메인별 집계, KPI, 피처 스토어 제공 | `GROUP BY` 집계, 다차원 스타 스키마, Materialized View | BI(Databricks SQL), 대시보드, ML 모델 서빙용 저지연 조회 |

> **🎯 실전/시험 함정**: Bronze 계층에서 원천 데이터의 불량 레코드를 **즉시 삭제(Drop)하면 안 됩니다**. Bronze는 원천 그대로를 보존해야 장애 시 재처리가 가능하며, 품질 필터링·중복 제거·형변환은 **Silver 계층**에서 수행하는 것이 Medallion 아키텍처의 정석입니다.


---

## 5. 실전 Databricks Lakehouse Platform · Workflows · Git Folders · SQL Warehouse 심화

### 5.1 Databricks SQL Warehouse 유형 & 비용/성능 비교
| SQL Warehouse 유형 | 콜드 스타트(기동 시간) | 자동 확장 (Scaling) | 최적 사용처 |
| :--- | :---: | :--- | :--- |
| **Serverless SQL Warehouse** | **2~6초 (초고속!)** | Photon 기본 탑재 + Intelligent Workload Management (IWM) 자동 큐잉 | **BI 대시보드 (Power BI/Tableau), 애드혹 분석 (최우선 권장!)** |
| **Pro SQL Warehouse** | 3~5분 | Photon 탑재, Predictive IO 지원 | 고객 VNet 내부 프라이빗 리소스 직접 연결이 필수일 때 |
| **Classic SQL Warehouse** | 4~6분 | 기본 Photon 미지원 | 레거시 단순 테스트용 |

### 5.2 Databricks Asset Bundles (DABs) CI/CD 배포 구조
```yaml
# databricks.yml: GitHub Actions에서 Dev -> Prod 환경으로 Job/DLT 파이프라인 선언적 배포
bundle:
  name: retail-lakehouse-etl
targets:
  dev:
    mode: development
    workspace:
      host: https://dbc-dev.cloud.databricks.com
  prod:
    mode: production
    workspace:
      host: https://dbc-prod.cloud.databricks.com
```
