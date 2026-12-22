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


---

## 6. 전사 AI 거버넌스 정책 & Intake Risk Triage 실전 템플릿

거버넌스가 서류 캐비닛에 잠들지 않으려면, 제품 팀이 새로운 AI 기능을 기획할 때 JIRA/ServiceNow 등에서 즉시 작성·자동 분류되는 **AI Use-Case Intake & Risk Triage 스키마** 와 **AUP(허용 사용 정책)** 가 코드/폼 수준으로 표준화되어 있어야 합니다.

### 6.1 AI Use-Case Intake & Risk-Tiered Triage 정책 스키마 (YAML)

```yaml
ai_system_intake:
  system_id: "AI-SYS-2026-042"
  name: "Enterprise Credit Pre-Screening Assistant"
  accountable_owner: "vp-retail-lending@corp.example" # RACI상 반드시 단 1명!
  technical_owner: "ml-platform-lead@corp.example"
  deployment_type: "In-House RAG + Tabular XGBoost Hybrid"
  base_models:
    - "amazon.nova-pro-v1:0 (Bedrock, Zero-Retention)"
    - "custom-credit-xgb-v3 (SageMaker)"
  regulatory_flags:
    eu_ai_act_tier: "HIGH_RISK (Annex III - Creditworthiness)"
    gdpr_art22_automated_decision: true
    korea_ai_basic_act_high_impact: true
    processes_pii: true
  mandatory_gates_required:
    - "Gate 1: Risk Triage Approved by AI Governance Lead"
    - "Gate 2: DPIA + Data Lineage & ZDR Contract Verified"
    - "Gate 3: Equal Opportunity (DI >= 0.85) + Local SHAP + Red Teaming ASR=0%"
    - "Gate 4: FRIA Completed + HITL Override UI + Kill-Switch Tested"
    - "Gate 5: Drift Monitor + Serious Incident Playbook (2d/10d/15d)"
  risk_tier: "TIER_3_DEEP_REVIEW" # TIER_1(Fast-Track), TIER_2(Standard), TIER_3(Deep Committee)
```

### 6.2 임직원 AI 허용 사용 정책 (Acceptable Use Policy — AUP) 5대 필수 조항

1. **비인가 도구 금지 & Safe-Harbor 사용 의무**: 회사 공식 승인 샌드박스(ZDR·PII 가드레일 적용) 외 무료 소비자형 AI 서비스에 소스코드, 고객 PII, 미공개 재무정보, 계약서 입력 금지.
2. **인간 검토 및 사실 검증 의무 (No Blind Copy-Paste)**: 생성형 AI의 출력물은 환각이나 편향, 구버전 정보를 포함할 수 있으므로 고객 발송·코드 병합·법무 검토 전 반드시 인간이 사실과 라이선스를 검증해야 함.
3. **고위험 의사결정 단독 자동화 금지**: 채용·승진·해고·신용평가·의료 진단 등 개인의 권리에 중대한 영향을 미치는 결정에 인간 감독(HITL) 없는 완전 자동 거절 금지.
4. **지식재산권 & 타인 권리 존중**: 타사 저작권이 걸린 코드·이미지 복제 생성 금지, 오픈소스 라이선스(GPL 등) 오염 여부 스캔 필수.
5. **Shadow AI 사면 신고 (Amnesty Funnel)**: 업무 효율을 위해 활용 중인 유용한 AI 워크플로우는 처벌 없이 AI CoE 포털에 등록해 공식 사내 파이프라인으로 안전하게 이관 요청.

---

## 7. 전사 AI 운영 모델 트레이드오프: 중앙집권 vs 완전분산 vs Hub-and-Spoke

조직 규모가 커질수록 "누가 AI를 승인하고 구축하는가"에 따라 혁신 속도와 사고 위험이 극명하게 갈립니다.

| 운영 모델 | 의사결정 및 실행 구조 | 장점 | 치명적 단점 | 적합한 조직 단계 |
| :--- | :--- | :--- | :--- | :--- |
| **중앙집권형 (Centralized)** | 단일 중앙 AI 팀이 모든 유스케이스 발굴·개발·승인을 독점 | 표준·보안 통제 일관성 최고 | **심각한 승인 병목(6개월 대기)**, 도메인 맥락 부족, 현업 Shadow AI 폭증 | 초기 파일럿 단계 (AI 과제 3개 미만 소규모) |
| **완전분산형 (Decentralized)** | 각 사업부/팀이 알아서 모델 도입·개발·배포 | 초기 실험 속도 최상 | 중복 벤더 계약으로 비용 폭주, 보안·규제 사각지대, 대형 사고 시 전사 책임 | **고위험·규제 산업에서는 절대 비권장** |
| **연합형 허브 앤 스포크 (Federated Hub-and-Spoke)** *(정석)* | **중앙 허브(AI CoE)** 는 공통 가드레일·플랫폼·표준·고위험 심사를 제공하고, **사업부 스포크(PM/엔지니어)** 가 도메인 제품을 자율 개발 | **속도 + 안전 + 재사용성 동시 달성**, Risk-Tiered Fast-Track 가능 | 허브와 스포크 간 명확한 RACI 및 CoE 역량 구축 필요 | **엔터프라이즈 표준 (AIGP 모범 답안)** |

---

## 8. 서드파티 AI 벤더 조달 실사 · AI-BOM · 공급망 리스크 관리

실무에서 기업 AI 사고의 절반 이상은 자체 학습 모델이 아니라 **외부 SaaS에 내장된 AI 기능이나 서드파티 LLM API** 에서 발생합니다. 법무·보안·AI PM은 조달(Procurement) 단계에서 아래 공급망 거버넌스를 통과한 벤더만 인벤토리에 등록해야 합니다.

### 8.1 서드파티 AI 공급망 리스크 매트릭스

| 리스크 영역 | 잠재 사고 시나리오 | 계약서 & 기술 실사 필수 통제 |
| :--- | :--- | :--- |
| **데이터 2차 학습 및 보관** | 고객 상담 로그가 벤더의 차기 범용 모델 학습에 쓰여 타사 응답에 유출(Regurgitation) | **Zero Base-Model Training** + **Zero-Data-Retention (ZDR)** 계약 확약 |
| **침묵의 모델 업데이트 (Silent Update)** | 벤더가 예고 없이 모델을 변경해 프롬프트 정확도와 출력 JSON 포맷이 하루아침에 붕괴 | **Pinned Model Snapshot**, 최소 90일 사전 Deprecation 통지 및 회귀 테스트 창 제공 |
| **저작권 침해 연대 책임** | 벤더 AI가 생성한 코드·이미지가 타사 저작권을 침해해 도입 기업이 피소됨 | **Copyright Indemnity(저작권 면책)** 조항 + Protected Material 필터 기본 활성화 |
| **하위 처리자 & 국외 이전** | 한국/EU 고객 데이터가 계약서에 없는 해외 하위 API 벤더로 재전송됨 | **Sub-processor 전체 목록** 공개, **EU SCCs / 데이터 거주지(Residency)** 리전 고정 |
| **오픈소스 공급망 백도어** | 외부 저장소에서 받은 가중치 파일(`.pkl`)에 원격 코드 실행(RCE) 악성코드 포함 | **AI-BOM(SPDX/CycloneDX)** 검증, **`SafeTensors` 포맷** 강제, SHA-256 해시 서명 |

---

## 9. Domain 1 트러블슈팅 플레이북 & AIGP 빈출 함정

### 9.1 거버넌스 조직 운영 장애 플레이북

| 조직 현상 / 실패 징후 | 근본 원인 | 진단 질문 | 해결 처방 (Green Flag) |
| :--- | :--- | :--- | :--- |
| **AI 아이디어 20개 중 1년째 프로덕션 출시가 0개 (Pilot Purgatory)** | 배포 직전 사후 감사 + 모든 과제에 동일한 6주 위원회 심사 적용 | 기획(Envision) 단계에 DPIA/법무 참여 여부? Tier 1/3 구분 존재? | **Shift-Left Governance** + **Risk-Tiered Triage**(저위험 자동 Fast-Track) 도입 |
| **보안팀이 외부 ChatGPT 접속을 막았더니 직원들이 개인 폰으로 업무 자료를 촬영해 질문함** | 공식 사내 안전 대안 없이 징계·차단으로만 대응 | 사내에 안전하고 편리한 공식 AI 샌드박스가 있는가? | **Safe-Harbor AI Sandbox** 구축 + 처벌 없는 **Amnesty Funnel** 로 워크플로우 이관 |
| **AI 사고 발생 후 제품팀·법무팀·벤더가 서로 네 탓이라며 수습 지연** | RACI 매트릭스에 `Accountable(A)` 이 여러 명이거나 모호함 | 이 AI 시스템의 최종 책임자 1인의 이름과 Kill-Switch 권한자가 적혀 있는가? | 시스템당 **단 1명의 Accountable 오너** 지정 및 계약/내부 RACI 명문화 |
| **고위험 편향 결함을 발견한 엔지니어가 출시 일정 때문에 보고를 망설임** | 무비난 문화 및 일방적 중단 권한 부재 | 보고 시 불이익 면제 및 출시 보류권이 있는가? | **Stop-Work Veto** 권한 공식화 및 **Blameless Post-Mortem** 제도화 |

### 9.2 AIGP Domain 1 시험 최빈출 함정

1. **함정 1 — "최고 평판의 클라우드 AI 벤더(AWS/Microsoft/OpenAI)를 사용하면 법적 최종 책임(Accountability)도 벤더가 대신 진다"**:
   - **거짓입니다!** 벤더는 인프라/기반 모델에 대한 Shared Responsibility를 질 뿐, 우리 고객에게 발생한 피해의 **최종 책임(Ultimate Accountability)은 절대 외주화할 수 없습니다.**
2. **함정 2 — "전사 AI 거버넌스 RACI 매트릭스에서 신중함을 기하기 위해 `Accountable (A)` 자리에 3명의 임원을 공동 지정한다"**:
   - RACI의 철칙은 **`Responsible(R)` 은 여럿일 수 있어도 `Accountable(A)` 은 반드시 정확히 1명** 입니다. 여럿이면 책임이 분산됩니다.
3. **함정 3 — "사내 감사팀(3차 방어선)이 모델 개발 단계부터 함께 Python 가드레일 코드를 작성해야 효율적이다"**:
   - 3차 방어선(내부/외부 감사)은 독립성과 객관성을 유지해야 하므로 **구축(1차)이나 정책 집행(2차)에 직접 개입하면 안 됩니다.**
4. **함정 4 — "Shadow AI를 근절하기 위해 외부 AI 사이트를 차단하고 위반 직원을 즉시 징계한다"**:
   - 처벌 일변도는 더 위험한 음지화(개인 모바일·USB 반출)를 부릅니다. **Amnesty Funnel + 공식 Safe-Harbor Sandbox** 가 정답입니다.
5. **함정 5 — "저위험 사내 번역 봇과 고위험 대출 심사 모델에 동일한 심층 윤리위원회 심사를 적용하는 것이 가장 공정한 거버넌스다"**:
   - 자원을 고위험에 집중하지 못해 오히려 위험 관리가 부실해지고 혁신이 마비됩니다. **Risk-Tiered Governance Triage** 가 정답입니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 글로벌 B2B SaaS 기업의 AI CoE 및 인벤토리 구축 90일 로드맵

### 10.1 시나리오 요구사항
- **조직 배경**: EU, 한국, 미국에 고객사를 둔 1,200명 규모의 B2B SaaS 기업. 현재 사내 8개 팀이 각자 외부 OpenAI/Anthropic 키를 발급받아 실험 중이고, 영업팀은 무료 AI 챗봇으로 고객 제안서를 요약하는 **Shadow AI** 가 만연해 있음.
- **경영진 목표**: 90일 내에 ISO/IEC 42001 준비 태세와 EU AI Act 대응 기반을 마련하되, 제품 출시 속도가 느려지지 않도록 설계할 것.

### 10.2 90일 아키텍처 & 조직 거버넌스 실행 계획

| 단계 | 핵심 거버넌스 산출물 | 기술·프로세스 구현 내용 | 성공 지표 (KPI / KRI) |
| :--- | :--- | :--- | :--- |
| **Day 1–30: 가시성 확보 & 양성화** | **전사 AI 시스템 인벤토리** + **AUP v1.0** + **Safe-Harbor Sandbox** | 사내 SSO 연동 ZDR 게이트웨이(Bedrock/Foundry) 오픈 + 30일간 처벌 없는 **Amnesty Funnel** 로 외부 AI 프롬프트 100% 이관; 모든 자체/서드파티 AI에 단 1명의 **Accountable 오너** 지정 | Shadow AI 외부 트래픽 85% 감소, 전사 AI 인벤토리 100% 등재 |
| **Day 31–60: 차등 심사 & Shift-Left** | **Risk-Tiered Triage** + **AI-BOM 스키마** + **벤더 ZDR/Indemnity 체크리스트** | Tier 1(내부 요약)은 자동 가드레일 확인 후 24시간 Fast-Track 승인, Tier 3(채용·신용 연동)는 FRIA·DPIA·Clarify 게이트 필수화; 구매/법무 조달에 ZDR·Silent Update 조항 의무화 | Tier 1 평균 승인 소요시간 `< 1일`, 신규 벤더 ZDR 계약률 100% |
| **Day 61–90: 3중 방어선 & 감사 체계** | **AI Steering Committee 헌장** + **Stop-Work Veto** + **3차 방어선 모의 감사** | 2차 방어선(AI CoE·법무·CISO)의 일방적 출시 보류권 명문화; 3차 방어선 내부 감사가 샘플 3개 고위험 시스템의 FRIA·Kill-Switch 작동 여부를 불시 검증해 이사회 보고 | 고위험 시스템 Kill-Switch 복구 테스트 통과율 100% |

### 10.3 AI 시스템 인벤토리 필수 JSON 스키마 예시

```json
{
  "registry_id": "AIGOV-INV-2026-019",
  "system_name": "HR Candidate Shortlisting Copilot",
  "business_owner_accountable": "head-of-talent@saas.example",
  "three_lines_contacts": {
    "first_line_pm": "pm-hr-tech@saas.example",
    "second_line_reviewer": "ai-governance-lead@saas.example",
    "third_line_auditor": "internal-audit@saas.example"
  },
  "supply_chain_ai_bom": {
    "model_provider": "Anthropic via AWS Bedrock (ap-northeast-2)",
    "zdr_verified": true,
    "copyright_indemnity": true,
    "model_version_pinned": "anthropic.claude-3-5-sonnet-20241022-v2:0"
  },
  "risk_classification": {
    "internal_tier": "TIER_3_HIGH_RISK",
    "eu_ai_act": "Annex III - Employment & Worker Management",
    "nyc_local_law_144_in_scope": true,
    "korea_ai_basic_act_high_impact": true
  },
  "controls": {
    "kill_switch_endpoint": "https://flags.internal/ai/hr-copilot/disable",
    "last_red_team_date": "2026-11-15",
    "next_bias_audit_due": "2027-11-15"
  }
}
```

### 10.4 AIGP Domain 1 자가 점검 체크리스트 (Self-Check)

- [ ] 확률적 AI가 결정론적 SW와 다른 5가지 고유 리스크(환각·드리프트·블랙박스·공격면·편향)를 즉답할 수 있는가?
- [ ] **3중 방어선(1차 제품팀 / 2차 CoE·법무·보안 / 3차 독립 감사)** 의 역할 경계와 `Stop-Work Veto` 의 의미를 설명할 수 있는가?
- [ ] **RACI 매트릭스** 에서 단일 AI 시스템의 `Accountable (A)` 는 반드시 1명이어야 하는 이유와 **책임의 비외주화(Non-Outsourceable Accountability)** 를 연결할 수 있는가?
- [ ] **Shadow AI** 발생 시 징계·차단 대신 **Amnesty Funnel + Safe-Harbor Sandbox** 를 제시할 수 있는가?


### 10.5 AI 거버넌스 성숙도 모델 (AI Governance Maturity Model 5단계)

조직의 현재 거버넌스 수준을 진단하고 이사회에 로드맵을 보고할 때 활용하는 표준 성숙도 척도입니다:

| 성숙도 단계 | 특징 및 상태 | 핵심 병목 / 위험 | 다음 단계 도약 액션 |
| :--- | :--- | :--- | :--- |
| **Level 1: Ad-Hoc (무통제)** | Shadow AI 만연, 인벤토리 부재, 팀별 개별 API 키 사용 | 기밀 유출, 규제 과징금 무방비 | **AUP 공포 + 전사 AI 인벤토리 + Safe-Harbor 샌드박스** 구축 |
| **Level 2: Repeatable (문서화)** | AI 윤리 원칙 및 수동 체크리스트 존재, 배포 직전 법무 검토 | **8주 출시 지연**, Pilot Purgatory | **Shift-Left Governance + Risk-Tiered Triage(Fast-Track)** 도입 |
| **Level 3: Defined (표준화)** | **Hub-and-Spoke AI CoE** + **3중 방어선** + 벤더 ZDR 계약 표준화 | 수작업 감사 증적 수집 비용 과다 | **ISO/IEC 42001(AIMS) SoA** 와 **CI/CD 자동 가드레일** 연동 |
| **Level 4: Managed (정량 통제)** | **Policy-as-Code**, 자동 편향/Red Teaming 게이트, 실시간 드리프트 경보 | 다국적 신규 규제(EU/한국/미국) 변화 대응 | **FRIA/Annex IV 자동 생성 파이프라인** 및 **Kill-Switch** 정기 모의훈련 |
| **Level 5: Optimizing (지속 최적화)** | **ISO 42001 공인 인증** 유지, Blameless Post-Mortem, FinOps+Risk 통합 대시보드 | — | 업계 표준 주도 및 공급망 AI-BOM 실시간 검증 |


### 10.6 이사회(Board) 보고용 월간 AI 거버넌스 대시보드 핵심 지표

| 보고 영역 | 이사회 핵심 질문 | 제출 지표 (Metrics) |
| :--- | :--- | :--- |
| **인벤토리 & shadow AI** | *"우리 회사가 쓰는 모든 AI를 파악하고 통제 중인가?"* | 등록 AI 시스템 수(Tier 1/2/3별), Shadow AI 차단 및 Safe-Harbor 전환율(%) |
| **규제 & 감사 태세** | *"EU AI Act · 한국 AI 기본법 · GDPR 위반 위험은 없는가?"* | 고위험 AI FRIA/DPIA 완료율(%), 벤더 ZDR·Indemnity 계약 커버리지(%) |
| **품질 & 안전사고** | *"환각·편향·보안 사고가 발생했는가?"* | 월간 Kill-Switch 발동 건수, Red Teaming ASR, 미해결 고위험 CAPA 건수 |

- **정책-운영 연계 원칙 (Policy-to-Control Traceability)**: 이사회에 보고하는 모든 KPI/KRI는 추상적 선언이 아니라 사내 인벤토리 ID(`AIGOV-INV-*`), 오너 이메일, 그리고 자동화된 CI/CD 게이트 로그와 1:1로 추적 가능해야 외부 ISO 42001 심사에서 실효성(Operating Effectiveness)을 인정받습니다.
