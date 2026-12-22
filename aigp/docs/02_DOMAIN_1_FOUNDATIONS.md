# 🏗️ Domain 1. AI 기술 리스크 분류와 전사 거버넌스 조직 설계 (Foundations of AI Governance)

> **학습 목표**: AI 시스템이 기존 소프트웨어와 근본적으로 다른 리스크를 만드는 기술적 이유를 이해하고, 혁신 속도를 죽이지 않으면서 위험을 통제하는 전사 조직·정책·인벤토리 구조를 설계할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/01-ai-governance-architecture.svg" alt="전사 AI 거버넌스 조직 아키텍처: AI Steering Committee, 3 Lines of Defense, Risk-Tiered Triage" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1] 전사 AI 거버넌스 조직 아키텍처</strong> — 책임(Accountability)은 이사회/운영위원회에 두고, 실행은 3중 방어선과 위험 등급별 차등 심사로 민첩하게 운영합니다.</figcaption>
</figure>

---

## 1.1 왜 AI는 기존 IT 거버넌스만으로 통제할 수 없는가?

| 비교 차원 | 전통적 결정론적 SW (Deterministic) | 현대 AI / LLM / Agentic AI (Probabilistic) |
| :--- | :--- | :--- |
| **동작 방식** | 개발자가 작성한 명시적 로직 (`if/else`) | 방대한 데이터에서 학습한 통계적 가중치 기반 확률 추론 |
| **테스트 가능성** | 입력 A → 항상 출력 B (100% 재현 가능) | 동일 프롬프트에도 미세하게 다른 출력, 환각(Hallucination) 발생 |
| **배포 후 변화** | 코드를 수정하지 않으면 성능 불변 | 외부 현실 분포 변화(**Data / Concept Drift**)로 가만히 두어도 성능·공정성 열화 |
| **설명가능성** | 코드 라인 추적으로 원인 100% 규명 | 수십억 파라미터 **블랙박스(Opacity)** 로 사후 추론(SHAP/LIME) 필요 |
| **보안 공격면** | SQL Injection, XSS 등 정형 코드 취약점 | **프롬프트 인젝션**, **데이터 중독**, **과도한 에이전트 권한(Excessive Agency)** |

---

## 1.2 AI 리스크 5대 핵심 축 (AI PM 리스크 진단 프레임워크)

1. **안전성 및 신뢰성 (Safety & Reliability)**: 환각(사실과 다른 그럴듯한 생성), 의료/자율주행 오판, 분포 외 입력(Out-of-Distribution)에 대한 취약성.
2. **공정성 및 비차별 (Fairness & Non-Discrimination)**: 역사적 편향(Historical Bias), 표본 편향(Sampling Bias), 측정 편향으로 인한 특정 집단(성별·연령·인종·지역)에 대한 체계적 불이익.
3. **프라이버시 및 데이터 보호 (Privacy)**: 학습 데이터 내 개인정보(PII) 암기 및 추출(Memorization/Regurgitation), 목적 외 2차 사용, 멤버십 추론 공격.
4. **보안 및 견고성 (Security & Robustness)**: 적대적 예제(Adversarial Examples), 간접 프롬프트 인젝션, 공급망 모델 백도어, 에이전트 권한 탈취.
5. **투명성 및 설명가능성 (Transparency & Accountability)**: 사용자가 AI와 상호작용 중임을 인지할 권리, 불리한 결정에 대한 근거 설명 및 이의제기 경로 보장.

---

## 1.3 전사 AI 거버넌스 조직 모델 (3 Lines of Defense & Hub-and-Spoke)

### 1. 3중 방어선 (Three Lines of Defense — 3LoD)
* **1차 방어선 (현업 제품팀 — AI PM, 엔지니어, 데이터 과학자)**: 위험의 **1차 소유자(Risk Owner)**. 기획 단계 자가진단, 데이터 정제, 가드레일 구현, Model Card 작성.
* **2차 방어선 (통제·자문 부서 — AI CoE, 법무, 보안, DPO)**: 정책·기준 수립, 고위험 AI에 대한 독립적 영향평가(FRIA/DPIA) 심사, 심각한 결함 발견 시 **일방적 배포 보류권(Stop-Work Veto)**.
* **3차 방어선 (독립 감사 — 내부 감사팀, 외부 ISO 인증기관)**: 1·2차 방어선이 서류상뿐만 아니라 실제로 작동하는지 독립 검증 후 이사회에 직보.

### 2. 책임의 비외주화 원칙 (Non-Outsourceable Accountability)
* AWS Bedrock, Azure OpenAI, Anthropic 등 최고 수준의 클라우드/모델 벤더를 도입하더라도(**Shared Responsibility Model**), **우리 회사의 AI 서비스가 고객에게 끼친 차별·오진·개인정보 유출의 최종 법적·평판 책임(Ultimate Accountability)은 전적으로 도입 기업(Deployer)의 경영진에게 귀속**됩니다.

### 3. Shadow AI (비인가 섀도우 AI) 대응 전략
* **실패 패턴 (Red Flag)**: 사내 직원이 업무 효율을 위해 몰래 외부 무료 ChatGPT/Claude에 사내 기밀을 넣는 현상을 적발·징계와 전면 차단으로만 대응 ➔ 개인 스마트폰/모바일 핫스팟으로 더 깊게 음지화!
* **모범 정답 (Green Flag — Amnesty Funnel & Safe-Harbor Sandbox)**:
  1. **사면 통로(Amnesty Funnel)**: 직원들이 이미 만든 유용한 프롬프트와 워크플로우를 징계 없이 자진 신고받음.
  2. **안전 샌드박스 제공**: 학습 미사용(Zero-Data-Retention)과 PII 마스킹 가드레일이 적용된 공식 사내 AI 도구를 제공해 안전하게 양성화.

---

## 1.4 AI 시스템 인벤토리 (AI System Inventory / Registry)

> **"무엇이 돌아가고 있는지 모르면 거버넌스도 할 수 없다."**

전사 AI 인벤토리에 반드시 기록해야 할 핵심 메타데이터:
* 시스템명 · 비즈니스 오너(Accountable 1인) · 기술 오너
* 자체 개발(In-house) vs 서드파티 SaaS/API(Vendor) 구분 및 사용 기반 모델(Base Model) 버전
* **위험 등급(Risk Tier 1~3)** 및 적용 규제(EU AI Act High-Risk 여부, GDPR/PIPA PII 포함 여부)
* 학습/RAG 데이터 출처, 마지막 편향/레드티밍 감사 일자, Kill-Switch 담당자


---

## 5. 실전 AIGP 거버넌스 조직 설계: RACI · AI Committee · ISO 42001 AIMS 구축

### 5.1 엔터프라이즈 AI 거버넌스 위원회(AI Governance Board) RACI 매트릭스

| 거버넌스 활동 | AI Product Owner | Data Scientist / ML Eng | CISO / Security | Legal / DPO | AI Ethics / Governance Lead |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **유즈케이스 위험 등급 분류 (Triage)** | **R** | C | C | C | **A** |
| **학습 데이터 저작권·GDPR 적법성 검증** | C | R | I | **A** | C |
| **편향성(Bias)·설명가능성(XAI) 테스트** | I | **R** | I | I | **A** |
| **AI Red Teaming & 프롬프트 인젝션 방어** | I | R | **A** | I | C |
| **고위험 AI 배포 최종 승인 (Go/No-Go)** | C | I | C | C | **A / R** |

### 5.2 ISO/IEC 42001 (AIMS) PDCA 사이클 핵심 산출물
- **Plan**: AI Policy, AI Risk Assessment Methodology, Statement of Applicability (SoA — 38개 Annex A 통제 항목 적용 여부 명시).
- **Do**: 데이터 품질 관리, 제3자 AI 공급자(Vendor) 실사, AI System Impact Assessment (AIIA) 실행.
- **Check**: 내부 감사, KPI/KRI 모니터링(드리프트, 오탐률), 경영진 검토(Management Review).
- **Act**: 부적합(Nonconformity) 시정 조치 및 지속적 개선.


---

## 5. 실전 AIGP AI 공급망(Vendor) 실사 · 데이터 거버넌스 · 워터마킹 심화

### 5.1 서드파티 AI 벤더(Vendor) 조달 실사(Due Diligence) 6대 체크리스트
1. **데이터 사용 정책**: 고객 프롬프트/업로드 데이터가 벤더의 기반 모델 재학습에 사용되는지 여부(Zero-Data-Retention 계약 확인).
2. **지적재산권(IP) 면책**: AI 출력물에 대한 저작권 침해 소송 시 벤더의 배상 책임(Copyright Indemnity) 포함 여부.
3. **사전 적합성 평가(Conformity / Audit)**: SOC 2 Type II, ISO/IEC 42001 인증, 모델 카드(Model Card) 및 레드팀 테스트 결과 제공 여부.
4. **보안 및 사고 통지 SLA**: 중대 데이터 유출 또는 AI 모델 결함 발견 시 고객 통지 기한(예: 24~48시간 이내).
5. **하위 처리자(Sub-processors) 투명성**: 오픈소스/서드파티 API 재호출 구조 및 데이터 국외 이전(Cross-Border Transfer: SCCs 등) 경로 공개.
6. **해지 및 데이터 파기(Exit Strategy)**: 계약 종료 시 Fine-tuning 가중치 및 임베딩 벡터 완전 삭제 증명.
