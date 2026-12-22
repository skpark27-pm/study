#!/usr/bin/env python3
"""
Build dedicated Microsoft Fabric & Power BI (DP-600 · PL-300) track (/ms-fabric-bi, 2,000 CBT Qs):
  - Domain 1 (25%, 500 Qs): OneLake, Lakehouse & Data Ingestion
  - Domain 2 (25%, 500 Qs): Data Transformation & Preparation
  - Domain 3 (30%, 600 Qs): Semantic Modeling & DAX Optimization
  - Domain 4 (20%, 400 Qs): Visualization, Governance & ALM
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

MS_FABRIC_BI_CFG = {
    "slug": "ms-fabric-bi",
    "prefix": "FAB",
    "title": "Microsoft Fabric & Power BI (DP-600 · PL-300)",
    "short_title": "MS Fabric & Power BI",
    "subtitle": "MS DP-600/PL-300 통합 가이드 · OneLake/Shortcuts/Medallion · Power Query & Spark/T-SQL · Star Schema/Direct Lake/DAX 최적화 · Purview 거버넌스/ALM & 2,000문항 CBT",
    "badge_text": "MICROSOFT · FABRIC & BI",
    "accent": "#0d9488",
    "accent_dark": "#0f766e",
    "accent_light": "#f0fdfa",
    "grad_end": "#134e4a",
    "passing_pct": 70,
    "passing_label": "700점 / 1000점 (70% 이상)",
    "official_count": 60,
    "official_min": 120,
    "glossary_placeholder": "키워드 검색 (예: OneLake, Shortcuts, Lakehouse, Warehouse, V-Order, Medallion, Dataflows Gen2, Query Folding, Star Schema, Direct Lake, VertiPaq, DAX, CALCULATE, RLS, OLS, Purview, Deployment Pipelines, Fabric CU)...",
    "seed": 20261253,
    "svgs": [
        (
            "01_fabric_onelake_medallion.svg",
            "Microsoft Fabric: OneLake, Medallion & Data Engineering Flow",
            "D1 OneLake·Shortcuts·Lakehouse vs Warehouse · D2 Power Query M·Query Folding·Spark/T-SQL 변환 파이프라인",
            [
                ("1. OneLake & Storage (D1)", "SINGLE SAAS DATA LAKE", [
                    ("OneLake & Delta Parquet", "테넌트 단일 논리 레이크 · 개방형 Delta 표준"),
                    ("OneLake Shortcuts", "ADLS·S3·GCS·Dataverse 무복사(Zero-Copy) 가상화"),
                    ("V-Order Optimization", "VertiPaq 친화 정렬·압축으로 읽기 성능 가속"),
                    ("Lakehouse vs Warehouse", "Spark/파일+SQL 엔드포인트 vs T-SQL ACID DDL/DML"),
                ]),
                ("2. Ingestion & Medallion", "BRONZE · SILVER · GOLD", [
                    ("Data Pipelines (Copy)", "대량 배치 추출·파라미터 제어·오케스트레이션"),
                    ("Dataflows Gen2", "Low-Code Power Query UI · 스테이징·출력 대상 지정"),
                    ("Mirroring & Eventstream", "SQL/Snowflake CDC 실시간 복제 · KQL 스트리밍"),
                    ("Medallion 3-Tier", "Bronze(원본) → Silver(정제/병합) → Gold(집계/스타)"),
                ]),
                ("3. Data Prep & Folding (D2)", "LOW-CODE & PRO-CODE", [
                    ("Power Query & M 언어", "Table.Transform · 단계별 변환 · 파라미터화"),
                    ("Query Folding", "원본 DB/Warehouse로 필터·조인·집계 푸시다운"),
                    ("Spark / PySpark Notebook", "대규모 분산 처리 · Delta MERGE · V-Order 쓰기"),
                    ("T-SQL Stored Proc / View", "Warehouse CTAS · MERGE · SQL 기반 ELT 정제"),
                ]),
                ("4. Quality & Incremental", "RELIABLE PIPELINES", [
                    ("Column Profiling & Quality", "Valid/Error/Empty 분포 점검 · 스키마 드리프트 방어"),
                    ("Incremental Refresh", "RangeStart/RangeEnd · 증분 파티션만 재처리"),
                    ("Staging vs Destination", "Dataflow Gen2 고속 복사 스테이징 Lakehouse 활용"),
                    ("Lakehouse SQL Endpoint", "자동 메타데이터 동기화 · 읽기 전용 T-SQL 뷰/쿼리"),
                ]),
            ],
        ),
        (
            "02_fabric_semantic_dax_governance.svg",
            "Power BI & Fabric: Semantic Modeling, DAX, Governance & ALM",
            "D3 Star Schema·Direct Lake·VertiPaq·DAX 최적화 · D4 Report UX·RLS/OLS·Purview·Deployment Pipelines & CU FinOps",
            [
                ("1. Semantic Modeling (D3)", "STAR SCHEMA & MODES", [
                    ("Star Schema 설계", "Fact(수치/이벤트) + Dimension(축/속성) · 1:N 단방향"),
                    ("Import vs DirectQuery", "인메모리 초고속(VertiPaq) vs 실시간 쿼리 푸시다운"),
                    ("Direct Lake Mode", "OneLake Delta 직접 로드 · Import 속도 + 복제 제로"),
                    ("Composite & Aggregations", "대용량 DirectQuery + 요약 Import 테이블 혼합 가속"),
                ]),
                ("2. DAX & VertiPaq Tuning", "CONTEXT & ENGINE", [
                    ("Row vs Filter Context", "행 컨텍스트(반복자) · 필터 컨텍스트 · Context Transition"),
                    ("CALCULATE & Modifiers", "ALL/ALLEXCEPT/REMOVEFILTERS/KEEPFILTERS/USERELATIONSHIP"),
                    ("Time Intelligence", "연속 날짜 테이블 필수 · TOTALYTD/SAMEPERIODLASTYEAR"),
                    ("VertiPaq & Perf Analyzer", "카디널리티 축소 · 불필요 열 제거 · DAX Studio/SE vs FE"),
                ]),
                ("3. UX & Security (D4)", "VISUALS & ACCESS CONTROL", [
                    ("Report UX & Navigation", "Drill-through · Bookmarks · Field Parameters · Sync Slicers"),
                    ("RLS & Dynamic Security", "행 수준 보안 · USERPRINCIPALNAME() 기반 동적 필터"),
                    ("OLS & CLS / Workspace Role", "테이블/열 은닉(OLS) · Admin/Member/Contributor/Viewer"),
                    ("Paginated & Mobile View", "인쇄·정형 대량 행 출력(RDL) · 모바일 반응형 레이아웃"),
                ]),
                ("4. Governance & ALM", "PURVIEW · GIT · CAPACITY", [
                    ("Microsoft Purview & Lineage", "엔드투엔드 계보 · 민감도 레이블(MIP) · Endorsement"),
                    ("Deployment Pipelines", "Dev → Test → Prod 승격 · 배포 규칙(Data Source/Param)"),
                    ("Git Integration (PBIP)", "Azure DevOps/GitHub 연동 · TMDL/PBIR 텍스트 기반 Diff"),
                    ("Fabric Capacity & CU", "F-SKU 통합 용량 · Smoothing/Bursting · Capacity Metrics 앱"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🏞️", "D1: OneLake · 레이크하우스 · 수집", 25, 500, "Domain 1: OneLake, Lakehouse & Data Ingestion (25%)", [
            ("OneLake 아키텍처 & Shortcuts 무복사 가상화", [
                {
                    "name": "OneLake 단일 테넌트 데이터 레이크 및 Delta Lake 개방형 포맷",
                    "option": "조직 전체에 하나의 논리적 SaaS 데이터 레이크(OneLake)를 제공하고 모든 Fabric 엔진(Spark, Warehouse, Power BI, KQL)이 동일한 개방형 Delta Parquet 테이블을 복사 없이 공유하도록 설계한다",
                    "best_for": "데이터 사일로와 엔진별 중복 ETL 복사를 제거하고 전사 단일 진실 공급원(OneCopy)을 구축",
                    "constraint": "OneLake는 테넌트당 정확히 1개만 존재하며 워크스페이스와 도메인 단위로 논리적 격리를 구성함",
                    "limit": "엔진마다 데이터를 CSV/고유 포맷으로 중복 복제하면 스토리지 비용과 동기화 불일치 오류가 급증함",
                    "diff": "DP-600 핵심 아키텍처인 OneLake의 단일 SaaS 레이크와 Delta-Parquet 통합 저장 원리를 구분합니다.",
                },
                {
                    "name": "OneLake Shortcuts(ADLS Gen2 · Amazon S3 · GCS · Dataverse 무복사 연동)",
                    "option": "기존 ADLS Gen2, Amazon S3, Google Cloud Storage, Dataverse 또는 다른 Fabric 워크스페이스의 데이터를 물리적으로 이동·복사하지 않고 Lakehouse의 Tables 또는 Files 영역에 포인터(Shortcut)로 마운트한다",
                    "best_for": "멀티 클라우드 및 기존 데이터 레이크 자산을 즉시 Fabric 분석과 Direct Lake 모델링에 연결",
                    "constraint": "Tables 섹션에 바로 인식시키려면 대상 경로가 유효한 Delta Lake 테이블 포맷이어야 하며 교차 리전 송신 비용과 캐싱을 고려해야 함",
                    "limit": "Shortcuts를 단순 데이터 마이그레이션 복제 도구로 오해해 원본 삭제 후에도 데이터가 남아있을 것이라 가정하면 데이터 손실이 발생함",
                    "diff": "데이터 복사(Copy)와 무복사 가상 참조(Shortcut)의 선택 기준 및 제약 사항을 판별합니다.",
                },
                {
                    "name": "V-Order 쓰기 최적화(Write-Time VertiPaq Optimization)",
                    "option": "Fabric Spark·Dataflow Gen2·Warehouse가 Delta Parquet 파일을 기록할 때 컬럼 정렬, 인코딩, RLE/사전 압축을 최적화하는 V-Order를 활성화해 Power BI Direct Lake 및 SQL 읽기 속도를 극대화한다",
                    "best_for": "읽기 비중이 압도적으로 높은 Gold 계층 애널리틱스 테이블과 Direct Lake 시맨틱 모델의 콜드/웜 로드 단축",
                    "constraint": "쓰기 시 CPU 연산량이 약 15% 내외 증가할 수 있어 초고빈도 스트리밍/Bronze 원시 적재에는 비활성화(Ingestion-optimized)하고 Silver/Gold에 적용함",
                    "limit": "비압축 JSON/CSV나 V-Order 미적용 소형 Parquet 파일 수만 개를 그대로 두면 Direct Lake가 DirectQuery로 폴백되거나 메모리 효율이 급감함",
                    "diff": "Delta Parquet 성능 최적화의 양대 축인 V-Order(읽기 인코딩)와 Compaction(OPTIMIZE, 파일 병합)을 구분합니다.",
                },
                {
                    "name": "OneLake File Explorer & Workspace Domain 격리 거버넌스",
                    "option": "비즈니스 부서별(재무·영업·제조) Fabric 도메인(Domains)을 정의해 워크스페이스를 논리적으로 묶고, 분석가는 Windows OneLake File Explorer로 로컬 폴더처럼 Lakehouse 파일에 안전하게 접근한다",
                    "best_for": "데이터 메시(Data Mesh) 조직에서 도메인 오너십과 중앙 OneLake 보안 경계를 동시에 확립",
                    "constraint": "OneLake 보안(RBAC)과 워크스페이스 역할(Admin/Member/Contributor/Viewer)이 실제 데이터 접근 권한을 제어함",
                    "limit": "모든 부서의 모든 아이템을 단일 'Default' 워크스페이스에 몰아넣으면 권한 분리, 용량 할당, 배포 파이프라인 관리가 불가능해짐",
                    "diff": "테넌트 → 도메인 → 워크스페이스 → 아이템 계층 구조와 데이터 메시 거버넌스 구성을 평가합니다.",
                },
            ]),
            ("Fabric Lakehouse vs Data Warehouse vs Eventhouse 선택", [
                {
                    "name": "Fabric Lakehouse (Spark 엔지니어링 + 파일/테이블 하이브리드 + SQL 엔드포인트)",
                    "option": "비정형·반정형 파일(CSV, JSON, 이미지, Parquet)과 Delta 테이블을 함께 저장하고, Spark/PySpark 노트북 중심의 대규모 변환과 읽기 전용 T-SQL Analytics Endpoint를 동시에 활용한다",
                    "best_for": "데이터 사이언스·머신러닝·반정형 로그 처리와 메달리온 Bronze/Silver 계층 구축",
                    "constraint": "Lakehouse의 SQL Analytics Endpoint는 읽기 전용(SELECT, View, Function)이며 T-SQL INSERT/UPDATE/DELETE DDL/DML 쓰기를 지원하지 않음",
                    "limit": "기존 T-SQL 저장 프로시저로 다중 테이블 트랜잭션(ACID) 업데이트를 수행해야 하는 시나리오에 Lakehouse SQL 엔드포인트를 선택하면 작업이 불가능함",
                    "diff": "Lakehouse(Spark 쓰기 + SQL 읽기 전용 엔드포인트)의 기능 경계와 적합 워크로드를 판별합니다.",
                },
                {
                    "name": "Fabric Data Warehouse (완전 관리형 T-SQL 엔진 & 다중 테이블 트랜잭션)",
                    "option": "관계형 스키마, 다중 테이블 ACID 트랜잭션, T-SQL DML(INSERT/UPDATE/DELETE/MERGE), 저장 프로시저, 동적 데이터 마스킹, 행/열 수준 SQL 보안을 지원하는 Fabric Warehouse를 구축한다",
                    "best_for": "SQL 역량 중심의 BI/엔터프라이즈 데이터 웨어하우스(EDW) 팀 및 엄격한 관계형 정합성이 필요한 Gold 계층",
                    "constraint": "비정형 파일 직접 저장(Files 폴더)과 PySpark 직접 쓰기를 제공하지 않으며 데이터는 내부적으로 OneLake Delta Parquet로 저장됨",
                    "limit": "JSON/이미지 등 비정형 원시 파일 보관이나 Spark MLlib 분산 학습이 주목적인 파이프라인에 Warehouse만 단독으로 사용하면 비효율적임",
                    "diff": "DP-600 단골 출제 포인트인 Lakehouse vs Data Warehouse 아키텍처 의사결정 기준을 구분합니다.",
                },
                {
                    "name": "Cross-Database T-SQL 쿼리(Lakehouse ↔ Warehouse 무복사 조인)",
                    "option": "동일 워크스페이스 내 Warehouse와 Lakehouse SQL Analytics Endpoint 간에 세 부분 이름(db.schema.table) 또는 T-SQL 뷰로 데이터를 복사하지 않고 실시간 조인 쿼리를 실행한다",
                    "best_for": "Spark로 정제한 Lakehouse Silver 테이블과 Warehouse의 마스터 차원 테이블을 즉시 통합",
                    "constraint": "원본 테이블이 모두 OneLake Delta 포맷으로 동기화되어 있어야 하며 쓰기는 각 엔진의 소유 테이블에만 허용됨",
                    "limit": "서로 다른 엔진 간 조인을 위해 매번 별도 복사 파이프라인을 돌리면 불필요한 CU 소모와 지연이 발생함",
                    "diff": "Fabric 내 서로 다른 T-SQL 엔드포인트 간 무복사 쿼리 패턴을 확인합니다.",
                },
                {
                    "name": "Real-Time Intelligence (Eventstream & KQL Eventhouse)",
                    "option": "IoT 텔레메트리, 클릭스트림, Kafka/Event Hubs 이벤트를 Eventstream으로 무코드 수집·라우팅하고 KQL(Kusto Query Language) 기반 Eventhouse에 초저지연 인덱싱·집계한다",
                    "best_for": "초 단위 실시간 대시보드, 이상 탐지(Activator 알림), 시계열 로그 검색",
                    "constraint": "배치성 ERP 마스터 데이터 적재나 복잡한 다차원 회계 정산은 Warehouse/Lakehouse가 적합하며 Eventhouse는 스트리밍 시계열에 특화됨",
                    "limit": "초당 수만 건의 이벤트를 1분 간격 배치 Dataflow Gen2로 처리하려 하면 CU 폭주와 SLA 지연이 발생함",
                    "diff": "배치 레이크/웨어하우스와 실시간 Eventhouse/Eventstream 선택 기준을 구분합니다.",
                },
            ]),
            ("데이터 수집(Ingestion): Data Pipelines · Dataflows Gen2 · Mirroring", [
                {
                    "name": "Data Factory Data Pipelines (Copy Activity · 오케스트레이션 · 제어 흐름)",
                    "option": "온프레미스·클라우드 100+ 커넥터에서 대용량 원시 데이터를 고속 복사(Copy Data)하고 ForEach, If Condition, Lookup, Notebook/Dataflow 호출을 순차·병렬 오케스트레이션한다",
                    "best_for": "테라바이트급 초기 벌크 적재, 파라미터 기반 동적 다중 테이블 수집, 엔드투엔드 DAG 스케줄링",
                    "constraint": "Copy Activity 자체는 복잡한 행 단위 변환보다 고속 이동에 초점이 있으며, 온프레미스 접근 시 On-Premises Data Gateway(OPDG) 또는 VNet 게이트웨이가 필요함",
                    "limit": "복잡한 비즈니스 로직 변환까지 모두 Copy Activity 매핑으로만 처리하려 하면 유지보수가 어려워짐",
                    "diff": "오케스트레이션과 대용량 고속 복사에 최적화된 Data Pipeline의 역할을 판별합니다.",
                },
                {
                    "name": "Dataflows Gen2 (Low-Code Power Query UI + Fabric 출력 대상 지정)",
                    "option": "Power BI/Excel 분석가에게 친숙한 Power Query GUI와 M 언어로 데이터를 시각적으로 정제·결합한 뒤, 출력 대상(Data Destination)을 Fabric Lakehouse, Warehouse, Azure SQL 등으로 지정해 Delta 테이블로 적재한다",
                    "best_for": "중소규모 데이터(수 GB 이하)의 로우코드 정제, 부서 셀프서비스 ETL, Power Query 재사용",
                    "constraint": "Dataflow Gen1과 달리 Fabric 아이템으로 동작하며 출력 대상을 지정하지 않으면 스테이징에만 머물러 후속 시맨틱 모델이 재사용하기 어려움",
                    "limit": "수억~수십억 행의 대규모 조인·집계를 Spark 대신 Dataflow Gen2로 처리하면 CU 소모가 급증하고 타임아웃 위험이 커짐",
                    "diff": "Dataflow Gen1 vs Gen2 차이(출력 대상 지정, 고속 복사 스테이징) 및 Spark/Pipeline과의 규모 기준을 구분합니다.",
                },
                {
                    "name": "Database Mirroring (Azure SQL · Snowflake · Cosmos DB 준실시간 CDC 복제)",
                    "option": "별도 ETL 파이프라인 코드 작성 없이 Azure SQL DB, Snowflake, Azure Cosmos DB 등의 운영 데이터베이스 변경분(CDC)을 OneLake Delta 테이블로 자동·지속 미러링한다",
                    "best_for": "운영 OLTP DB에 부하를 최소화하면서 항상 최신 상태의 분석용 복제본을 OneLake에 유지",
                    "constraint": "OneLake 스토리지 무료 제공 정책(일정 한도 내) 및 미러링 전용 컴퓨팅 정책을 확인하고, 원본 DB에서 CDC/변경 추적 선행 조건을 충족해야 함",
                    "limit": "복잡한 다중 소스 결합·비즈니스 표준화 변환까지 미러링 단계에서 직접 수행할 수 없으며 미러링된 테이블은 읽기 전용임",
                    "diff": "무코드 지속 복제인 Mirroring과 배치 수집인 Copy Activity/Shortcuts의 역할을 구분합니다.",
                },
                {
                    "name": "On-Premises Data Gateway(OPDG) vs VNet Data Gateway 연결 설계",
                    "option": "사내 온프레미스 SQL Server·파일 서버 연결에는 표준 On-Premises Data Gateway 클러스터를 구성하고, Azure VNet 내부 Private Endpoint 리소스에는 클라우드 관리형 VNet Data Gateway를 사용한다",
                    "best_for": "하이브리드 클라우드 및 폐쇄망 데이터 소스의 안전한 암호화 수집과 시맨틱 모델 새로 고침",
                    "constraint": "Personal Mode 게이트웨이는 단일 사용자 전용이며 Dataflow Gen2/공유 파이프라인/일정 새로 고침 공동 운영을 지원하지 않으므로 Enterprise(Standard) 모드를 사용해야 함",
                    "limit": "게이트웨이 단일 노드만 구성하면 패치·장애 시 전사 보고서 새로 고침이 중단되므로 고가용성 게이트웨이 클러스터가 필수임",
                    "diff": "OPDG Standard vs Personal 모드, VNet Data Gateway의 네트워크 적용 대상을 판별합니다.",
                },
            ]),
            ("Medallion 아키텍처 & Delta Lake 테이블 유지관리", [
                {
                    "name": "Medallion 3계층(Bronze · Silver · Gold) 계층별 설계 원칙",
                    "option": "Bronze에 원본 포맷/이력 그대로 Append-only 적재하고, Silver에서 중복 제거·타입 표준화·키 정합성·SCD Type 2를 적용하며, Gold에서 비즈니스 Star Schema(Fact/Dimension)와 V-Order 집계 테이블을 제공한다",
                    "best_for": "장애 발생 시 원본으로부터의 재처리(Replayability) 보장 및 다운스트림 BI 성능 극대화",
                    "constraint": "각 계층 간 책임 경계를 유지해야 하며 Power BI 보고서는 원칙적으로 Bronze를 직접 참조하지 않고 Gold(또는 정제된 Silver)만 연결함",
                    "limit": "Bronze에 원본 데이터를 덮어쓰기(Overwrite)해 원시 이력을 잃거나, Gold 테이블에 비정규화 중복 컬럼만 무분별하게 쌓으면 유지보수와 DAX 모델링이 붕괴됨",
                    "diff": "Bronze/Silver/Gold 각 계층의 데이터 품질·변환·모델링 책임을 구분합니다.",
                },
                {
                    "name": "Delta Lake 테이블 유지관리 (OPTIMIZE · VACUUM · Z-Order)",
                    "option": "빈번한 스트리밍/증분 적재로 쌓인 소형 파일(Small File Problem)을 OPTIMIZE로 적정 크기(예: 1GB 내외)로 병합하고, 자주 필터링되는 고카디널리티 키에 Z-Order를 적용하며, 보존 기간(기본 7일)이 지난 구버전 파일을 VACUUM으로 정리한다",
                    "best_for": "Direct Lake·Spark·SQL 쿼리 스캔 지연 방지 및 불필요한 과거 스냅샷 스토리지 비용 절감",
                    "constraint": "VACUUM 보존 기간(retention)을 0시간 등 너무 짧게 설정하면 진행 중인 장기 쿼리 실패 및 Time Travel 복구 불가 위험이 있음",
                    "limit": "유지관리 없이 소형 파일 수십만 개를 방치하면 메타데이터 읽기 오버헤드만으로 쿼리 타임아웃과 DirectQuery 폴백이 발생함",
                    "diff": "OPTIMIZE(파일 병합), V-Order(읽기 인코딩), Z-Order(데이터 스키핑 클러스터링), VACUUM(스냅샷 정리)의 역할을 구별합니다.",
                },
                {
                    "name": "Delta Time Travel & Schema Evolution/Enforcement",
                    "option": "Delta 트랜잭션 로그(_delta_log)를 이용해 특정 버전/시점 데이터로 롤백(Time Travel)하고, 기본 Schema Enforcement로 잘못된 스키마 유입을 차단하되 의도된 신규 컬럼 추가 시에만 mergeSchema(Schema Evolution)를 허용한다",
                    "best_for": "파이프라인 버그로 오염된 테이블의 신속한 시점 복구 및 업스트림 스키마 변경에 대한 안전한 통제",
                    "constraint": "VACUUM으로 삭제된 과거 버전 파일 시점으로는 Time Travel 조회가 불가능함",
                    "limit": "모든 파이프라인에 무조건 overwriteSchema를 켜두면 업스트림 컬럼 타입 변경이 Silver/Gold 시맨틱 모델을 조용히 파손시킴",
                    "diff": "Delta 로그 기반 무결성 보호(Enforcement)와 제어된 진화(Evolution)·시점 복구를 확인합니다.",
                },
                {
                    "name": "증분 수집 워터마크(Watermark) & CDC Upsert(MERGE)",
                    "option": "대용량 테이블 전체를 매일 Full Load하지 않고 수정 일시(LastModifiedDate) 또는 CDC 로그 기반 워터마크 테이블을 관리하며 Delta MERGE INTO 구문으로 신규 삽입·기존 행 갱신을 원자적으로 처리한다",
                    "best_for": "수억 건 트랜잭션 테이블의 수집 시간·CU 비용을 90% 이상 절감하면서 데이터 정합성 유지",
                    "constraint": "원본 시스템의 물리적 삭제(Hard Delete)까지 추적하려면 CDC 또는 Soft Delete 플래그가 필요함",
                    "limit": "매시간 전체 테이블을 덮어쓰기(Full Overwrite)하면 원본 DB 부하와 Fabric CU 스로틀링을 유발함",
                    "diff": "Full Load vs Watermark Append vs Delta MERGE Upsert 전략의 적용 조건을 판별합니다.",
                },
            ]),
        ]),
        ("domain2", "🔧", "D2: 데이터 변환 · 전처리", 25, 500, "Domain 2: Data Transformation & Preparation (25%)", [
            ("Power Query & M 언어 기반 정제·결합 패턴", [
                {
                    "name": "Merge Queries vs Append Queries 및 Join Kind(6종) 선택",
                    "option": "열(컬럼)을 수평 결합할 때는 Merge Queries(Left Outer, Inner, Left Anti 등 6가지 Join Kind)를 사용하고, 동일 스키마 행(월별 파일 등)을 수직 통합할 때는 Append Queries를 사용한다",
                    "best_for": "차원 보강(Merge) 및 다중 기간/지점 트랜잭션 통합(Append)을 코드 없이 정확하게 수행",
                    "constraint": "Left Anti Join은 일치하지 않는 고아 키(Orphan Keys)나 누락 레코드를 찾아내는 데이터 품질 감사용으로 매우 유용함",
                    "limit": "1:N 관계에서 중복 키가 있는 차원 테이블을 Merge하면 팩트 행이 의도치 않게 곱절로 부풀어 오르는(Row Explosion) 오류가 발생함",
                    "diff": "PL-300 빈출 주제인 Merge(수평 조인) vs Append(수직 유니온) 및 Left Anti/Right Anti 조인 활용법을 구분합니다.",
                },
                {
                    "name": "Pivot · Unpivot · Group By를 이용한 정규화 구조 변환",
                    "option": "가로로 펼쳐진 월별/지표별 열(Jan, Feb, Mar...)은 Unpivot Columns(또는 Unpivot Other Columns)로 세로 행(Attribute-Value) 구조로 정규화하고, 반대로 집계·교차표 변환이 필요할 때만 Pivot 및 Group By를 적용한다",
                    "best_for": "Excel 크로스탭 원본을 DAX Time Intelligence와 필터링에 최적화된 Star Schema 팩트 테이블로 전환",
                    "constraint": "향후 새로운 열(예: 신규 연도/월)이 추가될 가능성이 있다면 고정 열 선택 대신 'Unpivot Other Columns'를 선택해야 유지보수 깨짐을 방지함",
                    "limit": "월별 12개 컬럼을 그대로 모델에 올리면 DAX로 연누계(YTD)나 전기 대비 증감을 계산할 수 없고 12개 측정값을 따로 만들어야 함",
                    "diff": "Unpivot Other Columns의 동적 스키마 대응 장점을 포함해 Wide-to-Long 변환 원칙을 판별합니다.",
                },
                {
                    "name": "Power Query 파라미터(Parameters) & Custom Function 일괄 처리",
                    "option": "서버명, DB명, 필터 연도, RangeStart/RangeEnd를 Power Query Parameter로 분리하고 반복되는 정제 로직은 사용자 정의 함수(fnCleanFile)로 캡슐화해 폴더 내 다수 파일에 일괄 적용한다",
                    "best_for": "Dev/Test/Prod 환경 전환 자동화, 증분 새로 고침 구성, 다중 Excel/CSV 시트 표준 파싱",
                    "constraint": "환경 전환 파라미터는 배포 파이프라인 규칙(Deployment Rules)과 연동되도록 Text/DateTime 타입을 정확히 지정해야 함",
                    "limit": "연결 문자열과 필터 날짜를 M 코드에 하드코딩하면 배포 파이프라인이나 증분 새로 고침이 동작하지 않음",
                    "diff": "하드코딩 제거와 환경 분리·재사용을 위한 Parameter 및 Custom Function 설계를 확인합니다.",
                },
                {
                    "name": "Data Types 조기 확정 · Locale 지정 · Replace Values/Errors 처리",
                    "option": "변환 후반부가 아닌 적절한 시점에 컬럼 데이터 타입(Fixed Decimal Number, Whole Number, Date/Time)을 확정하고, 지역별 날짜·소수점 형식(예: DD/MM/YYYY vs MM/DD/YYYY)은 'Using Locale'로 파싱하며 오류 셀은 제거/대체 정책에 따라 처리한다",
                    "best_for": "숫자/날짜 오인식에 따른 조용한 계산 오류 및 새로 고침 실패(Type Conversion Error) 차단",
                    "constraint": "금액 연산에 부동소수점(Decimal Number) 대신 고정 소수점(Fixed Decimal Number, Currency)을 사용하면 반올림 오차를 줄일 수 있음",
                    "limit": "자동 생성된 'Changed Type' 단계를 방치하거나 미국식 로케일 기본값으로 유럽식 날짜('13/01/2026')를 변환하면 Error가 대량 발생함",
                    "diff": "Using Locale, Fixed Decimal vs Decimal, Remove Errors vs Replace Errors의 실무 적용을 구분합니다.",
                },
            ]),
            ("Query Folding 진단 및 성능 최적화", [
                {
                    "name": "Query Folding 원리 & View Native Query 검증",
                    "option": "Power Query 단계들을 SQL Server·Fabric Warehouse 등 원본 데이터 소스가 이해하는 단일 네이티브 SQL 쿼리로 번역·푸시다운(Query Folding)해 Power BI/Fabric 엔진 메모리로 불필요한 전체 행이 넘어오지 않게 한다",
                    "best_for": "대용량 RDBMS/웨어하우스 조회 시 네트워크 전송량과 Power Query Mashup 엔진 메모리 부하 최소화",
                    "constraint": "Applied Steps 우클릭 시 'View Native Query'가 활성화되거나 Fabric Query Folding Indicators(녹색/회색 아이콘)로 폴딩 여부를 반드시 검증해야 함",
                    "limit": "원본에서 1억 건을 모두 내려받은 뒤 마지막 단계에서 Date 필터를 거는 비폴딩 쿼리는 새로 고침 타임아웃과 OOM을 유발함",
                    "diff": "Query Folding의 핵심 개념과 View Native Query/Query Folding Indicator 검증 방법을 판별합니다.",
                },
                {
                    "name": "Folding을 깨뜨리는 연산 순서 재배치(Filter Early · Fold First)",
                    "option": "원본 SQL로 폴딩 가능한 Filter Rows, Remove Columns, Group By, Rename, Merge를 앞단에 배치하고, 폴딩을 깨뜨리는 Index Column 추가, Custom M 함수, 비표준 텍스트 파싱, Buffer는 가장 마지막 단계로 미룬다",
                    "best_for": "복잡한 M 변환이 필요하더라도 폴딩 가능한 범위(90%+)를 원본 DB에 위임해 새로 고침 속도를 유지",
                    "constraint": "네이티브 SQL 직접 입력(Value.NativeQuery) 사용 시에는 기본적으로 폴딩이 중단되므로 EnableFolding=true 옵션을 명시하거나 View로 캡슐화함",
                    "limit": "변환 첫 단계에 Add Index Column을 넣으면 이후 모든 필터와 조인이 로컬 Mashup 엔진에서 실행되어 성능이 붕괴됨",
                    "diff": "Query Folding을 유지하는 단계 순서 원칙과 Folding Breaker(인덱스, 비폴딩 M 함수, Buffer)를 구분합니다.",
                },
                {
                    "name": "Dataflow Gen2 Fast Copy & Staging Lakehouse 아키텍처",
                    "option": "대량 데이터 수집 시 Dataflow Gen2의 'Enable staging'과 Fast Copy 옵션을 활용해 원본 데이터를 내부 고속 스테이징 레이크하우스에 먼저 벌크 복사한 뒤 Fabric 컴퓨팅으로 대량 변환·적재한다",
                    "best_for": "Query Folding을 지원하지 않는 대용량 파일/API 소스나 수백만 행 변환 시 Dataflow Gen2 처리량 향상",
                    "constraint": "단순 소량 데이터에 불필요하게 스테이징을 켜면 중간 저장 오버헤드가 생길 수 있으므로 대상/볼륨에 따라 스테이징 토글을 조정함",
                    "limit": "비폴딩 소스를 스테이징 없이 Power Query 단일 Mashup 컨테이너에서 대용량 조인하면 메모리 한도 초과 오류가 발생함",
                    "diff": "Dataflow Gen2의 Staging vs Direct Destination 전략과 Fast Copy 적용 시점을 판별합니다.",
                },
                {
                    "name": "Query Diagnostics(Step Folding & Mashup 타이밍 분석)",
                    "option": "Power BI Desktop의 Query Diagnostics(Start Diagnostics / Diagnose Step)를 실행해 각 단계별 데이터 소스 쿼리 시간, Mashup 평가 시간, 중복 호출 횟수를 추적하고 병목을 제거한다",
                    "best_for": "새로 고침이 느린 쿼리에서 어느 단계가 폴딩 실패·다중 소스 재요청을 유발하는지 정밀 진단",
                    "constraint": "진단 테이블 자체도 리소스를 소비하므로 분석 완료 후 진단 기록을 중지하고 불필요한 진단 쿼리를 정리함",
                    "limit": "느린 새로 고침 원인을 추측으로만 튜닝하면 실제로는 Privacy Level 차단이나 중복 API 호출이 병목인 경우를 놓침",
                    "diff": "Power Query 단계 수준 병목 분석 도구인 Query Diagnostics의 활용 시나리오를 확인합니다.",
                },
            ]),
            ("Pro-Code 데이터 엔지니어링: Spark / PySpark · T-SQL", [
                {
                    "name": "Fabric Spark Notebook (PySpark / Spark SQL & High Concurrency Mode)",
                    "option": "복잡한 정규식 파싱, 대규모 다중 테이블 조인, SCD Type 2 병합, Python 데이터 전처리를 Spark DataFrame/Spark SQL로 구현하고, 여러 노트북이 단일 Spark 세션을 공유하는 High Concurrency 모드로 세션 기동 대기 시간을 단축한다",
                    "best_for": "수천만~수십억 행 규모의 Silver/Gold 변환 및 파이프라인 내 다중 노트북 순차/병렬 실행",
                    "constraint": "High Concurrency 모드에서는 동일 워크스페이스, 동일 사용자/라이브러리 환경(Environment) 및 동일 Lakehouse 기본 설정이 일치해야 세션을 공유할 수 있음",
                    "limit": "단순한 100행 필터링마다 매번 개별 Spark 세션을 새로 띄우면 실제 연산(2초)보다 세션 시작(1~2분) 오버헤드가 훨씬 큼",
                    "diff": "DP-600에서 강조하는 Spark High Concurrency 모드와 Starter Pool의 세션 지연 최소화 기법을 구분합니다.",
                },
                {
                    "name": "NotebookUtils(mssparkutils) · 파라미터 위젯 & 파이프라인 연동",
                    "option": "노트북 첫 셀을 Parameter Cell로 지정해 Data Pipeline으로부터 날짜·환경 변수를 주입받고, notebookutils.fs / notebookutils.notebook.run / runMultiple로 파일 제어 및 병렬 DAG를 오케스트레이션한다",
                    "best_for": "단일 노트북 코드로 여러 테이블·환경을 재사용하고 DAG 의존성 기반 병렬 변환 실행",
                    "constraint": "Data Pipeline에서 전달하는 파라미터 이름과 노트북 Parameter Cell의 변수명이 정확히 일치해야 값이 오버라이드됨",
                    "limit": "테이블별·환경별 노트북을 수십 개 복제해 하드코딩하면 스키마 변경 시 전수 수정이 필요해짐",
                    "diff": "Parameter Cell, notebookutils.notebook.runMultiple() DAG 병렬 실행 패턴을 확인합니다.",
                },
                {
                    "name": "Fabric Warehouse T-SQL (CTAS · MERGE · Stored Procedures)",
                    "option": "Warehouse에서 CREATE TABLE AS SELECT (CTAS), MERGE(지원 범위 내), INSERT/UPDATE, Stored Procedure를 이용해 대규모 SQL 기반 ELT 변환과 스냅샷/팩트 테이블 재구축을 수행한다",
                    "best_for": "T-SQL 전문 팀이 Spark 없이 분산 SQL 엔진으로 테라바이트급 Gold 스타 스키마를 구축·갱신",
                    "constraint": "Fabric Warehouse T-SQL은 기존 온프레미스 SQL Server 대비 일부 미지원 구문(예: Identity 컬럼의 특정 패턴, 트리거, XML/CLR 등)이 있으므로 Fabric T-SQL 지원 매트릭스를 확인해야 함",
                    "limit": "행 단위 커서(CURSOR) 또는 루프 기반 RBAR(Row-By-Agonizing-Row) T-SQL을 작성하면 분산 MPP 웨어하우스 성능이 심각하게 저하됨",
                    "diff": "분산 Warehouse 환경에서의 집합 기반(Set-based) CTAS/ELT와 T-SQL 제약 사항을 판별합니다.",
                },
                {
                    "name": "Surrogate Key 생성 & Slowly Changing Dimension (SCD Type 1 vs Type 2)",
                    "option": "원본 시스템 변경·다중 소스 통합에 독립적인 정수형 Surrogate Key(monotonically_increasing_id/row_number/HASH)를 부여하고, 이력 추적이 불필요한 오타 수정은 SCD Type 1(덮어쓰기), 고객 등급·부서 이동 이력을 과거 시점 기준으로 분석해야 할 때는 SCD Type 2(ValidFrom/ValidTo/IsCurrent)를 구현한다",
                    "best_for": "조직 개편이나 고객 등급 변경 후에도 과거 매출 집계가 당시 소속·등급 기준으로 왜곡 없이 재현됨",
                    "constraint": "SCD Type 2 적용 시 팩트 적재 과정에서 거래일 기준 유효 구간(TransactionDate BETWEEN ValidFrom AND ValidTo)과 조인해 정확한 Surrogate Key를 매핑해야 함",
                    "limit": "자연 키(Natural Key)로만 조인하고 SCD Type 1로 덮어쓰면 작년에 '실버' 등급 고객에게 발생한 매출이 올해 '골드' 등급 매출로 사후 왜곡됨",
                    "diff": "SCD Type 1 vs Type 2 설계 및 Fact 테이블과의 Surrogate Key 시점 매핑 원리를 구분합니다.",
                },
            ]),
            ("데이터 프로파일링 · 품질 검증 · 증분 새로 고침", [
                {
                    "name": "Power Query Data Profiling (Column Quality · Distribution · Profile)",
                    "option": "Power Query 편집기의 View 탭에서 Column Quality(Valid/Error/Empty 비율), Column Distribution(Distinct/Unique 개수), Column Profile(최소/최대/평균/표준편차/분포 히스토그램)을 활성화해 데이터 이상을 조기 탐지한다",
                    "best_for": "모델링 전 누락 키, 중복 ID(Primary Key 유일성 위배), 비정상 이상치와 널 비율을 즉시 진단",
                    "constraint": "기본 프로파일링은 상위 1,000행만 샘플링하므로 전체 데이터셋 검증이 필요할 때는 좌측 하단 상태를 'Column profiling based on entire data set'으로 전환해야 함",
                    "limit": "상위 1,000행 샘플링만 보고 중복 키나 후속 행의 NULL이 없다고 단정하면 차원 테이블 1:N 관계 설정 시 새로 고침 실패가 발생함",
                    "diff": "PL-300 핵심 함정인 '상위 1,000행 기본값 vs 전체 데이터셋 프로파일링' 및 Distinct vs Unique 구분을 확인합니다.",
                },
                {
                    "name": "Import 모델 Incremental Refresh (RangeStart / RangeEnd 파티셔닝)",
                    "option": "Power Query에 정확한 이름의 Date/Time 파라미터 `RangeStart`와 `RangeEnd`를 생성해 팩트 테이블 날짜 컬럼에 `>= RangeStart` 및 `< RangeEnd` 필터를 적용한 뒤, Power BI Incremental Refresh 정책(보관 기간/증분 기간)을 설정한다",
                    "best_for": "수년간 누적된 대용량 Import 팩트 테이블에서 최근 수일~수주 파티션만 빠르게 재적재",
                    "constraint": "반드시 한쪽은 포함(>=), 다른 쪽은 미포함(<) 조건을 사용해야 파티션 경계 행의 중복이나 누락을 방지하며, 원본 소스가 Query Folding을 지원해야 효과가 큼",
                    "limit": "파라미터 대소문자 오타나 양쪽 모두 `<=`, `>=`를 사용하면 경계 시각 데이터가 두 파티션에 중복 적재됨",
                    "diff": "RangeStart/RangeEnd의 정확한 명명 규칙, 경계 조건(>= 및 <), Query Folding 필수 요건을 판별합니다.",
                },
                {
                    "name": "Hybrid Table & Detect Data Changes (실시간 + 증분 최적화)",
                    "option": "Incremental Refresh 정책에서 과거 데이터는 Import 파티션으로 보관하고 최신 당일 파티션만 DirectQuery로 유지하는 Hybrid Table과, 변경 감지 컬럼(ModifiedDate)의 최대값이 변한 파티션만 갱신하는 Detect Data Changes를 구성한다",
                    "best_for": "수억 건 과거 이력은 인메모리 고속 조회를 유지하면서 오늘 발생한 최신 거래만 실시간 반영",
                    "constraint": "Hybrid Table 및 XMLA 기반 증분 파티션 관리는 Power BI Premium / Fabric Capacity(F-SKU) 라이선스 환경에서 완전히 지원됨",
                    "limit": "Detect Data Changes 없이 모든 증분 파티션을 매번 재로드하거나, 반대로 수정일만 추적해 삭제(Delete) 이벤트를 놓치지 않도록 주의해야 함",
                    "diff": "표준 Incremental Refresh, Detect Data Changes, Hybrid Table(Import+DirectQuery)의 차이를 구분합니다.",
                },
                {
                    "name": "Privacy Levels (Public · Organizational · Private) & Formula.Firewall",
                    "option": "각 데이터 소스의 기밀 수준(Public, Organizational, Private)을 일관되게 설정해 Private 소스 데이터가 Query Folding 과정 중 외부 Public 소스로 유출되는 것을 막고, 불가피한 다중 소스 결합 시 스테이징 쿼리 분리 또는 명시적 권한 모델로 Formula.Firewall 오류를 해결한다",
                    "best_for": "인사/급여(Private) 데이터가 외부 웹 API(Public) 쿼리 파라미터로 직렬화 전송되는 보안 사고 방지",
                    "constraint": "보안을 위해 'Ignore Privacy Levels' 옵션을 무조건 켜면 민감 키가 외부 소스 SQL/HTTP 요청으로 노출될 위험이 있음",
                    "limit": "로컬 Excel 목록(Private)을 SQL Server WHERE IN 절에 직접 병합하려다 Formula.Firewall 오류를 만나면 쿼리 구조를 스테이징/원본 분리에 맞게 재설계해야 함",
                    "diff": "Privacy Level 3단계의 의미와 Formula.Firewall 오류의 보안적 원인·올바른 해결책을 확인합니다.",
                },
            ]),
        ]),
        ("domain3", "📐", "D3: 시맨틱 모델링 · DAX 최적화", 30, 600, "Domain 3: Semantic Modeling & DAX Optimization (30%)", [
            ("Star Schema 모델링 & 관계(Relationship) 설계", [
                {
                    "name": "Star Schema (Fact vs Dimension) 및 Snowflake 비정규화 원칙",
                    "option": "집계 가능한 수치·트랜잭션 이벤트는 좁고 긴 Fact 테이블(외래키+수치만 포함)에 두고, 필터·슬라이싱 기준 속성(제품·고객·매장·날짜)은 넓고 짧은 Dimension 테이블로 분리하되 다단계 Snowflake 조인은 Power Query에서 단일 차원 테이블로 평탄화(Denormalize)한다",
                    "best_for": "DAX 필터 전파 단순화, 모호한 경로 제거, VertiPaq 엔진 압축률 및 쿼리 속도 극대화",
                    "constraint": "Fact 테이블의 고카디널리티 텍스트 설명이나 중복 차원 속성은 제거하고 Dimension의 기본키(1)와 Fact의 외래키(*)를 연결함",
                    "limit": "OLTP 원천 테이블을 단일 빅 평면 테이블(One Big Table)로 두거나 다단계 Snowflake 체인을 유지하면 VertiPaq 메모리 폭증과 DAX 복잡도가 급증함",
                    "diff": "PL-300·DP-600 최고 빈출 원칙인 Star Schema 정석(1:N 단방향, Snowflake 평탄화, Fact 슬림화)을 확인합니다.",
                },
                {
                    "name": "관계 카디널리티(1:N · 1:1 · N:N) 및 단방향(Single) vs 양방향(Both) 필터",
                    "option": "Dimension(1) → Fact(*) 방향의 단일(Single) 교차 필터를 기본 원칙으로 삼고, M:N 관계나 양방향(Both) 필터는 모호성(Ambiguity)과 심각한 성능 저하를 피하기 위해 가교 테이블(Bridge) + CROSSFILTER DAX 함수로 대체한다",
                    "best_for": "다중 Fact 테이블(예: Sales + Budget)이 공통 차원(Date, Product)을 공유할 때 순환 참조와 필터 누수 방지",
                    "constraint": "차원 간 슬라이서 동기화가 필요할 때는 양방향 관계 대신 Fact 테이블 기반 비주얼 레벨 필터(Measure IS NOT BLANK)를 우선 고려함",
                    "limit": "편의상 모든 관계에 'Both(양방향)'를 켜두면 다중 팩트 모델에서 경로 충돌로 모델 유효성 오류가 발생하거나 잘못된 집계가 출력됨",
                    "diff": "양방향(Bi-directional) 필터의 위험성과 Bridge Table / CROSSFILTER 대안을 판별합니다.",
                },
                {
                    "name": "활성(Active) vs 비활성(Inactive) 관계 및 Role-Playing Dimension",
                    "option": "Fact 테이블에 주문일(OrderDate)과 배송일(ShipDate) 등 여러 날짜 키가 있을 때, 하나의 Date 테이블과 주 관계만 Active(실선)로 두고 나머지는 Inactive(점선)로 설정한 뒤 필요 측정값에서만 `CALCULATE(..., USERELATIONSHIP(Fact[ShipDate], Date[Date]))`로 활성화하거나 독립 차원(Role-Playing)을 둔다",
                    "best_for": "동일 차원(날짜, 지역 등)을 여러 역할로 참조할 때 모호성 없는 모델 유지 및 선택적 기준일 분석",
                    "constraint": "두 테이블 사이에는 동시에 단 하나의 Active 관계만 존재할 수 있으며, 주문일/배송일을 한 차트 축에 동시에 비교해야 할 때는 Role-Playing 차원 복제가 유리할 수 있음",
                    "limit": "단일 Date 테이블에 주문일·배송일 두 개의 Active 관계를 동시에 걸려 시도하면 모델 자체가 허용하지 않음",
                    "diff": "Role-Playing Dimension 처리 방법(USERELATIONSHIP vs 테이블 복제)의 장단점을 구분합니다.",
                },
                {
                    "name": "전용 날짜 테이블(Mark as Date Table) & Granularity(세분성) 정렬",
                    "option": "연속된 모든 날짜가 누락 없이 포함된 전용 Date Dimension을 생성해 'Mark as Date Table'로 지정하고, 서로 다른 세분성(예: 일별 Sales vs 월별 Budget)의 Fact 테이블을 연결할 때는 월 단위 공통 차원 또는 할당(Allocation) 설계를 적용한다",
                    "best_for": "DAX Time Intelligence 함수(TOTALYTD, SAMEPERIODLASTYEAR)의 정확한 동작과 다중 세분성 예산 대 실적 비교",
                    "constraint": "Auto Date/Time 옵션은 숨겨진 로컬 날짜 테이블을 날짜 컬럼마다 자동 생성해 모델 크기를 부풀리므로 운영 모델에서는 반드시 비활성화함",
                    "limit": "거래가 없는 주말·공휴일이 빠진 팩트 테이블의 날짜 컬럼만으로 시계열 함수를 호출하면 전기 비교 값이 누락됨",
                    "diff": "Auto Date/Time 비활성화, Mark as Date Table 필수 요건, 다중 세분성(Grain) 처리 원칙을 확인합니다.",
                },
            ]),
            ("스토리지 모드(Import · DirectQuery · Direct Lake · Composite)", [
                {
                    "name": "Import Mode (VertiPaq 인메모리 엔진 최고 속도)",
                    "option": "데이터를 압축·인코딩해 Power BI/Fabric 메모리(VertiPaq)에 적재함으로써 복잡한 DAX 연산과 다중 비주얼 상호작용을 밀리초 단위로 응답하게 한다",
                    "best_for": "대부분의 엔터프라이즈 BI 대시보드, 복잡한 Time Intelligence/DAX 계산, 최고 사용자 응답성 요구",
                    "constraint": "예약된 새로 고침(Import) 주기에 따른 데이터 지연이 존재하며 용량(SKU)별 최대 모델 메모리 한도 내에 들어가야 함",
                    "limit": "초 단위 실시간 재고 확인이 필수이거나 메모리 한도를 수배 초과하는 원시 페타바이트 테이블 전체를 Import하려 하면 실패함",
                    "diff": "최고 성능과 DAX 완전 호환성을 제공하는 Import 모드의 강점과 메모리/신선도 제약을 구분합니다.",
                },
                {
                    "name": "DirectQuery Mode (실시간 소스 푸시다운 & 제약 사항)",
                    "option": "데이터를 메모리에 복사하지 않고 사용자가 보고서를 조작할 때마다 원본 DB(SQL Server, Snowflake 등)로 실시간 SQL 쿼리를 전송해 최신 데이터를 조회한다",
                    "best_for": "실시간(초 단위) 데이터 신선도가 필수이거나 데이터 주권·메모리 초과로 데이터 복제가 불가능한 경우",
                    "constraint": "원본 DB 동시성·인덱스 성능에 전적으로 의존하며 일부 Power Query/DAX 계산 열·Time Intelligence 기능 제한 및 100만 행 반환 한도가 적용됨",
                    "limit": "단순 성능 문제를 해결하려고 검증 없이 Import 대신 DirectQuery를 선택하면 오히려 매 클릭마다 원본 DB 부하와 심각한 지연이 발생함",
                    "diff": "DirectQuery가 필요한 정확한 유스케이스(실시간성, 초거대 미적재 데이터)와 성능·DAX 제약을 판별합니다.",
                },
                {
                    "name": "Direct Lake Mode (OneLake Delta 직접 로드 + Import 속도 + 무복사)",
                    "option": "Fabric Lakehouse/Warehouse의 OneLake Delta Parquet(V-Order) 컬럼을 예약 새로 고침 복사 없이 직접 VertiPaq 메모리로 온디맨드 로드해 Import급 DAX 성능과 실시간에 가까운 최신성을 동시에 달성한다",
                    "best_for": "Microsoft Fabric 기반 대용량(수억~수십억 행) 엔터프라이즈 시맨틱 모델의 표준 스토리지 모드",
                    "constraint": "T-SQL 뷰, 계산 테이블 등 미지원 객체나 SKU별 Guardrail(Parquet 파일 수/행 수/메모리 한도)을 초과하면 자동으로 DirectQuery 모드로 Fallback될 수 있음(DirectLakeBehavior 설정 확인)",
                    "limit": "Lakehouse의 T-SQL View 위에 Direct Lake 모델을 걸면 DirectQuery로 폴백되어 기대한 인메모리 성능이 나오지 않음",
                    "diff": "DP-600 핵심 시험 주제인 Direct Lake의 동작 원리, V-Order 시너지, DirectQuery Fallback 조건을 구분합니다.",
                },
                {
                    "name": "Composite Model & Dual Storage Mode + User-Defined Aggregations",
                    "option": "대용량 Fact 테이블은 DirectQuery로 두고 요약 집계 테이블(Aggregated Fact)은 Import로 두어 Power BI가 요약 수준 쿼리는 인메모리 Import로 자동 라우팅(Manage Aggregations)하게 하며, 공유 Dimension은 Dual 모드로 설정한다",
                    "best_for": "수십억 행 상세 조회(DirectQuery)와 상위 KPI/월별 트렌드 초고속 응답(Import Aggregations)을 동시에 만족",
                    "constraint": "Dimension을 Import로만 두면 DirectQuery Fact와 조인 시 성능이 저하되므로 Dual 모드로 두어 Import/DQ 양쪽 모두와 최적으로 결합함",
                    "limit": "집계 테이블(Import)과 상세 테이블(DQ) 간 새로 고침 시점이 어긋나면 KPI 합계와 드릴다운 상세 합계가 일치하지 않을 수 있음",
                    "diff": "Dual 모드의 역할(차원 테이블용)과 Composite + Aggregations 최적화 구조를 확인합니다.",
                },
            ]),
            ("DAX 핵심 원리: Evaluation Context · CALCULATE · Time Intelligence", [
                {
                    "name": "Row Context vs Filter Context 및 Context Transition(컨텍스트 전환)",
                    "option": "계산 열(Calculated Column)이나 반복자 함수(SUMX, AVERAGEX, FILTER)가 생성하는 행 컨텍스트와 슬라이서·시각화·CALCULATE가 생성하는 필터 컨텍스트를 구분하고, 행 컨텍스트 내부에서 측정값([Total Sales]) 또는 `CALCULATE(...)`를 호출할 때 발생하는 Context Transition(행 → 동등 필터 전환)을 정확히 이해한다",
                    "best_for": "중첩 반복 및 동적 순위(RANKX), 고객별 첫 구매일/누적 매출 계산 시 의도치 않은 전체 합계 반복 버그 방지",
                    "constraint": "반복자(`SUMX`) 안에 `CALCULATE` 없이 집계 함수(`SUM`)만 쓰면 행 컨텍스트가 필터로 전환되지 않아 모든 행에 전체 합계가 반복됨",
                    "limit": "Calculated Column을 남발해 행 단위 계산을 모델에 물리 저장하면 파일 크기와 새로 고침 시간이 폭증하므로 동적 집계는 반드시 Measure로 작성함",
                    "diff": "DAX의 가장 중요한 개념인 Row Context, Filter Context, Context Transition(암묵적 CALCULATE)을 판별합니다.",
                },
                {
                    "name": "CALCULATE & 필터 수정자(ALL · ALLEXCEPT · REMOVEFILTERS · KEEPFILTERS)",
                    "option": "`CALCULATE(<expr>, <filter1>, ...)`로 기존 필터 컨텍스트를 수정·재정의하며, 비율(%) 분모 계산 시 `REMOVEFILTERS()`(또는 `ALL()`), 특정 축만 유지 시 `ALLEXCEPT()`, 기존 슬라이서 필터를 덮어쓰지 않고 교집합으로 좁힐 때는 `KEEPFILTERS()`를 사용한다",
                    "best_for": "전체 대비 점유율(% of Total), 카테고리 내 비중, 특정 조건부 필터 측정값 구현",
                    "constraint": "`CALCULATE([Sales], Product[Color] = \"Red\")`는 내부적으로 `FILTER(ALL(Product[Color]), ...)`로 동작해 기존 색상 슬라이서를 덮어쓰므로, 교집합 필터가 필요하면 `KEEPFILTERS`로 감싸야 함",
                    "limit": "`FILTER(Sales, Sales[Amount] > 100)`처럼 전체 팩트 테이블을 스캔하는 테이블 필터 인수를 `CALCULATE`에 넘기면 심각한 메모리·CPU 저하가 발생함(컬럼 필터 사용 필수)",
                    "diff": "REMOVEFILTERS vs ALL vs ALLEXCEPT vs KEEPFILTERS 및 팩트 테이블 필터 안티패턴을 구분합니다.",
                },
                {
                    "name": "Time Intelligence (TOTALYTD · SAMEPERIODLASTYEAR · DATEADD) & DATESYTD",
                    "option": "표시(Mark as Date Table)된 연속 날짜 테이블을 기반으로 `TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATEADD('Date'[Date], -1, YEAR)`, `DATESINPERIOD`를 사용해 누계(YTD/MTD), 전년 동기 대비(YoY), 이동 평균(Rolling 12M)을 계산한다",
                    "best_for": "재무·영업 리포트의 기간 비교 KPI 및 동적 이동 합계 지표 표준화",
                    "constraint": "회계연도 마감일이 12월 31일이 아닌 경우 `TOTALYTD([Sales], 'Date'[Date], \"06/30\")`처럼 Year End Date 파라미터를 명시해야 함",
                    "limit": "단순 날짜 필터 없이 `SAMEPERIODLASTYEAR`를 쓰거나 날짜 테이블에 빈 날짜가 존재하면 계산이 비거나 런타임 오류가 남",
                    "diff": "YTD/YoY/Rolling 지표 작성법과 비달력 회계연도 파라미터 처리 및 날짜 연속성 요건을 확인합니다.",
                },
                {
                    "name": "VAR / RETURN 변수화 · DIVIDE · Iterator(SUMX) & Calculation Groups",
                    "option": "중복 계산 방지와 디버깅 가독성을 위해 `VAR ... RETURN`으로 중간 스칼라/테이블을 한 번만 평가해 재사용하고, 0 나눗셈 방지에는 `/` 대신 `DIVIDE(a, b, 0)`를 사용하며, 반복적인 기간 비교(YTD/YoY/QoQ) 측정값 폭발을 막기 위해 Calculation Groups(Tabular Editor / Power BI Model Explorer)를 도입한다",
                    "best_for": "DAX 성능 2~5배 향상, 0 나눗셈 Infinity 오류 차단, 측정값 개수 수백 개 → 수십 개로 축소",
                    "constraint": "`VAR`는 선언 시점의 컨텍스트에서 단 한 번 평가되어 상수화되므로 이후 `CALCULATE` 내부 필터 변경의 영향을 받지 않음에 주의해야 함",
                    "limit": "측정값이 20개이고 시간 비교 패턴이 10개라고 해서 200개 측정값을 수작업으로 복제하면 모델 유지보수가 불가능해짐",
                    "diff": "VAR 평가 시점(Lazy vs Eager), DIVIDE 안전성, Calculation Groups(SELECTEDMEASURE) 활용을 구분합니다.",
                },
            ]),
            ("VertiPaq 메모리 최적화 · Performance Analyzer · 진단 도구", [
                {
                    "name": "VertiPaq 압축 원리 (Cardinality 축소 · Value/Dictionary/RLE 인코딩)",
                    "option": "컬럼 카디널리티(고유 값 수)가 메모리 크기를 지배하므로 불필요한 고카디널리티 컬럼(거래 ID, 밀리초 타임스탬프, 미사용 감사 열)을 제거하고, DateTime은 Date와 Time 두 열로 분리하며, 소수점 정밀도를 필요한 자리수로 반올림해 Dictionary·RLE 압축률을 극대화한다",
                    "best_for": "시맨틱 모델 RAM 점유율 50~80% 절감 및 Direct Lake/Import 메모리 용량 초과 방지",
                    "constraint": "정렬(Sort) 순서가 RLE(Run-Length Encoding) 효율에 직접 영향을 주므로 Power Query/V-Order 단계에서 저카디널리티 주요 축 기준으로 정렬하면 압축률이 더 좋아짐",
                    "limit": "보고서에서 단 한 번도 쓰지 않는 UUID 기본키나 Full JSON 로그 텍스트 컬럼을 Fact 테이블에 남겨두면 메모리 대부분을 낭비함",
                    "diff": "VertiPaq의 3대 인코딩(Value, Dictionary, RLE)과 카디널리티 축소 전략(날짜/시간 분리, 미사용 열 제거)을 판별합니다.",
                },
                {
                    "name": "Performance Analyzer (DAX Query · Visual Display · Other 병목 분리)",
                    "option": "Power BI Desktop의 Performance Analyzer를 실행해 느린 보고서 페이지의 각 비주얼별 소요 시간을 'DAX query'(엔진 연산), 'Visual display'(브라우저/렌더링), 'Other'(대기열 경합)로 분해해 정확한 병목 원인을 특정한다",
                    "best_for": "페이지 로딩이 10초 이상 걸릴 때 DAX 최적화 대상인지, 비주얼 개수 과다(Other 대기)인지, 맵/복잡한 SVG 렌더링 문제인지 판별",
                    "constraint": "측정 시 캐시 왜곡을 막기 위해 빈 페이지에서 저장·재오픈하거나 DAX Studio로 캐시(Clear Cache)를 비운 상태에서 테스트해야 함",
                    "limit": "'Other' 시간이 길다면 단일 페이지에 30~40개 비주얼/카드가 몰려 동시 쿼리 경합이 발생한 것이므로 DAX만 고쳐서는 해결되지 않음",
                    "diff": "Performance Analyzer의 3대 시간 항목 해석과 Copy Query → DAX Studio 연계 워크플로를 구분합니다.",
                },
                {
                    "name": "DAX Studio & Server Timings (Storage Engine vs Formula Engine)",
                    "option": "DAX Studio에서 Server Timings를 켜 쿼리 실행 시간을 Storage Engine(SE, 멀티스레드 병렬·단순 집계)과 Formula Engine(FE, 단일스레드·복잡 로직)으로 나누어 분석하고, SE에서 처리할 수 있는 계산을 FE CallbackDataID로 넘기지 않도록 DAX를 리팩토링한다",
                    "best_for": "수초 걸리는 복잡한 DAX 측정값의 FE 병목과 과도한 SE Materialization(대량 중간 테이블 생성) 제거",
                    "constraint": "세로/가상 조인, IF 분기 안의 복잡한 측정값 호출, 비최적화 RANKX/FILTER 패턴은 FE 부하와 CallbackDataID를 유발함",
                    "limit": "단순히 총 실행 시간만 보고 감으로 식을 고치면 SE Cache Hit인지 실제 Cold Query 최적화인지 구별할 수 없음",
                    "diff": "SE(멀티스레드) vs FE(단일스레드), CallbackDataID, VertiPaq Analyzer(모델 메모리 분석) 활용을 판별합니다.",
                },
                {
                    "name": "TMDL (Tabular Model Definition Language) & Best Practice Analyzer(BPA)",
                    "option": "JSON 기반의 거대한 model.bim 대신 가독성 높은 YAML 유사 텍스트 포맷인 TMDL(Tabular Model Definition Language)로 시맨틱 모델을 편집·Git Diff 관리하고, Semantic Link(SemPy) 또는 Tabular Editor BPA 규칙으로 양방향 필터·미사용 열·서식 누락을 자동 감사한다",
                    "best_for": "대형 엔터프라이즈 시맨틱 모델의 코드 리뷰, 일괄 측정값 수정, 품질 게이트 자동화",
                    "constraint": "TMDL 폴더 구조에서 들여쓰기(Indentation) 오류는 모델 직렬화 실패를 일으키므로 스키마 검증을 거쳐 배포함",
                    "limit": "수백 개 측정값이 들어있는 모델을 매번 수작업 GUI 클릭만으로 검수하면 표준 명명 규칙·포맷 스트링 누락이 반복됨",
                    "diff": "DP-600 최신 범위인 TMDL 포맷, Semantic Link(SemPy), BPA 자동 품질 점검을 확인합니다.",
                },
            ]),
        ]),
        ("domain4", "📊", "D4: 시각화 · 거버넌스 · ALM", 20, 400, "Domain 4: Visualization, Governance & ALM (20%)", [
            ("Power BI 리포트 UX · 인터랙션 · 스토리텔링 최적화", [
                {
                    "name": "Drill-through · Cross-page Tooltip · Bookmarks & Selection Pane",
                    "option": "요약 차트에서 우클릭으로 상세 내역 페이지로 컨텍스트를 유지한 채 이동하는 Drill-through, 마우스 호버 시 보조 차트를 띄우는 Report Page Tooltip, 필터/레이어 표시 상태를 저장하는 Bookmarks를 조합해 깔끔한 1화면-다계층 UX를 설계한다",
                    "best_for": "단일 보고서 페이지에 과도한 표와 차트를 욱여넣지 않으면서 경영진 요약부터 거래 단위 상세까지 탐색 제공",
                    "constraint": "Bookmarks 생성 시 'Data'(필터 상태 유지 여부), 'Display'(숨김/표시 토글), 'Current Page', 'Selected Visuals vs All Visuals' 옵션을 목적에 맞게 체크/해제해야 의도치 않은 필터 초기화를 막음",
                    "limit": "페이지 전체 비주얼 상태를 덮어쓰는 Bookmark를 잘못 저장하면 사용자가 걸어둔 슬라이서가 버튼 클릭 시마다 초기화되는 불만이 생김",
                    "diff": "PL-300 UX 핵심 기능(Drill-through vs Drill-down, Bookmark 옵션 Data/Display/Selected Visuals)을 구분합니다.",
                },
                {
                    "name": "Field Parameters & Dynamic Formatting / What-If Parameters",
                    "option": "사용자가 슬라이서에서 측정값(매출/이익/수량)이나 분석 차원 축(지역/제품/채널)을 직접 교체할 수 있는 Field Parameters와 시뮬레이션용 Numeric Range Parameter, 조건부 동적 서식 문자열(Dynamic Format Strings)을 적용한다",
                    "best_for": "동일 차트를 지표별·축별로 수십 개 복제하지 않고 단 하나의 유연한 셀프서비스 차트로 통합",
                    "constraint": "기존 Bookmarks를 이용해 차트 5개를 겹쳐 놓고 숨김 전환하는 구식 방식보다 Field Parameters가 유지보수와 성능 면에서 월등히 우수함",
                    "limit": "서로 다른 단위(통화 ₩ vs 비율 %)를 하나의 Field Parameter로 묶으면서 동적 서식이나 적절한 FORMAT을 고려하지 않으면 숫자가 왜곡 표시됨",
                    "diff": "Field Parameters vs Bookmarks 대체 기준 및 What-If 파라미터 활용을 판별합니다.",
                },
                {
                    "name": "Edit Interactions · Sync Slicers & 조건부 서식 / 접근성(Accessibility)",
                    "option": "비주얼 간 교차 필터링(Filter) vs 강조(Highlight) vs 무시(None) 동작을 Edit Interactions로 세밀히 제어하고, 다중 페이지 공통 슬라이서는 Sync Slicers로 동기화하며, 색각 이상자를 고려한 색상 대비·Tab Order·Alt Text를 설정한다",
                    "best_for": "KPI 카드나 기준선 차트가 다른 클릭에 의해 원치 않게 필터링되는 현상 차단 및 전사 접근성 준수",
                    "constraint": "페이지 당 슬라이서와 비주얼 개수가 많을수록 초기 쿼리 수가 증가하므로 Filter Pane 활용 및 Apply 버튼(Query Reduction) 설정을 병행함",
                    "limit": "전년 대비 기준 카드까지 클릭 시 필터링되도록 방치하거나 빨강/초록 색상만으로 상태를 구분하면 오해와 접근성 위반이 발생함",
                    "diff": "Filter vs Highlight 차이, Sync Slicers, Filter Pane vs Canvas Slicer, 접근성(Alt Text/Tab Order)을 확인합니다.",
                },
                {
                    "name": "Paginated Reports (.rdl) · Dashboards(Pin/Alerts) · AI Visuals(Q&A / Decomposition Tree)",
                    "option": "수천 행의 완벽한 페이지 분할 인쇄/PDF/Excel 내보내기가 필요한 재무제표·송장에는 Paginated Reports(.rdl)를 사용하고, 여러 보고서 핵심 타일을 한눈에 모으고 데이터 알림(Alerts)을 거는 데는 Power BI Service Dashboard를, 원인 분해·자연어 탐색에는 Decomposition Tree·Key Influencers·Q&A(Synonyms 설정)를 사용한다",
                    "best_for": "인터랙티브 탐색(PBIX)과 정형 문서 출력(RDL), 실시간 임계치 알림 요구를 적재적소에 분리 대응",
                    "constraint": "Power BI Report(.pbix)의 테이블 비주얼은 스크롤 영역 내 일부만 PDF로 인쇄되므로 다중 페이지 전체 행 출력은 반드시 Paginated Report를 사용해야 함",
                    "limit": "임원에게 인쇄용 월간 거래 명세서 50페이지 PDF를 매일 자동 발송해야 하는데 일반 Power BI Report 내보내기만 고집하면 행이 잘림",
                    "diff": "Interactive Report(.pbix) vs Paginated Report(.rdl) vs Service Dashboard의 기능적 차이를 판별합니다.",
                },
            ]),
            ("보안 아키텍처: Workspace Roles · RLS · OLS · OneLake Security", [
                {
                    "name": "Workspace Roles (Admin · Member · Contributor · Viewer) 최소 권한 원칙",
                    "option": "콘텐츠 소비 전용 사용자에게는 반드시 Viewer 역할만 부여(또는 Power BI App 배포)해 RLS가 정상 작동하게 하고, 보고서/파이프라인 개발자는 Contributor, 배포/권한 관리자는 Member, 테넌트/용량 설정 관리자는 Admin으로 분리한다",
                    "best_for": "일반 뷰어가 시맨틱 모델 원본 데이터나 타 부서 보고서를 수정·다운로드하지 못하도록 엄격히 통제",
                    "constraint": "중요: RLS(행 수준 보안)는 Viewer 역할 사용자에게만 적용되며, Admin·Member·Contributor 역할 사용자는 RLS 규칙을 우회해 모든 행을 조회할 수 있음",
                    "limit": "보고서 소비자 전원에게 편하다는 이유로 Workspace Contributor 권한을 주면 RLS가 완전히 무력화되는 치명적 보안 사고가 남",
                    "diff": "PL-300·DP-600 최고 빈출 함정인 'RLS는 Workspace Viewer(또는 App 사용자)에게만 적용, Admin/Member/Contributor는 우회' 원칙을 확인합니다.",
                },
                {
                    "name": "Static & Dynamic Row-Level Security (RLS — USERPRINCIPALNAME)",
                    "option": "고정 부서별 역할(Static RLS) 대신 사용자 이메일을 반환하는 `USERPRINCIPALNAME()` 함수와 사용자-지역 매핑 테이블을 결합한 Dynamic RLS를 구현하고, 다대다 매핑 시 보안 필터 방향('Apply security filter in both directions') 옵션을 정확히 검토한다",
                    "best_for": "수천 명의 영업사원·지점장에게 단 하나의 시맨틱 모델과 단일 RLS 역할만으로 각자 담당 데이터만 노출",
                    "constraint": "Power BI Desktop의 'View as' 기능으로 특정 역할 및 특정 사용자 이메일(`Other user`) 기준 필터링을 반드시 사전 테스트하고, Service에서 Security 메뉴에 AD 그룹/사용자를 매핑해야 함",
                    "limit": "Desktop에서 역할만 만들고 Power BI Service 시맨틱 모델 Security에 사용자/보안 그룹을 추가하지 않으면 아무도 보고서를 볼 수 없음",
                    "diff": "Static vs Dynamic RLS, USERPRINCIPALNAME() vs USERNAME(), Service Security 매핑 절차를 구분합니다.",
                },
                {
                    "name": "Object-Level Security (OLS) & Data Masking / Build Permission",
                    "option": "민감한 테이블이나 컬럼(예: 원가, 인사 연봉, SSN) 자체의 존재와 스키마 메타데이터를 특정 역할에서 완전히 숨겨야 할 때는 OLS(Object-Level Security, Tabular Editor 등)를 적용하고, 별도 보고서 작성자에게만 시맨틱 모델 재사용을 허용할 때는 Build Permission을 부여한다",
                    "best_for": "단순 행 필터(RLS)를 넘어 특정 직군에게 급여/마진율 컬럼 자체를 차단하고 재사용 거버넌스 구현",
                    "constraint": "OLS로 숨겨진 컬럼을 직접 참조하는 비주얼을 열면 권한 없는 사용자에게 해당 비주얼 오류가 발생하므로 별도 보고서 분리나 대체 설계를 병행해야 함",
                    "limit": "동일 역할 내에 RLS와 OLS를 혼용해 서로 다른 테이블에 걸 때 규칙 충돌 및 예상치 못한 비주얼 깨짐이 발생할 수 있음",
                    "diff": "행 숨김(RLS) vs 테이블/열 메타데이터 자체 숨김(OLS) vs Read/Reshare/Build 권한 차이를 판별합니다.",
                },
                {
                    "name": "Power BI Apps(Audience 분리) & Service Principal 자동화",
                    "option": "워크스페이스 내부 개발 자산을 직접 노출하지 않고 승인된 보고서·대시보드만 Power BI App으로 패키징하며, 단일 워크스페이스 내에서도 최대 25개 Audience 그룹별로 보여줄 보고서 페이지를 세분화하고, API/CI-CD 자동화에는 개인 계정 대신 Service Principal을 사용한다",
                    "best_for": "개발 중인 중간 테이블·미완성 보고서 노출 차단 및 부서별 맞춤형 포털 경험 단일화",
                    "constraint": "Service Principal을 Fabric/Power BI REST API에서 사용하려면 Admin Portal 테넌트 설정에서 'Service principals can use Fabric APIs'를 허용하고 대상 보안 그룹을 지정해야 함",
                    "limit": "임직원 개인 계정 비밀번호로 배포 파이프라인과 새로 고침 자동화를 걸어두면 담당자 퇴사·MFA 변경 시 전사 파이프라인이 중단됨",
                    "diff": "Workspace 직접 공유 vs App + Multiple Audiences 배포 및 Service Principal 인증 설계를 구분합니다.",
                },
            ]),
            ("거버넌스 · Microsoft Purview · Lineage · Endorsement", [
                {
                    "name": "Item Endorsement (Promoted vs Certified) & 시맨틱 모델 재사용",
                    "option": "작성자가 품질을 자신 있게 권장하는 자산에는 'Promoted'를 부여하고, 중앙 거버넌스 검토자가 엄격한 기준(문서화·정확성·성능)을 통과한 골든 데이터셋에만 제한적으로 'Certified' 인증 배지를 부여해 전사 OneLake Data Hub에서 우선 검색되게 한다",
                    "best_for": "비슷한 이름의 중복 시맨틱 모델 난립(Spreadsheet Chaos) 방지 및 신뢰할 수 있는 단일 기준 모델(Golden Dataset) 확산",
                    "constraint": "Promoted는 쓰기 권한이 있는 누구나 지정할 수 있지만, Certified는 Admin Portal에서 지정된 공인 검토자 보안 그룹만 부여할 수 있음",
                    "limit": "모든 부서 팀원에게 Certified 부여 권한을 열어두면 인증 배지의 신뢰성과 거버넌스 의미가 사라짐",
                    "diff": "Promoted(작성자 권장) vs Certified(테넌트 지정 검토자 공식 인증)의 권한과 거버넌스 차이를 판별합니다.",
                },
                {
                    "name": "End-to-End Lineage View & Impact Analysis(영향도 분석)",
                    "option": "원본 데이터 소스 → Dataflow/Pipeline/Lakehouse → 시맨틱 모델 → 다수 워크스페이스의 보고서·대시보드까지 이어지는 Lineage View를 확인하고, 스키마 변경·컬럼 삭제 전 Impact Analysis로 영향받는 다운스트림 보고서 개수와 담당자에게 사전 공지한다",
                    "best_for": "Gold 테이블 컬럼 수정 시 전사 수십 개 보고서가 연쇄 파손되는 장애 예방",
                    "constraint": "워크스페이스 간 교차 연결된 시맨틱 모델 영향도를 정확히 파악하려면 Impact Analysis에서 Cross-workspace 하이라이트를 확인해야 함",
                    "limit": "영향도 분석 없이 Warehouse 뷰 컬럼명을 즉시 변경하면 연결된 모든 Power BI 보고서 새로 고침이 실패함",
                    "diff": "Lineage View(계보 추적)와 Impact Analysis(변경 파급 영향 사전 진단)의 운영 활용을 확인합니다.",
                },
                {
                    "name": "Microsoft Purview Sensitivity Labels(MIP) & Downstream Inheritance",
                    "option": "시맨틱 모델·Lakehouse·보고서에 Confidential / Highly Confidential 등 Microsoft Purview 정보 보호 민감도 레이블을 지정하면 다운스트림 보고서 및 내보낸 Excel/PDF/PowerPoint 파일까지 암호화와 워터마크·레이블이 자동 상속(Downstream Inheritance)된다",
                    "best_for": "데이터가 Power BI 바깥(로컬 Excel/PDF)으로 내보내진 뒤에도 DLP 및 엔터프라이즈 권한 암호화 유지",
                    "constraint": "다운스트림 상속이 작동하려면 Admin Portal 테넌트 설정에서 Sensitivity Labels와 Downstream Inheritance 옵션이 활성화되어야 함",
                    "limit": "레이블만 붙이고 DLP/암호화 정책이 연결되지 않은 단순 텍스트 태그는 외부 유출 시 실질적 파일 보호를 제공하지 못함",
                    "diff": "Purview Information Protection 민감도 레이블의 다운스트림·파일 내보내기 보호 상속 원리를 구분합니다.",
                },
                {
                    "name": "Microsoft Fabric Admin Portal · Monitoring Hub · Activity Log 감사",
                    "option": "Admin Portal에서 테넌트 수준 기능(내보내기, 외부 공유, Copilot, Git)을 보안 그룹 단위로 세분화 통제하고, Monitoring Hub로 진행/실패 중인 파이프라인·Spark·새로 고침 작업을 실시간 추적하며, 감사 로그(Activity Events API / Purview Audit)로 장기 규정 준수 감사를 수행한다",
                    "best_for": "중앙 CoE(Center of Excellence)의 테넌트 가드레일 유지 및 보안 감사 증적 확보",
                    "constraint": "Power BI/Fabric 기본 활동 로그는 보관 기간 제한이 있으므로 장기 감사를 위해 Fabric/Purview 감사 로그를 Lakehouse에 주기적으로 수집 저장하는 것이 권장됨",
                    "limit": "테넌트 설정을 'Entire organization'에 전면 개방(예: CSV 내보내기/Publish to web)하면 민감 데이터 외부 유출 경로를 통제할 수 없음",
                    "diff": "Publish to web(익명 공개 위험) 통제, Monitoring Hub vs Activity Log 장기 보관 구조를 구분합니다.",
                },
            ]),
            ("ALM(Deployment Pipelines · Git) & Fabric Capacity FinOps", [
                {
                    "name": "Deployment Pipelines (Dev → Test → Prod) & Deployment Rules",
                    "option": "Development, Test, Production 3단계 워크스페이스를 Deployment Pipeline으로 연결하고, 단계 간 승격 시 데이터 소스 연결(Dev DB → Prod DB)과 Power Query 파라미터(Environment=Prod)가 자동 전환되도록 Deployment Rules를 구성한다",
                    "best_for": "운영 보고서 직접 수정 금지, 검증된 변경분만 선별(Selective) 배포 및 신속한 Compare/Rollback",
                    "constraint": "Deployment Rules(Data source / Parameter rules)는 대상(Test/Prod) 워크스페이스 단계에서 설정하며, 첫 배포 후 규칙을 지정하고 재배포/새로 고침해야 운영 데이터가 반영됨",
                    "limit": "Deployment Rules 없이 Prod로 배포하면 Prod 보고서가 여전히 Dev 테스트 DB를 바라보거나 파라미터 불일치로 잘못된 수치를 보여줌",
                    "diff": "DP-600 ALM 핵심 출제 항목인 Deployment Pipelines 3단계, Compare diff, Deployment Rules 설정 위치를 확인합니다.",
                },
                {
                    "name": "Git Integration & PBIP (Power BI Project · PBIR/TMDL) 버전 관리",
                    "option": "Power BI Desktop 파일을 단일 바이너리(.pbix) 대신 텍스트 기반 프로젝트 포맷인 PBIP(보고서=PBIR, 모델=TMDL)로 저장하고, Fabric Workspace를 Azure DevOps 또는 GitHub 브랜치와 연동해 Pull Request 코드 리뷰·병합·자동 배포를 수행한다",
                    "best_for": "여러 개발자가 동일 시맨틱 모델/보고서에서 동시 작업 시 충돌 해결 및 변경 이력 추적(CI/CD)",
                    "constraint": "다수 개발자 협업 시 각자 개인 Feature Workspace를 Git Feature Branch에 연결해 작업 후 PR로 Main(Dev/Shared)에 병합하는 워크플로를 권장함",
                    "limit": "바이너리 `.pbix` 파일을 SharePoint/Git에 올리면 측정값 한 줄을 고쳐도 텍스트 Diff와 머지가 불가능해 덮어쓰기 충돌이 발생함",
                    "diff": "바이너리 .pbix vs 텍스트 기반 .pbip(PBIR+TMDL) 구조와 Branch-out 워크플로를 구분합니다.",
                },
                {
                    "name": "Fabric Capacity (F-SKU) · CU(Capacity Units) · Smoothing & Bursting",
                    "option": "모든 Fabric 워크로드(Data Factory, Spark, Warehouse, Power BI)가 공유하는 단일 F-SKU Capacity의 CU(Capacity Units) 소비 구조를 이해하고, 단기 스파이크를 완화하는 Bursting 및 Background(24시간)/Interactive(5분) Smoothing 메커니즘을 고려해 작업 스케줄을 분산한다",
                    "best_for": "불필요한 과다 SKU 사이징 없이 피크 타임 보고서 지연과 스로틀링(Throttling) 방지",
                    "constraint": "누적 부채(Carryforward)가 임계치를 초과하면 Interactive Delay(지연) → Interactive Rejection(차단) → Background Rejection 순으로 스로틀링이 단계 발동됨",
                    "limit": "모든 대형 Spark ETL과 Power BI Import 새로 고침을 정각(예: 오전 06:00)에 동시 스케줄링하면 CU 급등으로 출근 시간 사용자 보고서가 스로틀링됨",
                    "diff": "DP-600 FinOps 핵심 개념인 Interactive vs Background Smoothing, Bursting, Throttling 발동 단계를 구분합니다.",
                },
                {
                    "name": "Microsoft Fabric Capacity Metrics App & Surge Protection / Pause-Resume",
                    "option": "Fabric Capacity Metrics App의 Compute/Storage 페이지에서 CU 사용률(% Overload), 시간대별 피크 워크로드, 스로틀링 주범 아이템(Top Consumers)을 식별하고, 비업무 시간 F-SKU Pause/Resume 또는 Autoscale/Surge Protection으로 비용과 가용성을 최적화한다",
                    "best_for": "어떤 부서의 비효율적 DAX/Spark/Dataflow가 전체 용량을 고갈시키는지 정확히 추적(Chargeback/튜닝)",
                    "constraint": "F-SKU를 Pause하면 컴퓨팅 비용은 정지되지만 OneLake 스토리지 과금은 유지되며, Pause 중에는 해당 용량 내 모든 보고서·파이프라인 접근이 중단됨",
                    "limit": "F2/F4 소형 용량을 멈춤 없이(24/7) 방치하거나 Metrics App 진단 없이 무조건 SKU만 계속 상향하면 클라우드 비용이 낭비됨",
                    "diff": "Capacity Metrics App 진단 지표와 F-SKU Pause/Resume 시 과금·서비스 영향 범위를 판별합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Microsoft Fabric & Power BI (DP-600 · PL-300) 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: OneLake, Lakehouse & Data Ingestion (25%)\n",
        "domain2": "# Domain 2: Data Transformation & Preparation (25%)\n",
        "domain3": "# Domain 3: Semantic Modeling & DAX Optimization (30%)\n",
        "domain4": "# Domain 4: Visualization, Governance & ALM (20%)\n",
    },
    "glossary_md": "# 📖 Microsoft Fabric & Power BI (DP-600 · PL-300) 대백과 용어사전\n",
}


def main():
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, MS_FABRIC_BI_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(MS_FABRIC_BI_CFG["overview_md"]):
            MS_FABRIC_BI_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(MS_FABRIC_BI_CFG["glossary_md"]):
            MS_FABRIC_BI_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(MS_FABRIC_BI_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(MS_FABRIC_BI_CFG["domain_mds"][dk]):
                MS_FABRIC_BI_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(MS_FABRIC_BI_CFG)
    # Sync UX & CBT fixes from pmp/ and sap/
    track_root = os.path.join(repo, MS_FABRIC_BI_CFG["slug"])
    pmp_portal_js = os.path.join(repo, "pmp", "portal.js")
    if os.path.exists(pmp_portal_js):
        shutil.copy2(pmp_portal_js, os.path.join(track_root, "portal.js"))
    sap_portal_css = os.path.join(repo, "sap", "portal.css")
    if os.path.exists(sap_portal_css):
        shutil.copy2(sap_portal_css, os.path.join(track_root, "portal.css"))
    sap_cbt_css = os.path.join(repo, "sap", "cbt-app", "style.css")
    if os.path.exists(sap_cbt_css):
        shutil.copy2(sap_cbt_css, os.path.join(track_root, "cbt-app", "style.css"))


if __name__ == "__main__":
    main()
