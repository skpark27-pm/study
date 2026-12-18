# 📖 AI 거버넌스 · 규제 · 리스크 · 보안 대백과 교재 (AI Governance & AIGP Master Textbook Glossary)

> **AI PM · 법무 · 보안 · 엔지니어가 공유하는 글로벌 AI 거버넌스 핵심 개념 65+ 심층 해부**  
> 6개 챕터 · 아키텍처 삽화 6종(클릭 확대 🔍) · 실무 정답 시그널(Green Flag) vs 오답 함정(Red Flag) 완비

---

## 🧭 교재 목차 (Textbook Chapters)

<div class="textbook-toc">
  <a href="#aigp-ch1" class="toc-chip">🏛️ Ch.1 조직 거버넌스 · 책임 · 리스크 트리아지</a>
  <a href="#aigp-ch2" class="toc-chip">⚖️ Ch.2 EU AI Act · GDPR · 한국 AI 기본법 · IP</a>
  <a href="#aigp-ch3" class="toc-chip">📐 Ch.3 국제 표준 (NIST AI RMF · ISO 42001)</a>
  <a href="#aigp-ch4" class="toc-chip">🔄 Ch.4 데이터 프라이버시(PETs) · 수명주기 문서화</a>
  <a href="#aigp-ch5" class="toc-chip">⚖️ Ch.5 공정성(Fairness) · XAI · 인간 감독(HITL)</a>
  <a href="#aigp-ch6" class="toc-chip">🛡️ Ch.6 LLM/에이전트 보안 · 드리프트 · 사고 대응</a>
</div>

---

<a id="aigp-ch1"></a>

## Chapter 1. 전사 AI 거버넌스 조직, 책임 및 리스크 분류

<figure class="textbook-figure">
  <img src="./assets/images/01-ai-governance-architecture.svg" alt="전사 AI 거버넌스 조직 아키텍처: AI Steering Committee, 3 Lines of Defense, Risk-Tiered Triage" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1] 전사 AI 거버넌스 조직 및 3중 방어선(3LoD)</strong> — 위험 등급별 차등 심사와 책임 귀속 구조를 한눈에 정리합니다.</figcaption>
</figure>

### 1.1 Shift-Left Governance (거버넌스 좌측 이동 / Governance-by-Design)
* **정의**: 모델 개발이 끝난 배포 직전에 사후 감사(Late-stage Audit)를 받는 대신, **제품 기획(Envision)과 데이터 수집 초기 단계부터 법무·보안·윤리 가드레일을 제품 요구사항(PRD)과 CI/CD 파이프라인에 자동 내재화**하는 원칙입니다.
* **실무 효과**: 배포 직전 전면 재작업(Rework)과 Pilot Purgatory(파일럿 무덤)를 원천 차단합니다.

### 1.2 Risk-Tiered Governance Triage (위험 등급별 차등 심사)
* **정의**: 모든 AI 과제를 똑같이 6주짜리 위원회 심사에 묶지 않고, **저위험(Tier 1, 내부 요약 등)은 자동 가드레일 기반 Fast-Track으로 즉시 승인**하고, **고위험(Tier 3, 채용·신용·의료)에만 심층 위원회 심사(Deep Review)** 역량을 집중하는 운영 패턴입니다.

### 1.3 Three Lines of Defense (3중 방어선 모델)
* **1차 방어선 (현업/제품팀 — AI PM · ML 엔지니어)**: 위험의 1차 소유자(Risk Owner), 통제 구현.
* **2차 방어선 (통제/자문 — AI CoE · 법무 · CISO · DPO)**: 정책 수립, 독립 영향평가 심사, **Stop-Work Veto(배포 보류권)**.
* **3차 방어선 (독립 감사 — 내부 감사 · 외부 인증기관)**: 1·2차 방어선 실효성 객관 검증 및 이사회 직보.

### 1.4 Non-Outsourceable Ultimate Accountability (외주화 불가 최종 책임)
* **정의**: 클라우드나 서드파티 AI 모델(Shared Responsibility)을 도입하더라도, 자사 서비스가 고객에게 끼친 차별·오진·개인정보 유출의 **최종 법적·윤리적 책임은 절대 벤더에 떠넘길 수 없으며 도입 기업(Deployer) 경영진에게 귀속**된다는 원칙입니다.

### 1.5 AI System Inventory / Registry (전사 AI 시스템 인벤토리)
* **정의**: 사내에서 자체 개발하거나 외부 SaaS/API로 도입한 **모든 AI 시스템의 목록·오너·위험 등급·기반 모델·데이터 출처·감사 이력을 중앙 관리하는 단일 대장**입니다.

### 1.6 Shadow AI & Amnesty Funnel (섀도우 AI 양성화 통로)
* **정의**: 현업 직원이 비인가 외부 무료 AI에 사내 데이터를 입력하는 현상(`Shadow AI`)을 처벌·차단으로만 막으면 음지화됩니다. **기존 워크플로우를 징계 없이 신고(`Amnesty Funnel`)받아 보안 가드레일이 적용된 공식 사내 샌드박스(`Safe-Harbor Sandbox`)로 이관**하는 것이 모범 해법입니다.

---

<a id="aigp-ch2"></a>

## Chapter 2. 글로벌 AI 규제, 법무, 개인정보 및 지식재산권(IP)

<figure class="textbook-figure">
  <img src="./assets/images/02-eu-ai-act-pyramid.svg" alt="EU AI Act 4단계 위험 피라미드, GPAI, 과징금, Provider vs Deployer 책임" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2] EU AI Act 4단계 위험 피라미드 &amp; GPAI 체계</strong> — 금지/고위험/제한적/최소 위험 분류와 공급자·배포자 역할별 의무를 보여줍니다.</figcaption>
</figure>

### 2.1 EU AI Act — 4-Tier Risk-Based Approach (4단계 위험 기반 접근)
* **Unacceptable Risk (금지)**: 사회 신용 점수, 직장/학교 감정 인식, 무차별 얼굴 스크래핑 등 (과징금 최대 **€35M 또는 글로벌 매출 7%**).
* **High-Risk (고위험 — Annex III)**: 채용, 신용평가, 교육, 의료, 핵심 인프라, 생체인식 (적합성 평가, CE 마킹, FRIA, 인간 감독 의무; 위반 시 최대 **€15M / 3%**).
* **Limited Risk (제한적 위험)**: 챗봇 AI 고지, 딥페이크/생성물 워터마크 표기.
* **Minimal Risk (최소 위험)**: 스팸 필터 등 — 법적 강제 없음.

### 2.2 Provider vs Deployer & Substantial Modification (공급자 vs 배포자 전환)
* **Provider**: AI 시스템을 개발해 자사 이름으로 시장에 출시하는 주체.
* **Deployer**: AI 시스템을 도입해 업무/서비스에 운영하는 주체.
* **⚠️ 핵심 함정**: Deployer라도 모델에 **실질적 수정(Substantial Modification)** 을 가하거나 고위험 용도로 목적을 변경해 재배포하면 법적으로 **Provider 의무 전체를 승계**합니다.

### 2.3 GPAI (General-Purpose AI) & Systemic Risk ($10^{25}$ FLOPs)
* **일반 GPAI**: 기술문서 작성, 저작권 준수 정책, **학습 데이터셋 요약 공개**.
* **시스템적 위험 GPAI**: 누적 학습 연산량 **$10^{25}$ FLOPs 초과** 모델은 적대적 레드티밍, 시스템 리스크 완화, 중대 사고 보고, 고수준 사이버보안 의무 추가.

### 2.4 GDPR Article 22 & 한국 개인정보보호법(PIPA) 제37조의2
* **핵심 권리**: 오직 **완전히 자동화된 의사결정(프로파일링)** 에만 근거하여 개인에게 법적 또는 중대한 영향을 미치는 결정을 받지 않을 권리 + **인간 개입 요구권 · 설명 요구권 · 이의제기권**.

### 2.5 한국 AI 기본법 (고영향 AI & 생성형 AI 투명성)
* **고영향 AI**: 생명·신체·기본권에 중대한 영향을 미치는 영역(채용·대출·의료·에너지 등)에 대해 사전 고지, 위험관리 방안 수립 및 영향평가 추진.
* **생성형 AI**: AI에 의해 생성된 결과물임을 이용자가 인식할 수 있도록 고지/워터마크 표시 의무.

### 2.6 Copyright, Fair Use, TDM Opt-Out & Copyright Indemnity
* **학습 단계**: 미국은 **Fair Use(공정 이용)** 4요소 법리로 다투며, EU는 저작권자가 **TDM(Text & Data Mining) Opt-Out**을 명시하면 상업적 학습 불가.
* **생성물 단계**: 순수 AI 자동 생성물은 인간 창작성 부재로 저작권 보호 불가. 기업 도입 시 벤더의 **저작권 면책 조항(Copyright Indemnity)** 필수 확인.

---

<a id="aigp-ch3"></a>

## Chapter 3. 국제 AI 거버넌스 표준 프레임워크

<figure class="textbook-figure">
  <img src="./assets/images/03-nist-iso-frameworks.svg" alt="NIST AI RMF 1.0 (GOVERN, MAP, MEASURE, MANAGE)과 ISO/IEC 42001 (AIMS) PDCA 비교" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3] NIST AI RMF 1.0 × ISO/IEC 42001 (AIMS)</strong> — 실무 리스크 프레임워크와 제3자 인증 경영시스템의 상호 보완 구조입니다.</figcaption>
</figure>

### 3.1 NIST AI RMF 1.0 (`GOVERN` · `MAP` · `MEASURE` · `MANAGE`)
* **GOVERN**: 전 단계를 관통하는 최상위 기둥(정책, 책임, 문화, 벤더 관리).
* **MAP**: 사용 맥락 파악, 이해관계자 식별, 예상 오용 및 리스크 매핑 (`Go / No-Go` 포함).
* **MEASURE**: 정확도·공정성·견고성·설명가능성 정량/정성 평가 및 TEVV(Test, Evaluate, Verify, Validate).
* **MANAGE**: 리스크 우선순위 대응, 완화 조치 실행, 배포 후 모니터링 및 퇴역.

### 3.2 ISO/IEC 42001 (AIMS — AI Management System)
* **정의**: 세계 최초의 **제3자 공인 인증이 가능한 AI 경영시스템 국제 표준**. ISO 27001과 동일한 PDCA 구조(조항 4~10) + Annex A 38개 통제항목 + 적용성 선언서(SoA)로 구성됩니다.

### 3.3 ISO/IEC 23894 & OECD AI Principles
* **ISO/IEC 23894**: AI 리스크 관리 세부 가이드라인(인증 표준이 아닌 지침서).
* **OECD AI 원칙**: 포용적 성장·인권 중심·투명성·견고성·책임성의 5대 원칙으로, EU AI Act·G7 히로시마 프로세스·한국 AI 기본법 등 전 세계 법규의 철학적 모태가 되었습니다.

---

<a id="aigp-ch4"></a>

## Chapter 4. 데이터 프라이버시(PETs) & 수명주기 투명성 문서

<figure class="textbook-figure">
  <img src="./assets/images/04-ai-lifecycle-gates.svg" alt="AI 제품 수명주기 5단계 거버넌스 관문과 산출물(AIA, Datasheet, Model Card)" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4] AI 수명주기 5단계 관문 및 핵심 투명성 산출물</strong> — 각 단계별 필수 문서화를 통해 사후 감사 대응력을 확보합니다.</figcaption>
</figure>

### 4.1 Anonymization vs Pseudonymization (익명화 vs 가명화)
* **가명화(Pseudonymization)**: 이름·주민번호를 토큰/해시로 치환했으나 추가 정보와 결합 시 재식별 가능 ➔ **여전히 GDPR/PIPA상 개인정보 규제 대상!**
* **익명화(Anonymization)**: 합리적 수단으로 더 이상 개인을 식별할 수 없도록 비가역 처리 ➔ 개인정보 법규 적용 제외.

### 4.2 Differential Privacy (차등 프라이버시)
* **정의**: 데이터 집계나 모델 학습 과정에 수학적으로 보정된 노이즈($\epsilon$)를 주입해, 특정 개인의 레코드가 포함되었는지 여부를 공격자가 통계적으로 구별할 수 없도록 보호하는 기술입니다.

### 4.3 Federated Learning (연합 학습) & Synthetic Data (합성 데이터)
* **연합 학습**: 민감 원본 데이터를 중앙으로 전송하지 않고 각 기기/병원에서 로컬 학습한 모델 가중치 변화량(Gradients)만 집계.
* **합성 데이터**: 실제 개인 데이터 대신 통계적 특성을 모사한 인공 데이터 생성(단, 과적합 시 원본 레코드 복제 유출 주의).

### 4.4 Datasheet for Datasets vs Model Card / System Card
* **Datasheet for Datasets**: 데이터셋의 수집 목적, 구성, 전처리, 결측치, 잠재 편향, 라이선스 기록.
* **Model Card / System Card**: 모델의 의도된 사용처(Intended Use), 금지된 사용처(Out-of-Scope), 하위 집단별 성능 지표, 한계점 공개.

### 4.5 DPIA vs AIA vs FRIA (3대 영향평가 비교)
* **DPIA (Data Protection Impact Assessment)**: GDPR 제35조 기반, **개인정보 처리 위험** 평가.
* **AIA (Algorithmic Impact Assessment)**: AI 시스템 전반의 공정성·안전성·사회적 영향 평가.
* **FRIA (Fundamental Rights Impact Assessment)**: **EU AI Act 고위험 AI 배포자(Deployer)**(공공기관, 은행/보험 등)가 배포 전 반드시 수행해야 하는 **기본권 영향평가**.

---

<a id="aigp-ch5"></a>

## Chapter 5. 알고리즘 공정성(Fairness), XAI & 인간 감독(HITL)

<figure class="textbook-figure">
  <img src="./assets/images/05-fairness-xai-hitl.svg" alt="공정성 3대 지표, 편향 완화 3단계, SHAP/LIME XAI, HITL 자동화 편향 방어" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5] 공정성 · 설명가능성(XAI) · 인간 감독(HITL) 아키텍처</strong> — 대리 변수 함정 차단부터 자동화 편향 방지 UX까지 연결합니다.</figcaption>
</figure>

### 5.1 Fairness Through Unawareness & Proxy Variables (대리 변수 함정)
* 성별·인종 컬럼만 제거하면 공정해질 것이라는 오답 패턴. 우편번호(`Zip Code`), 소비 패턴 등 **대리 변수(Proxy Variables)** 를 통해 차별(`Redlining`)이 그대로 학습되므로 통계적 편향 측정이 필수입니다.

### 5.2 Demographic Parity vs Equal Opportunity vs Equalized Odds
* **Demographic Parity**: 집단 간 긍정 판정 비율 자체를 동일화.
* **Equal Opportunity**: 실제 자격자($Y=1$)의 선발률(**TPR**)을 집단 간 동일화 (채용·대출 심사 핵심).
* **Equalized Odds**: **TPR**과 **FPR(오탐율)** 모두 집단 간 동일화.

### 5.3 Global vs Local Explainability (`SHAP` · `LIME` · `Counterfactuals`)
* **Global**: 모델 전체의 피처 중요도 파악.
* **Local**: **"왜 특정 고객 A가 거절되었는가?"** 개별 예측 1건에 대한 변수 기여도 설명 (`SHAP`, `LIME`, 반사실적 설명 `Counterfactuals`).
* **Glass-Box (White-Box) 모델**: 금융·의료 규제에서 완전한 투명성이 요구될 때는 딥러닝 대신 의사결정트리·선형/로지스틱 회귀 등 본질적 해석 가능 모델 채택.

### 5.4 HITL · HOTL · Automation Bias (자동화 편향 & Rubber-Stamping)
* **HITL (Human-in-the-Loop)**: 저신뢰/고위험 건을 인간이 최종 승인·개입.
* **HOTL (Human-on-the-Loop)**: 시스템은 자동 실행하되 인간이 대시보드로 감독하고 이상 시 즉시 개입.
* **Automation Bias & Rubber-Stamping**: 검수자가 AI 추천을 읽지 않고 무비판적으로 승인 클릭하는 현상 ➔ **인지적 마찰(Cognitive Friction — 근거 단락 선택 강제)**, AI 확신도 숨김, 블라인드 감사 샘플링으로 방어.

---

<a id="aigp-ch6"></a>

## Chapter 6. LLM · 에이전트 보안, 드리프트 & 사고 대응

<figure class="textbook-figure">
  <img src="./assets/images/06-llm-agent-security.svg" alt="LLM 및 Agentic AI 심층 방어 파이프라인, OWASP 위협, Kill-Switch 및 규제 보고" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 6] LLM &amp; Agentic AI 보안 방어 및 사고 대응 체계</strong> — 간접 인젝션·권한 폭주 방어와 법정 사고 보고 타임라인을 정리합니다.</figcaption>
</figure>

### 6.1 Direct vs Indirect Prompt Injection (직접/간접 프롬프트 인젝션)
* **Direct**: 사용자가 직접 탈옥 프롬프트 입력.
* **Indirect**: AI가 요약·검색하는 **외부 이메일·웹페이지·이력서 PDF 안에 숨겨진 악성 명령어**가 실행되는 공격 ➔ 외부 데이터 경계 분리(`Spotlighting/Delimiters`) + 입력 가드레일 + 에이전트 최소 권한 격리로 방어.

### 6.2 Excessive Agency, PoLP & Step-Up Authorization
* 자율 에이전트에 DB 쓰기/삭제·결제 전체 권한을 주는 치명적 위험(`Excessive Agency`)을 막기 위해, **기본 Read-Only 최소 권한(PoLP)** 을 부여하고 고위험 실행 시 **결정론적 정책 엔진과 인간 단계별 승인(Step-Up Auth)** 을 강제합니다.

### 6.3 Contextual Grounding & Automated Reasoning
* **Contextual Grounding**: LLM 답변이 RAG 검색 출처 문서에 실제로 근거하는지 검증해 환각(Hallucination)을 차단.
* **Automated Reasoning**: 약관·수수료·규제 정책 같은 엄격한 규칙을 수학적 논리로 검증.

### 6.4 Data Poisoning, Membership Inference & Model Inversion
* **Data Poisoning**: 훈련 데이터 오염/백도어 주입 ➔ 출처 서명 + Golden Validation Set.
* **Membership Inference**: 특정 개인 데이터가 학습에 쓰였는지 추론 ➔ 차등 프라이버시(DP).
* **Model Inversion / Extraction**: 반복 API 질의로 원본 데이터·모델 복원 ➔ Rate Limiting & Logits 제한.

### 6.5 Data Drift vs Concept Drift & Kill-Switch / Circuit Breaker
* **Data Drift**: 입력 분포 변화 / **Concept Drift**: 입력과 정답 간의 근본 관계 변화.
* **Kill-Switch & Circuit Breaker**: 심각한 환각·기밀 유출·비용 폭주 시 **재배포 없이 1초 내 AI 경로를 차단하고 안전한 규칙 기반 시스템으로 우회(Graceful Degradation)** 하는 비상 안전장치.


---

## 제6장. 글로벌 AI 규제 · 기술 표준 · 실전 레드팀 심화 (Advanced AIGP)

### AI Act Fundamental Rights Impact Assessment (FRIA)
- **핵심 정의**: EU AI Act 제27조에 따라 고위험(High-Risk) AI 시스템을 공공기관이나 필수 민간 서비스(신용평가, 보험, 채용, 교육)에 **배치(Deploy)하기 전** 배포자(Deployer)가 반드시 수행해야 하는 기본권 영향 평가입니다.
- **실전/시험 함정**: DPIA(GDPR 데이터 보호 영향 평가)와 별개로 또는 보완적으로 수행되며, 영향받는 개인·집단의 권리 침해 위험과 인간 감독(Human Oversight) 조치를 문서화해야 합니다.

### Conformity Assessment & CE Marking (EU AI Act)
- **핵심 정의**: 고위험 AI 시스템 제공자(Provider)가 EU 시장 출시 전 품질관리시스템(QMS), 기술 문서, 로깅, 정확성·견고성 요건을 충족했음을 입증하고 **CE 마크**를 부착하는 법적 적합성 평가 절차입니다.

### GPAI with Systemic Risk (10^25 FLOPs Threshold)
- **핵심 정의**: EU AI Act에서 누적 학습 연산량이 **$10^{25}$ FLOPs** 를 초과하는 범용 AI(GPAI) 모델에 부여되는 가중 규제 등급으로, 적대적 테스트(Model Evaluation), 전신적 위험 평가·완화, 중대 사고 보고, 사이버보안 강화 의무가 추가됩니다.

### ISO/IEC 23894 (AI Risk Management) & ISO/IEC 22989 (AI Concepts)
- **핵심 정의**: ISO/IEC 42001(AIMS)을 뒷받침하는 핵심 자매 표준으로, **23894**는 AI 특화 리스크 식별·분석·대응 프로세스를, **22989**는 AI 시스템 수명주기·역할(Provider/Producer/Customer/Partner) 표준 용어를 정의합니다.

### NIST AI 600-1 (Generative AI Profile)
- **핵심 정의**: NIST AI RMF 1.0을 생성형 AI(GenAI) 환경에 맞춰 확장한 프로파일로, CBRN 위험, 환각(Confabulation), 데이터 프라이버시, 지적재산권, 정보 무결성 등 **12대 GenAI 특화 리스크**와 400+ 완화 액션을 제시합니다.

### Automated Decision-Making (GDPR Article 22)
- **핵심 정의**: 개인에게 법적 또는 이와 유사한 중대한 영향을 미치는 결정을 **인간의 개입 없이 오직 자동화된 처리(프로파일링 포함)만으로 내리지 않을 권리**입니다.
- **예외 및 안전장치**: 계약 체결/이행 필수, EU/회원국 법률 허용, 명시적 동의 시 허용되나, 이 경우에도 **인간 개입 요구권, 의견 표명권, 결정 이의제기권**을 반드시 보장해야 합니다.

### AI Red Teaming & OWASP Top 10 for LLM Applications
- **핵심 정의**: 공격자 관점에서 프롬프트 인젝션(`LLM01`), 민감 정보 노출(`LLM02`), 공급망 취약점(`LLM03`), 데이터·모델 중독(`LLM04`), 과도한 에이전트 권한(`LLM06: Excessive Agency`) 등을 모의 공격해 가드레일의 빈틈을 찾는 선제적 보안 검증입니다.

### Differential Privacy & Federated Learning (PETs)
- **핵심 정의**: 개인정보 보호 강화 기술(Privacy-Enhancing Technologies)의 양대 축으로, 통계 쿼리/학습 기울기에 수학적 노이즈($\epsilon$)를 추가해 특정 개인 포함 여부를 역추적할 수 없게 하는 **차분 프라이버시(Differential Privacy)** 와, 원본 데이터를 중앙 서버로 모으지 않고 엣지/병원/디바이스 로컬에서 학습한 가중치만 집계하는 **연합 학습(Federated Learning)** 입니다.

### Model Collapse & Synthetic Data Governance
- **핵심 정의**: AI가 생성한 합성 데이터를 정제 없이 차세대 모델 학습에 반복 재투입할 때 분포의 꼬리(다양성)가 사라지고 출력이 붕괴하는 **모델 붕괴(Model Collapse)** 현상과, 이를 막기 위한 데이터 출처(Provenance)·워터마킹 거버넌스입니다.

### Shadow AI Governance & Acceptable Use Policy (AUP)
- **핵심 정의**: 임직원이 회사 승인 없이 외부 무료 생성형 AI 웹서비스에 사내 소스코드·고객 PII를 붙여넣는 **Shadow AI** 리스크를 통제하기 위해, AUP(허용 사용 정책) 수립 + DLP/CASB 차단 + 사내 승인 엔터프라이즈 AI 대안 제공을 결합하는 거버넌스입니다.
