# Domain 1 & 2: 위협 탐지 및 자동화 사고 대응 (30%)

| AWS 서비스 | 핵심 역할 | 주요 입력 / 대상 |
| :--- | :--- | :--- |
| **Amazon GuardDuty** | ML 기반 실시간 **위협 탐지** | CloudTrail, VPC Flow, DNS, S3, EKS, RDS, Lambda |
| **AWS Security Hub** | 중앙 **CSPM 통합** (ASFF · CIS/FSBP) | GuardDuty, Inspector, Macie, Config 경보 집계 |
| **Amazon Detective** | 경보의 **근본 원인(RCA) 그래프 조사** | GuardDuty·Security Hub Finding 시각화 |
| **Amazon Inspector** | 지속적 **취약점(CVE) 스캐닝** | EC2, ECR 컨테이너 이미지, Lambda 함수 |
| **Amazon Macie** | ML 기반 **민감정보(PII) 자동 식별** | Amazon S3 버킷 객체 |
