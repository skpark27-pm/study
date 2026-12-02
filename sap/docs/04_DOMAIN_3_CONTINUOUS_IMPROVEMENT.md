# ⚙️ Domain 3: 기존 솔루션 지속 개선 — 멀티 계정 운영 자동화 & FinOps (25%)

> **수백 개 계정을 수동으로 패치하고 예산을 쫓아가는 순간 운영은 무너진다 — StackSets, SSM, 그리고 전사 Savings Plans 거버넌스**  
> 공식 참조: [CloudFormation StackSets](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/what-is-cfnstacksets.html) · [SSM Patch Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager.html) · [Consolidated Billing Discount Sharing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/consolidatedbilling-other.html)

---

## 1. 멀티 계정 운영 자동화 & 엔터프라이즈 FinOps

<figure class="textbook-figure">
  <img src="./assets/images/05_sap_ops_finops_automation.svg" alt="멀티 계정 운영 자동화 및 엔터프라이즈 FinOps 지속 개선" />
  <figcaption><strong>[그림 5]</strong> CloudFormation StackSets(SERVICE_MANAGED) · Systems Manager(Patch/Automation) · Savings Plans Discount Sharing · Compute Optimizer 통합 구조</figcaption>
</figure>

### 1.1 대규모 멀티 계정 운영 자동화 3대 기둥
1. **CloudFormation StackSets (`SERVICE_MANAGED` 권한 모드)**: AWS Organizations OU를 대상으로 지정하면 수백 개 계정·리전에 보안/로깅/IAM 스택을 한 번에 배포하고, **Auto-Deployment**로 미래에 OU에 편입되는 신규 계정에도 자동 배포됩니다.
2. **AWS Systems Manager (Patch Manager + Automation + Inventory)**:
   - **Patch Manager**: EC2 및 온프레미스 하이브리드 서버에 Patch Baseline과 Maintenance Window로 무중단 OS 패치 자동화.
   - **Automation Runbooks**: AWS Config 규칙 위반 또는 GuardDuty/EventBridge 경보 발생 시 사전 승인된 런북으로 5초 내 자동 복구.
3. **AWS Service Catalog + EC2 Image Builder**: 개발팀에 관리자 권한 대신 보안·태그·암호화가 사전 검증된 표준 인프라 제품(Service Catalog)과 최신 패치 Golden AMI(Image Builder)만 셀프서비스로 제공합니다.

### 1.2 SAP급 FinOps 지속 개선 3단계 공식
1. **1단계 — 전사 적정 크기화(Right-Sizing)**: 약정을 사기 전에 반드시 조직 전체 **AWS Compute Optimizer** 권고를 반영해 과다 프로비저닝을 제거하고 **Graviton4**로 전환합니다.
2. **2단계 — Savings Plans & Discount Sharing 통제**: Management Account에서 Compute / EC2 Instance / SageMaker / Database Savings Plans의 **Discount Sharing**(전사 공유 vs 특정 BU 그룹 공유 vs 특정 계정 제외)을 재무 정책에 맞춰 정밀 통제합니다.
3. **3단계 — CUR + Anomaly Detection**: 조직 단위 CUR(Data Exports)을 S3+Athena+QuickSight로 분석하고, **AWS Cost Anomaly Detection**으로 비정상 일일 지출 급증을 조기 차단합니다.
