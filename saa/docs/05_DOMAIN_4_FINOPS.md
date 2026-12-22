# 💰 Domain 4: 비용 최적화 & 클라우드 FinOps 아키텍처 (20%)

> **클라우드 청구서는 곧 아키텍처의 성적표다 — AI PM이 수익성(Gross Margin)을 지키기 위해 반드시 알아야 할 비용 공학**  
> **Task 4.1** 비용 최적화 스토리지 · **Task 4.2** 비용 최적화 컴퓨트 · **Task 4.3** 비용 최적화 DB · **Task 4.4** 비용 최적화 네트워크  
> 공식 참조: [Cost Optimization Pillar](https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html) · [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html) · [VPC Pricing](https://aws.amazon.com/vpc/pricing/)

---

## 1. AI PM과 아키텍트가 반드시 잡아야 할 3대 클라우드 비용 함정

많은 스타트업과 엔터프라이즈 AI 팀이 CPU/GPU 요금만 쳐다보다가 **네트워크 전송비와 방치된 스토리지에서 월 수천~수만 달러를 누수**합니다.

<figure class="textbook-figure">
  <img src="./assets/images/08_cloud_finops_cost_traps.svg" alt="클라우드 FinOps 핵심 비용 함정 해부도 및 AWS 비용 거버넌스 전략" />
  <figcaption><strong>[그림 8]</strong> NAT Gateway $0.045/GB 함정과 무료 Gateway Endpoint 해법, Cross-AZ·Egress 비용 구조, 컴퓨트 계층화 및 AWS FinOps 4대 거버넌스 도구</figcaption>
</figure>

### 1.1 함정 #1: NAT Gateway 데이터 처리비 (\$0.045/GB) 폭탄

- **발생 구조**: 프라이빗 서브넷의 EC2/EKS/SageMaker 노드가 S3의 AI 학습 데이터셋이나 DynamoDB에 접근할 때, 라우팅 테이블에 기본 경로(`0.0.0.0/0 → NAT Gateway`)만 있으면 모든 트래픽이 NAT Gateway를 통과합니다.
- **실제 비용 충격**: `us-east-1` 기준 NAT Gateway는 시간당 \$0.045(월 ~\$32.85) 외에 **통과하는 모든 데이터 1GB당 \$0.045**를 부과합니다. 월 100TB의 S3 데이터를 읽으면 **NAT 데이터 처리비만으로 매월 \$4,500(약 600만 원)**이 날아갑니다.
- **원클릭 해법**: VPC에 **S3 & DynamoDB Gateway Endpoint**를 연결하면 **시간당 \$0.00, 데이터 처리비 \$0.00(완전 무료)**으로 트래픽이 AWS 내부 백본으로 직결되어 \$4,500가 즉시 \$0이 됩니다.

### 1.2 함정 #2: Cross-AZ 데이터 전송비 (\$0.01/GB 양방향 = \$0.02/GB 왕복)

- **발생 구조**: 같은 리전이라도 AZ-a와 AZ-b 사이를 오가는 트래픽은 **양방향 각각 \$0.01/GB**가 과금됩니다.
  - 대표 사례 ①: 비용을 아낀다며 AZ-a에만 NAT Gateway 1개를 두고 AZ-b/AZ-c 인스턴스가 공유하면, Cross-AZ 비용(\$0.01/GB) + NAT 처리비(\$0.045/GB)가 이중 부과됩니다. 월 3.3TB 이상 트래픽이라면 **AZ별 NAT Gateway 배치**가 더 저렴하고 고가용성까지 확보합니다.
  - 대표 사례 ②: Kafka/MSK, Elasticsearch, 분산 AI 추론 클러스터가 AZ를 무작위로 넘나들며 통신하면 네트워크 요금이 컴퓨트 요금을 역전합니다 → **AZ-Aware Routing(동일 AZ 우선 호출)** 설정 필수.

### 1.3 함정 #3: S3 직접 인터넷 Egress (\$0.09/GB) vs CloudFront (~\$0.085/GB + 1TB 무료)

- S3에서 사용자에게 직접 파일을 전송하면 GB당 \$0.09가 과금되지만, 앞에 **Amazon CloudFront**를 두면:
  1. **S3 → CloudFront 오리진 전송비 = \$0.00 (무료)**
  2. CloudFront 인터넷 Egress 단가가 더 낮고(~\$0.085/GB, 대용량 구간 추가 할인), **매월 1TB 상시 무료 티어** 포함.
  3. 엣지 캐시 히트로 오리진 요청 수까지 대폭 줄어 **속도↑ + 보안↑(OAC) + 비용↓** 3마리 토끼를 동시에 잡습니다.

---

## 2. 컴퓨트 & 데이터베이스 비용 계층화 전략 (Commitment Blending)

### 2.1 EC2 / 컨테이너 / 서버리스 구매 옵션 정밀 비교

| 구매 옵션 | 최대 할인율 | 약정 기간 | 유연성 & 적용 범위 | 최적 워크로드 |
| :--- | :---: | :---: | :--- | :--- |
| **On-Demand** | 0% (정가) | 없음 | 완전 유연 (초당 과금) | 단기 테스트, 예측 불가 급증 스파이크 |
| **Compute Savings Plans** | **최대 66%** | 1년 / 3년 | **최상**: EC2(패밀리·리전·OS 무관) + **Fargate + Lambda** 자동 적용 | 아키텍처가 계속 진화하는 성장기 SaaS/AI 팀 (**1순위 추천**) |
| **EC2 Instance Savings Plans** | **최대 72%** | 1년 / 3년 | 특정 리전·인스턴스 패밀리 고정 (사이즈·OS 유연) | 안정화된 상시 베이스라인 워크로드 |
| **Standard / Convertible RI** | **72% / 66%** | 1년 / 3년 | 마켓플레이스 재판매 가능(Standard) · 수동 교환(Convertible) | 용량 예약(Capacity Reservation)이 필요한 특정 AZ 고정 |
| **Spot Instances** | **최대 90%** | 없음 | **2분 전 회수 통지** (언제든 중단 가능) | CI/CD, 영상 인코딩, **체크포인트 ML 학습(SageMaker Managed Spot)** |
| **Dedicated Hosts** | 물리 서버 단위 | On-Demand / 1~3년 | 물리 소켓/코어 가시성 제공 | **BYOL(Oracle/Windows 코어당 라이선스)** · 엄격한 규제 |

### 2.2 실리콘 & 관리형 DB 비용 최적화 레버

1. **AWS Graviton4 (ARM64) 전환**: EC2(`M8g`/`R8g`/`C8gn`), Lambda(arm64), ECS Fargate, RDS/Aurora, ElastiCache(Valkey)를 x86에서 Graviton으로 전환하면 코드 변경 없이(Python/Node/Go/Java/컨테이너 멀티아치) **가격 대비 성능 30~40% 즉시 개선**.
2. **Aurora Serverless v2 vs Provisioned**: 간헐적·예측 불가 트래픽(개발/스테이징, 야간 트래픽 0인 B2B SaaS)은 **Aurora Serverless v2**로 0.5 ACU(또는 자동 일시 중지 0 ACU)까지 축소해 유휴 비용 제거.
3. **DynamoDB On-Demand vs Provisioned**: 신규 출시·불규칙 스파이크는 **On-Demand**, 트래픽이 예측 가능한 성숙기 서비스는 **Provisioned + Auto Scaling + Reserved Capacity** 전환으로 최대 70% 절감.

---

## 3. 생성형 AI 워크로드 FinOps: AI PM의 수익성 방정식

생성형 AI 서비스는 기존 SaaS(매출총이익률 80%+)와 달리 **호출당 변동비(토큰·GPU)**가 크기 때문에 아키텍처 레벨의 FinOps 설계가 제품 생존을 좌우합니다.

| AI 비용 레버 | 안티패턴 (❌) | FinOps 정석 아키텍처 (✅) | 기대 절감 효과 |
| :--- | :--- | :--- | :---: |
| **모델 라우팅 (Model Tiering)** | 모든 단순 분류/요약 요청에 최상위 대형 모델 호출 | 의도 분류/요약은 경량 모델(Haiku/Nova Lite), 복합 추론만 대형 모델로 **동적 라우팅** | **50~75%↓** |
| **Bedrock 과금 모델** | 대량 고정 트래픽을 계속 On-Demand로 호출하거나, 저트래픽에 Provisioned 예약 | 변동·초기 트래픽은 **On-Demand(토큰당)**, 24/7 고밀도 상시 트래픽·파인튜닝은 **Provisioned Throughput** | **20~40%↓** |
| **프롬프트 & 시맨틱 캐싱** | 매 요청마다 동일한 긴 시스템 프롬프트·사내 규정 문서를 반복 전송 | **Bedrock Prompt Caching** + **ElastiCache Valkey 시맨틱 캐시** 적용 | **50~85%↓** |
| **커스텀 학습·추론 실리콘** | 고가 범용 NVIDIA GPU On-Demand로 장시간 학습·추론 | 학습은 **AWS Trainium + Managed Spot Training(S3 체크포인트)**, 추론은 **AWS Inferentia(`Inf2`)** | **40~70%↓** |

---

## 4. AWS FinOps 4대 거버넌스 도구 & 실전 비용 통제

| 도구 | 핵심 역할 | 실무 활용 시나리오 |
| :--- | :--- | :--- |
| **AWS Cost Explorer** | 과거 **13개월** 비용 추세 분석 + 미래 예측 + SP/RI 추천 | *"지난달 NAT Gateway와 Bedrock 비용이 왜 2배 뛰었는가?"* 서비스·태그별 드릴다운 |
| **AWS Budgets** | 예산 임계치 알림(실제/예측) + **자동 조치(Budget Actions)** | 개발 계정 월 예산 \$500의 80% 도달 시 Slack 경보, 100% 초과 시 EC2 신규 생성 IAM Deny 자동 적용 |
| **AWS Compute Optimizer** | ML 기반 EC2·EBS·Lambda·Fargate·RDS **적정 크기(Right-Sizing)** 추천 | CPU 사용률 8%인 `m6i.4xlarge` 인스턴스를 `m7g.xlarge`로 다운사이징 권고 |
| **Cost & Usage Reports (CUR)** | 시간·리소스·태그 단위의 가장 정밀한 원본 청구서 → S3 저장 | **S3 + Athena + QuickSight**로 고객사(Tenant)·AI 기능별 **요청당 원가(Unit Economics)** 대시보드 구축 |

### 4.1 실전 Lab: S3 Lifecycle 자동 티어링 & 미사용 리소스 청소

```json
// S3 Lifecycle 정책: 업로드 후 30일 Standard-IA → 90일 Glacier Instant → 365일 Deep Archive + 미완료 Multipart 7일 자동 삭제
{
  "Rules": [
    {
      "ID": "AI-Dataset-Cost-Lifecycle",
      "Status": "Enabled",
      "Filter": { "Prefix": "raw-datasets/" },
      "Transitions": [
        { "Days": 30, "StorageClass": "STANDARD_IA" },
        { "Days": 90, "StorageClass": "GLACIER_IR" },
        { "Days": 365, "StorageClass": "DEEP_ARCHIVE" }
      ],
      "AbortIncompleteMultipartUpload": {
        "DaysAfterInitiation": 7
      }
    }
  ]
}
```

> **💡 숨겨진 FinOps 체크리스트 (월말 5분 점검)**:
> 1. **미완료 Multipart Upload(S3)**: 업로드 중단된 대용량 조각이 눈에 보이지 않게 계속 과금됨 → Lifecycle `AbortIncompleteMultipartUpload` 필수!
> 2. **연결 안 된 EBS 볼륨 & 미사용 Elastic IP**: EC2 종료 후 `DeleteOnTermination=false`로 남은 고아 EBS 볼륨과 미할당 EIP는 매달 조용히 과금됩니다.
> 3. **Cost Allocation Tags (`Environment`, `Team`, `Product`, `CostCenter`)**: 태그 없는 리소스는 AWS Organizations **Tag Policy + SCP**로 생성 단계에서 차단해 100% 비용 귀속을 달성합니다.


---

## 5. 실전 SAA-C03 비용 최적화(FinOps) 시나리오별 정답 매핑 6선

| 시험 시나리오 | 비효율적 보기 (오답) | 최적 비용 절감 해법 (정답) |
| :--- | :--- | :--- |
| **1. 매일 오전 9~18시만 쓰는 개발/테스트 EC2 & RDS** | Reserved Instance 3년 약정 구매 | **AWS Instance Scheduler** (EventBridge + Lambda/SSM)로 야간·주말 자동 중지 (`Stopped` EC2는 컴퓨트 과금 0원!) |
| **2. 중단되어도 상관없는 4시간짜리 대용량 영상 인코딩/시뮬레이션** | On-Demand 또는 1년 Savings Plans | **EC2 Spot Instances (최대 90% 할인)** + 체크포인팅(S3) + 다중 인스턴스 타입 풀 |
| **3. S3에 수백만 개의 파일이 쌓이는데 30일 이후 거의 안 읽힘 (단, 가끔 즉시 조회 필요)** | S3 Glacier Deep Archive (복원 12시간 소요) | **S3 Standard-IA** 또는 **S3 Glacier Instant Retrieval** (밀리초 즉시 조회 + 비용 대폭 절감) |
| **4. 100명의 데이터 분석가가 S3의 50TB CSV를 매일 Athena로 쿼리해 비용 폭증** | Redshift 대형 클러스터 상시 가동 | **AWS Glue로 Apache Parquet + Snappy 압축 + 날짜 파티셔닝 변환** → Athena 스캔 비용 **90%+ 절감!** |
| **5. 프라이빗 서브넷의 EC2가 S3와 대용량 백업을 주고받으며 NAT Gateway 요금 폭증** | NAT Gateway 크기 증설 / IGW 연결 | **S3 Gateway VPC Endpoint** 추가 (완전 무료, 라우팅 테이블만 수정!) |
| **6. 예측 불가능한 트래픽의 PostgreSQL 개발/스테이징 DB** | `db.r6g.2xlarge` Multi-AZ 상시 가동 | **Amazon Aurora Serverless v2** (0 ACU 자동 일시정지/최소 0.5 ACU 스케일링) |


---

## 6. 실전 SAA-C03 비용 최적화(FinOps) 심화 체크리스트 & 아키텍처 트레이드오프

### 6.1 컴퓨트 · 스토리지 · 네트워크 3대 비용 절감 레버 총정리

| 영역 | 비용 절감 기법 | 절감률 & 주의사항 |
| :--- | :--- | :--- |
| **컴퓨트** | **Compute Savings Plans** (EC2/Fargate/Lambda 통합) | 최대 **66%** 절감 (1년/3년 약정) |
| **컴퓨트** | **EC2 Spot + Auto Scaling (Mixed Instances Policy)** | 최대 **90%** 절감 (무상태 웹 + 배치 작업 혼합) |
| **컴퓨트** | **AWS Graviton (ARM64: `m7g`, `c7g`, `r7g`)** | 동일 x86 대비 **최대 40% 가격 대비 성능 우위** |
| **스토리지** | **S3 Intelligent-Tiering** vs **Lifecycle Rules** | 접근 패턴 불명확 시 Intelligent-Tiering(조회료 0), 명확 시 Lifecycle(Glacier IR/Deep Archive) |
| **스토리지** | **EBS `gp2` → `gp3`** & **미연결 고아 EBS 스냅샷 정리** | `gp3` 전환 즉시 **20% 절감** + 기본 3,000 IOPS 확보 |
| **네트워크** | **S3/DynamoDB Gateway VPC Endpoint** + **CloudFront 캐싱** | NAT Gateway 데이터 처리 비용(\$0.045/GB) 제거 + CloudFront 캐시 히트 시 오리진 전송 무료 |

### 6.2 비용 최적화 아키텍처 판단 4대 원칙
1. **고정 비용 vs 사용량 비례**: 하루 2시간만 도는 배치 서버는 24시간 EC2보다 **AWS Lambda / Fargate / Batch** 가 90% 저렴합니다.
2. **데이터 전송(Egress) 방향 최소화**: 동일 AZ 내 통신은 무료이므로, 대용량 데이터를 주고받는 분석 노드는 가능하면 같은 AZ에 배치하고, S3 앞단에는 CloudFront를 세워 인터넷 송신 단가를 낮춥니다.
3. **압축 + 컬럼형 포맷**: Athena/Redshift Spectrum으로 S3를 조회할 때 JSON/CSV 대신 **Apache Parquet + ZSTD/Snappy 압축** 으로 변환하면 스캔 데이터량과 실행 시간이 동시에 **80~95%** 줄어듭니다.
4. **AWS Budgets + Anomaly Detection**: 예상치 못한 무한 루프 Lambda나 NAT Gateway 루프로 청구서가 폭증하기 전에 예산 임계치 알람과 자동 차단(Budgets Actions)을 걸어둡니다.


---

## 7. 실전 SAA-C03 비용 최적화(FinOps) 심화 체크리스트 & 시험 함정 6선

### 7.1 자주 출제되는 비용 함정 vs 최적 아키텍처 해법

1. **NAT Gateway 비용 폭탄 함정**:
   - 프라이빗 서브넷의 EC2/ECS가 같은 리전의 S3 또는 DynamoDB로 매일 100TB 백업을 올릴 때 NAT Gateway를 거치면 데이터 처리비만 **\$4,500+/월** 이 나옵니다.
   - **해법**: 라우팅 테이블에 **S3 / DynamoDB Gateway VPC Endpoint (완전 무료!)** 를 추가하면 100TB 전송 비용이 **\$0** 이 됩니다.
2. **EBS 스냅샷 & S3 구버전(Noncurrent Versions) 방치**:
   - S3 Versioning을 켜두고 Lifecycle 만료 규칙을 안 걸면, 매일 덮어쓰는 파일의 과거 버전이 무한 누적되어 스토리지 비용이 10배로 불어납니다.
   - **해법**: `NoncurrentVersionExpiration (예: 30일 후 삭제)` + `AbortIncompleteMultipartUpload (7일 후 중단)` Lifecycle Rule 필수 설정!
3. **CloudFront vs S3 직접 다운로드 비용 비교**:
   - 전 세계 사용자가 S3에서 매달 50TB의 정적 파일/영상을 다운로드할 때, S3에서 직접 인터넷으로 내보내면 GB당 \$0.09~0.126이 과금되지만, **CloudFront를 앞단에 두면 S3 → CloudFront 전송은 무료이고 CloudFront → 인터넷 단가가 더 저렴하며 캐시 히트 시 오리진 부하도 0**이 됩니다.
4. **AWS Cost Explorer vs AWS Budgets vs Cost & Usage Report (CUR)**:
   - **Cost Explorer**: 지난 13개월 비용 시각화 및 향후 12개월 ML 예측, RI/Savings Plans 추천 조회.
   - **AWS Budgets**: 월간 비용 또는 사용량(예: EC2 시간) 임계치 초과 시 이메일/SNS 경고 및 **Budgets Actions(자동 IAM 차단/EC2 중지)**.
   - **CUR (Cost and Usage Report)**: 시간별·리소스 ID별·태그별 가장 세분화된 원본 청구 데이터를 S3로 내보내 Athena/QuickSight로 분석.
5. **DynamoDB 비용 최적화 (Standard vs Standard-IA)**:
   - 테이블에 저장된 데이터 크기가 매우 크고(예: 50TB 로그/이력) 읽기/쓰기 트래픽은 적은 경우, **DynamoDB Standard-IA (Infrequent Access)** 테이블 클래스를 선택하면 **스토리지 비용을 60% 즉시 절감**할 수 있습니다.
6. **RDS / Aurora 개발·테스트 환경 비용 절감**:
   - 업무 시간 외(야간/주말)에 쓰지 않는 개발용 RDS는 **Amazon EventBridge + Lambda/SSM** 으로 자동 중지(`StopDBInstance` — 최대 7일 중지 가능, 이후 자동 재시작되므로 주간 스케줄 재중지)하거나 **Aurora Serverless v2 (Min 0 ACU)** 를 사용합니다.


---

## 8. 실전 SAA-C03 비용 최적화(FinOps) 심화 전략 & 종합 비교표 (20,000자+ 완성)

### 8.1 AWS 스토리지 클래스별 비용 vs 조회 지연 vs 최소 보관 기간 완전 비교

| S3 스토리지 클래스 | 가용성 / 내구성 | 최소 보관 기간 | 최소 객체 크기 과금 | 복원 지연 시간 | 최적 용도 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **S3 Standard** | 99.99% / 11 9s | 없음 | 없음 | **밀리초 (즉시)** | 빈번히 읽고 쓰는 활성 데이터 |
| **S3 Intelligent-Tiering** | 99.9% / 11 9s | 없음 | 128KB (미만은 Frequent 고정) | **밀리초~수시간** (아카이브 티어 선택 시) | **접근 패턴 예측 불가 데이터 레이크 (조회료 $0!)** |
| **S3 Standard-IA** | 99.9% / 11 9s | **30일** | **128KB** | **밀리초 (즉시)** | 월 1회 미만 조회 + 즉시 접근 필수 백업/DR |
| **S3 One Zone-IA** | 99.5% (**단일 AZ!**) | **30일** | **128KB** | **밀리초 (즉시)** | **재생성 가능한** 썸네일·2차 백업 (Standard-IA 대비 20% 저렴) |
| **S3 Glacier Instant Retrieval** | 99.9% / 11 9s | **90일** | **128KB** | **밀리초 (즉시!)** | 분기 1회 조회 의료 영상·뉴스 아카이브 (즉시 응답 필수) |
| **S3 Glacier Flexible Retrieval** | 99.99% / 11 9s | **90일** | 40KB 메타 | **1~5분(Expedited), 3~5시간(Standard), 5~12시간(Bulk)** | 연 1~2회 감사 복원용 백업 |
| **S3 Glacier Deep Archive** | 99.99% / 11 9s | **180일** | 40KB 메타 | **12시간(Standard) ~ 48시간(Bulk)** | **7~10년 법적 장기 보관** (테이프 대체, 최저 비용 \$0.00099/GB!) |

### 8.2 서버리스 · 데이터 · 네트워킹 비용 절감 실전 공식 5선
1. **API Gateway HTTP API vs REST API**: JWT/OIDC 인증과 단순 프록시만 필요하다면 REST API 대신 **HTTP API** 선택 시 **비용 최대 70% 절감**!
2. **DynamoDB Standard-IA + TTL**: 과거 이력 데이터를 S3로 내보내기(Export to S3)하거나 `TTL`로 자동 만료 삭제하면 WCU 과금 0원으로 테이블 크기와 비용을 유지할 수 있습니다.
3. **VPC Interface Endpoint vs NAT Gateway 손익분기점**: Interface Endpoint는 AZ당 시간당 약 \$0.01/시간(\$7.3/월) 고정비가 발생하므로, 트래픽이 극소수인 Dev 환경은 NAT Gateway를 공유하고 **월 수백 GB 이상 대용량 트래픽이 흐르는 Prod 서비스는 Interface Endpoint** 로 전환하는 것이 유리합니다 (단, **S3/DynamoDB Gateway Endpoint는 시간당 비용도 \$0 완전 무료** 이므로 무조건 생성!).
4. **CloudWatch Logs 보관 기간(Retention) 설정**: 로그 그룹 생성 시 기본값인 `Never Expire`를 그대로 두면 수년 치 로그가 쌓여 과금되므로, 30일/90일 만료 설정 후 장기 보관은 **S3 Glacier** 로 내보냅니다.
5. **AWS Cost Explorer Right-Sizing + Savings Plans**: 24/7 상시 EC2/Fargate/Lambda 베이스라인은 **1년/3년 Compute Savings Plans**, 예측 불가 스파이크는 **Spot + On-Demand** 로 혼합해 총 컴퓨트 비용을 50~70% 절감합니다.
---

## 9. AWS FinOps 심층 관측성: CUR 2.0 + Athena · Compute Optimizer · S3 Storage Lens

비용 최적화(FinOps)의 제1원칙은 **"측정하지 않으면 최적화할 수 없다"** 입니다. SAA-C03에서는 단순 가격 할인 옵션을 넘어, 대규모 조직에서 낭비 요인을 자동으로 찾아내는 거버넌스 도구의 정확한 역할을 묻습니다.

### 9.1 AWS FinOps 4대 분석 도구 정밀 비교

| 서비스 | 분석 대상 및 깊이 | 시험에서 정답으로 고르는 결정적 키워드 |
| :--- | :--- | :--- |
| **AWS Data Exports (CUR 2.0)** | 시간별/리소스별/태그별 **가장 세밀한 원시 과금 CSV/Parquet** 데이터 | *"S3에 저장해 **Athena SQL / QuickSight**로 부서별·태그별 커스텀 비용 대시보드 구축"* |
| **AWS Cost Explorer** | 최대 13개월 과거 비용 + 12개월 ML 예측 + RI/Savings Plans 추천 | *"비개발자/관리자가 콘솔 UI에서 서비스별 비용 추이 시각화 및 미사용 약정 확인"* |
| **AWS Compute Optimizer** | EC2, ASG, EBS(IOPS/Throughput), Lambda(Memory), ECS Fargate **성능 지표 기반 적정 크기(Right-Sizing)** | *"CloudWatch 메모리 메트릭까지 분석해 과다 프로비저닝된 EC2/EBS/Lambda 다운사이징 추천"* |
| **S3 Storage Lens** | 조직 전체 수천 개 S3 버킷의 **미완료 멀티파트 업로드(Incomplete Multipart Uploads)**, 구버전 용량, 암호화 현황 | *"전사 S3 버킷 중 수개월간 방치된 미완료 멀티파트 조각과 비효율 버킷 한눈에 탐지"* |

### 9.2 Athena로 CUR 2.0 데이터에서 낭비 비용 Top 3 즉시 색출하는 SQL Lab

```sql
-- 1. 이번 달 NAT Gateway 데이터 처리비(NatGateway-Bytes)와 고정비(NatGateway-Hours) 합계 Top 5 리소스 조회
SELECT
  line_item_resource_id,
  line_item_usage_type,
  ROUND(SUM(line_item_usage_amount), 2) AS total_usage,
  ROUND(SUM(line_item_unblended_cost), 2) AS total_usd
FROM finops_db.cur_v2_export
WHERE billing_period = '2026-12'
  AND product_servicecode = 'AmazonEC2'
  AND line_item_usage_type LIKE '%NatGateway%'
GROUP BY 1, 2
ORDER BY total_usd DESC
LIMIT 5;

-- 2. 미연결(Available) 상태의 고아 EBS 볼륨 및 탄력적 IP(Idle EIP) 낭비 금액 집계
SELECT
  line_item_usage_account_id,
  line_item_resource_id,
  ROUND(SUM(line_item_unblended_cost), 2) AS wasted_usd
FROM finops_db.cur_v2_export
WHERE billing_period = '2026-12'
  AND (line_item_usage_type LIKE '%EBS:VolumeUsage%' OR line_item_usage_type LIKE '%ElasticIP:IdleAddress%')
GROUP BY 1, 2
HAVING SUM(line_item_unblended_cost) > 10
ORDER BY wasted_usd DESC;
```

---

## 10. 컴퓨트 · 네트워킹 · 데이터 · GenAI 비용 최적화 수학 & 실전 블루프린트

### 10.1 Savings Plans vs Reserved Instances (RI) vs Capacity Reservations 정밀 비교

| 구매 옵션 | 적용 대상 & 유연성 | 할인율 | 시험 핵심 구분 포인트 |
| :--- | :--- | :---: | :--- |
| **Compute Savings Plans** | EC2 패밀리·크기·OS·리전 변경 자동 적용 + **Fargate + Lambda까지 자동 커버!** | 최대 **66%** | 가장 유연함. 서버리스/컨테이너/EC2 혼합 현대화 환경의 기본 추천 정답 |
| **EC2 Instance Savings Plans** | 특정 **리전 + 인스턴스 패밀리**(예: `ap-northeast-2`의 `m7g`) 고정, 크기/OS 자유 | 최대 **72%** | 패밀리가 고정된 대규모 스테디 스테이트 EC2/EMR 워크로드에 최대 할인 |
| **Standard / Convertible RI** | EC2, **RDS, ElastiCache, OpenSearch, Redshift** 약정 지원 | 최대 **72%** | **RDS·ElastiCache·Redshift** 는 Savings Plans 대상이 아니므로 반드시 **RI** 구매! |
| **On-Demand Capacity Reservation (ODCR)** | 할인 없음(100% 정가), **AZ 내 특정 EC2 용량 물리적 예약** (언제든 취소 가능) | 0% (용량 보장) | *"재해 복구(DR)나 대규모 이벤트 전 특정 AZ의 GPU(`p5`) / 대규모 EC2 용량 확보 보장"* |

> **시험 함정**: ODCR(On-Demand Capacity Reservation) 자체는 요금 할인이 전혀 없지만, **동일한 스펙의 Regional Savings Plans 또는 Regional RI를 보유하고 있으면 ODCR과 결합되어 용량 보장 + 약정 할인을 동시에 적용**받습니다!

### 10.2 네트워킹 & 스토리지 비용 절감 결정적 손익분기 공식 4선

1. **S3/DynamoDB 트래픽이 많은 Private Subnet**: **NAT Gateway(\$0.045/GB)** 대신 **Gateway VPC Endpoint(\$0/GB 완전 무료)** 로 즉시 전환 → 트래픽 100TB 기준 월 **\$4,500** 절감!
2. **S3에서 외부 인터넷으로 대용량 이미지/동영상 배포**: S3 직접 Egress(\$0.09/GB) 대신 **CloudFront (매월 1TB 무료 + \$0.085/GB 이하)** + 압축(Brotli/Gzip) 적용 시 전송비 15~50% 절감.
3. **EBS `gp2` → `gp3` 무중단 마이그레이션**: `gp2`(\$0.10/GB)는 3,000 IOPS를 얻으려면 1TB를 할당해야 하지만, **`gp3`(\$0.08/GB)는 용량과 무관하게 기본 3,000 IOPS + 125MB/s 제공**! 용량 단가 자체도 20% 저렴하고 온라인 수정(`ModifyVolume`) 시 다운타임 0초.
4. **DynamoDB Standard vs Standard-IA (Infrequent Access)**: 테이블 스토리지 단가는 60% 저렴하지만 읽기/쓰기(RCU/WCU) 단가는 25% 비쌉니다. 따라서 **스토리지 비용이 전체 테이블 월간 비용의 50% 이상을 차지하는 감사 로그/과거 주문 이력 테이블**에만 `Standard-IA`가 유리합니다!

### 10.3 생성형 AI (Bedrock / SageMaker) FinOps 4대 레버

| 비용 절감 레버 | 기술 구현 | 기대 절감 효과 |
| :--- | :--- | :--- |
| **Bedrock Batch Inference** | 야간 요약·대량 문서 태깅 등 비실시간 추론을 S3 JSONL 배치 작업으로 전환 | 실시간 On-Demand 대비 **정확히 50% 할인** |
| **Model Tiering (모델 라우팅)** | 단순 분류/SQL 추출은 경량 모델(Claude Haiku / Amazon Nova Micro), 고난도 추론만 Opus/Sonnet 라우팅 | 전체 토큰 추론 비용 **60~80% 절감** |
| **Prompt Caching** | 반복 전송되는 10,000+ 토큰 시스템 지침/사내 규정 문서를 캐시 키로 고정 | 캐시 적중 입력 토큰 비용 **최대 90% 절감** |
| **SageMaker Spot Managed Training** | 체크포인트(`s3://...`)를 저장하며 Spot 인스턴스로 모델 학습 (`use_spot_instances=True`) | P4d/P5 GPU 학습 비용 **최대 70~90% 절감** |

---

## 11. Domain 4 FinOps 시험 최다 출제 함정 10선 요약표

| 시험 시나리오 키워드 | 오답 (비효율 선택) | 최적의 비용 효율 정답 |
| :--- | :--- | :--- |
| **S3 액세스 패턴을 전혀 예측할 수 없는 파일 저장소** | 수동 Lifecycle로 30일 후 Glacier 이동 | **S3 Intelligent-Tiering** (조회 요금 $0, 소액 모니터링 비용으로 자동 계층화) |
| **3년간 거의 안 쓰지만 규정상 보관, 복원 시 12시간까지 허용** | S3 Glacier Instant Retrieval | **S3 Glacier Deep Archive** (\$0.00099/GB/월 — 가장 저렴한 12~48시간 복구 아카이브) |
| **월 1회 실행, 2분 소요되는 정형 배치 작업 (상태 비저장)** | t3.micro EC2 24/7 상시 실행 | **AWS Lambda + EventBridge Scheduler** (Free Tier + 초당 밀리초 과금으로 사실상 $0) |
| **1시간 내 언제든 중단·재시작 가능한 대규모 이미지 렌더링** | On-Demand EC2 Auto Scaling | **EC2 Spot Instances (Capacity-Optimized 전략)** + 다수 인스턴스 패밀리 혼합 |
| **개발/테스트용 RDS PostgreSQL을 야간/주말에 자동 중지 원함** | RDS 인스턴스 매번 수동 삭제/복구 | **Aurora Serverless v2 (Min ACU = 0 Auto-Pause)** 또는 EventBridge+Lambda로 RDS 자동 Stop/Start |
| **온프레미스 서버들이 AWS API가 아니라 S3와 대용량 통신 중 (Private IP)** | S3 Gateway Endpoint로 온프렘 직접 연결 시도 | Gateway Endpoint는 온프렘(DX/VPN)에서 직접 라우팅 불가! **S3 Interface Endpoint (PrivateLink)** 사용 (단, 트래픽 큼 시 비용 비교) |
| **CloudWatch Logs가 5년째 `Never Expire`로 월 수천 달러 청구됨** | 모든 로그 수집 자체를 비활성화 | **Retention Policy(30~90일) 설정** + 장기 감사 로그는 **S3 Glacier / CloudWatch Logs Infrequent Access** 티어 활용 |
| **부서별 비용 배분(Chargeback)을 위해 계정 분리 vs 태그 중 관리** | 단일 계정에 모든 팀 리소스 혼합 후 태그만 의존 | **AWS Organizations 다중 계정 분리 + Cost Allocation Tags 활성화 + AWS Budgets 경보** |
| **API Gateway로 단순 JWT 검증 후 Lambda로 프록시 전달** | API Gateway REST API 사용 | **API Gateway HTTP API** (REST API 대비 **비용 최대 70% 절감** + 지연시간 단축) |
| **실시간 데이터 대시보드가 매주 월요일 오전에만 1시간 접속 폭발** | Redshift RA3 클러스터를 최대 사양으로 24/7 유지 | **Amazon Redshift Serverless** (유휴 시간 과금 0원, 실행 시에만 RPU 초당 과금) |
---

## 12. AWS FinOps 거버넌스 자동화: AWS Budgets Actions · Cost Anomaly Detection · Tag Policies

비용 폭탄을 월말 청구서를 보고 나서야 발견하면 이미 늦습니다. 엔터프라이즈 FinOps 아키텍처는 **실시간 이상 징후 탐지 → 자동 알림 → 예산 초과 시 IAM/SCP 자동 제어**까지 연결합니다.

### 12.1 실전 FinOps 자동 통제 CLI Lab: AWS Budgets + Cost Anomaly Detection

```bash
# 1. AWS Cost Anomaly Detection 모니터 생성 (서비스별/계정별 비정상 비용 급증 ML 자동 탐지)
aws ce create-anomaly-monitor \
  --anomaly-monitor '{
    "MonitorName": "OrgServiceSpendMonitor",
    "MonitorType": "DIMENSIONAL",
    "MonitorDimension": "SERVICE"
  }'

# 2. 일일 예상 초과액 $100 이상 시 Slack/SNS로 즉시 경보 구독 등록
aws ce create-anomaly-subscription \
  --anomaly-subscription '{
    "SubscriptionName": "FinOpsSlackAlert",
    "ThresholdExpression": {"Dimensions": {"Key": "ANOMALY_TOTAL_IMPACT_ABSOLUTE", "Values": ["100"], "MatchOptions": ["GREATER_THAN_OR_EQUAL"]}},
    "Frequency": "IMMEDIATE",
    "MonitorArnList": ["arn:aws:ce::111122223333:anomalymonitor/abc-123"],
    "Subscribers": [{"Type": "SNS", "Address": "arn:aws:sns:ap-northeast-2:111122223333:finops-alerts"}]
  }'
```

* **AWS Budgets Actions**: 단순 이메일 경보를 넘어, 월간 개발(Sandbox) 계정 예산이 100%를 초과하는 순간 **자동으로 `DenyEC2RunInstances` IAM/SCP 정책을 적용하거나 실행 중인 비핵심 EC2/RDS 인스턴스를 중지(Stop)** 할 수 있습니다!
* **AWS Organizations Tag Policies**: 전사 계정에 `CostCenter`, `Environment`, `Owner` 태그 키의 대소문자 및 허용 값(`prod`, `staging`, `dev`)을 강제해 비용 배분 누락을 방지합니다(생성 시 차단까지 하려면 SCP의 `aws:RequestTag` 조건과 결합!).

---

## 13. 데이터 전송(Data Transfer) & 데이터베이스 FinOps 심층 절감 매트릭스

| 비용 발생 구간 | 기본 과금 구조 (주의!) | 최적 비용 절감 아키텍처 (SAA-C03 정답 패턴) |
| :--- | :--- | :--- |
| **동일 AZ 내 사설 IP 통신** | **$0.00 / GB** (완전 무료!) | 지연 민감·대용량 셔플 배치(Spark/HPC)는 **Cluster Placement Group (단일 AZ)** 배치로 전송비 $0 달성 |
| **동일 리전 내 Cross-AZ 통신** | **$0.01/GB 송신 + $0.01/GB 수신 = $0.02/GB** | ALB **Cross-Zone Load Balancing** 비활성화(NLB 기본 꺼짐), **EKS Topology Aware Routing**으로 동일 AZ 파드 간 우선 통신 |
| **Private Subnet → S3 / DynamoDB** | NAT Gateway 경유 시 **$0.045/GB + 시간당 $0.045** | **Gateway VPC Endpoint ($0/GB, 시간당 $0)** 라우팅 테이블 추가 |
| **EC2/ALB → 외부 인터넷 직접 송신** | 리전별 **$0.09 ~ $0.126 / GB** | **CloudFront** 경유 시 **매월 1TB 무료** + 더 낮은 Egress 단가($0.085/GB 이하) + 원본 오리진 전송비 **$0 (무료!)** |
| **다중 리전 S3 복제 / DB 복제** | 리전 간 전송 **$0.02 / GB** (서울→도쿄 등) | S3 CRR 시 필수 버킷/접두사 필터링(`Prefix` 지정) + S3 Transfer Acceleration은 실제 엣지 가속 필요 시에만 선별 적용 |
| **RDS / Aurora 개발계 24/7 구동** | 야간/주말에도 인스턴스 시간당 과금 100% 발생 | **Aurora Serverless v2 (Min ACU = 0)** 자동 일시정지, 또는 `Graviton` (`db.m7g` / `db.r7g`) 전환으로 최대 20~35% 절감 |

### 13.1 스토리지 & 아카이브 FinOps 의사결정 체크리스트

1. **S3 Lifecycle + Multipart Upload Cleanup**: 모든 S3 버킷 기본 규칙으로 `AbortIncompleteMultipartUpload(DaysAfterInitiation: 7)`을 추가해 실패한 대용량 업로드 조각이 영원히 과금되는 현상을 차단합니다.
2. **EBS Snapshot 아카이브 & 고아 스냅샷 정리**: 90일 이상 된 비증분 장기 보관용 EBS 스냅샷은 **EBS Snapshots Archive 티어(최대 75% 저렴, 최소 90일 보관)** 로 내리고, AWS Recycle Bin으로 실수 삭제를 방어합니다.
3. **AWS Lambda Architecture = `arm64` (Graviton2)**: Node.js, Python, Go, Java, Rust 등 아키텍처 중립 런타임은 설정 한 줄만 **`arm64`** 로 바꿔도 **성능 최대 19% 향상 + 실행 비용 20% 즉각 절감**됩니다!
4. **Amazon Aurora I/O-Optimized vs Standard**: 전체 Aurora 월간 비용 중 **I/O 요금이 25%를 초과**하는 쓰기/읽기 집중형 DB는 `Aurora I/O-Optimized` 모드로 전환하면 I/O 과금이 $0이 되어 총비용을 최대 40% 절감할 수 있습니다.
---

## 14. AWS Well-Architected Cost Optimization & Sustainability 심화 6원칙

SAA-C03 시험에서는 단순한 "싼 서비스 고르기"를 넘어 **AWS Well-Architected Framework 비용 최적화 + 지속가능성(Sustainability)** 관점의 아키텍처 판단을 묻습니다.

### 14.1 실무 FinOps 리팩토링 Before & After 6대 사례

| 기존 고비용 레거시 아키텍처 (Before) | 최적화된 FinOps 아키텍처 (After) | 핵심 절감 요인 |
| :--- | :--- | :--- |
| 모든 개발/스테이징 환경에 상시 On-Demand `m6i.xlarge` EC2 + NAT Gateway 배치 | **Graviton (`t4g`/`m7g`)** + **AWS Instance Scheduler**로 야간/주말 Stop + IPv6 Egress-Only IGW | 컴퓨트 70% + NAT 비용 제거 |
| 매일 100GB CSV 로그를 RDS에 넣고 SQL 리포트 실행 | **S3 (Parquet/Zstd) + Glue Catalog + Amazon Athena + QuickSight SPICE** | DB 스토리지/라이선스 90% 절감 |
| EC2 10대에서 하루 1회 5분 실행되는 크론잡 구동 | **EventBridge Scheduler → AWS Lambda (`arm64`)** (또는 AWS Batch on Spot) | 유휴 시간 과금 0원 (99% 절감) |
| 다중 리전 정적 웹/미디어 파일을 S3에서 직접 다운로드 | **CloudFront + OAC + Brotli/Gzip 압축 + 긴 Cache-Control TTL** | S3 Egress 대비 전송비 대폭 절감 + 월 1TB 무료 |
| 단일 DynamoDB 테이블에 5년 치 감사 로그를 On-Demand로 보관 | **DynamoDB TTL**로 90일 후 자동 무료 삭제 + **DynamoDB Streams/Export → S3 Glacier** | WCU 무료 삭제 + 스토리지 비용 95% 절감 |
| 사내 온프레미스 Oracle/SQL Server를 EC2 기본 라이선스 포함(License Included)으로 이전 | **EC2 Dedicated Hosts + AWS License Manager (BYOL)** + 기존 SA/코어 라이선스 재활용 | 고가 상용 DB 라이선스 중복 과금 제거 |
---

## 15. AWS FinOps 실전 아키텍처 계산 연습 (SAA-C03 숫자 감각 완성)

시험에서는 직접적인 암산보다 **트래픽·용량 구조에 따른 비용 폭발 지점을 직관적으로 가려내는 능력**을 평가합니다. 아래 4가지 대표 사례의 비용 구조를 반드시 체화하세요.

### 15.1 월간 비용 시뮬레이션 비교 4선

1. **Private EC2 50대가 매월 S3에서 100TB의 ML 학습 데이터를 내려받는 경우**:
   - **NAT Gateway 경유 시**: 데이터 처리비 `100,000 GB × $0.045 = $4,500/월` + NAT 시간당 고정비 → **연 $54,000 낭비!**
   - **S3 Gateway VPC Endpoint 적용 시**: 데이터 처리비 **$0**, 고정비 **$0** → **월 $4,500 즉시 절감(100% 무료화)!**
2. **매일 밤 2시간만 돌아가는 GPU 배치 추론/ETL (월 60시간 vs 730시간)**:
   - On-Demand 24/7 방치: `730시간 × $4.00 = $2,920/월`
   - EventBridge + AWS Batch(Spot 70% 할인)로 필요한 60시간만 실행: `60시간 × $1.20 = $72/월` (**97.5% 절감!**)
3. **S3에 저장된 50TB의 과거 고객 상담 녹취록 (연 1~2회 감사 시에만 복구, 12시간 복원 허용)**:
   - S3 Standard (`$0.023/GB`): `50,000 × $0.023 = $1,150/월`
   - S3 Glacier Deep Archive (`$0.00099/GB`): `50,000 × $0.00099 = $49.50/월` (**월 $1,100 이상 절감!**)
4. **S3 버킷에 SSE-KMS 암호화를 적용해 매월 1억 건의 작은 IoT 파일을 저장/조회하는 경우**:
   - S3 Bucket Keys 미사용 시: 1억 건 × KMS API 비용(`$0.03 / 10,000건` = `$300/월`) 발생
   - **S3 Bucket Keys 활성화 시**: 버킷 단위 데이터 키 재사용으로 KMS 호출이 99% 감소해 **월 $3 이하로 절감!**
### 15.2 AWS CloudFormation StackSets & Service Catalog 기반 FinOps 표준화
* **AWS Service Catalog**: 개발팀이 콘솔이나 CLI로 마음대로 비싼 GPU/대형 RDS를 생성하지 못하도록, 플랫폼 팀이 승인한 **표준 크기·Graviton·태깅·보존 기간이 내장된 템플릿(Product)** 만 카탈로그로 노출해 과다 프로비저닝을 원천 예방합니다.
* **AWS Trusted Advisor (Business/Enterprise Support)**: 5대 카테고리(비용 최적화, 성능, 보안, 내결함성, 서비스 한도)를 자동 점검해 **유휴 Load Balancer, 저사용률 EC2(CPU 10% 미만), 미연결 EBS, 만료 임박 RI** 목록을 한눈에 리포팅합니다.
* **Amazon Q Developer in AWS Console / Cost Explorer**: 자연어로 *"지난달 Seoul 리전 NAT Gateway 비용이 왜 2배 올랐는지 분석해 줘"* 라고 질의해 FinOps 근본 원인을 수초 만에 파악할 수 있습니다.

### 15.3 AWS Compute Optimizer & Cost Explorer Right-Sizing 실전 CLI
```bash
# Compute Optimizer에서 메모리 사용량까지 반영해 과다 프로비저닝된 EC2 인스턴스 다운사이징 추천 목록 추출
aws compute-optimizer get-ec2-instance-recommendations   --filters Name=Finding,Values=OVER_PROVISIONED   --query "instanceRecommendations[*].{Id:instanceArn,Current:currentInstanceType,Recommended:recommendationOptions[0].instanceType,SavingsUSD:recommendationOptions[0].estimatedMonthlySavings.value}"
```
* **주의 사항**: Compute Optimizer가 EC2 **메모리 사용률(Memory Utilization)** 까지 분석하려면 반드시 각 EC2 인스턴스에 **CloudWatch Agent**를 설치해 커스텀 메모리 메트릭(`mem_used_percent`)을 수집해야 합니다(미설치 시 CPU와 네트워크만 보고 추천합니다).
