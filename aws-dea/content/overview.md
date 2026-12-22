# AWS Certified Data Engineer - Associate (DEA-C01) 종합 학습 가이드

> **시험 코드**: `DEA-C01` · **문항 수**: 65문항 (채점 50문항 + 미채점 15문항) · **시험 시간**: 130분 · **합격 기준**: 720 / 1,000점 (약 72%) · **유형**: 객관식(단일 선택 / 다중 선택)

AWS Certified Data Engineer - Associate (`DEA-C01`)는 AWS 환경에서 확장 가능하고 안전하며 비용 효율적인 데이터 파이프라인을 설계·구축·운영·보안 통제하는 실무 역량을 검증하는 시험입니다. 기존 Data Analytics Specialty(`DAS-C01`)의 핵심 실무 패턴을 Associate 수준으로 재편하면서 **Apache Iceberg/Hudi 오픈 테이블 포맷, Redshift Zero-ETL & Serverless, AWS Glue Data Quality(DQDL), Amazon MWAA, Lake Formation LF-TBAC, Amazon DataZone** 등 최신 AWS 데이터 플랫폼 역량이 대폭 강화되었습니다.

---

## 1. 공식 시험 블루프린트 및 도메인별 가중치

| 도메인 | 공식 명칭 | 비중 | 2,000문항 CBT 배분 | 핵심 서비스 · 기술 스택 |
| :--- | :--- | :---: | :---: | :--- |
| **Domain 1** | **Data Ingestion and Transformation** (데이터 수집 및 변환) | **34%** | **680문항** | Kinesis Data Streams/Firehose, MSK, Flink, DMS(CDC), AppFlow, DataSync, Transfer Family, AWS Glue(DynamicFrame/Bookmarks), EMR Serverless, Lambda, Iceberg/Hudi/Delta, Schema Registry |
| **Domain 2** | **Data Store Management** (데이터 스토어 관리) | **26%** | **520문항** | S3 Partitioning/Projection/Parquet/ORC/Lifecycle/Object Lock, Redshift RA3/Serverless/DISTKEY/SORTKEY/Spectrum/Zero-ETL, DynamoDB/Streams/GSI, OpenSearch, Timestream, Neptune, Glue Data Catalog/Partition Index |
| **Domain 3** | **Data Operations and Support** (데이터 운영 및 지원) | **22%** | **440문항** | Step Functions(Standard/Express/Distributed Map), Amazon MWAA(Airflow), EventBridge(Rules/Pipes/Scheduler), Glue Workflows, Glue Data Quality(DQDL), DataBrew, CloudWatch/Spark UI/X-Ray, DLQ/Idempotency, Small File & Skew 튜닝, FinOps |
| **Domain 4** | **Data Security and Governance** (데이터 보안 및 거버넌스) | **18%** | **360문항** | Lake Formation(LF-TBAC, Row/Column/Cell Filter, Cross-Account RAM), SSE-KMS/S3 Bucket Key, Redshift RLS/DDM, Secrets Manager, Amazon Macie, Amazon DataZone, CloudTrail Data Events, VPC Endpoints(Gateway/Interface), SCP |
| **합계** | **DEA-C01 전체 범위** | **100%** | **2,000문항** | **실무 아키텍처 트레이드오프 + 비용/성능/보안 최적화 통합 검증** |

> [!IMPORTANT]
> **DEA-C01 출제 성향 핵심**: 전체 문제의 절반 이상이 단순 서비스 정의가 아니라 **"가장 운영 오버헤드가 적으면서(least operational overhead)", "가장 비용 효율적이며(most cost-effective)", "가장 빠르게 구현 가능한(with minimal code)"** 조합을 고르는 시나리오형 문제입니다. 동일 기능을 수행하더라도 요구 지연 시간(Sub-second vs Near Real-time vs Batch), 데이터 크기(MB vs TB/PB), 팀 역량(SQL vs PySpark vs No-Code)에 따라 정답 서비스가 갈립니다.

---

## 2. 전체 아키텍처 조감도 (시각화 다이어그램)

### 2.1 수집 · 변환 · 레이크하우스 및 목적별 데이터 스토어 (Domain 1 & Domain 2)

![AWS DEA-C01 Ingestion & Lakehouse Architecture](./images/01_aws_dea_ingestion_lakehouse.svg)

데이터 엔지니어링의 상류(Upstream)인 **수집(Ingestion) → 변환(Transformation) → 저장(Storage)** 흐름은 크게 세 갈래의 속도로 움직입니다.

1. **초저지연 스트리밍 경로 (Hot Path)**: 프로듀서 → Kinesis Data Streams 또는 MSK → Managed Service for Apache Flink(상태 기반 윈도우 집계) → DynamoDB / OpenSearch / Redshift.
2. **준실시간 CDC & 레이크하우스 경로 (Warm Path)**: 운영 DB(RDS/Aurora) → DMS CDC 또는 Zero-ETL → Amazon Data Firehose / Glue Streaming → S3 Apache Iceberg(ACID Upsert/Time Travel) → Athena / Redshift Spectrum.
3. **대용량 배치 & 하이브리드 경로 (Batch Path)**: 온프레미스(DataSync), B2B 파트너(Transfer Family), SaaS(AppFlow) → S3 Raw(Bronze) → Glue ETL(DynamicFrame + Bookmarks) / EMR Serverless → S3 Parquet(Silver/Gold) → Redshift RA3 `COPY` 적재.

### 2.2 오케스트레이션 · 데이터 품질 · 보안 거버넌스 (Domain 3 & Domain 4)

![AWS DEA-C01 Operations, Governance & Security](./images/02_aws_dea_ops_governance_security.svg)

파이프라인을 프로덕션에서 지속 운영하려면 **오케스트레이션 · 관측성 · 품질 검증 · 세밀한 보안 제어**가 필수입니다.

1. **오케스트레이션 계층**: Glue 단독 체인은 **Glue Workflows**, AWS 이종 서비스 결합과 장기/대규모 팬아웃은 **Step Functions(Standard/Express/Distributed Map)**, Python DAG 생태계 및 날짜 백필은 **Amazon MWAA**, 이벤트 필터링 및 1:1 소스-타깃 연결은 **EventBridge Rules/Pipes**가 담당합니다.
2. **품질 및 FinOps 계층**: **AWS Glue Data Quality(DQDL)**로 불량 데이터를 적재 전 격리하고, **Small File Compaction(`coalesce`/`OPTIMIZE`)**과 **Spark AQE/Salting**으로 셔플·스큐 병목을 해소하며, **Athena Workgroup 상한**과 **Glue Flex**로 예산을 통제합니다.
3. **보안 및 거버넌스 계층**: **Lake Formation LF-TBAC + Data Filters**로 테이블 복제 없이 행·열·셀 단위 보안을 구현하고, **SSE-KMS + S3 Bucket Key**로 암호화 비용을 절감하며, **Amazon Macie**로 PII 유출을 탐지하고, **Amazon DataZone**으로 도메인 간 데이터 구독 거버넌스를 운영합니다.

---

## 3. 4주 집중 합격 로드맵 (4-Week Study Plan)

| 주차 | 학습 목표 | 집중 도메인 & 실습 과제 | CBT 목표 |
| :---: | :--- | :--- | :--- |
| **1주차** | **수집 · 스트리밍 · CDC 완전 정복** | `domain1.md` 전반부 정독 · KDS vs Firehose vs MSK 트레이드오프 표 암기 · DMS Full Load+CDC 및 Glue Bookmarks/DynamicFrame 코드 패턴 숙지 · Iceberg vs Hudi 비교 | D1 300문항 풀이 (정답률 70%+) |
| **2주차** | **S3 레이크 & Redshift/NoSQL 스토어 마스터** | `domain2.md` 정독 · S3 파티셔닝/Projection/Parquet/Lifecycle 규칙 정리 · Redshift RA3/Serverless 및 `DISTKEY`/`SORTKEY`/`COPY`/`UNLOAD`/Spectrum/Zero-ETL 튜닝 | D1+D2 누적 800문항 (정답률 75%+) |
| **3주차** | **오케스트레이션 · 품질 · 성능/비용 튜닝** | `domain3.md` 정독 · Step Functions vs MWAA vs EventBridge Pipes 분기점 · DQDL 구문 및 `EvaluateDataQuality` · Spark Skew(Salting/AQE) & Small File 해결 | D3 440문항 집중 + 오답 노트 |
| **4주차** | **보안 거버넌스 통합 & 실전 모의고사** | `domain4.md` + `glossary.md` 전체 복습 · Lake Formation LF-TBAC/Cell-level/Cross-Account 흐름 정리 · SSE-KMS/Bucket Key, Macie, DataZone, VPC Endpoint 점검 | 실전 모드 65문항(130분) × 3회 이상 (80%+ 유지) |

---

## 4. 시험에 반드시 나오는 Top 10 함정(Exam Traps) 요약

시험에서는 그럴듯해 보이지만 실무 제약이나 비용/아키텍처 원칙에 위배되는 오답 선지(Distractor)가 반복적으로 출제됩니다.

| 순위 | 함정 시나리오 (오답 패턴) | 왜 틀렸는가? (핵심 제약) | 올바른 정답 아키텍처 |
| :---: | :--- | :--- | :--- |
| **1** | **"Kinesis Data Firehose로 500ms 이내 초저지연 실시간 경보 파이프라인 구축"** | Firehose는 최소 **60초** (또는 1 MB) 버퍼링 지연이 있어 Sub-second 실시간 처리가 불가함 | **Kinesis Data Streams (또는 MSK)** + **Lambda / Managed Flink** 사용 |
| **2** | **"Glue 작업에서 워커 수(DPU)를 2배로 늘려 단일 태스크 99% 정체(Data Skew) 해결"** | 특정 키(NULL 등)에 데이터가 몰린 Skew는 1개 익스큐터 코어가 처리하므로 워커를 늘려도 빨라지지 않음 | **Spark AQE Skew Join**, **Key Salting**, 소형 테이블 **Broadcast Join** 적용 |
| **3** | **"S3에 수백만 개의 10 KB JSON 파일이 있는데 Athena `LIMIT 10`으로 스캔 비용 절감"** | 비압축/비파티션 JSON에서 `LIMIT`는 전체 파일 I/O 및 메타데이터 리스팅 오버헤드를 막지 못함 | **Parquet/ORC 변환 + Snappy/ZSTD + Compaction(128~512 MB) + 파티셔닝** |
| **4** | **"Lake Formation으로 컬럼/행 보안을 걸었는데 사용자가 여전히 민감 컬럼을 조회함"** | 사용자 IAM 역할에 `s3:GetObject` 직접 권한이 남아 있거나 `IAMAllowedPrincipals` Super 권한이 활성 상태 | S3 직접 IAM 접근 제거, `IAMAllowedPrincipals` 해제 후 **Lake Formation Credential Vending**만 허용 |
| **5** | **"부서별로 행/열 권한이 다르므로 S3 버킷에 부서별 복제본(Copy) 생성"** | 스토리지 중복 비용, 동기화 지연, 관리 복잡성이 폭증하는 안티패턴 | 단일 테이블 위에 **Lake Formation Data Filters(Row/Column/Cell 보안)** 적용 |
| **6** | **"Glue ETL Job이 VPC 내 RDS에 붙도록 Network Connection을 연결했는데 S3 타임아웃 발생"** | Glue VPC Connection 연결 시 트래픽이 VPC 서브넷으로 라우팅되는데 S3로 가는 경로(NAT 또는 VPC Endpoint)가 없음 | 서브넷 라우팅 테이블에 무료 **S3 VPC Gateway Endpoint** 추가 |
| **7** | **"S3 버킷을 SSE-KMS로 암호화한 뒤 수백만 개 소형 파일 처리 시 KMS 스로틀링 및 요금 폭증"** | 객체마다 `kms:GenerateDataKey`/`Decrypt` API가 호출되어 리전 초당 한도(TPS)와 요금이 급증 | **S3 Bucket Key** 활성화 (KMS 요청 비용 최대 99% 절감) |
| **8** | **"Redshift에서 대용량 결과 추출 시 Python 클라이언트에서 `SELECT *` 페이징으로 S3 업로드"** | 모든 데이터가 리더 노드(Leader Node) 단일 스트림을 통과해 병목과 메모리 장애 발생 | 컴퓨트 노드에서 S3로 병렬 직접 내보내는 **`UNLOAD`** 명령 사용 |
| **9** | **"고카디널리티 컬럼(`user_id`, `timestamp` 초)으로 S3 Hive 파티셔닝 및 Glue Crawler 실행"** | 수백만 개 미세 파티션 폴더와 소형 파일이 생성되어 Athena Planning Time 및 Crawler 비용 폭증 | 날짜(`year/month/day`) 등 적정 카디널리티 파티션 + **Partition Projection** 또는 **Iceberg Hidden Partitioning** |
| **10** | **"Amazon Macie를 파이프라인 앞에 두어 S3에 적재되는 모든 PII 데이터를 자동 마스킹"** | Macie는 S3 내 민감 데이터를 **탐지·분류·경보**하는 서비스이며 데이터를 직접 변조·마스킹하지 않음 | 탐지는 **Macie**, 실제 마스킹/비식별화는 **Glue / Glue DataBrew / Lambda**로 수행 |

---

## 5. 서비스 선택 의사결정 치트시트 (Quick Decision Matrix)

### 5.1 스트리밍 & 데이터 이동 서비스 선택
- **다중 소비자 독립 읽기 + 365일 재처리 + 1초 미만 지연** → **Amazon Kinesis Data Streams** (EFO 활용)
- **소비자 앱 코드 없이 S3/Redshift/OpenSearch/Iceberg 자동 버퍼링 적재** → **Amazon Data Firehose**
- **기존 Apache Kafka 클러스터·Debezium·Kafka Connect 무수정 이관** → **Amazon MSK (+ MSK Connect)**
- **실시간 5분 슬라이딩 윈도우·세션 집계·워터마크 지연 데이터 처리** → **Amazon Managed Service for Apache Flink**
- **운영 DB(Oracle/Postgres/MySQL) 무중단 초기 적재 + 지속 변경분(CDC) 복제** → **AWS DMS (Full Load + CDC)**
- **Aurora/RDS/DynamoDB 변경분을 코드 없이 Redshift로 초 단위 직접 복제** → **Redshift Zero-ETL Integration**
- **Salesforce/SAP/ServiceNow 등 외부 SaaS 연동** → **Amazon AppFlow**
- **온프레미스 NFS/SMB 수백 TB 고속 온라인 전송** → **AWS DataSync** (외부 B2B 파트너 SFTP는 **Transfer Family**, 오프라인 물리 전송은 **Snowball Edge**)

### 5.2 변환 & 오케스트레이션 서비스 선택
- **카탈로그 통합 + 서버리스 PySpark/Scala ETL + 증분 Bookmark** → **AWS Glue ETL** (비긴급 배치는 **Glue Flex**)
- **15분 이내·10 GB 이하 경량 이벤트/레코드 변환** → **AWS Lambda**
- **수십~수백 TB·커스텀 라이브러리·Spot 비용 극대화·Trino/Hive/HBase** → **Amazon EMR (Serverless / EC2 / EKS)**
- **코드 없는 시각적 프로파일링 및 정제 레시피** → **AWS Glue DataBrew**
- **AWS 서비스(Glue/Lambda/EMR/Athena/SNS) JSON 상태 머신·장기 실행/대규모 S3 병렬 맵** → **AWS Step Functions**
- **기존 Python Airflow DAG·복잡한 날짜 백필(Backfill)·커스텀 Sensor** → **Amazon MWAA**
- **SQS/Kinesis/DynamoDB Streams에서 이벤트 필터링/보강 후 1:1 직접 전송(보일러플레이트 Lambda 제거)** → **Amazon EventBridge Pipes**

---

## 6. 학습 팁: 2,000문항 CBT & 용어사전 활용법

1. **개념 학습 후 즉시 도메인별 CBT 점검**: 좌측/상단 탭에서 `D1`~`D4` 본문을 읽은 뒤, 상단 **CBT 모의고사** 탭에서 해당 도메인 필터로 20~30문항씩 집중 풀이하세요.
2. **선지 분석 4원칙**: 모든 문제에서 ① **지연 시간 요구**(Sub-second vs Minute vs Batch), ② **운영 오버헤드 최소화**(Serverless/Managed 우선), ③ **비용 구조**(Athena 스캔 바이트, S3 요청 수, Glue DPU), ④ **보안 경계**(Lake Formation vs IAM vs VPC Endpoint)를 체크하면 정답률이 급상승합니다.
3. **실시간 용어사전 검색**: 헷갈리는 키워드(`DQDL`, `LF-TBAC`, `Partition Projection`, `IteratorAgeMilliseconds`, `RA3`, `MoR vs CoW` 등)는 **용어사전** 탭에서 즉시 검색해 한계점과 시험 함정까지 함께 확인하세요.
