# Databricks Certified Data Engineer (Associate · Pro) 종합 학습 가이드

> **2025–2026년 최신 플랫폼 용어(Lakeflow Jobs · Lakeflow Declarative Pipelines · DABs · Liquid Clustering · Unity Catalog ABAC)** 를 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![Databricks Medallion & Delta Lake](images/01_dbx_medallion_delta.svg)

## 1. 2025–2026 핵심 용어 변경(Rename) & 시험 개요

| 구 명칭 | **2025–2026 최신 공식 명칭** | 핵심 역할 |
| :--- | :--- | :--- |
| Databricks Workflows / Jobs | **Lakeflow Jobs** | 프로덕션 태스크 오케스트레이션 |
| Delta Live Tables (DLT) | **Lakeflow Spark Declarative Pipelines** | 선언적 Streaming Table / Materialized View |
| Databricks Asset Bundles | **Declarative Automation Bundles (DABs)** | `databricks.yml` 기반 IaC/CI-CD 배포 |
| Databricks Repos | **Databricks Git folders** | Git 연동 버전 관리 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 데이터 수집 · 스트리밍 · Medallion (25%)** — Auto Loader vs `COPY INTO`, `availableNow=True`, Bronze→Silver→Gold, Output Mode
2. **D2: Delta Lake 3.x · 성능 최적화 (25%)** — **Liquid Clustering(`CLUSTER BY AUTO`)** vs Z-Order, **Deletion Vectors(MoR)**, Time Travel vs `VACUUM`, Photon
3. **D3: Lakeflow 파이프라인 · Jobs · DABs (25%)** — Streaming Table vs Materialized View, Expectations(Warn/Drop/Fail), AUTO CDC(SCD 1/2), DABs
4. **D4: Unity Catalog · ABAC · 거버넌스 (25%)** — 3-Level Namespace, Managed vs External, **ABAC(Governed Tags)**, Delta Sharing, System Tables
