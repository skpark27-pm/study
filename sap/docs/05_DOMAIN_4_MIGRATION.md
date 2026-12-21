# 🚚 Domain 4: 대규모 마이그레이션 · 워크로드 현대화 (20%)

> **핵심 목표**: 수백~수천 대의 온프레미스 서버, 이기종 데이터베이스, 페타바이트급 스토리지를 다운타임과 리스크를 최소화하며 AWS로 이전하고(**7 Rs · MGN · DMS+SCT · DataSync · Snowball Edge**), 레거시 모놀리스를 **Strangler Fig 패턴**으로 점진적 현대화하는 엔터프라이즈 역량을 완성합니다.

<figure class="textbook-figure">
  <img src="./assets/images/04_migration_7rs_strangler.svg" alt="대규모 마이그레이션 7 Rs 전략, MGN, DMS+SCT 및 Strangler Fig 현대화" />
  <figcaption><strong>[그림 6]</strong> 7 Rs 마이그레이션 의사결정, AWS MGN / DMS+SCT / DataSync 이관 파이프라인 및 Strangler Fig 점진적 현대화 아키텍처</figcaption>
</figure>

---

## 1. 엔터프라이즈 포트폴리오 평가 & 7 Rs 마이그레이션 전략

### 1.1 평가(Assess) 단계 3대 핵심 서비스
1. **AWS Migration Evaluator (구 TSO Logic)**: 온프레미스 서버의 실제 CPU/RAM/IOPS 사용률과 Microsoft SQL/Windows 라이선스(BYOL vs License Included)를 수집해 **실제 적정 크기(Right-sized) 기반 TCO 비교 리포트**를 산출합니다.
2. **AWS Application Discovery Service (ADS)**: Agentless(VMware vCenter 연동) 또는 Agent 기반(OS 프로세스·TCP 네트워크 연결 종속성 맵핑)으로 서버 간 통신 그래프를 추출해 **마이그레이션 웨이브(Wave) 그룹**을 설계합니다.
3. **AWS Migration Hub**: MGN, DMS 등 여러 이관 도구의 진행 상태와 앱 단위 Cutover 현황을 단일 콘솔에서 통합 추적합니다.

### 1.2 AWS 7 Rs 전략 심층 비교 매트릭스

| 전략 | 별칭 / 핵심 도구 | 소요 시간·비용 | 대표 선택 시나리오 (시험 핵심 키워드) |
| :--- | :--- | :---: | :--- |
| **1. Rehost** | **Lift & Shift** (`AWS MGN`) | 빠름 / 낮음 | **데이터센터 계약 만료 임박(3~6개월)**, 대규모 서버의 코드 변경 없는 신속 이관 |
| **2. Relocate** | **Hypervisor/Container Shift** (`VMware Cloud on AWS`, `EKS/ECS`) | **가장 빠름** | 온프렘 vSphere VM을 IP·VM 포맷 변경 없이 그대로 이동하거나, Docker 앱을 EKS로 이동 |
| **3. Replatform** | **Lift, Tinker & Shift** (`RDS`, `ElastiCache`, `Elastic Beanstalk`, `App2Container`) | 중간 / 중간 | 앱 코드는 유지하되 자체 관리 DB/웹서버를 **관리형 RDS/ECS**로 전환해 운영 부담 절감 |
| **4. Refactor / Re-architect** | **Cloud-Native** (`Lambda`, `Aurora`, `EventBridge`, `Strangler Fig`) | 길고 높음 | 모놀리스 병목 해소, 초당 수십만 확장, 비즈니스 민첩성 극대화 필요 |
| **5. Repurchase** | **Drop & Shop** (`AWS Marketplace SaaS`, `Amazon Connect`) | 빠름 / 구독형 | 사내 구축 CRM/HR/콜센터를 Salesforce·Workday·Amazon Connect 등 SaaS로 대체 |
| **6. Retire** | **Decommission** | 0 (비용 절감) | Discovery 결과 실제 트래픽·사용자가 없는 좀비 서버(보통 전체의 10~20%) 폐기 |
| **7. Retain** | **Revisit** | 유지 | 메인프레임·초저지연 공장 설비·엄격한 로컬 규제 워크로드는 온프렘 유지 후 하이브리드 연동 |

---

## 2. 서버 · 데이터베이스 · 스토리지 무중단 이관 파이프라인

### 2.1 서버 이관: AWS Application Migration Service (MGN)
* **작동 원리**:
  1. 소스 서버(물리 서버, VMware, Hyper-V, 타 클라우드)에 경량 **AWS Replication Agent** 설치.
  2. 에이전트가 디스크 블록 변경분을 TLS로 AWS **Staging Area Subnet**의 경량 복제 서버로 **연속 블록 레벨 복제(Continuous Block-level Replication)** (EBS 스냅샷 자동 갱신).
  3. **Launch Template**에서 대상 EC2 인스턴스 타입·서브넷·SG·IAM Role·Post-Launch Scripts(SSM) 사전 정의.
  4. **Test Cutover**로 격리된 서브넷에서 부팅·앱 동작 검증 후, **Final Cutover** 시 최소 다운타임(수 분)으로 프로덕션 EC2 전환.
* **주의**: 구식 *Server Migration Service (SMS)* 나 *CloudEndure Migration* 은 폐기되었으므로 시험에서 항상 **AWS MGN**을 선택합니다.

### 2.2 데이터베이스 이관: AWS DMS + AWS SCT & Native Replication

| 이관 시나리오 | 최적 도구 조합 | 핵심 아키텍처 포인트 |
| :--- | :--- | :--- |
| **이기종(Heterogeneous) + 무중단**<br>예: 온프렘 Oracle / SQL Server → **Aurora PostgreSQL** | **AWS SCT + AWS DMS (Full Load + CDC)** | **SCT**로 DDL·저장 프로시저·함수·뷰 스키마 사전 변환 → **DMS**로 초기 적재 후 트랜잭션 로그 기반 **CDC 실시간 동기화** |
| **동종(Homogeneous) + 초저지연 Cutover**<br>예: 온프렘 MySQL → RDS/Aurora MySQL | **네이티브 복제(Binlog Read Replica)** 또는 **DMS** | 저장 프로시저/인덱스 100% 보존이 필요하면 네이티브 백업+Binlog 복제, 필터링/테이블 병합이 필요하면 DMS |
| **대용량(수십 TB) 이기종 DB + 저속 회선** | **Snowball Edge + DMS** | 초기 Full Load를 Snowball Edge로 오프라인 S3 적재 후, DMS CDC로 마지막 변경분만 온라인 따라잡기 |
| **DB 이관 후 데이터 정합성 검증** | **DMS Data Validation** | 원본과 대상 테이블의 행 수(Row Count) 및 체크섬 자동 비교 |

> **🎯 실전/시험 함정**:
> - **AWS DMS는 스키마(테이블/PK)만 최소한으로 옮길 뿐, 보조 인덱스(Secondary Index), 외래 키(FK), 저장 프로시저(Stored Procedure), 트리거는 옮기지 못합니다!** 따라서 이기종 DB 이관 시 반드시 **AWS SCT(Schema Conversion Tool)** 를 먼저 실행해야 하며, 대량 Full Load 성능 향상을 위해 **Load 중에는 보조 인덱스/FK를 껐다가 Load 완료 후 재활성화**하는 것이 모범 답안입니다.

### 2.3 대규모 스토리지 이관: DataSync vs Storage Gateway vs Snowball Edge

| 비교 기준 | AWS DataSync | AWS Storage Gateway (File/Volume/Tape) | AWS Snowball Edge |
| :--- | :--- | :--- | :--- |
| **주 목적** | 온프렘 ↔ AWS 간 **고속 일회성/주기적 대량 데이터 이동** | 온프렘 앱이 클라우드 S3를 **로컬 캐시**로 지속 사용 | **네트워크 대역폭 부족 / 에어갭** 대용량 오프라인 이관 |
| **전송 프로토콜** | 전용 병렬 프로토콜 (NFS/SMB/HDFS/Object → S3/EFS/FSx) | 로컬 NFS/SMB/iSCSI/VTL 노출 → 백그라운드 S3 동기화 | 물리 장비(80TB/210TB) 배송 + 로컬 컴퓨팅(EC2/Lambda) 지원 |
| **계산 공식 암기!** | **100 Mbps 회선으로 100 TB 전송 시 약 90~100일 소요!** | 핫 데이터 로컬 SSD 캐싱 (ms 응답), 콜드 데이터 S3 저장 | **1Gbps 이하 회선 + 수십~수백 TB + 1~2주 내 이관** 시 필수 |

---

## 3. 레거시 현대화 아키텍처: Strangler Fig Pattern & 컨테이너/서버리스 전환

### 3.1 Strangler Fig Pattern (교살자 무화과 패턴) 4단계 실행

거대한 레거시 모놀리스(예: 15년 된 Java EE 모놀리스 + 단일 Oracle DB)를 한 번에 재작성(Big Bang Rewrite)하면 실패 확률이 매우 높습니다. **Strangler Fig 패턴**으로 무중단 점진 전환을 수행합니다.

```
[Client] ──▶ [CloudFront / API Gateway / ALB (Facade Router)]
                   │
                   ├── (/api/v2/payments/*) ──▶ [신규 마이크로서비스 (ECS/Lambda + DynamoDB)]
                   │                                  ▲ (CDC 동기화: DMS / Debezium)
                   └── (/legacy/* 나머지)    ──▶ [기존 모놀리스 (EC2 + Oracle)]
```

1. **Coexist (공존 파사드 구축)**: 모놀리스 앞단에 **Amazon API Gateway** 또는 **ALB(경로 기반 라우팅)** 를 배치해 모든 트래픽을 통과시킵니다(클라이언트 엔드포인트 변경 없음).
2. **Extract & Transform (기능 단위 분리)**: 변경이 잦거나 트래픽이 몰리는 도메인(예: 장바구니, 결제)부터 AWS App2Container/ECS Fargate 또는 AWS Lambda로 분리합니다.
3. **Data Synchronization (이중 쓰기 회피 → CDC 동기화)**: 모놀리스 DB와 신규 서비스 DB 간 데이터 정합성을 위해 애플리케이션 이중 쓰기(Dual Write) 대신 **DMS CDC / Outbox 패턴 + EventBridge** 로 비동기 동기화합니다.
4. **Eliminate (모놀리스 종료)**: 모든 경로가 신규 마이크로서비스로 이관되면 기존 모놀리스와 파사드 라우팅 규칙을 제거(`Retire`)합니다.

### 3.2 메인프레임 & .NET / Java 레거시 현대화 도구
- **AWS Mainframe Modernization**: IBM z/OS COBOL/PL1 워크로드를 **Blu Age(자동 Java 리팩토링)** 또는 **Micro Focus(Replatform)** 로 AWS 관리형 런타임에 이관.
- **AWS App2Container (A2C)**: 온프레미스 VM에서 실행 중인 Java/ASP.NET 앱을 분석해 **Dockerfile, ECS Task Definition, Kubernetes Manifest, CI/CD 파이프라인**을 자동 생성.
- **AWS Microservice Extractor for .NET**: 거대한 .NET 모놀리스의 코드 호출 그래프를 시각화해 독립 마이크로서비스로 안전하게 분리합니다.


---

## 4. 대규모 마이그레이션 웨이브(Wave) 설계 & Cutover 체크리스트 (Deep-Dive)

### 4.1 6R/7R 마이그레이션 팩토리(Migration Factory) 4단계 실행 모델

수백~수천 대의 서버를 한 번에 옮기면 장애 대응이 불가능하므로 **의존성 그래프(ADS) 기반 Wave(물결) 단위**로 쪼개어 이전합니다.

1. **Wave 0 (Landing Zone & Pilot)**: Control Tower, Shared VPC/Cloud WAN, DX/VPN, DNS 포워더 구축 후 비중요 Dev/Test 앱 5~10대 파일럿 이관.
2. **Wave 1 (Stateless & Low-Risk)**: 독립적인 웹 서버, 내부 툴, 배치 서버를 **AWS MGN**으로 Rehost.
3. **Wave 2 (Core Stateful & DB-Coupled)**: **AWS SCT + DMS (Full Load + CDC)** 로 DB 사전 동기화 후, 연결된 앱 그룹(Move Group)을 주말 유지보수 창에 일괄 Cutover.
4. **Wave 3 (Post-Migration Optimization & Modernization)**: Rehost로 옮긴 EC2의 Right-Sizing(Compute Optimizer), RDS 전환(Replatform), 핵심 도메인 **Strangler Fig** 마이크로서비스 분해(Refactor).

### 4.2 이기종 DB & 대용량 데이터 이관 함정 총정리

| 이관 과제 | 자주 발생하는 실패 원인 | 엔터프라이즈 해결책 |
| :--- | :--- | :--- |
| **Oracle → Aurora PostgreSQL 대량 적재 중 속도 저하** | 대상 DB의 Secondary Index, Foreign Key, Trigger가 Full Load 중 매 행마다 갱신됨 | Full Load 전 대상 DB의 **FK/비고유 인덱스/트리거 비활성화** → Load 완료 후 재활성화 + **DMS Parallel Load (Table/Partition 분할)** |
| **LOB (BLOB/CLOB) 컬럼 데이터 잘림** | DMS 기본 `Limited LOB Mode` 최대 크기(기본 32KB) 초과 | `Full LOB Mode` 또는 LOB 최대 크기를 명시한 `Inline LOB Mode`(성능 우수) 설정 |
| **500TB 온프렘 NAS를 1Gbps 회선으로 2주 내 이관** | 1Gbps 이론 최대치로도 500TB는 **약 46~60일 이상 소요**되어 기한 내 불가 | **AWS Snowball Edge 여러 대 병렬 주문**으로 초기 500TB 오프라인 시딩 + 마지막 2주 변경분만 **AWS DataSync** 증분 동기화! |
| **로컬 하드코딩된 IP/도메인으로 Cutover 후 앱 연결 실패** | 소스 서버 코드/설정 파일에 온프렘 DB IP(`192.168.10.50`)가 하드코딩됨 | Cutover 전 DNS 도메인(`db.internal.corp`) 기반으로 전환하거나 **MGN Post-Launch SSM Script**로 설정 파일 자동 치환 |
| **Strangler Fig 전환 중 모놀리스와 신규 서비스 간 데이터 불일치** | 앱 코드에서 양쪽 DB에 동시에 쓰는 Dual-Write 구현 시 부분 실패 발생 | Dual-Write 절대 금지 → **Transactional Outbox 패턴** 또는 **DMS/Debezium CDC → EventBridge** 기반 비동기 복제 |

### 4.3 Cutover Runbook 핵심 6단계
1. **T-7일 (Dry-Run)**: MGN `Launch Test Instance` 및 DMS Validation으로 격리된 테스트 서브넷에서 E2E 기능/성능 검증.
2. **T-1시간 (Freeze)**: 온프렘 소스 DB 쓰기 트래픽 중지(Read-Only 전환) 또는 DNS TTL을 **60초**로 사전 하향.
3. **T-0 (Drain & Final Sync)**: DMS CDC 지연(`CDCLatencySource/Target`)이 **0초**에 도달하고, MGN 마지막 스냅샷 복제가 완료됨을 확인.
4. **T+10분 (Cutover Launch)**: MGN `Launch Cutover Instances` 실행 및 대상 EC2/RDS 헬스체크 통과 확인.
5. **T+20분 (Traffic Switch)**: Route 53 / ALB / Global Accelerator 트래픽을 AWS 신규 엔드포인트로 전환 (초기 Canary 10% → 100%).
6. **T+2시간 (Validation & Decommission)**: CloudWatch/X-Ray 에러율 0% 확인 후 온프렘 소스 서버 전원 차단(즉시 폐기하지 않고 7~14일 Rollback Buffer 유지 후 Retire).


---

## 5. 대규모 마이그레이션 심화: 메인프레임 · VMware · Windows/SQL · 컨테이너 현대화

### 5.1 VMware vSphere → AWS 이전 3가지 전략 비교

| 전략 | 서비스 / 방법 | 소요 기간 & 특징 | 언제 선택하는가? |
| :--- | :--- | :--- | :--- |
| **1. Relocate** | **VMware Cloud on AWS (VMC)** / **Amazon EVS** | **가장 빠름 (vMotion 무중단 이관)** | 온프렘 vCenter, NSX, vSAN 운영 도구·IP·VM 포맷을 전혀 바꾸지 않고 데이터센터 철수해야 할 때 |
| **2. Rehost** | **AWS MGN (Application Migration Service)** | 빠름, VM을 네이티브 EC2 AMI로 변환 | 장기적으로 AWS 네이티브(Auto Scaling, SSM, Graviton, EBS) 혜택을 받고 싶을 때 |
| **3. Replatform / Refactor** | **App2Container** / **ECS·EKS** | 중간~길음 | 노후 OS/미들웨어(WebLogic/IIS)를 컨테이너화해 라이선스·운영 비용을 50% 이상 줄이고 싶을 때 |

### 5.2 Microsoft Windows · SQL Server 라이선스 최적화 (BYOL vs License Included)

- **Dedicated Hosts (전용 호스트)**: 기존 온프레미스 Windows Server / SQL Server Enterprise 라이선스(Software Assurance 없는 2019 이전 영구 라이선스 등)를 그대로 가져와 쓰는 **BYOL (Bring Your Own License)** 시 물리 소켓/코어 단위로 라이선스 비용을 극적으로 절감하기 위해 필수입니다 (**License Manager** 로 호스트 할당 자동화).
- **License Included (EC2 / RDS)**: AWS가 시간당 요금에 라이선스를 포함해 제공 — 트래픽 변동이 크거나 단기 확장 시 유리.
- **현대화(Refactor)**: SQL Server → **Amazon Aurora PostgreSQL** (Babelfish for Aurora PostgreSQL 활용 시 T-SQL 코드 수정 최소화!) 또는 .NET Framework → **.NET 8 on Linux (Graviton ECS/Lambda)** 로 전환해 SQL/Windows 라이선스 비용을 완전히 0원으로 제거합니다.

### 5.3 메인프레임(IBM z/OS) & ERP(SAP) 대규모 이관 패턴

1. **AWS Mainframe Modernization**:
   - **Automated Refactoring (Blu Age)**: 수백만 줄의 COBOL/JCL/CICS 코드를 현대적인 **Java Spring Boot 마이크로서비스 + Aurora PostgreSQL** 로 자동 변환 (유지보수 인력난 해소).
   - **Replatform (Micro Focus)**: COBOL 코드를 유지한 채 AWS 관리형 Linux/x86 런타임으로 신속 이전해 MIPS 과금 절감.
2. **SAP on AWS**: 대규모 HANA 인메모리 DB(수 TB~24TB RAM)는 **EC2 High Memory (`u-6tb1`, `u7i`)** 인증 인스턴스 + **EBS `io2 Block Express`** + **AWS Backint Agent for SAP HANA** (S3 직접 백업) 조합이 표준입니다.

### 5.4 스트리밍 · 이벤트 기반 레거시 통합 (Change Data Capture 아키텍처)

레거시 모놀리스를 Strangler Fig 패턴으로 분리하는 과도기(수개월~1년) 동안, **모놀리스 DB와 신규 마이크로서비스 DB 간의 실시간 정합성**을 유지하는 표준 아키텍처입니다.

```
[레거시 Oracle / MSSQL] ──(트랜잭션 로그 읽기)──▶ [AWS DMS CDC / Debezium]
                                                        │
                                                        ▼
                                        [Amazon Kinesis / MSK (Kafka)]
                                                        │
                                    ┌───────────────────┴───────────────────┐
                                    ▼                                       ▼
                        [신규 주문 마이크로서비스]              [신규 검색 OpenSearch / 분석]
                        (ECS Fargate + DynamoDB)               (EventBridge Pipes 연동)
```

### 5.5 Domain 4 실전 마이그레이션 의사결정 Q&A 5선

| 실전 시험 시나리오 | 핵심 제약 조건 | 정답 전략 & 서비스 조합 |
| :--- | :--- | :--- |
| **1. 온프렘 Oracle 15TB DB(저장 프로시저 200개 포함)를 최소 다운타임으로 Aurora PostgreSQL로 이전** | 이기종 DB + 저장 프로시저 + 최소 다운타임 | **AWS SCT** (스키마/프로시저 변환) + **AWS DMS (Full Load + CDC)** + Load 중 FK/보조 인덱스 비활성화 |
| **2. 100Mbps 인터넷 회선만 있는 지방 연구소에서 120TB 유전체 데이터를 2주 안에 S3로 이전** | 저속 회선(100Mbps로 120TB는 ~110일 소요) + 2주 기한 | **AWS Snowball Edge (2대 병렬 주문)** 오프라인 전송 + 마지막 변경분만 DataSync 동기화 |
| **3. 온프렘 VMware 300대를 2개월 안에 데이터센터 계약 만료 전까지 코드/네트워크 변경 없이 철수** | 2개월 초단기 + IP/운영 방식 변경 불가 | **Relocate: VMware Cloud on AWS (HCX vMotion 무중단 이관)** |
| **4. 10년 된 Java 모놀리스를 한 번에 쪼개지 않고 결제·배송 기능부터 무중단으로 서버리스 전환** | 점진적 무중단 현대화 + 클라이언트 변경 X | **Strangler Fig Pattern**: API Gateway/ALB 경로 기반 라우팅 + DMS CDC 동기화 |
| **5. 온프렘 파일 서버(SMB)를 클라우드로 옮기되, 현장 직원들이 기존처럼 1ms 로컬 속도로 CAD 파일 열람 필수** | 온프렘 캐시 유지 + 클라우드 S3 백업/확장 | **Amazon S3 File Gateway (Storage Gateway)** 로컬 SSD 캐시 배치 |


---

## 6. 대규모 마이그레이션 엔지니어링 심화: MGN · DMS · DataSync · Snowball 실전 랩

### 6.1 AWS MGN (Application Migration Service) 네트워크 · 보안 · Post-Launch 자동화

대규모 데이터센터 이전(예: 500대 VM) 시 MGN은 **Staging Area Subnet** 과 **Target Production Subnet** 을 엄격히 분리해 운영합니다.

```
[온프렘 데이터센터] ──(TLS 443 / TCP 1500: DX 또는 VPN)──▶ [Staging Area Subnet]
                                                                │ (경량 Replication Server t3.small + EBS)
                                                                ▼ (EBS Snapshot 자동 생성)
                                                       [Target Production Subnet]
                                                        - Launch Template (인스턴스 타입, SG, IMDSv2)
                                                        - Post-Launch Actions (SSM Document 자동 실행!)
```

* **필수 네트워크 포트**:
  - 소스 서버 → AWS MGN API (`mgn.<region>.amazonaws.com`): **TCP 443** (제어 평면)
  - 소스 서버 → Staging Area Replication Server: **TCP 1500** (블록 복제 데이터 평면 — Direct Connect 또는 VPN Private IP 통신 가능!)
* **Post-Launch Actions (Cutover 직후 자동 실행)**:
  - Cutover로 새 EC2가 부팅되자마자 AWS Systems Manager(SSM)를 통해 **① 구식 온프레미스 백업/모니터링 에이전트 제거, ② CloudWatch Agent & CrowdStrike 설치, ③ Active Directory 도메인 조인, ④ DB 연결 문자열 치환**을 100% 무인 자동화합니다.

### 6.2 AWS DMS (Database Migration Service) 아키텍처 & CDC 성능 튜닝 심화

1. **Replication Instance 사이징 & Multi-AZ**:
   - DMS는 **단순 네트워크 패스스루가 아니라 메모리에서 변환·버퍼링**을 수행합니다. 대량 LOB 변환이나 수십 개 테이블 동시 CDC 시 CPU/Memory가 부족하면 `r6i.2xlarge` 이상 메모리 최적화 인스턴스와 **Multi-AZ** 를 사용합니다.
2. **CDC 소스 DB 필수 사전 설정**:
   - **Oracle**: `ARCHIVELOG` 모드 + `Supplemental Logging` (PK/고유 키 전체 컬럼) 활성화 (LogMiner 또는 Binary Reader 사용 — 대량 트랜잭션 시 **Binary Reader** 권장).
   - **PostgreSQL**: `wal_level = logical`, `max_replication_slots` 및 `max_wal_senders` 상향.
   - **MySQL/MariaDB**: `binlog_format = ROW`, `binlog_row_image = FULL`, 보존 기간 최소 24시간(`expire_logs_days` / `binlog_expire_logs_seconds`).
3. **S3 타겟(Data Lake) 이관 시 Parquet CDC 적재**:
   - DMS는 온프렘 Oracle/MSSQL 변경분을 직접 **S3에 Apache Parquet 포맷**으로 적재하면서 `Op` 컬럼(`I` Insert, `U` Update, `D` Delete)을 붙여주므로, 이후 **Apache Iceberg / Hudi / Glue** 로 실시간 업서트(Upsert) 파이프라인을 구축할 수 있습니다.

### 6.3 대규모 스토리지 전송 시간 계산 공식 & DataSync vs Snowball 손익분기점

시험에서 네트워크 대역폭과 데이터 용량을 주고 **"온라인 전송(DataSync) vs 오프라인 전송(Snowball Edge)"** 을 고르게 하는 계산 문제가 빈출됩니다.

```text
[전송 시간 계산 공식 (네트워크 오버헤드 약 80% 효율 반영)]
  전송 시간(초) = (데이터 용량 TB × 8 × 10^12 bits) / (회선 대역폭 bps × 0.8)

예시 1) 100 TB 데이터를 100 Mbps 회선으로 전송:
  = (100 × 8 × 10^12) / (100 × 10^6 × 0.8) = 10,000,000 초 ≈ 115일!  ──▶ Snowball Edge 필수!

예시 2) 100 TB 데이터를 10 Gbps Direct Connect 전용선으로 전송:
  = (100 × 8 × 10^12) / (10 × 10^9 × 0.8) = 100,000 초 ≈ 1.15일!   ──▶ AWS DataSync 온라인 전송 최적!
```

* **AWS DataSync 성능 튜닝**:
  - 단일 DataSync Agent는 최대 **10 Gbps** 까지 처리 가능하며, 10Gbps를 넘는 초고속 전송이 필요하면 여러 대의 DataSync Agent를 배치해 디렉토리 프리픽스별로 병렬 태스크를 실행합니다.
  - 온프렘에서 S3로 보낼 때 **S3 Storage Class (예: Intelligent-Tiering 또는 Glacier Instant)** 를 태스크에서 직접 지정해 불필요한 Standard 티어 비용을 막습니다.

### 6.4 레거시 모놀리스 현대화 심화: Strangler Fig + Event-Driven + Database Decomposition

모놀리스 애플리케이션을 마이크로서비스로 쪼갤 때 가장 어려운 부분은 **코드 분리가 아니라 공유 데이터베이스(Shared Monolithic DB) 분리**입니다.

| 단계 | 아키텍처 전환 작업 | 핵심 주의사항 (시험 함정) |
| :--- | :--- | :--- |
| **Phase 1: Edge Facade** | 모놀리스 앞단에 **API Gateway / ALB** 배치, 모든 트래픽 통과 | 클라이언트 앱 URL/SDK 변경 없음 |
| **Phase 2: Read-Only Offload** | 조회 트래픽(상품 카탈로그, 주문 내역)부터 신규 서비스(ECS+ElastiCache/DynamoDB)로 분리, **DMS CDC** 로 모놀리스 DB 변경분 단방향 동기화 | 모놀리스 DB의 읽기 부하 60~80% 즉시 경감 |
| **Phase 3: Write Cutover (Outbox)** | 신규 주문/결제 쓰기를 신규 서비스로 전환하고, 기존 레거시 리포팅을 위해 역방향 이벤트(EventBridge/SQS) 발행 | **양쪽 DB 동시 쓰기(Dual Write) 절대 금지** (분산 트랜잭션 불일치 유발!) |
| **Phase 4: Retire Monolith** | 모든 도메인이 분리되면 모놀리스 EC2/Oracle 라이선스 최종 폐기 | 막대한 상용 DB/미들웨어 라이선스 비용 100% 절감 |

### 6.5 대규모 마이그레이션 거버넌스: Migration Hub Orchestrator & Wave Automation

- **AWS Migration Hub Orchestrator**: MGN(서버 복제), DMS(DB 복제), SSM(Post-launch 스크립트), 애플리케이션 헬스체크를 **단일 워크플로우 템플릿**으로 엮어 수백 대 서버의 Wave Cutover 순서를 자동 조율합니다.
- **Cutover 실패 시 Rollback 원칙**: Cutover 직후 치명적 버그가 발견되면 AWS 신규 DB에서 발생한 쓰기 데이터를 역방향 DMS CDC로 온프렘에 재동기화하거나(사전 역방향 태스크 준비 필수!), 쓰기 Freeze 상태였다면 Route 53/Global Accelerator 가중치만 즉시 온프렘으로 원복합니다.


---

## 7. 대규모 마이그레이션 심화: 애플리케이션 · 컨테이너 · 데이터 레이크 · 거버넌스 (30,000자+ 완결)

### 7.1 AWS App2Container (A2C) 기반 Java / .NET 모놀리스 컨테이너화 5단계

레거시 VM(Windows IIS ASP.NET 또는 Linux Tomcat/JBoss Java)에서 실행 중인 앱을 소스 코드 전면 재작성 없이 ECS/EKS로 현대화할 때 **AWS App2Container** 를 사용합니다.

```bash
# 1. 소스 서버에서 실행 중인 앱 목록 탐색
app2container inventory

# 2. 특정 앱(예: java-tomcat-1234) 의존성·포트·네트워크 분석
app2container analyze --application-id java-tomcat-1234

# 3. Dockerfile + 컨테이너 이미지 + ECS TaskDefinition / EKS Deployment YAML 자동 생성
app2container containerize --application-id java-tomcat-1234

# 4. ECR 푸시 및 CodePipeline CI/CD 배포 아티팩트 생성
app2container generate app-deployment --application-id java-tomcat-1234 --deploy
```

* **시험 포인트**: App2Container는 **소스 코드가 없는 레거시 바이너리(WAR/EAR/IIS 패키지)조차** 실행 중인 VM 프로세스·파일·라이브러리를 추출해 컨테이너 이미지로 패키징해 줄 수 있습니다.

### 7.2 온프레미스 Hadoop / Spark / Hive 클러스터 → Amazon EMR / Glue 현대화 전략

| 온프레미스 빅데이터 구성 | 클라우드 이관 전략 | 핵심 설계 포인트 & 비용 절감 |
| :--- | :--- | :--- |
| **상시 운영 HDFS + Spark + Hive** | **Replatform**: **Amazon EMR on EC2 / EKS + S3 (EMRFS)** | HDFS에 데이터를 두지 말고 **S3로 이관(`AWS DataSync` / `S3DistCp`)** → 컴퓨트(EMR)와 스토리지(S3) 분리로 야간 클러스터 종료 시 비용 **70%+ 절감** |
| **임시성(Transient) 배치 Spark 잡** | **Refactor**: **EMR Serverless** 또는 **AWS Glue** | 클러스터 프로비저닝·튜닝 관리 0, 실행된 초 단위 vCPU/RAM만 과금 |
| **Hive Metastore (온프레미스 MySQL)** | **AWS Glue Data Catalog** 로 통합 | EMR, Athena, Redshift Spectrum, Glue가 단일 카탈로그 공유 |

### 7.3 하이브리드 스토리지 이관 심화: Storage Gateway 3종 정밀 비교

| Storage Gateway 유형 | 노출 프로토콜 | 백엔드 AWS 저장소 | 대표 마이그레이션 / 하이브리드 시나리오 |
| :--- | :--- | :--- | :--- |
| **Amazon S3 File Gateway** | **NFS (v3/v4.1), SMB** | **Amazon S3** (객체 1:1 매핑!) | 온프렘 앱이 로컬 NFS/SMB로 파일 저장 → 즉시 S3 객체로 변환되어 Athena/Bedrock/S3 Lifecycle 활용 가능 |
| **Amazon FSx File Gateway** | **SMB** (Active Directory 통합) | **Amazon FSx for Windows File Server** | 지사 사무실의 Windows 파일 공유에 로컬 SSD 캐시를 두어 1ms 접근 속도 제공 |
| **Volume Gateway (Cached vs Stored)** | **iSCSI 블록 볼륨** | **Amazon S3 (EBS 스냅샷 생성)** | `Cached`: 주 데이터는 S3, 핫 블록만 로컬 캐싱 / `Stored`: 전체 데이터 온프렘 유지 + 비동기 S3/EBS 스냅샷 백업 |
| **Tape Gateway (VTL)** | **iSCSI 가상 테이프(VTL)** | **S3 → Glacier Flexible / Deep Archive** | 기존 Veeam/Veritas NetBackup 테이프 백업 워크플로우를 코드 변경 없이 클라우드 아카이브로 대체 |

### 7.4 데이터베이스 이관 고급 트러블슈팅: AWS DMS 에러 & 정합성 검증

1. **DMS Task 실패: `ORA-01555: snapshot too old` (Oracle Full Load 중)**:
   - 원인: 대용량 테이블 Full Load가 몇 시간 걸리는 동안 소스 Oracle의 Undo Tablespace가 덮어써짐.
   - 해결: Oracle `UNDO_RETENTION` 상향 + DMS **Parallel Load (`MaxFullLoadSubTasks` 증가, 파티션/범위 분할 병렬 적재)** 로 Full Load 시간 단축.
2. **DMS CDC 지연(Latency) 급증 (`CDCLatencyTarget` > 수백 초)**:
   - 원인: 타겟 DB(RDS/Aurora)에 쓰기 병목(인덱스/FK 유지, 작은 인스턴스) 또는 DMS Batch Apply 비효율.
   - 해결: DMS **`BatchApplyEnabled: true`** 확인, 타겟 인스턴스 일시 상향(Scale-up), 복제 인스턴스 디스크/메모리(`r6i`) 증설.
3. **DMS Data Validation (`EnableValidation: true`)**:
   - 이관 완료 후 `aws_dms_validation_failures_v1` 제어 테이블을 조회해 행 수 불일치나 컬럼 값 오차가 난 레코드만 자동 식별·재동기화합니다.

### 7.5 마이그레이션 프로젝트 거버넌스: MRA → MRA Action Plan → Migration Factory

* **AWS Migration Acceleration Program (MAP) 3단계 프레임워크**:
  1. **Assess (평가)**: **Migration Readiness Assessment (MRA)** 로 조직의 클라우드 성숙도(비즈니스/인력/거버넌스/플랫폼/보안/운영) 6대 관점 진단 + **Migration Evaluator** TCO 산출.
  2. **Mobilize (동원)**: Landing Zone(Control Tower) 구축, **ADS** 로 앱 의존성 분석 및 Wave 계획 수립, 파일럿 앱 2~3개 실전 이관으로 런북 검증.
  3. **Migrate & Modernize (이관 및 현대화)**: **Migration Factory** 팀이 Wave 1~N을 반복 실행(MGN/DMS/DataSync)하고, 이관 후 **Compute Optimizer + Strangler Fig** 로 지속 최적화·현대화.

### 7.6 Domain 4 실전 최종 점검 체크리스트
- [ ] **시간 제약 극심(3개월 내 DC 철수)** → `Rehost (AWS MGN)` 또는 `Relocate (VMC)`
- [ ] **이기종 DB 무중단(Oracle/MSSQL → Aurora)** → `AWS SCT` (스키마/SP) + `AWS DMS (Full Load + CDC)`
- [ ] **네트워크 계산 (대역폭 vs 용량)** → 100Mbps로 수십 TB 이상 + 수 주 기한이면 무조건 `Snowball Edge`
- [ ] **레거시 모놀리스 무중단 분해** → `Strangler Fig` (API Gateway/ALB 파사드 + CDC 동기화, Dual Write 금지!)
- [ ] **로컬 파일 캐시 + 클라우드 확장** → `S3 File Gateway` (NFS/SMB → S3 객체) 또는 `FSx File Gateway`


---

## 8. 대규모 마이그레이션 종합 사례 연구 & Cutover 실패 복구 시나리오

### 8.1 사례: 금융권 온프레미스 400대 서버 + Oracle RAC 30TB + 200TB NAS 무중단 이관

* **제약 조건**:
  1. 데이터센터 임대 계약 만료까지 **5개월** 남음.
  2. Oracle RAC 30TB에는 150개의 PL/SQL 저장 프로시저가 있으며, 서비스 다운타임 허용 한도(Cutover Window)는 **주말 새벽 2시간 이내**.
  3. 본사 ↔ 서울 리전 간 전용선은 1Gbps이며, 200TB NAS 파일은 3주 내 이관 완료 필요.
* **정답 아키텍처 설계**:
  1. **평가 & Wave 설계**: **AWS ADS (Agent + Agentless)** 로 400대 서버의 네트워크 종속성 매핑 → 5개 Wave로 분할, **Migration Evaluator** 로 Windows/SQL BYOL vs License Included TCO 산출.
  2. **200TB NAS 이관**: 1Gbps 회선으로 200TB 전송 시 약 20~25일(100% 점유 시에도 아슬아슬, 다른 트래픽 마비!) → **AWS Snowball Edge (3대 병렬)** 로 초기 200TB 오프라인 적재 후, Cutover 직전 마지막 1주일 변경분만 **AWS DataSync** 로 온라인 증분 동기화.
  3. **Oracle RAC 30TB → Aurora PostgreSQL**: **AWS SCT** 로 스키마·PL/SQL 변환(호환 불가 프로시저는 사전 수동 튜닝) → 초기 Full Load는 **Snowball Edge + DMS** 또는 병렬 DMS(FK/인덱스 비활성화 후 적재) → Cutover 전까지 **DMS CDC (Binary Reader)** 로 0초 지연 유지.
  4. **400대 앱 서버**: Wave별로 **AWS MGN** 연속 블록 복제 → Test Cutover 검증 → 주말 2시간 창에 일괄 Cutover 실행 + Post-Launch SSM 스크립트로 신규 Aurora 엔드포인트 연결 및 모니터링 에이전트 설치.

### 8.2 마이그레이션 실패 유형별 즉시 롤백(Rollback) & 복구 플레이북

| 발생 장애 | 원인 분석 | 즉시 복구 / 롤백 조치 |
| :--- | :--- | :--- |
| **MGN Cutover EC2 부팅 실패 (Kernel Panic / 드라이버 누락)** | 온프렘 구형 Linux 커널 또는 커스텀 스토리지 드라이버 호환 문제 | MGN **Test/Cutover 전 Post-Launch/Pre-Launch 드라이버 검증**, 실패 시 DNS를 온프렘으로 즉시 원복하고 AMI 수정 |
| **DMS CDC 전환 후 신규 Aurora DB에서 한글/특수문자 깨짐** | 소스 Oracle(`KO16MSWIN949` / `AL32UTF8`)과 타겟 PG(`UTF8`) 캐릭터셋 매핑 누락 | DMS Endpoint Extra Connection Attributes에 캐릭터셋 명시 및 테스트 환경 검증 후 재적재 |
| **Strangler Fig 전환 중 신규 마이크로서비스 메모리 누수 장애** | 트래픽 100%를 한 번에 넘김 | API Gateway/ALB **Weighted Target Group** 가중치를 즉시 `신규 0% / 기존 모놀리스 100%`로 5초 내 롤백 |
| **Cutover 후 일부 배치 잡이 온프렘 SMB 경로(`\\nas01\share`)를 못 찾음** | 앱 코드 내 UNC 경로 하드코딩 | **FSx for Windows File Server** + **Route 53 Private DNS / DFS Namespace** 로 기존 호스트명(`nas01.corp`)을 FSx로 투명 매핑 |

### 8.3 SAP-C03 Domain 4 최종 핵심 키워드 매핑표
- **코드 변경 없는 신속 서버 이관** = `AWS MGN (Rehost)`
- **VMware 운영 환경 그대로 신속 이관** = `VMware Cloud on AWS (Relocate)`
- **이기종 DB 스키마 + 무중단 CDC** = `AWS SCT + AWS DMS`
- **저속 회선 + 수십~수백 TB + 촉박한 기한** = `AWS Snowball Edge` (+ 마지막 변경분 `DataSync`)
- **모놀리스 점진적 무중단 분해** = `Strangler Fig Pattern` (API Gateway/ALB 파사드 + CDC 동기화)
- **로컬 1ms 캐시 + 클라우드 S3 확장** = `Amazon S3 File Gateway`


---

## 9. SAP-C03 Domain 4 대규모 마이그레이션 · 현대화 심층 실전 부록 (30,000자+ 완결)

### 9.1 AWS MGN (Application Migration Service) & DMS 실전 CLI 자동화 스크립트

수백 대의 서버를 마이그레이션할 때는 콘솔 수동 클릭 대신 **AWS CLI / Python Boto3** 로 Wave별 Cutover를 스크립트화하여 휴먼 에러를 제거합니다.

```bash
# 1. MGN 복제 상태가 'HEALTHY' 이고 'READY_FOR_CUTOVER' 인 소스 서버 목록 조회
aws mgn describe-source-servers \
  --filters '{"isArchived": false}' \
  --query 'items[?lifeCycle.state==`READY_FOR_CUTOVER`].[sourceServerID, dataReplicationInfo.dataReplicationState, sourceProperties.identificationHints.hostname]' \
  --output table

# 2. Wave 1 서버 일괄 Test Cutover 실행 (프로덕션 영향 없는 격리 서브넷 검증)
aws mgn start-test \
  --source-server-ids s-0123456789abcdef0 s-0123456789abcdef1

# 3. 검증 완료 후 Final Cutover 실행 & Cutover 완료 마킹
aws mgn start-cutover \
  --source-server-ids s-0123456789abcdef0 s-0123456789abcdef1
```

### 9.2 데이터 레이크 & 분석 워크로드 마이그레이션 결정 매트릭스

| 온프레미스 소스 시스템 | 클라우드 목표 아키텍처 | 최적 이관 도구 & 주의사항 |
| :--- | :--- | :--- |
| **Teradata / Netezza / Greenplum (수백 TB DW)** | **Amazon Redshift (RA3)** | **AWS Schema Conversion Tool (SCT) Data Extractors** 로 로컬 추출 + S3 업로드(또는 Snowball) 후 Redshift `COPY` 적재 |
| **온프레미스 Apache Kafka 클러스터** | **Amazon MSK** | **MirrorMaker 2** 로 토픽·파티션·컨슈머 오프셋 무중단 실시간 미러링 |
| **온프레미스 Hadoop HDFS (500TB) + Spark** | **Amazon S3 + EMR Serverless / EMR on EKS** | DataSync/Snowball로 HDFS → S3(Parquet/Iceberg) 이전 후 Spark 코드의 `hdfs://` 경로만 `s3a://` 로 치환 |
| **온프레미스 Windows File Server + DFS-N/DFS-R** | **Amazon FSx for Windows File Server** | **AWS DataSync** 로 NTFS ACL 권한/타임스탬프까지 100% 보존하며 온라인 이관 |
| **온프레미스 NetApp ONTAP (NFS+SMB+Snapshot)** | **Amazon FSx for NetApp ONTAP** | 네이티브 **NetApp SnapMirror** 복제로 블록 레벨 증분 동기화 및 무중단 전환 |

### 9.3 Strangler Fig 현대화 시 API Gateway · EventBridge · Aurora 결합 상세 패턴

1. **트래픽 점진 전환 (Canary Routing)**:
   - API Gateway Stage Variables 또는 ALB Weighted Target Groups를 사용해 `/api/orders` 트래픽의 `5% → 25% → 50% → 100%` 를 신규 마이크로서비스(ECS Fargate / Lambda)로 이동합니다.
2. **이중 데이터 정합성 검증 (Shadow Traffic / Dark Launch)**:
   - 실제 사용자 응답은 기존 모놀리스가 반환하되, 요청을 비동기로 신규 마이크로서비스에도 복제 전송(**Traffic Mirroring** 또는 EventBridge)하여 두 시스템의 응답 결과(JSON Diff)와 지연시간을 프로덕션 트래픽으로 사전 검증한 뒤 Cutover합니다.
3. **데이터베이스 스키마 분리(Database-per-Service)**:
   - 모놀리스 Oracle의 `ORDERS`, `PAYMENTS`, `CUSTOMERS` 테이블이 외래 키(FK)로 얽혀 있을 때, 한 번에 FK를 끊지 말고 **① 앱 레벨 JOIN 제거(API 호출로 대체) → ② DMS CDC로 신규 서비스 전용 DB(DynamoDB/Aurora) 복제 → ③ 쓰기 전환 후 레거시 테이블 Read-Only/Deprecated** 순으로 안전하게 분리합니다.

### 9.4 마이그레이션 7 Rs 최종 의사결정 플로우차트

```
[온프레미스 워크로드 발견 (ADS / Migration Evaluator)]
   │
   ├── 1) 더 이상 비즈니스 가치가 없거나 미사용? ──────────────────▶ Retire (폐기, 비용 0원)
   ├── 2) 규제/하드웨어 종속으로 클라우드 이전 불가? ─────────────▶ Retain (온프렘 유지 + Outposts/DX 연동)
   ├── 3) 상용 SaaS로 대체 가능? ───────────────────────────────▶ Repurchase (Salesforce, Workday 등)
   ├── 4) VMware 운영 환경 그대로 초단기 이전? ────────────────▶ Relocate (VMware Cloud on AWS)
   ├── 5) DC 계약 만료 임박, 코드 수정 불가? ───────────────────▶ Rehost (AWS MGN 연속 블록 복제)
   ├── 6) OS/DB 관리 부담만 제거(RDS, ECS, Elastic Beanstalk)? ─▶ Replatform (Lift, Tinker & Shift)
   └── 7) 확장성·비용·민첩성 극대화(서버리스/마이크로서비스)? ────▶ Refactor (Strangler Fig + DMS CDC)
```
