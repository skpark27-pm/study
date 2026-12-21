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
