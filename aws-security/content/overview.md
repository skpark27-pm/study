# AWS Certified Security – Specialty (`SCS-C03`) 종합 학습 가이드

> **2025년 12월 2일 정식 개편된 최신 `SCS-C03`** (IAM 20% 최다 비중, **신규 Domain 6 & RCP 추가**) 공식 출제 기준을 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![AWS SCS-C03 IAM & Org Guardrails](images/01_aws_sec_iam_gov.svg)

---

## 1. 시험 개요 및 `SCS-C02` → `SCS-C03` 핵심 변화

AWS Certified Security – Specialty(`SCS-C03`)는 클라우드 아키텍처 전반의 위협 탐지, 자동화된 사고 대응, 제로 트러스트 기반 자격 증명·거버넌스, 네트워크 방어, 암호화 및 데이터 보호 역량을 검증하는 최상위 보안 전문가 자격증입니다.

| 항목 | 세부 내용 |
| :--- | :--- |
| **현행 시험 코드** | **`SCS-C03`** (2025년 12월 2일 정식 출시 · 구 `SCS-C02` 은퇴) |
| **문항 / 시간** | 총 65문항 (채점 대상 50문항 + 미채점 15문항) · **170분** |
| **합격 기준** | **750 / 1,000점** (Scaled Score 기준, 약 75% 이상) |
| **응시 유형** | 객관식 단일 선택(Multiple Choice) 및 복수 선택(Multiple Response) |
| **핵심 개편 포인트** | ① **IAM 비중 20%로 1위 격상**<br>② **사고 대응(Incident Response) 14% 독립 도메인화**<br>③ **Domain 6(보안 기반 및 거버넌스 14%) 신설** — **RCP(Resource Control Policies)**, AI Opt-Out 정책 추가 |

---

## 2. 공식 6대 도메인 ↔ 4대 학습 모듈 매핑

본 포털은 공식 `SCS-C03` 시험 가이드의 6개 도메인을 실전 아키텍처 흐름에 맞춰 **4개의 핵심 학습 모듈(D1~D4)**로 재구성했습니다.

| 학습 모듈 | 공식 `SCS-C03` 도메인 | 시험 비중 | 핵심 출제 서비스 및 토픽 |
| :--- | :--- | :---: | :--- |
| **D1: 위협 탐지 & 사고 대응** | **Domain 1**: Detection (16%)<br>**Domain 2**: Incident Response (14%) | **30%** | GuardDuty(Runtime/RDS/S3), Security Hub CSPM, Detective, Inspector, Macie, CloudTrail Lake, EventBridge + SSM/Lambda 자동 격리 및 포렌식 |
| **D2: IAM & 거버넌스** | **Domain 4**: IAM (20%)<br>**Domain 6**: Governance (14%) | **34%** | 정책 평가 순서, **SCP vs RCP vs Permission Boundary**, Cross-Account, Confused Deputy, Access Analyzer(Unused Access), Control Tower, Config |
| **D3: 인프라 · 네트워크 보안** | **Domain 3**: Infrastructure Security (18%) | **18%** | Network Firewall(Suricata/TLS), WAF, Shield Advanced, Firewall Manager, **VPC Endpoint Policy**, VPC Lattice vs PrivateLink, IMDSv2, SSM |
| **D4: 데이터 보호 · KMS · PKI** | **Domain 5**: Data Protection (18%) | **18%** | KMS Key Policy/Grants/MRK/XKS, CloudHSM, S3 Bucket Keys, **S3 Object Lock(Governance vs Compliance)**, Secrets Manager vs SSM, ACM Private CA |

---

## 3. 2025/2026 `SCS-C03` 필수 최신 업데이트 6선

구버전(`SCS-C02`) 학습 자료만으로는 절대 맞힐 수 없는 최신 출제 포인트를 반드시 숙지해야 합니다.

1. **AWS Organizations RCP (Resource Control Policies)**
   - 기존 SCP는 조직 내부 계정의 **IAM 주체(Principal)**에만 적용되어 외부 계정의 악의적 요청이나 익명 접근을 리소스 단에서 일괄 통제할 수 없었습니다.
   - **RCP**는 S3, KMS, STS, SQS, Secrets Manager 등 지원 리소스에 대해 조직 전체 차원의 **리소스 기반 최대 권한 경계**를 강제하며, `aws:PrincipalOrgID` 조건으로 외부 주체의 접근을 원천 차단합니다.
2. **AWS Security Hub CSPM & 자동화 규칙(Automation Rules)**
   - Security Hub가 중앙 CSPM(Cloud Security Posture Management) 허브로서 ASFF(AWS Security Finding Format) 표준을 통해 GuardDuty·Inspector·Macie·Config 결과를 통합합니다.
   - Lambda를 직접 작성하지 않고도 **Automation Rules**를 통해 특정 심각도/리소스 태그에 따라 Finding 상태를 자동 업데이트하거나 억제(Suppress)할 수 있습니다.
3. **Amazon GuardDuty 확장 런타임 및 데이터 위협 탐지**
   - 단순 CloudTrail/VPC Flow/DNS 분석을 넘어 **EKS/ECS/EC2 Runtime Monitoring**(eBPF 기반 컨테이너/호스트 프로세스 감시), **RDS Protection**(로그인 이상 징후), **S3 Protection**, **Lambda Protection**, **Malware Protection for S3**(업로드 시점 악성코드 스캔)가 출제됩니다.
4. **IAM Access Analyzer — Unused Access & 정책 생성**
   - 기존 외부 접근(External Access) 분석 외에, 조직 전체의 **미사용 액세스(Unused Access)**(장기 미사용 역할, 미사용 액세스 키, 과도한 권한)를 자동 탐지하고 CloudTrail 로그 기반으로 최소 권한 정책을 자동 생성하는 기능이 중요해졌습니다.
5. **AWS KMS External Key Store (XKS) & Multi-Region Keys (MRK)**
   - 규제 요건상 키 물질(Key Material)을 AWS 클라우드 외부(온프레미스 HSM)에 보관해야 할 때 사용하는 **XKS**와, 리전 간 동일한 Key ID(`mrk-*`) 및 키 물질을 공유하여 재암호화 없이 복호화하는 **Multi-Region Keys**의 차이를 묻는 문제가 빈출합니다.
6. **AWS Network Firewall & VPC Lattice**
   - Gateway Load Balancer(GWLB) 기반의 L3~L7 상태 저장 방화벽(Suricata 규칙, TLS 검사, 도메인 필터링)인 **Network Firewall**과, 복잡한 VPC 피어링 없이 L7 서비스 간 IAM 인증 메시를 구현하는 **VPC Lattice**가 핵심입니다.

---

## 4. 3단계 고득점 학습 로드맵

1. **1단계 — 코어 아키텍처 및 정책 평가 마스터 (1~2주)**
   - 시험 비중 34%를 차지하는 **D2(IAM & 거버넌스)**를 최우선으로 정복합니다.
   - 특히 **동일 계정(Same-Account) vs 교차 계정(Cross-Account)** 정책 평가 흐름과 **SCP vs RCP vs Permission Boundary**의 교집합 원리를 손으로 그릴 수 있어야 합니다.
2. **2단계 — 탐지·대응 파이프라인 및 암호화/네트워크 심화 (2~3주)**
   - **D1(탐지/사고 대응)**에서 GuardDuty → Security Hub → EventBridge → Lambda/SSM Automation으로 이어지는 이벤트 기반 자동 격리 패턴을 익힙니다.
   - **D3(네트워크)**의 데이터 유출 방지(VPC Endpoint Policy + `aws:ResourceOrgID`)와 **D4(데이터 보호)**의 KMS Key Policy/Grants/Object Lock 세부 옵션을 비교표 중심으로 정리합니다.
3. **3단계 — 2,000문항 CBT 실전 시뮬레이션 및 오답 정복 (1~2주)**
   - 우측 상단 **CBT 모의고사** 탭에서 도메인별 취약 파트를 집중 공략하고, **용어사전**의 `시험 / 실무 함정` 포인트를 반복 복습하여 170분 실전 감각을 완성합니다.

---

## 5. 공식 AWS 권장 학습 리소스

- **AWS Security Reference Architecture (AWS SRA)**: 멀티 계정 환경에서 Security Tooling, Log Archive, Shared Services 계정에 GuardDuty·Security Hub·Network Firewall을 배치하는 공식 청사진
- **AWS Well-Architected Framework — Security Pillar**: 자격 증명, 탐지, 인프라 보호, 데이터 보호, 사고 대응 모범 사례
- **AWS Skill Builder (`SCS-C03` Exam Prep)**: 공식 모의고사 및 도메인별 핸즈온 랩
- **AWS IAM User Guide — Policy Evaluation Logic**: 정책 평가 순서 및 조건 키(`aws:PrincipalOrgID`, `aws:SourceArn`, `aws:RequestedRegion`) 레퍼런스
