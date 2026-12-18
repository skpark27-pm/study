# 🌍 Domain 2: 신규 솔루션 설계 — Multi-Region Active-Active & 초고속 DR (29%)

> **핵심 목표**: `SAP-C03`에서 가장 높은 출제 비중(29%)을 차지하는 신규 솔루션 아키텍처—Multi-Region Active-Active, 초고속 DR(RTO/RPO < 1분), 글로벌 데이터 일관성(Aurora DSQL/Global DB, DynamoDB Global Tables, S3 MRAP), 대규모 비동기 디커플링, HPC 및 엔터프라이즈 배포 자동화—를 마스터합니다.

<figure class="textbook-figure">
  <img src="./assets/images/03_multi_region_active_active.svg" alt="Multi-Region Active-Active 글로벌 아키텍처" />
  <figcaption><strong>[그림 3]</strong> Global Accelerator · Route 53 ARC · Aurora Global/DSQL · DynamoDB Global Tables · S3 MRAP 통합 Multi-Region Active-Active 아키텍처</figcaption>
</figure>

---

## 1. 비즈니스 연속성 & 4대 재해 복구(DR) 전략 정밀 비교

| DR 전략 | RPO (데이터 손실) | RTO (복구 시간) | 평소 비용 | 아키텍처 핵심 구성 |
| :--- | :---: | :---: | :---: | :--- |
| **Backup & Restore** | 수 시간 | 수 시간~24시간 | **최저 (1x)** | AWS Backup 크로스 리전 스냅샷 복사, S3 CRR, 장애 시 CloudFormation/Terraform으로 전체 스택 신규 배포 |
| **Pilot Light** | 초~분 단위 | 10~30분 | **낮음 (1.2x)** | **데이터 계층(Aurora Global DB, DynamoDB Global)만 실시간 활성**, 컴퓨팅(EC2/ECS)은 0대(AMI만 준비) → 장애 시 Auto Scaling 기동 |
| **Warm Standby** | 초 단위 | 수 분 | **중간 (1.5x)** | 데이터 계층 실시간 활성 + **축소된 컴퓨팅(예: 10~20% 용량)이 상시 실행** → 장애 시 트래픽 전환 + 즉시 스케일 아웃 |
| **Multi-Site Active-Active** | **~0 (수 ms~1초)** | **~0 (< 1분)** | **최대 (2x)** | 모든 리전이 100% 프로덕션 용량으로 실시간 트래픽 동시 처리 (`Global Accelerator` / `Route 53 ARC`) |

> **🎯 실전/시험 함정**: 지문에서 `"평소 DR 리전의 컴퓨팅 비용을 최소화하되, DB는 1초 이내 복제로 데이터 유실을 막고 15분 내 복구(RTO 15m)"` 를 요구하면 **`Pilot Light`** 가 정답입니다. 반면 `"DR 리전에서도 헬스체크가 통과되는 최소한의 웹/API 서버가 항상 떠 있어야 하며 수 분 내 전환"` 이면 **`Warm Standby`** 입니다.

---

## 2. 글로벌 트래픽 라우팅: Global Accelerator vs Route 53 ARC vs CloudFront

### 2.1 왜 DNS(Route 53)만으로는 1분 미만 페일오버가 어려운가?
- 전통적 Route 53 DNS Failover는 클라이언트 OS, 브라우저, ISP 로컬 리졸버가 **DNS TTL을 무시하고 캐싱**할 수 있어 전 세계 트래픽이 정상 리전으로 완전히 넘어가는 데 수 분~수십 분이 걸립니다.
- **AWS Global Accelerator**: 전 세계 Edge Location에서 **고정 Anycast IP 2개**로 TCP/UDP L4 트래픽을 받아 AWS 글로벌 사설 백본을 통해 정상 리전 ALB/NLB로 직접 터널링합니다. 헬스체크 실패 시 **DNS 캐시와 무관하게 30초 내외**로 정상 리전으로 트래픽을 즉시 우회하며, **Traffic Dial (0~100%)** 로 리전 간 카나리 전환도 지원합니다.
- **Amazon Route 53 ARC (Application Recovery Controller)**:
  - **Readiness Check**: DR 리전의 Auto Scaling 쿼터, KMS 키, DB 용량, 라우팅 테이블이 실제 페일오버 트래픽을 감당할 수 있는지 **사전 지속 검증**.
  - **Routing Control**: 극단적 리전 장애로 AWS 컨트롤 플레인이 마비되어도 고가용성 데이터 플레인 클러스터 API를 통해 리전 온/오프를 전환하며, **Safety Rules**로 두 리전이 동시에 꺼지는 사고를 원천 차단합니다.

### 2.2 Global Accelerator vs CloudFront 선택 매트릭스

| 구분 | Amazon CloudFront | AWS Global Accelerator |
| :--- | :--- | :--- |
| **계층 / 프로토콜** | **L7** (HTTP / HTTPS / WebSocket) | **L4** (TCP / UDP) |
| **캐싱 여부** | 엣지 로케이션에 정적/동적 응답 캐싱 | 캐싱 없음 (최적 경로 프록시 가속) |
| **고정 IP 제공** | 기본 동적 IP (별도 Static Anycast 유료 옵션) | **기본 2개 고정 Anycast IPv4 제공** |
| **최적 사용처** | 정적 자산, S3 다운로드, WAF 통합 웹/API, 미디어 스트리밍 | **비-HTTP(IoT MQTT, 게임 UDP, VoIP, 금융 FIX), 고정 IP 화이트리스트, 1분 미만 리전 페일오버** |

---

## 3. 글로벌 데이터베이스 & 스토리지 일관성 아키텍처

### 3.1 Aurora Global Database vs Aurora DSQL vs DynamoDB Global Tables

| 데이터베이스 | 데이터 모델 | 다중 리전 쓰기(Active-Active) | 복제 지연 & 일관성 | 최적 아키텍처 |
| :--- | :--- | :--- | :--- | :--- |
| **Aurora Global DB** | RDBMS (MySQL/PG) | **단일 Primary 쓰기** + Secondary **Write Forwarding** | 스토리지 레벨 **< 1초** 물리 복제 | 읽기 집중 글로벌 서비스, RPO 1초 / RTO < 1분 DR |
| **Aurora DSQL** *(신규)* | 서버리스 분산 SQL (PG 호환) | **진정한 Multi-Region Active-Active 쓰기** | **강한 ACID 일관성** (스냅샷 격리) | 인프라 관리 없는 글로벌 금융·결제·원장 동시 쓰기 |
| **DynamoDB Global Tables** | Key-Value / Document NoSQL | **진정한 Multi-Region Active-Active 쓰기** | ~1초 비동기 복제, **Last-Writer-Wins** (최종 일관성) | 초저지연(ms) 글로벌 세션, 장바구니, 게임 리더보드 |

### 3.2 Amazon S3 Multi-Region Access Points (MRAP) + CRR + RTC
- **동작 구조**:
  1. `us-east-1`, `eu-west-1`, `ap-northeast-2` 버킷을 하나의 글로벌 MRAP 엔드포인트(`*.accesspoint.s3-global.amazonaws.com`)로 묶습니다.
  2. **S3 Cross-Region Replication (CRR)** 양방향 복제 + **Replication Time Control (RTC)** 을 활성화해 객체의 99.99%가 **15분 이내(대부분 수 초)** 타 리전으로 복제되도록 SLA를 보장합니다.
  3. 리전 장애 시 MRAP **Failover Controls**로 수 분 내 Active 리전을 전환합니다(코드 변경 0줄).

### 3.3 AWS KMS Multi-Region Keys (`mrk-...`)
- 클라이언트 측 암호화(AWS Encryption SDK)나 DynamoDB Global Tables 클라이언트 암호화 시, 리전 A에서 `mrk-1234`로 암호화한 데이터를 리전 B의 동일한 키 물질을 가진 `mrk-1234` 복제 키로 **재암호화 없이 즉시 복호화**합니다.

---

## 4. 엔터프라이즈 복합 패턴 5대 치트시트 & 비동기·HPC 설계

<figure class="textbook-figure">
  <img src="./assets/images/06_sap_master_patterns.svg" alt="AWS SA Professional 실전 복합 아키텍처 5대 핵심 패턴 치트시트" />
  <figcaption><strong>[그림 4]</strong> SAP-C03 실전 복합 아키텍처 5대 핵심 패턴 (EventBridge Pipes · Step Functions Saga · VPC Lattice · FSx Lustre HPC · CloudFront OAC + Lambda@Edge)</figcaption>
</figure>

### 4.1 대규모 비동기 디커플링 & 분산 트랜잭션 (Saga Pattern)
1. **EventBridge Pipes**: SQS, Kinesis, DynamoDB Streams 등 소스에서 이벤트를 받아 **Event Filtering + Enrichment(Lambda/API Gateway) + Target(Step Functions)** 을 접착제 코드 없이 연결합니다.
2. **AWS Step Functions (Standard vs Express)**:
   - **Standard Workflow**: 최대 **1년** 실행, **Exactly-once** 실행 보장, 실행 이력 시각화 → **결제·주문·보상 트랜잭션(Saga Pattern)** 필수.
   - **Express Workflow**: 최대 **5분** 실행, 초당 10만 건+ 초고처리량, At-least-once → IoT 수집, 실시간 스트림 보강, 마이크로서비스 오케스트레이션.
3. **Amazon EventBridge Global Endpoints**: Route 53 헬스체크와 연동해 Primary 리전 장애 시 이벤트 수집을 Secondary 리전 Event Bus로 자동 페일오버합니다.

### 4.2 고성능 컴퓨팅 (HPC) & 대규모 파일 스토리지 결정 표

| 요구사항 | 최적 AWS 스토리지 / 네트워크 | 핵심 이유 |
| :--- | :--- | :--- |
| **수백 GB/s 초고속 병렬 연산 (ML 학습, 유전체, 금융 시뮬)** | **Amazon FSx for Lustre** + **EFA (Elastic Fabric Adapter)** | S3와 네이티브 연동(Lazy Loading) + POSIX 병렬 파일시스템 + OS 우회 RDMA 초저지연 노드 간 통신 |
| **Windows Active Directory + SMB/DFS-R 사내 파일 서버** | **Amazon FSx for Windows File Server** | AD 통합, NTFS ACL, Shadow Copies, Multi-AZ 자동 페일오버 |
| **엔터프라이즈 NetApp ONTAP / 멀티프로토콜(NFS+SMB)** | **Amazon FSx for NetApp ONTAP** | SnapMirror 온프렘 복제, 중복제거/압축, 멀티프로토콜 동시 접근 |
| **Linux 컨테이너(ECS/EKS)/Lambda 공유 POSIX 스토리지** | **Amazon EFS (Elastic File System)** | 서버리스 자동 확장, 다중 AZ 동시 마운트(`RWX`), EFS Access Points |

### 4.3 엔터프라이즈 배포 전략: Blue/Green · Canary · Immutable
- **CodeDeploy / ALB Weighted Target Groups**: Blue(v1) 90% → Green(v2) 10% 카나리 트래픽 분할 후 CloudWatch Alarm(`5xx > 1%`) 발생 시 1분 내 자동 롤백.
- **CloudFront OAC (Origin Access Control) + Signed URL / Signed Cookies**: S3 버킷을 완전 비공개로 두고 OAC로만 접근 허용(구 OAI는 SSE-KMS 및 최신 리전 미지원으로 폐기 대상!). 다수 파일(HLS 동영상 스트리밍 세그먼트 등) 권한 제어 시 **Signed Cookies**를 사용합니다.


---

## 5. 실전 Multi-Region Active-Active & 초고속 DR 심화 설계 (Deep-Dive)

### 5.1 Multi-Region Active-Active 인증·세션·충돌 해결 아키텍처

단순히 컴퓨트와 DB를 두 리전에 띄우는 것만으로는 진정한 Active-Active가 완성되지 않습니다. **사용자 세션, 상태 비저장 JWT, 쓰기 충돌(Write Conflict), 멱등성(Idempotency)** 까지 해결해야 합니다.

| 계층 | Active-Active 설계 난제 | 엔터프라이즈 표준 해법 |
| :--- | :--- | :--- |
| **DNS / 라우팅** | 리전 장애 시 DNS 캐싱으로 인한 수 분간 에러 | **AWS Global Accelerator** (Anycast 2개 IP, 30초 내 헬스체크 우회) + **Route 53 ARC** (Safety Rules) |
| **웹 세션 / 캐시** | 서울 리전 로그인 후 장애로 도쿄 리전 전환 시 로그아웃됨 | **Stateless JWT (KMS Multi-Region Key 서명)** 또는 **DynamoDB Global Tables 세션 스토어** (ElastiCache는 리전 간 네이티브 Active-Active 미지원!) |
| **트랜잭션 DB** | 두 리전에서 동시에 같은 행(Row) UPDATE 시 데이터 유실 | **Aurora DSQL** (다중 리전 강한 ACID 일관성) 또는 **DynamoDB Global Tables** (Last-Writer-Wins + 조건부 쓰기 설계) |
| **객체 스토리지** | 리전 A에 업로드 직후 리전 B 사용자가 즉시 조회 | **S3 MRAP + 양방향 CRR + RTC (15분 SLA)** + 업로드 직후엔 원본 리전 우선 읽기 Fallback |
| **결제/주문 멱등성** | 네트워크 재시도나 페일오버 중 중복 결제 요청 발생 | API Gateway/Lambda에서 `Idempotency-Key` 헤더를 **DynamoDB Global Tables 조건부 쓰기(`attribute_not_exists`)** 로 원자적 검증 |

### 5.2 Amazon S3 MRAP Failover Control & Route 53 ARC 실전 CLI

```bash
# 1. S3 MRAP 라우팅 상태 확인 (Active-Active vs Active-Passive 전환)
aws s3control get-multi-region-access-point-routes \
  --account-id 123456789012 \
  --mrap global-app-data-mrap

# 2. 리전 장애 시 2분 이내에 us-east-1(0%) -> ap-northeast-2(100%)로 트래픽 즉시 전환!
aws s3control submit-multi-region-access-point-routes \
  --account-id 123456789012 \
  --mrap global-app-data-mrap \
  --route-updates '[{"Bucket":"prod-us-east-1","TrafficDialPercentage":0},{"Bucket":"prod-ap-northeast-2","TrafficDialPercentage":100}]'
```

### 5.3 대규모 이벤트 드리븐 Saga 패턴 (Step Functions + 보상 트랜잭션)

분산 마이크로서비스에서 2PC(Two-Phase Commit)는 확장성 병목을 일으키므로 **Saga 패턴(순방향 실행 + 실패 시 역방향 보상 트랜잭션)** 을 사용합니다.

```
[1. 주문 생성 (Pending)] ──▶ [2. 재고 차감] ──▶ [3. 결제 승인] ──▶ [4. 주문 확정 (Confirmed)]
                                  │ 실패              │ 실패
                                  ▼                   ▼
                         [주문 취소 보상] ◀── [재고 복구 보상]
```
- **구현 핵심**: 반드시 **Step Functions Standard Workflow** (`Catch` 블록으로 보상 상태 연결) + 각 Lambda/ECS 태스크의 **멱등성 보장** + **DLQ(SQS)** 를 결합합니다.

### 5.4 컨테이너 & 서버리스 대규모 동시성 제어 (Lambda · ECS · EKS)

1. **AWS Lambda Concurrency & SnapStart**:
   - **Reserved Concurrency**: 특정 중요 함수에 동시성 슬롯을 영구 예약(계정 기본 1,000 한도에서 차감)하고, 동시에 **최대 동시성 상한선(Throttle Cap)** 으로 다운스트림 RDS 보호.
   - **Provisioned Concurrency**: Cold Start 0ms가 필요한 결제/인증 API에 사전 초기화 컨테이너 상시 대기(비용 발생).
   - **Lambda SnapStart**: Java/Python/.NET 함수의 초기화 스냅샷(MicroVM Firecracker)을 캐싱해 추가 비용 없이 Cold Start를 10배 이상 단축.
2. **Amazon EKS 대규모 확장 아키텍처**:
   - **Karpenter**: 기존 Cluster Autoscaler보다 수십 초 빠르게 워크로드 Pod 스펙에 딱 맞는 EC2(Spot/On-Demand/Graviton 혼합)를 직접 프로비저닝·통합(Consolidation)해 컴퓨트 비용을 최대 40% 절감.
   - **VPC CNI Prefix Delegation**: ENI당 보조 IP 개수 한계를 극복해 단일 노드(`c6i.xlarge` 등)에 110개 이상의 Pod를 배치할 수 있게 `/28` IPv4 프리픽스를 할당.
