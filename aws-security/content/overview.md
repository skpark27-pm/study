# AWS Certified Security – Specialty (`SCS-C03`) 종합 학습 가이드

> **2025년 12월 2일 정식 개편된 최신 `SCS-C03`** (IAM 20% 최다 비중, **신규 Domain 6 & RCP 추가**) 공식 출제 기준을 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![AWS SCS-C03 IAM & Org Guardrails](images/01_aws_sec_iam_gov.svg)

## 1. 시험 개요 및 `SCS-C02` → `SCS-C03` 핵심 변화

| 항목 | 세부 내용 |
| :--- | :--- |
| **현행 시험 코드** | **`SCS-C03`** (2025.12.02 출시 · 구 `SCS-C02` 은퇴) |
| **문항 / 시간 / 합격** | 65문항 · 170분 · **750 / 1,000점 (75%)** |
| **SCS-C03 핵심 신설** | **IAM 20% 1위 격상**, **사고 대응(IR) 독립 도메인화(14%)**, **Domain 6(거버넌스 14%) 신설 — Resource Control Policies(RCPs)**, AI Opt-Out 정책 |

## 2. 4대 통합 학습 로드맵

1. **D1: 위협 탐지 & 자동화 사고 대응 (30%)** — GuardDuty·Security Hub·Detective·Inspector·Macie, CloudTrail Lake, EventBridge+EC2 포렌식
2. **D2: IAM 정책 평가 · SCP/RCP · 거버넌스 (34%)** — **RCP vs SCP vs Permission Boundary**, Cross-Account 평가, Confused Deputy, Cognito
3. **D3: 인프라 · 네트워크 · 엣지 보안 (18%)** — Network Firewall·WAF·Shield Advanced, VPC Endpoint Policy, VPC Lattice vs PrivateLink, SG vs NACL
4. **D4: 데이터 보호 · KMS · 시크릿 · PKI (18%)** — KMS Key Policy/Grants/CloudHSM, S3 Bucket Keys/Object Lock, Secrets Manager vs SSM, ACM
