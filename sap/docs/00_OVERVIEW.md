# 🏆 AWS 엔터프라이즈 복합 아키텍처 심층 학습 가이드 개요 (AWS SAP-C03 / SAP-C02)

> **단일 VPC 수준(SAA)을 넘어, 수백 개 AWS 계정 거버넌스 · 글로벌 Cloud WAN · Direct Connect BGP 엔지니어링 · Multi-Region Active-Active · 대규모 7 Rs 마이그레이션까지 클라우드 아키텍처의 정점을 마스터하기 위한 단행본 교재 개요**  
> **4대 핵심 도메인 심층 교재** · **텍스트 선택 가능 인라인 SVG 도해 6종** · **5대 실전 복합 패턴 치트시트** · **100문항 고난도 시나리오 CBT** · **하단 AWS SAP-C03 / SAP-C02 공식 자격증 안내**

---

## 1. 왜 AWS Solutions Architect – Professional 수준의 깊이가 필요한가?

대기업·유니콘·글로벌 SaaS 조직에서는 단일 계정·단일 리전 설계가 아니라 **복잡한 조직 구조와 레거시 유산 속에서 보안·가용성·비용·이관 속도를 동시에 풀어내는 엔터프라이즈 설계 능력**이 요구됩니다.

1. **조직 복잡성 통제 (100+ 계정)**: **AWS Control Tower**, **Organizations SCP(CfCT)**, **AWS RAM** 공유 네트워크, **CloudFormation StackSets(`SERVICE_MANAGED`)**로 수백 개 계정을 코드로 일관 통제합니다.
2. **글로벌 하이브리드 네트워킹**: **AWS Cloud WAN**, **Transit Gateway Inter-Region Peering + Inspection VPC(Appliance Mode)**, **Direct Connect Gateway BGP Communities (`7224:7100/7200/7300`)**, **Route 53 Resolver Inbound/Outbound**를 자유자재로 조합합니다.
3. **초고속 글로벌 Active-Active & 대규모 7 Rs 현대화**: **Global Accelerator + Aurora Global/DSQL + DynamoDB Global Tables + S3 MRAP**, 그리고 **MGN · DMS+SCT · DataSync · Strangler Fig**로 대규모 온프레미스 자산을 무중단 현대화합니다.
4. **2026년 11월 최신 세대교체 반영**: 2026년 11월 16일 `SAP-C02`가 은퇴하고 **11월 17일 `SAP-C03`**으로 전환되었으며, 본 교재는 최신 Cloud WAN · Aurora DSQL · S3 MRAP · Network Firewall Resolved IP 검증까지 완벽히 반영합니다.

<figure class="textbook-figure">
  <img src="./assets/images/01_sap_curriculum_roadmap.svg" alt="AWS Solutions Architect Professional 4대 도메인 지도" />
  <figcaption><strong>[그림 1]</strong> AWS Certified Solutions Architect – Professional (SAP-C03 / SAP-C02) 4대 핵심 도메인 비중과 2026년 11월 세대교체 요약</figcaption>
</figure>

---

## 2. 4대 핵심 학습 영역 커리큘럼 지도

| 영역 | 핵심 학습 주제 | 공식 비중 |
| :--- | :--- | :---: |
| **Domain 1. 조직 복잡성 해결** | Control Tower · Organizations SCP(CfCT) · AWS RAM · Cloud WAN · TGW Inter-Region & Appliance Mode · DX Gateway BGP Communities · Route 53 Resolver · Network Firewall Inspection VPC | **26%** |
| **Domain 2. 신규 솔루션 설계 (최다)** | Multi-Region Active-Active(Global Accelerator · Aurora Global/DSQL · DynamoDB Global Tables · S3 MRAP · Route 53 ARC · KMS Multi-Region Keys), 복합 디커플링 & HPC | **29%** |
| **Domain 3. 기존 솔루션 지속 개선** | CloudFormation StackSets(`SERVICE_MANAGED`), Systems Manager(Patch Manager/Automation), Service Catalog, Savings Plans Discount Sharing, Compute Optimizer, Well-Architected 지속 개선 | **25%** |
| **Domain 4. 대규모 마이그레이션·현대화** | 7 Rs 전략(Rehost/Relocate/Replatform/Refactor/Repurchase/Retire/Retain), Migration Hub, AWS MGN, DMS+SCT, DataSync, Snowball Edge, **Strangler Fig** 점진적 현대화 | **20%** |

---

## 3. (선택 목표) AWS Certified Solutions Architect – Professional (`SAP-C03` / `SAP-C02`) 공식 자격증 안내

| 항목 | 공식 기준 (AWS Training & Certification) |
| :--- | :--- |
| **시험 코드 / 등급** | **`SAP-C03`** (2026.11.17 전환 · 구 `SAP-C02` 2026.11.16 은퇴) — **Professional** (최상위 클라우드 아키텍트 인증) |
| **문항 수 & 시간** | 총 **75문항** (채점 **65문항** + 비채점 **10문항**) · **180분 (3시간)** *(ESL +30분 사전 신청 가능 → 210분)* |
| **합격 기준 / 응시료** | **750 / 1,000점** · **\$300 USD** (부가세 별도) · 유효기간 **3년** |
| **공식 안내 링크** | [AWS SAP 공식 페이지](https://aws.amazon.com/certification/certified-solutions-architect-professional/) · [공식 시험 가이드 PDF](https://d1.awsstatic.com/training-and-certification/docs-sa-pro/AWS-Certified-Solutions-Architect-Professional_Exam-Guide.pdf) · [재인증 정책](https://aws.amazon.com/certification/recertification/) |
