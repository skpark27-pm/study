# Databricks Certified Data Engineer (Associate · Pro) 종합 학습 가이드

> **2025–2026년 최신 플랫폼 용어(Lakeflow Jobs · Lakeflow Spark Declarative Pipelines · DABs · Liquid Clustering · Unity Catalog ABAC)** 를 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![Databricks Medallion & Delta Lake](images/01_dbx_medallion_delta.svg)

---

## 1. 시험 개요 및 출제 청사진

Databricks Certified Data Engineer Associate (2025–2026 리뉴얼 기준)는 Lakehouse 아키텍처 위에서 데이터 수집, 변환, Delta Lake 최적화, Lakeflow 오케스트레이션, Unity Catalog 거버넌스를 구현하는 실무 역량을 검증합니다.

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 코드 / 시간** | **Data Engineer Associate** · **90분** · **45문항** (객관식 단일 선택) |
| **합격 기준** | **70% 이상** (약 32문항 이상 정답 필요, 부분 점수 없음) |
| **유효기간** | 취득일로부터 **2년** |
| **핵심 평가 범위** | 1) Databricks Lakehouse Platform & 수집 2) ELT with Spark SQL & Python 3) Lakeflow 파이프라인 & Jobs 4) Unity Catalog 거버넌스 |

### 2025–2026 핵심 용어 변경(Rename) 완벽 정리

Databricks는 2025년 Data + AI Summit을 기점으로 주요 제품명을 **Lakeflow** 및 **Declarative** 브랜드로 통합했습니다. 구 명칭과 신 명칭을 모두 숙지해야 시험과 실무 문서를 혼동 없이 해석할 수 있습니다.

| 구 명칭 (Legacy) | **2025–2026 최신 공식 명칭** | 핵심 역할 및 시험 포인트 |
| :--- | :--- | :--- |
| Databricks Workflows / Jobs | **Lakeflow Jobs** | 프로덕션 태스크(Notebook, SQL, Pipeline, dbt) DAG 오케스트레이션 |
| Delta Live Tables (DLT) | **Lakeflow Spark Declarative Pipelines** | 선언적 Streaming Table / Materialized View / Expectations / AUTO CDC |
| Databricks Asset Bundles | **Declarative Automation Bundles (DABs)** | `databricks.yml` 기반 IaC 및 Dev/Staging/Prod CI-CD 배포 |
| Databricks Repos | **Databricks Git folders** | Git 연동 소스 코드 버전 관리 및 브랜치 협업 |
| `APPLY CHANGES INTO` | **AUTO CDC (`create_auto_cdc_flow`)** | SCD Type 1 / Type 2 변경 데이터 캡처 자동화 (구 SQL 구문도 호환) |

---

## 2. 4대 핵심 도메인 비중 및 학습 포커스

| 도메인 | 비중 | 핵심 출제 키워드 |
| :--- | :---: | :--- |
| **Domain 1: 데이터 수집 · 스트리밍 · Medallion** | **25%** | Auto Loader(`cloudFiles`) vs `COPY INTO`, `trigger(availableNow=True)`, Output Mode, Bronze→Silver→Gold |
| **Domain 2: Delta Lake 3.x 내부 구조 및 최적화** | **25%** | **Liquid Clustering(`CLUSTER BY AUTO`)** vs Z-Order, **Deletion Vectors(MoR)**, Time Travel vs `VACUUM`, Photon |
| **Domain 3: Lakeflow 파이프라인 · Jobs · DABs** | **25%** | Streaming Table vs Materialized View, Expectations 3단계, AUTO CDC(SCD 1/2), DABs(`databricks.yml`) |
| **Domain 4: Unity Catalog · ABAC · 거버넌스** | **25%** | 3-Level Namespace, Managed vs External, **ABAC(Governed Tags)**, Delta Sharing, System Tables |

---

## 3. 3단계 합격 학습 로드맵 (4~6주 완성)

| 단계 | 기간 | 학습 목표 | 실행 전략 |
| :--- | :---: | :--- | :--- |
| **1단계: Lakehouse & Delta 코어** | 1~2주 | Medallion, Delta 트랜잭션 로그, Liquid Clustering 이해 | `_delta_log` JSON/Checkpoint 구조, CoW vs MoR(Deletion Vectors), `VACUUM` 기본 7일 규칙 정복 |
| **2단계: 수집·변환·Lakeflow 실습** | 2~3주 | Auto Loader, Structured Streaming, Lakeflow 파이프라인 | `spark.readStream.format("cloudFiles")` 옵션, `availableNow=True`, `EXPECT` 3단계, SCD Type 2 코드 숙달 |
| **3단계: 거버넌스 & 모의고사** | 4~6주 | Unity Catalog 권한 모델, DABs 및 90분 실전 감각 | Managed vs External `DROP TABLE` 차이, 3-Level `GRANT` 상속, CBT 2,000문항 오답 노트 정리 |

---

## 4. 공식 리소스 및 실무 레퍼런스

- **Databricks Academy & Exam Guide**: [Databricks Certified Data Engineer Associate Official Page](https://www.databricks.com/learn/certification/data-engineer-associate) — 최신 시험 가이드 및 샘플 문항.
- **Databricks 공식 문서 (Lakeflow & Delta Lake)**: `docs.databricks.com` 내 *Lakeflow Spark Declarative Pipelines*, *Liquid Clustering*, *Unity Catalog ABAC* 섹션.
- **Databricks Asset Bundles CLI 레퍼런스**: `databricks bundle validate / deploy / run` 워크플로우 가이드.
