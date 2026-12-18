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
