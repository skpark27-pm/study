# 🏆 AWS 엔터프라이즈 복합 아키텍처 완전 정복 단행본 가이드 (`SAP-C03` / `SAP-C02`)

> **단일 VPC 수준(SAA)을 넘어, 수백 개 AWS 계정 거버넌스 · 글로벌 Cloud WAN · Direct Connect BGP 엔지니어링 · Multi-Region Active-Active · 대규모 7 Rs 마이그레이션까지 클라우드 아키텍처의 정점을 마스터하기 위한 단행본 교재**  
> **4대 핵심 도메인 심층 교재** · **텍스트 선택 가능 인라인 SVG 도해 6종** · **5대 실전 복합 패턴 치트시트** · **2,000문항 고난도 무중복 CBT**

---

## 1. 왜 AWS Solutions Architect – Professional 수준의 깊이가 필요한가?

대기업·유니콘·글로벌 SaaS 조직에서는 단일 계정·단일 리전 설계가 아니라 **복잡한 조직 구조와 레거시 유산 속에서 보안·가용성·비용·이관 속도를 동시에 풀어내는 엔터프라이즈 설계 능력**이 요구됩니다. AWS `SAP-C03` (2026년 11월 17일 개편)은 단순 서비스 기능 암기가 아니라 **다중 제약 조건(Multi-Constraint) 하에서의 최적 아키텍처 트레이드오프**를 묻습니다.

1. **조직 복잡성 통제 (100+ 계정)**: **AWS Control Tower**, **Organizations SCP & RCP(Resource Control Policy)**, **CfCT(Customizations for Control Tower)**, **IAM Identity Center(ABAC)**, **AWS RAM** 공유 네트워크, **CloudFormation StackSets(`SERVICE_MANAGED`)** 로 수백 개 계정을 코드로 일관 통제합니다.
2. **글로벌 하이브리드 네트워킹**: **AWS Cloud WAN**, **Transit Gateway Inter-Region Peering + Inspection VPC(Appliance Mode + GWLB)**, **Direct Connect Gateway BGP Communities (`7224:7100/7200/7300`)**, **Route 53 Resolver Inbound/Outbound** 를 자유자재로 조합합니다.
3. **초고속 글로벌 Active-Active & 대규모 7 Rs 현대화**: **Global Accelerator + Aurora Global/DSQL + DynamoDB Global Tables + S3 MRAP + Route 53 ARC**, 그리고 **MGN · DMS+SCT · DataSync · Snowball Edge · Strangler Fig** 로 대규모 온프레미스 자산을 무중단 현대화합니다.
4. **2026년 11월 최신 세대교체 반영**: 2026년 11월 16일 `SAP-C02`가 은퇴하고 **11월 17일 `SAP-C03`** 으로 전환되었으며, 본 교재는 최신 **Cloud WAN · Aurora DSQL · S3 MRAP · Organizations RCP · Network Firewall Resolved IP 검증 · Amazon Q / Bedrock 엔터프라이즈 거버넌스**까지 완벽히 반영합니다.

<figure class="textbook-figure">
  <img src="./assets/images/01_sap_curriculum_roadmap.svg" alt="AWS Solutions Architect Professional 4대 도메인 지도" />
  <figcaption><strong>[그림 1]</strong> AWS Certified Solutions Architect – Professional (SAP-C03 / SAP-C02) 4대 핵심 도메인 비중과 2026년 11월 세대교체 요약</figcaption>
</figure>

---

## 2. 4대 핵심 학습 영역 커리큘럼 지도 & 세부 출제 기준

| 영역 | 세부 출제 과제(Task Statements) 및 핵심 기술 스택 | 공식 비중 |
| :--- | :--- | :---: |
| **Domain 1. 조직 복잡성 해결** | • **1.1 네트워크 연결성 아키텍처**: Cloud WAN, TGW Inter-Region Peering, TGW Appliance Mode, GWLB(GENEVE), DX Gateway BGP Communities, Route 53 Resolver, PrivateLink(Overlapping CIDR)<br>• **1.2 멀티 계정 보안 & 거버넌스**: Control Tower, CfCT, Organizations SCP/RCP, Permission Boundaries, IAM Identity Center(SAML/SCIM/ABAC), AWS RAM, KMS Multi-Region Keys<br>• **1.3 하이브리드 감사·로깅·컴플라이언스**: Organization CloudTrail, Config Aggregator, Security Hub, GuardDuty Delegated Admin | **26%** |
| **Domain 2. 신규 솔루션 설계 (최다)** | • **2.1 배포·자동화 전략**: CloudFormation StackSets, CDK, Terraform/IaC 파이프라인, Blue/Green & Canary<br>• **2.2 비즈니스 연속성 & 초고속 DR**: Backup & Restore → Pilot Light → Warm Standby → Multi-Site Active-Active, Route 53 ARC, Global Accelerator<br>• **2.3 글로벌 데이터·보안·확장성**: Aurora Global DB(Write Forwarding), Aurora DSQL, DynamoDB Global Tables, S3 MRAP(RTC), EventBridge Pipes, Step Functions, HPC(FSx for Lustre/EFA) | **29%** |
| **Domain 3. 기존 솔루션 지속 개선** | • **3.1 운영 우수성 개선**: Systems Manager(Patch Manager, Automation, Session Manager), Config Auto-Remediation, AIOps/Observability(X-Ray, OpenTelemetry)<br>• **3.2 성능·안정성 개선**: 캐싱 계층(CloudFront/ElastiCache/DAX), Read Replica/Proxy, 비동기 디커플링<br>• **3.3 비용 최적화(FinOps)**: Compute Optimizer, Savings Plans Discount Sharing, CUR + Athena, S3 Intelligent-Tiering/Lifecycle | **25%** |
| **Domain 4. 대규모 마이그레이션·현대화** | • **4.1 포트폴리오 평가 & 7 Rs**: Migration Evaluator, Application Discovery Service, Migration Hub, 7 Rs 전략 선택<br>• **4.2 서버·스토리지·DB 이관**: AWS MGN(Rehost), VMware Cloud(Relocate), DMS + SCT(CDC), DataSync vs Storage Gateway vs Snowball Edge<br>• **4.3 아키텍처 현대화**: Strangler Fig Pattern, 모놀리스 → 컨테이너(ECS/EKS) · 서버리스(Lambda/EventBridge) 점진적 전환 | **20%** |

---

## 3. SAP-C03 실전 문제 해독 프레임워크 (4-Step Elimination Method)

`SAP-C03` 시험의 문제 지문은 보통 **5~8줄**로 길고, 4개의 보기 모두 기술적으로는 작동하는 아키텍처인 경우가 많습니다. 아래 4단계 프레임워크로 1분 내에 정답을 가려내세요.

1. **제약 조건(Constraint) 태깅**: 지문 끝 문장의 핵심 요구사항에 밑줄을 긋습니다.
   - `"가장 운영 오버헤드가 적은(least operational overhead)"` → 관리형/서버리스/AWS 네이티브(Cloud WAN, Control Tower, Aurora DSQL)
   - `"가장 비용 효율적인(most cost-effective)"` → Active-Passive / Pilot Light / Spot / Savings Plans / S3 Intelligent-Tiering
   - `"IP 대역이 겹치는(overlapping CIDR)"` → VPC Peering/TGW 즉시 탈락 → **AWS PrivateLink** 또는 NAT 게이트웨이
   - `"최소 다운타임 / RTO 1분 미만"` → DNS TTL 의존 Route 53 단독 탈락 → **Global Accelerator** / **Route 53 ARC** / **Aurora Global DB**
2. **안티패턴 즉시 소거**:
   - 여러 계정에 개별 IAM User/Access Key 생성 → 탈락 (**IAM Identity Center + STS**)
   - Control Tower 기본 SCP 콘솔 수동 편집 → 탈락 (**CfCT / Organizations API**)
   - Inspection VPC에 TGW 연결 시 Appliance Mode 미언급/비활성 → 패킷 비대칭 드롭으로 탈락
   - 정적 데이터 센터 회선 100Mbps로 200TB 이관 → 수개월 소요로 탈락 (**Snowball Edge**)
3. **연결성 방향(Directionality) 확인**:
   - 온프렘 → AWS DNS 질의: **Route 53 Inbound Endpoint**
   - AWS → 온프렘 DNS 질의: **Route 53 Outbound Endpoint + Forwarding Rule**
   - PrivateLink: 소비자(Interface Endpoint) → 제공자(NLB + Endpoint Service) **단방향** 시작
4. **서비스 조합의 완결성 검증**:
   - 예: S3 MRAP만 켜서는 리전 간 데이터가 자동 복제되지 않으므로 반드시 **S3 Cross-Region Replication (CRR) + Replication Time Control (RTC)** 이 짝을 이뤄야 합니다.

---

## 4. 3단계 단행본 마스터 학습 로드맵

```
[1단계: 엔터프라이즈 거버넌스 & 네트워킹 뼈대 확립 (Domain 1)]
  - Control Tower / Organizations SCP·RCP / RAM / Identity Center 계층 도식화
  - Cloud WAN vs TGW + GWLB Appliance Mode 패킷 흐름 및 DX BGP Communities 암기

[2단계: 글로벌 고가용성 · FinOps · 마이그레이션 패턴 체화 (Domain 2 · 3 · 4)]
  - Multi-Region Active-Active 4대 축(Global Accelerator · Aurora DSQL · DynamoDB Global · S3 MRAP)
  - 7 Rs(MGN · DMS+SCT · DataSync · Strangler Fig) 및 FinOps(CUR · Discount Sharing) 실전 Lab 숙지

[3단계: 2,000문항 고난도 무중복 CBT + 오답노트 정밀 타격]
  - [학습 모드] 도메인별 집중 공략(각 400~580문항) → 개념 구멍 제거
  - [실전 모드] 75문항 · 180분 타이머 실전 모의고사 → 750/1,000점(75%+) 안정권 달성
```

---

## 5. (선택 목표) AWS Certified Solutions Architect – Professional (`SAP-C03` / `SAP-C02`) 공식 자격증 안내

| 항목 | 공식 기준 (AWS Training & Certification) |
| :--- | :--- |
| **시험 코드 / 등급** | **`SAP-C03`** (2026.11.17 전환 · 구 `SAP-C02` 2026.11.16 은퇴) — **Professional** (최상위 클라우드 아키텍트 인증) |
| **문항 수 & 시간** | 총 **75문항** (채점 **65문항** + 비채점 **10문항**) · **180분 (3시간)** *(ESL 비영어권 +30분 사전 신청 시 210분)* |
| **합격 기준 / 응시료** | **750 / 1,000점** (Scaled Score 100~1,000) · **\$300 USD** (부가세 별도) · 유효기간 **3년** |
| **공식 안내 링크** | [AWS SAP 공식 페이지](https://aws.amazon.com/certification/certified-solutions-architect-professional/) · [공식 시험 가이드 PDF](https://d1.awsstatic.com/training-and-certification/docs-sa-pro/AWS-Certified-Solutions-Architect-Professional_Exam-Guide.pdf) · [재인증 정책](https://aws.amazon.com/certification/recertification/) |
