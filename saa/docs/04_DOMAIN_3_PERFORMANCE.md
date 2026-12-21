# ⚡ Domain 3: 고성능 컴퓨트 · 스토리지 · DB & 생성형 AI 인프라 (24%)

> **워크로드의 I/O · 지연시간(P99) · 동시성 패턴을 정확히 읽어 최적의 클라우드 프리미티브를 조합하는 성능 공학**  
> **Task 3.1** 고성능 스토리지 · **Task 3.2** 탄력적 컴퓨트 · **Task 3.3** 고성능 DB · **Task 3.4** 확장형 네트워크 · **Task 3.5** 데이터 수집·변환  
> 공식 참조: [Performance Efficiency Pillar](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html) · [S3 Storage Classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html) · [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html)

---

## 1. 컴퓨트 & 로드 밸런싱 성능 설계

<figure class="textbook-figure">
  <img src="./assets/images/06_compute_storage_decision_matrix.svg" alt="고성능 컴퓨트 및 스토리지 설계 매트릭스" />
  <figcaption><strong>[그림 6]</strong> EC2 · ECS Fargate · EKS · Lambda 컴퓨트 선택 기준과 Object(S3) · Block(EBS) · File(EFS/FSx) 3대 스토리지 패러다임 매트릭스</figcaption>
</figure>

### 1.1 컴퓨트 4대 패러다임 & Auto Scaling 전략

1. **Amazon EC2 & Placement Groups**:
   - **Cluster Placement Group**: 단일 AZ 내 초근접 물리 랙 배치 → **초저지연·초고대역폭(100~200Gbps)**, HPC·분산 AI 학습에 필수.
   - **Spread Placement Group**: 서로 다른 물리 하드웨어 랙에 최대 7대/AZ 분산 → 극단적 가용성이 필요한 소수 핵심 노드.
   - **Partition Placement Group**: 대규모 분산 데이터(Kafka, Cassandra, Hadoop)를 논리 파티션별 랙 격리.
2. **EC2 Auto Scaling 4대 정책**:
   - **Target Tracking (기본 권장)**: 온도조절기 방식(`CPU = 50%` 또는 `ALBRequestCountPerTarget` 유지).
   - **Step Scaling**: 알람 초과 폭에 따라 차등 증설(+2대 / +4대).
   - **Predictive Scaling**: ML이 과거 14일 데이터로 향후 **48시간 부하를 예측**해, 부팅이 느린 앱을 출근 피크 **이전**에 선제 증설 ([Docs](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-predictive-scaling.html)).
3. **AWS Lambda 성능 튜닝 & 콜드스타트 제거**:
   - **메모리 = CPU 비례 법칙**: Lambda는 128MB~10,240MB 설정 가능하며, **1,769MB에서 정확히 1 vCPU**를 할당받습니다. CPU 집약적 작업은 메모리를 늘리면 실행 시간이 단축되어 오히려 총비용이 내려가는 경우가 많습니다.
   - **SnapStart (무료)** vs **Provisioned Concurrency (유료)**: Java/Python/.NET 함수의 초기화 지연은 **SnapStart**로 무료 단축(단, EFS·Provisioned Concurrency와 병행 불가). 모든 런타임에서 P99 10ms급 엄격한 SLA가 필요하면 **Provisioned Concurrency** 선택.
4. **ECS Fargate vs Amazon EKS**:
   - AWS 중심 빠른 운영·컨트롤 플레인 비용 \$0 → **ECS on Fargate**.
   - 멀티클라우드 이식성·Karpenter 초고속 GPU 노드 스케일링·vLLM/Ray/Argo CD 생태계 → **Amazon EKS**.

### 1.2 Elastic Load Balancing (ALB vs NLB vs GWLB) 정밀 선택

| 기준 | Application Load Balancer (ALB) | Network Load Balancer (NLB) | Gateway Load Balancer (GWLB) |
| :--- | :--- | :--- | :--- |
| **OSI 계층** | Layer 7 (HTTP/HTTPS/gRPC/WebSocket) | Layer 4 (TCP/UDP/TLS) | Layer 3/4 (**GENEVE 포트 6081**) |
| **핵심 강점** | URL 경로·호스트·헤더 라우팅, WAF 직결, Sticky Session | 초저지연, 초당 수백만 req, **AZ별 고정 Static/Elastic IP**, 클라이언트 IP 보존 | 서드파티 방화벽·IDS/IPS 가상 어플라이언스 투명 삽입 |
| **Lambda 타겟** | **직접 지원 ✅** | 불가 ❌ (NLB → ALB → Lambda 체이닝 필요) | 불가 ❌ |

---

## 2. 스토리지 3대 패러다임 (Object · Block · File)

### 2.1 Amazon S3 8대 스토리지 클래스 & 성능 최적화

| 스토리지 클래스 | 최소 보관 기간 | 조회 지연 시간 | 핵심 용도 및 아키텍처 주의점 |
| :--- | :---: | :---: | :--- |
| **S3 Express One Zone** | 없음 | **한 자릿수 ms** | 단일 AZ 디렉터리 버킷. AI/ML 학습·실시간 분석 최강 성능. *(주의: CloudFront 직접 오리진 불가)* |
| **S3 Standard** | 없음 | ms | 3+ AZ 내구성(11 9's). 빈번 접근 웹·앱 자산 |
| **S3 Intelligent-Tiering** | **없음** | ms (자동 이동) | 접근 패턴을 예측할 수 없을 때 자동 티어링 (128KB 미만은 Frequent 유지) |
| **S3 Standard-IA** | **30일** | ms | 월 1회 미만 접근 + Multi-AZ 필수 (조회 시 GB당 과금) |
| **S3 One Zone-IA** | **30일** | ms | 재생성 가능한 썸네일·2차 백업 (Standard-IA 대비 ~20% 저렴) |
| **S3 Glacier Instant Retrieval** | **90일** | **ms (즉시)** | 분기 1회 접근하되 **즉시(ms) 열람**이 필요한 의료영상·뉴스 아카이브 |
| **S3 Glacier Flexible Retrieval** | **90일** | 비동기(1~5분 / 3~5시간 / 5~12시간 무료) | 규제 백업·DR 아카이브 |
| **S3 Glacier Deep Archive** | **180일** | 비동기(12시간 / 48시간) | 7~10년 장기 법정 보관 (AWS 최저가 스토리지) |

- **S3 대용량 성능 기법**:
  - **Multipart Upload**: 100MB 이상 파일 권장, 5GB 초과 필수(병렬 조각 업로드로 속도·안정성 향상).
  - **S3 Transfer Acceleration**: 전 세계 원거리 사용자가 AWS 엣지 로케이션을 통해 S3로 고속 업로드.
  - **S3 Byte-Range Fetches**: 대용량 파일의 특정 바이트 구간만 병렬 다운로드.

### 2.2 Amazon EBS vs EFS vs FSx 패밀리

- **EBS `gp3` (범용 SSD 기본 표준)**: 용량과 IOPS(기본 3,000 → 최대 16,000)·처리량(기본 125 → 최대 1,000 MiB/s)을 완전히 독립 설정. 기존 `gp2` 대비 약 20% 저렴하고 성능 예측 가능.
- **EBS `io2 Block Express`**: SAP HANA·Oracle 등 미션 크리티컬 DB용. 볼륨당 최대 **256,000 IOPS**, **4,000 MiB/s**, 서브 밀리초 지연 + 동일 AZ **Multi-Attach** 지원(클러스터 파일 시스템 GFS2 등 필수).
- **EBS `st1` / `sc1` (HDD)**: Kafka 브로커·빅데이터 로그 같은 대규모 **순차(Sequential) I/O** 전용 (부팅 볼륨 불가).
- **Amazon EFS**: 서버리스 Multi-AZ **Linux NFS** 공유 파일 시스템(수천 개 EC2/Fargate/Lambda 동시 마운트).
- **Amazon FSx 패밀리**:
  - **FSx for Lustre**: **AI/ML 분산 학습 & HPC 최강자**. 초당 수백 GB 처리량, 서브 ms 지연, **S3 버킷과 양방향 네이티브 동기화**.
  - **FSx for Windows File Server**: 네이티브 SMB + Active Directory + NTFS ACL.
  - **FSx for NetApp ONTAP**: NFS + SMB + iSCSI 멀티프로토콜 + 스냅샷·중복제거·압축.

---

## 3. 고성능 데이터베이스 · 인메모리 캐싱 · 데이터 분석

### 3.1 워크로드별 최적 DB & 캐시 선택

- **DynamoDB 성능 핵심**:
  - **GSI (Global Secondary Index)**: 다른 파티션 키 사용 가능, 언제든 추가/삭제 가능, 독립 용량, **최종 일관성**.
  - **LSI (Local Secondary Index)**: 동일 파티션 키 + 다른 정렬 키, **테이블 생성 시에만 정의**, 파티션당 10GB 제한, **강력한 일관성 지원**.
  - **DAX (DynamoDB Accelerator)**: DynamoDB 전용 마이크로초 인메모리 Write-Through 캐시(읽기 집중 워크로드에 코드 변경 최소화로 10배 가속).
- **ElastiCache: Valkey / Redis vs Memcached**:
  - **Valkey (구 Redis OSS 후속 표준)**: AWS Graviton4 기반에서 Graviton3 대비 처리량 **47%↑**, P99 지연 **43%↓**. Sorted Set(실시간 리더보드), Pub/Sub, Multi-AZ 복제, 그리고 **생성형 AI 시맨틱 캐시 + 에이전트 세션 메모리** 표준 엔진.
  - **Memcached**: 멀티스레드 수직/수평 단순 객체 캐시 전용 (영속성·복제 불필요 시).
- **데이터 분석 4대 서비스 조합**:
  - **Athena (S3 직접 SQL)** + **AWS Glue (서버리스 ETL & Data Catalog)** + **Apache Parquet 압축 + 날짜 파티셔닝** → 데이터 웨어하우스 없이 스캔량·비용 90% 절감.
  - **Amazon Redshift**: 페타바이트급 복합 JOIN·BI 대시보드용 컬럼형 MPP 데이터 웨어하우스.
  - **Kinesis Data Streams (AWS 네이티브)** vs **Amazon MSK (Kafka API 호환 필수)** vs **Kinesis Data Firehose (Zero-Ops S3/Redshift/OpenSearch 자동 적재)**.

---

## 4. 엔터프라이즈 생성형 AI & Agentic RAG 아키텍처 on AWS

현대 AI PM과 클라우드 아키텍트에게 가장 중요한 실무 역량은 **생성형 AI를 보안·성능·비용 균형 속에 프로덕션화하는 능력**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/07_genai_rag_bedrock_architecture.svg" alt="엔터프라이즈 생성형 AI, Agentic RAG 및 커스텀 ML 파이프라인 on AWS" />
  <figcaption><strong>[그림 7]</strong> Amazon Bedrock(Guardrails · Knowledge Bases · Agents), ElastiCache Valkey 시맨틱 캐시, Aurora pgvector/OpenSearch, SageMaker Unified Studio &amp; FSx Lustre 통합 아키텍처</figcaption>
</figure>

### 4.1 2025–2026 엔터프라이즈 GenAI 핵심 패턴

1. **Managed RAG (Bedrock Knowledge Bases + Vector Store)**:
   - 기존 PostgreSQL/Aurora 운영팀이 있다면 **`Aurora PostgreSQL + pgvector`**로 메타데이터·관계형 데이터·벡터를 단일 DB에서 ACID 트랜잭션으로 통합.
   - 수천만 문서 규모의 하이브리드(키워드 BM25 + 벡터) 검색이 필요하면 **`OpenSearch Serverless`** 채택.
2. **시맨틱 캐싱(Semantic Caching)으로 TTFT & 토큰 비용 60% 절감**:
   - **ElastiCache Serverless for Valkey**에 질문 임베딩과 LLM 응답을 캐싱해, 유사한 고객 문의가 들어올 때 Bedrock 호출 없이 10ms 내에 즉시 응답합니다.
3. **커스텀 모델 학습 & 추론 가속 파이프라인**:
   - **Amazon SageMaker Unified Studio**에서 데이터 거버넌스(DataZone) + ML 학습 + Bedrock 앱 프로토타이핑을 통합 관리.
   - 대용량 학습 데이터셋 I/O 병목은 **S3 Express One Zone** 또는 **FSx for Lustre**로 해소하고, **AWS Trainium(`Trn2`)**으로 학습, **AWS Inferentia(`Inf2`)**로 저비용 고속 추론을 수행합니다.

### 4.2 실전 Lab: Athena 쿼리 성능 10배 가속 & 비용 95% 절감 DDL

```sql
-- ❌ 안티패턴: S3의 비압축 JSON 1TB를 풀스캔 → Athena 스캔 비용 $5/쿼리, 45초 소요
-- ✅ 정석 패턴: AWS Glue로 Parquet(Snappy) 변환 + 연/월/일 파티셔닝 적용 → 스캔량 20GB, $0.10/쿼리, 2초 완료
CREATE EXTERNAL TABLE ai_inference_logs_parquet (
  request_id STRING,
  tenant_id STRING,
  model_id STRING,
  input_tokens INT,
  output_tokens INT,
  latency_ms INT
)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION 's3://askpapa-ai-lake/curated/inference_logs/'
TBLPROPERTIES ('parquet.compression'='SNAPPY');
```


---

## 5. 실전 SAA-C03 성능 최적화 심화: 캐싱 계층 · EBS/EFS/FSx · Lambda 튜닝

### 5.1 스토리지 IOPS · 처리량 · 프로토콜 정밀 비교표

| 스토리지 서비스 | 연결 프로토콜 / 범위 | 최대 성능 & 핵심 특징 | 시험 오답 함정 |
| :--- | :--- | :--- | :--- |
| **EBS `gp3`** | 블록 (단일 EC2, 단일 AZ) | 기본 **3,000 IOPS / 125 MB/s** (최대 16,000 IOPS, 1,000 MB/s 독립 설정) | `gp2`보다 **20% 저렴**하며 용량과 IOPS가 분리됨! |
| **EBS `io2 Block Express`** | 블록 (단일 AZ, Multi-Attach) | 최대 **256,000 IOPS**, **4,000 MB/s**, 99.999% 내구성 | **서브-밀리초 + 64,000 IOPS 이상 초고성능 DB** 전용 |
| **EBS `st1` vs `sc1`** | HDD 블록 (EC2) | `st1`(Throughput Optimized, Big Data/Kafka, 500MB/s) vs `sc1`(Cold HDD) | **루트(OS 부팅) 볼륨으로 사용 불가!** |
| **Amazon EFS** | **NFSv4** (다중 AZ, 수천 대 EC2/Lambda/ECS 동시 마운트) | 자동 확장, Bursting vs Elastic Throughput, **IA / Archive 티어** | Windows EC2 미지원! (Windows 공유는 **FSx for Windows**) |
| **Amazon FSx for Lustre** | POSIX 병렬 파일시스템 | **수백 GB/s, <1ms**, S3 네이티브 양방향 동기화 | HPC, ML 학습, 자율주행 시뮬레이션 전용 |

### 5.2 AWS Lambda 성능 & 비용 최적화 4대 레버
1. **메모리 할당 = CPU 비례 증가**: Lambda는 메모리(128MB~10GB)에 비례해 vCPU가 할당됩니다(`1,769MB` = 1 vCPU). CPU 집약적 작업은 메모리를 올리면 실행 시간이 절반 이하로 줄어 **총 비용이 오히려 감소**합니다 (**AWS Lambda Power Tuning** 활용).
2. **Global Execution Context 재사용**: DB 커넥션, SDK 클라이언트(`boto3.client`), 설정 파일은 `handler()` 함수 바깥(전역 영역)에 선언해 Warm Start 시 재사용합니다.
3. **`/tmp` 임시 스토리지**: 기본 512MB에서 최대 **10GB**까지 확장 가능(대용량 ML 모델/PDF 임시 처리).
4. **Lambda + EFS**: 10GB를 초과하는 거대한 ML 가중치나 공유 파일 접근이 필요할 때 Lambda를 VPC에 연결하고 EFS를 마운트합니다.


---

## 6. 실전 SAA-C03 고성능 컴퓨트 · 스토리지 · 데이터베이스 심화

### 6.1 Amazon DynamoDB 핵심 설계 패턴 (PK + SK + GSI + LSI + TTL)

1. **단일 테이블 설계 (Single-Table Design)**: 조인(JOIN)이 없는 NoSQL 특성상 `PK = USER#1001`, `SK = ORDER#2026-12-18` 처럼 복합 기본 키를 설계해 한 번의 `Query`로 사용자 정보와 주문 목록을 1~5ms 내에 조회합니다.
2. **GSI vs LSI 정밀 비교**:
   - **LSI (Local Secondary Index)**: 테이블과 **동일한 Partition Key**, 다른 Sort Key 사용. **반드시 테이블 생성 시에만 정의 가능** (나중에 추가/삭제 불가!), 강한 일관성 읽기 지원, 파티션당 10GB 제한.
   - **GSI (Global Secondary Index)**: 완전히 다른 Partition Key와 Sort Key 사용. **언제든 생성·삭제 가능**, 최종 일관성(Eventually Consistent) 읽기만 지원, 별도 WCU/RCU 설정(쓰기 스로틀링 시 메인 테이블까지 막힐 수 있음 주의!).
3. **DynamoDB TTL (Time To Live)**: 만료 타임스탬프 속성을 지정하면 **추가 WCU 비용 없이 48시간 이내에 만료된 세션/로그 항목을 자동 삭제**합니다.

### 6.2 Amazon Aurora vs RDS vs Redshift vs EMR 선택 요약

| 요구사항 | 최적 서비스 | 핵심 이유 |
| :--- | :--- | :--- |
| **고가용성 OLTP RDBMS + 빠른 읽기 확장 + 최소 관리** | **Amazon Aurora** | 3개 AZ에 6개 데이터 사본 자동 복제, 스토리지 자동 확장(최대 128TB), 최대 15개 저지연 Read Replica |
| **기존 상용 Oracle/SQL Server 호환 + OS/DB 패치 자동화** | **Amazon RDS** | Aurora는 MySQL/PostgreSQL 호환만 지원하므로 Oracle/MSSQL/MariaDB는 RDS 선택 |
| **페타바이트급 사내 BI 리포팅 & 복잡한 다중 테이블 SQL 조인** | **Amazon Redshift** | MPP 컬럼형 데이터 웨어하우스, S3 데이터 레이크와 Spectrum 조인 |
| **S3에 저장된 테라바이트급 로그/Parquet 일회성 Ad-hoc SQL 분석** | **Amazon Athena** | 서버 프로비저닝 0, 쿼리당 스캔 바이트(\$5/TB)만 과금 |


---

## 7. 실전 SAA-C03 고성능 데이터 분석 · 스트리밍 · 컴퓨트 최적화 심화

### 7.1 실시간 스트리밍 & 빅데이터 파이프라인 아키텍처 4대 패턴

1. **서버리스 실시간 로그/클릭스트림 → S3 Data Lake (코드 0줄)**:
   - App/IoT → **Amazon Data Firehose** (60초/1MB 버퍼링, 동적 파티셔닝 `year/month/day`, Apache Parquet 자동 변환) → **Amazon S3** → **Glue Crawler** → **Amazon Athena** / **QuickSight** 시각화.
2. **초저지연(<1초) 스트림 집계 및 이상 탐지**:
   - **Kinesis Data Streams** → **Managed Service for Apache Flink** (슬라이딩 윈도우 실시간 집계) → **SNS / Lambda** 경보.
3. **S3 대량 데이터 레이크 성능 10배 가속 패턴**:
   - S3에 수백만 개의 작은 JSON 파일(각 10KB)이 있으면 Athena/EMR 파일 오픈 오버헤드가 큽니다.
   - **Glue ETL** 로 ① **128MB~512MB 크기의 Apache Parquet** 로 병합, ② **Snappy/ZSTD 압축**, ③ **`dt=2026-12-21/` Hive 파티셔닝** 적용 시 쿼리 속도 10배↑ & Athena 비용 90%↓!
4. **기계 학습 & GenAI 워크로드 고성능 스토리지**:
   - 수십 대의 GPU EC2(`p5`/`g5`)가 S3의 수백 TB 이미지/학습 데이터를 동시에 읽어야 할 때 S3 API 지연이 병목이면 **Amazon FSx for Lustre (S3 DRA 연동)** 를 마운트해 수백 GB/s POSIX 속도로 학습합니다.

### 7.2 EC2 · 컨테이너 · 서버리스 컴퓨트 선택 최종 가이드

| 워크로드 유형 | 최적 컴퓨트 서비스 | 핵심 이유 & 시험 함정 |
| :--- | :--- | :--- |
| **15분 이내 완료되는 이벤트 기반 API/이미지 리사이징/웹훅** | **AWS Lambda** | 유휴 비용 0원, 밀리초 단위 자동 확장 (최대 15분 실행, 10GB RAM 제한) |
| **Docker 컨테이너 + 서버 패치/클러스터 관리 0 + 장기 실행 API/배치** | **ECS on AWS Fargate** | 태스크 단위 vCPU/RAM 과금, 15분 제한 없음, ALB/NLB 완벽 통합 |
| **기존 Kubernetes Helm 차트 및 멀티 클라우드 K8s 호환 필수** | **Amazon EKS** (with Karpenter / Fargate) | 표준 K8s API 100% 호환 |
| **단순 웹 앱/컨테이너 이미지 URL만으로 HTTPS + 오토스케일링 5분 배포** | **AWS App Runner** | VPC/ALB 설정 없이 가장 빠른 PaaS 배포 |
| **OS 커널 튜닝, GPU/HPC, Windows/SAP, 또는 24/7 고밀도 고정 부하** | **Amazon EC2** (Auto Scaling + Placement Group) | 완전한 OS/하드웨어 제어 + Spot/Savings Plans 최대 할인 |


---

## 8. 실전 SAA-C03 고성능 스토리지 · 데이터베이스 · 네트워크 심화 설계 (22,000자+ 완성)

### 8.1 Amazon S3 성능 최적화 5대 기법 (초고속 업로드/다운로드)

1. **S3 Prefix 병렬 확장**: S3는 단일 프리픽스당 **초당 3,500 PUT/COPY/POST/DELETE** 및 **초당 5,500 GET/HEAD** 요청을 처리합니다. 프리픽스를 여러 개(`s3://bucket/part-a/`, `part-b/`, ...)로 분산하면 초당 수십만 요청까지 선형 확장됩니다.
2. **Multipart Upload (필수 100MB+, 5GB 초과 강제)**: 대용량 파일을 여러 파트로 쪼개 **병렬 업로드**하므로 네트워크 끊김 시 해당 파트만 재전송하고 전체 업로드 시간을 대폭 단축합니다.
3. **S3 Byte-Range Fetches**: 대용량 파일(예: 50GB Parquet/영상)의 특정 바이트 범위만 `Range: bytes=0-1048575` 헤더로 **병렬 분할 다운로드**해 읽기 속도를 배가시킵니다.
4. **S3 Transfer Acceleration**: 전 세계 지사/사용자가 대용량 파일을 업로드할 때 공용 인터넷 대신 가장 가까운 **CloudFront Edge Location** 을 통해 AWS 전용 백본으로 S3에 전송합니다 (50~500% 속도 향상).
5. **S3 Select / Athena**: 10GB CSV/JSON/Parquet 파일 전체를 EC2로 내려받아 필터링하는 대신, S3/Athena SQL로 필요한 행·컬럼만 추출해 네트워크 대역폭과 컴퓨트 비용을 절감합니다.

### 8.2 EC2 인스턴스 패밀리 & EBS 성능 선택 실전 가이드

| 워크로드 유형 | 추천 EC2 패밀리 | 추천 EBS 볼륨 | 핵심 이유 |
| :--- | :--- | :--- | :--- |
| **범용 웹/API/마이크로서비스** | **`m7g` (Graviton4/3)** / `m7i` | `gp3` (3,000 IOPS 기본) | 균형 잡힌 vCPU:RAM (1:4), 최고의 가격 대비 성능 |
| **고성능 연산 · 미디어 인코딩 · 배치** | **`c7g` / `c7i`** | `gp3` | 높은 vCPU 비율 (1:2), 높은 클럭 속도 |
| **인메모리 DB(SAP HANA, Redis) · 대용량 캐시** | **`r7g` / `x2idn`** | `io2 Block Express` | 높은 메모리 비율 (1:8~1:16) + 초저지연 IOPS |
| **초고속 로컬 스크래치 캐시 (임시 데이터)** | **`i4i` / `im4gn`** (NVMe Instance Store) | OS 부트만 `gp3` | 수백만 IOPS 로컬 NVMe SSD (**인스턴스 Stop/Terminate 시 데이터 휘발 주의!**) |
| **대규모 ML 학습 / LLM 추론** | **`p5` (H100) / `trn2` / `inf2`** | `FSx for Lustre` + `gp3` | GPU/Trainium/Inferentia 가속 및 EFA 초고속 네트워킹 |
