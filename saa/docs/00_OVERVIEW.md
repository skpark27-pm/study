# ☁️ 클라우드 아키텍처 심층 학습 가이드 개요 (AWS SAA-C03 커리큘럼 로드맵)

> **단순 자격증 암기를 넘어, AI PM과 아키텍트가 엔지니어와 시스템 설계 · 제로트러스트 보안 · 고가용성(DR) · FinOps 비용 최적화를 동등한 깊이로 논의하기 위한 단행본 수준 커리큘럼 개요**  
> **4대 핵심 설계 도메인 심층 교재** · **아키텍처 SVG 삽화 8종** · **실전 IAM/VPC/CLI/FinOps 랩** · **200문항 시나리오 CBT** · **하단 AWS SAA-C03 자격증 연계**

---

## 1. 왜 클라우드 아키텍처를 깊이 공부해야 하는가?

생성형 AI 프로덕트(Agentic RAG, 멀티모달 서빙, 실시간 데이터 파이프라인)와 글로벌 SaaS를 성공적으로 출시·운영하려면 **"기능 기획"만으로는 부족합니다.**

1. **엔지니어와의 아키텍처 공통 언어 확보**: VPC 서브넷 격리, Multi-AZ vs Multi-Region, SQS/EventBridge 디커플링, S3 스토리지 티어링, Amazon Bedrock & Valkey 캐시 구조를 원리부터 이해하면 **설계 리뷰·장애 포스트모템·보안 감사 회의에서 핵심 질문을 던지고 트레이드오프를 주도**할 수 있습니다.
2. **AI 프로덕트의 Unit Economics(단가) 통제**: AI 서비스는 GPU/토큰 비용뿐 아니라 **NAT Gateway 데이터 처리비(\$0.045/GB), Cross-AZ 전송비(\$0.02/GB), 잘못된 스토리지 클래스·온디맨드 방치**에서 수익성이 무너집니다. FinOps 원리를 체화하면 아키텍처 변경만으로 월 인프라 비용을 40~70% 절감할 수 있습니다.
3. **단행본 교재형 구성 & PDF 합본 출력**: 상단 4개 설계 도메인 교재와 대백과 용어사전은 한 권의 클라우드 아키텍처 단행본으로 구성되어 있습니다. 우측 상단 **`🖨️ 전체 교재 PDF`** 버튼으로 언제든 A4 교재 PDF로 저장해 오프라인 학습할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/01_aws_well_architected_pillars.svg" alt="AWS Well-Architected 6대 원칙과 SAA-C03 4대 설계 도메인 지도" />
  <figcaption><strong>[그림 1]</strong> AWS Well-Architected Framework 6대 기둥(운영·보안·안정성·성능·비용·지속가능성)과 SAA-C03 4대 아키텍처 설계 도메인 매핑</figcaption>
</figure>

---

## 2. AWS Well-Architected Framework 6대 기둥 (클라우드 설계의 보편 원칙)

모든 클라우드 아키텍처 의사결정은 [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)의 6대 기둥 위에서 균형을 맞춥니다.

| 기둥 (Pillar) | 핵심 질문 | 실무 핵심 설계 원칙 |
| :--- | :--- | :--- |
| **1. 운영 우수성** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/design-principles.html)) | 시스템을 코드로 안전하게 운영·관측하고 있는가? | Operations as Code(IaC), 소규모 가역적 배포, 실패 예측(Game Day), 관리형 서비스 우선 |
| **2. 보안** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/design-principles.html)) | 데이터와 계정을 모든 계층에서 보호하는가? | 강력한 ID 기반(IAM Identity Center), 심층 방어, 전구간 암호화(KMS/TLS), 사람과 데이터 분리 |
| **3. 안정성** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/design-principles.html)) | AZ/리전 장애 시 목표 RTO·RPO 내에 자동 복구되는가? | 자동 장애 복구, 수평 확장(Horizontal Scaling), 용량 추측 중단, 정기 DR 훈련 |
| **4. 성능 효율성** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/design-principles.html)) | 워크로드 특성에 맞는 최적의 컴퓨트·스토리지·DB인가? | 서버리스 우선, 글로벌 엣지 배포, 기계적 공감(Mechanical Sympathy), 빠른 실험 |
| **5. 비용 최적화** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/design-principles.html)) | 최소 비용으로 최대 비즈니스 가치를 창출하는가? | Cloud Financial Management(FinOps), 소비 기반 모델, 태그 기반 비용 귀속, 비차별적 중노동 제거 |
| **6. 지속 가능성** ([Docs](https://docs.aws.amazon.com/wellarchitected/latest/sustainability-pillar/design-principles.html)) | 에너지 효율과 탄소 발자국을 최소화하는가? | Graviton4 고효율 실리콘 채택, 유휴 리소스 자동 종료, 관리형·서버리스 극대화 |

---

## 3. 4대 핵심 학습 영역 커리큘럼 지도 (Master Curriculum Map)

| 영역 | 핵심 학습 주제 | 실무·AI PM 의사결정 포인트 | 공식 비중 |
| :--- | :--- | :--- | :---: |
| **Domain 1. 보안 아키텍처** | IAM Identity Center, STS, Organizations SCP, Permission Boundary, 3-Tier VPC, CloudFront OAC, WAF/Shield, KMS 봉투 암호화, Secrets Manager, GuardDuty/Macie/Security Hub | 멀티테넌트 AI 데이터 격리, 장기 키 제거, Bastion 없는 SSM 접속, 규제 감사 대응 | **30%** |
| **Domain 2. 복원력 & DR** | Multi-AZ vs Multi-Region, 4대 DR 전략(Backup/Pilot Light/Warm Standby/Active-Active), RDS Multi-AZ vs Read Replica vs Aurora Global/DSQL, SQS/SNS/EventBridge/Step Functions | SLA 99.99% 달성을 위한 RTO/RPO 예산 협상, 연쇄 장애 방지 디커플링 | **26%** |
| **Domain 3. 고성능 & AI 인프라** | EC2/ECS Fargate/EKS/Lambda(SnapStart), ALB/NLB/GWLB, S3 8대 클래스(Express One Zone), EBS `gp3`/`io2 Block Express`, EFS vs FSx Lustre, DynamoDB/Valkey, Amazon Bedrock & SageMaker Unified Studio | LLM TTFT 단축, 시맨틱 캐싱(Valkey), AI 학습용 FSx Lustre vs S3 선택 | **24%** |
| **Domain 4. 비용 최적화 & FinOps** | Savings Plans(Compute vs Instance), Spot 90% 절감, Graviton4, NAT Gateway \$0.045/GB 함정 → 무료 Gateway Endpoint, Cross-AZ 전송비, CloudFront Egress, Cost Explorer/Budgets/Compute Optimizer/CUR, Bedrock On-Demand vs Provisioned | AI 추론·데이터 전송 단가 통제, 월간 인프라 청구서 누수 차단 | **20%** |

---

## 4. 실무 중심 4주 집중 학습 로드맵

| 주차 | 학습 목표 | 추천 학습 동선 |
| :---: | :--- | :--- |
| **1주차** | **제로트러스트 보안 & VPC 네트워킹 체화** | `🔤 대백과 용어사전` 1~2장 + `🛡️ 1. 보안 아키텍처` 정독 + 그림 2·3 완벽 이해 → Domain 1 CBT 50문항 |
| **2주차** | **고가용성(HA) · 재해복구(DR) & 이벤트 디커플링** | `🔄 2. 복원력 & DR` 정독 + 그림 4·5(RTO/RPO · SNS+SQS Fan-out) → Domain 2 CBT 50문항 |
| **3주차** | **고성능 컴퓨트·스토리지·DB & 생성형 AI 인프라** | `⚡ 3. 고성능 & AI` 정독 + 그림 6·7(Bedrock RAG · S3/EBS/FSx) → Domain 3 CBT 50문항 |
| **4주차** | **클라우드 FinOps 비용 함정 정복 & 실전 모의고사** | `💰 4. 비용 & FinOps` 정독 + 그림 8 → **실전 65문항 모의고사(130분)** 3회 이상 80%+ 달성 |

---

## 5. (선택 목표) AWS Certified Solutions Architect – Associate (SAA-C03) 공식 자격증 안내

본 교재의 4대 영역을 실무 관점으로 깊이 학습한 뒤, 지식을 공신력 있게 검증하고 싶다면 **AWS SAA-C03** 자격증 취득으로 자연스럽게 이어갈 수 있습니다.

| 항목 | 공식 기준 (AWS Training & Certification) |
| :--- | :--- |
| **시험 코드 / 명칭** | **SAA-C03** — AWS Certified Solutions Architect – Associate |
| **문항 수 & 유형** | 총 **65문항** (채점 **50문항** + 비채점 사전평가 **15문항**) · 객관식 단일/복수 선택 |
| **시험 시간** | **130분** (비영어권 응시자는 시험 예약 전 ESL +30분 연장 신청 가능 → 총 160분) |
| **합격 기준** | **720 / 1,000점** (Scaled Score 100~1,000) |
| **응시료 / 유효기간** | **\$150 USD** (부가세 별도) · 자격 유효기간 **3년** |
| **공식 안내 링크** | [AWS SAA-C03 공식 페이지](https://aws.amazon.com/certification/certified-solutions-architect-associate/) · [공식 시험 가이드 PDF](https://d1.awsstatic.com/training-and-certification/docs-sa-assoc/AWS-Certified-Solutions-Architect-Associate_Exam-Guide.pdf) · [시험 등록 포털](https://www.aws.training/Certification) |

> **💡 실전 시험 핵심 팁**: SAA-C03 문제는 대부분 **"가장 운영 오버헤드가 적은(least operational overhead)"** 또는 **"가장 비용 효율적인(most cost-effective)"** 요구조건이 문장 끝에 숨어 있습니다. 본 포털의 **200문항 시나리오 CBT**는 바로 이 제약 조건 판별 훈련에 특화되어 있습니다.
