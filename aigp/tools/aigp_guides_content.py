#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deep-Dive AI Governance & Regulation Curriculum Guides (AI PM 실전 심층 교재 + IAPP AIGP 연계)
"""

OVERVIEW_MD = r"""# 🧭 AI 거버넌스 · 규제 · 리스크 심층 학습 로드맵 (AI PM 마스터 커리큘럼 & IAPP AIGP)

> **단순 자격증 암기를 넘어, AI PM이 실무에서 CISO · 법무(CLO) · DPO · ML 엔지니어 · 경영진과 동등하게 의사결정하기 위한 심층 거버넌스 교재**  
> **4대 핵심 도메인 심층 교재** · **아키텍처 도해 삽화 6종** · **실전 의사결정 시나리오 200문항 CBT** · **IAPP AIGP(AI Governance Professional) 완벽 연계**

---

## 1. 왜 AI PM에게 'AI 거버넌스'가 최고의 무기가 되는가?

전통적인 소프트웨어(결정론적 코드: `if A then B`)와 달리, **AI/LLM/Agentic AI는 확률적(Probabilistic)으로 동작**합니다. 이 때문에 AI 제품을 기획·출시할 때 PM은 기능 완성도만 챙겨서는 절대 프로덕션에 도달할 수 없습니다.

* **출시 직전 브레이크 방지 (Shift-Left)**: 6개월간 만든 고객 AI 챗봇이 출시 일주일 전 법무/보안 심사에서 "개인정보 무단 학습·저작권 침해·환각 면책 부재"로 폐기되는 **PoC Graveyard(파일럿 무덤)** 를 막으려면, **PRD 기획 1일 차부터 거버넌스 요건을 제품 설계에 녹여내야** 합니다.
* **규제 준수를 비즈니스 경쟁력(Trust Moat)으로 전환**: 엔터프라이즈 B2B 고객은 "성능 좋은 AI"보다 **"EU AI Act · ISO 42001 · GDPR · 한국 AI 기본법을 준수하고 감사 추적(Audit Trail)이 되는 신뢰할 수 있는 AI"** 에 지갑을 엽니다.
* **C-Suite 공통 언어 확보**: 리스크 허용치(Risk Appetite), 책임 분리(Provider vs Deployer), FRIA/DPIA, 편향 측정 지표(Equal Opportunity), 결정론적 가드레일(Deterministic Guardrails)을 정확히 다룰 줄 아는 PM은 조직 내 대체 불가능한 **AI 전략 리드**로 자리매김합니다.

---

## 2. 4대 심층 학습 아키텍처 (실무 역량 ➔ AIGP 자격증 자연 연계)

<figure class="textbook-figure">
  <img src="./assets/images/01-ai-governance-architecture.svg" alt="전사 AI 거버넌스 조직 아키텍처: AI 운영위원회, 3 Lines of Defense, Risk-Tiered Triage 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1] 전사 AI 거버넌스 조직 아키텍처와 위험 등급별 차등 심사(Risk-Tiered Triage)</strong> — 모든 AI 과제를 느리게 심사하지 않고 위험 등급에 따라 자동 승인(Fast-Track)과 심층 위원회 심사(Deep Review)로 분기하는 현대적 운영 모델입니다.</figcaption>
</figure>

| 학습 영역 | 실무 AI PM 핵심 역량 (Deep Learning Focus) | IAPP AIGP 공식 출제 연결 |
| :--- | :--- | :--- |
| **Domain 1. 거버넌스 기초 & 조직 설계** | 확률적 AI 리스크 5대 축, 3중 방어선(3LoD), AI 운영위원회, AI 인벤토리, Shadow AI 양성화 | Foundations of AI Governance (~22%) |
| **Domain 2. 글로벌 법규 · IP & 국제 표준** | EU AI Act 4단계 피라미드 & GPAI, GDPR Art.22, 한국 AI 기본법, 저작권/TDM, **NIST AI RMF**, **ISO/IEC 42001** | Laws, Standards & Frameworks (~28%) |
| **Domain 3. 개발 수명주기 거버넌스 (Shift-Left)** | Risk Triage, FRIA/AIA/DPIA, 데이터 계보·차등 프라이버시, 공정성 3대 지표 & 편향 완화, SHAP/LIME, Model Card, Red Teaming | Governing AI Development (~25%) |
| **Domain 4. 배포 · 에이전트 보안 & 사고 대응** | 서드파티 조달/ZDR 계약, Shadow/Canary, HITL 자동화 편향 방어, OWASP LLM(프롬프트 인젝션·Excessive Agency), Kill-Switch & 규제 보고 | Governing AI Deployment & Operations (~25%) |

---

## 3. 목표 자격증 안내: IAPP AIGP (Artificial Intelligence Governance Professional)

충분히 원리를 이해하고 나면, 글로벌 최고 권위의 AI 거버넌스 전문 자격인 **IAPP AIGP** 취득으로 역량을 객관적으로 인증할 수 있습니다.

* **주관 기관**: IAPP (International Association of Privacy Professionals — CIPP/E, CIPM 주관 글로벌 권위 기관)
* **시험 구성**: 객관식 **100문항** (시나리오 기반 실무 의사결정 문제 다수 포함) / **시험 시간 180분(3시간)**
* **합격 기준**: **300 / 500점** 이상 (상대 척도 점수)
* **공식 링크**: [IAPP AIGP 공식 안내 ↗](https://iapp.org/certify/aigp/) | [NIST AI RMF 1.0 원문 ↗](https://www.nist.gov/itl/ai-risk-management-framework) | [EU AI Act Explorer ↗](https://artificialintelligenceact.eu/)

---

## 4. 권장 4주 심층 학습 루틴

1. **1주차 (언어와 큰 그림)**: **📖 대백과 교재 & 용어사전**의 6종 아키텍처 삽화를 정독하며 거버넌스·법무·보안 핵심 용어 80+개를 완전히 내재화
2. **2주차 (규제와 표준의 구조화)**: **Domain 1 & Domain 2**에서 EU AI Act 4단계 피라미드, Provider vs Deployer, NIST AI RMF, ISO 42001 PDCA를 실무 사례와 연결
3. **3주차 (제품 수명주기와 기술 방어)**: **Domain 3 & Domain 4**에서 공정성 지표, SHAP/LIME, HITL 자동화 편향 방지, OWASP LLM 에이전트 보안 설계 습득
4. **4주차 (의사결정 시뮬레이션)**: **💻 실전 CBT (200문항 시나리오 풀)** 를 학습 모드로 풀며 "가장 그럴듯한 오답(Red Flag)"과 "실무 모범 정답(Green Flag)"의 차이를 체화
"""

DOMAIN1_MD = r"""# 🏗️ Domain 1. AI 기술 리스크 분류와 전사 거버넌스 조직 설계 (Foundations of AI Governance)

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
"""

DOMAIN2_MD = r"""# ⚖️ Domain 2. 글로벌 AI 규제 · 법무 · IP 및 국제 표준 (Laws, Standards & Frameworks)

> **학습 목표**: 글로벌 AI 규제의 사실상 표준(Brussels Effect)인 **EU AI Act**를 조항 수준으로 해독하고, **GDPR · 한국 AI 기본법 · 미국 규제 · 저작권/IP** 이슈 및 **NIST AI RMF / ISO 42001** 표준을 제품 설계에 직접 매핑할 수 있습니다.

---

## 2.1 EU AI Act 심층 해부 (위험 기반 접근법)

<figure class="textbook-figure">
  <img src="./assets/images/02-eu-ai-act-pyramid.svg" alt="EU AI Act 4단계 위험 피라미드, GPAI(Systemic Risk), 과징금 체계, Provider vs Deployer 책임 분리 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2] EU AI Act 4단계 위험 피라미드 · GPAI 의무 · 과징금 체계</strong> — EU 역외 기업(한국·미국 기업 포함)이라도 AI 출력물이 EU 시민에게 영향을 미치면 역외 적용(Extraterritorial Scope)됩니다.</figcaption>
</figure>

### 1. 4단계 위험 분류 및 법적 의무
1. **수용 불가 위험 (Unacceptable Risk — 전면 금지, 과징금 최대 €35M 또는 글로벌 매출 7%)**:
   * 정부/기업의 **사회 신용 점수(Social Scoring)**, 잠재의식 조작(Subliminal Manipulation), 취약계층 악용
   * 직장 및 교육기관 내 **감정 인식(Emotion Recognition)** (의료·안전 목적 제외)
   * 인터넷/CCTV에서 무차별적으로 얼굴 이미지를 긁어모으는 **안면인식 DB 구축(Untargeted Scraping)**
   * 공공장소 실시간 원격 생체인식(엄격한 법집행 예외 외 금지)
2. **고위험 AI (High-Risk AI — Annex III, 과징금 최대 €15M 또는 매출 3%)**:
   * **8대 대표 영역**: 채용/인사평가, 신용평가/보험심사, 교육 입학·채점, 핵심 인프라, 생체인식 분류, 법집행, 이민/국경, 사법/민주 절차 (+ 의료기기·차량 안전부품 등 Annex I).
   * **필수 의무**: 위험관리시스템(RMS), 고품질·비편향 데이터 거버넌스, 기술문서(Annex IV), 자동 로깅, **인간 감독(Human Oversight)**, 정확성·견고성·사이버보안, **적합성 평가(Conformity Assessment) & CE 마킹**, 공공/금융 등 배포자의 **기본권 영향평가(FRIA)**.
3. **제한적 위험 (Limited Risk — 투명성 고지 의무)**:
   * 챗봇 이용 시 **"당신은 AI와 대화하고 있습니다"** 명시적 고지
   * 생성형 AI 텍스트/이미지/오디오/영상에 기계 판독 가능한 **워터마크(Metadata/Provenance)** 및 딥페이크 표기
4. **최소 위험 (Minimal Risk)**: 스팸 필터, 게임 AI 등 — 법적 강제 없음, 자발적 행동강령 권장.

### 2. GPAI (범용 AI 모델 — General-Purpose AI) 특별 규제
* **일반 GPAI 모델**: 기술문서 유지, 하위 통합자(Downstream Provider)에게 정보 제공, EU 저작권법(TDM 옵트아웃) 준수 정책 수립, **학습 데이터셋의 충분히 상세한 요약(Summary) 공개**.
* **시스템적 위험(Systemic Risk) GPAI**: 누적 학습 연산량이 **$10^{25}$ FLOPs 초과**하는 초거대 프론티어 모델은 **적대적 레드티밍 평가, 시스템 리스크 완화, 중대 사고 즉시 보고, 고수준 사이버보안** 의무가 추가됩니다.

### 3. Provider (공급자) vs Deployer (도입·운영자) 전환 함정!
> **🎯 실무 & AIGP 최다 함정**: 외부 벤더의 일반 AI를 사다 쓰는 **Deployer**라도, ① 자사 브랜드/상표를 붙여 재판매하거나, ② 의도된 사용 목적(Intended Purpose)을 고위험 용도로 변경하거나, ③ 모델에 **실질적 수정(Substantial Modification — 대규모 파인튜닝 등)** 을 가하면 법적으로 **`Provider`로 격상되어 모든 개발자 의무(적합성 평가·CE 마킹 등)를 떠안게 됩니다!**

---

## 2.2 글로벌 핵심 규제 비교 (GDPR · 한국 AI 기본법 · 미국)

| 규제 / 지역 | 핵심 조항 및 AI PM 실무 체크포인트 |
| :--- | :--- |
| **🇪🇺 GDPR (개인정보보호법)** | • **제22조**: 오직 자동화된 의사결정(프로파일링)에만 근거해 법적/중대한 영향을 받지 않을 권리 + **인간 개입 요구권**<br>• **제35조 DPIA**: 신기술(AI) 기반 대규모 개인정보 처리 시 사전 영향평가 필수<br>• **목적 제한 & 데이터 최소화**: 서비스 제공용으로 수집한 고객 데이터를 동의 없이 AI 학습에 전용 금지 |
| **🇰🇷 한국 AI 기본법** | • **고영향 AI** 지정 영역(에너지·의료·채용·대출심사 등)에 대한 사전 이용자 고지, 위험관리 방안 수립 및 영향평가 노력 의무<br>• **생성형 AI** 결과물 워터마크/고지 의무<br>• **개인정보보호법(PIPA) 제37조의2**: 자동화된 결정에 대한 **거부권 및 설명 요구권** 이미 시행 중! |
| **🇺🇸 미국 (부문별·주법 중심)** | • 연방 포괄법 대신 **FTC**(기만적 AI 마케팅·불공정 관행 제재), **EEOC**(채용 AI 차별 금지), **FDA**(의료 AI)<br>• 주법: **NYC Local Law 144**(채용 자동화 도구 매년 독립 편향 감사 + 결과 공개), **Colorado AI Act**(고위험 알고리즘 차별 방지) |

---

## 2.3 지식재산권(IP) · 저작권 · 오픈소스 라이선스 리스크

1. **입력(학습) 단계**: 타인의 저작물을 허락 없이 크롤링해 학습할 때 **공정 이용(Fair Use — 미국)** 또는 **TDM(Text & Data Mining — EU/일본/한국 논의)** 예외 적용 여부가 핵심 쟁점. EU에서는 저작권자가 `robots.txt` 등으로 옵트아웃(Opt-out)을 명시하면 상업적 학습 불가.
2. **출력(생성물) 단계**: 미국 저작권청(USCO) 기준 **인간의 충분한 창작적 개입 없이 AI가 순수 자동 생성한 결과물은 저작권 보호 대상이 아님**. 또한 생성물이 기존 저작물(캐릭터·코드·기사)을 그대로 복제할 경우 침해 소송 위험 ➔ B2B 엔터프라이즈 AI 도입 시 벤더의 **저작권 면책 조항(Copyright Indemnity)** 계약 여부 필수 확인!

---

## 2.4 국제 표준 프레임워크: NIST AI RMF 1.0 × ISO/IEC 42001 (AIMS)

<figure class="textbook-figure">
  <img src="./assets/images/03-nist-iso-frameworks.svg" alt="NIST AI RMF 1.0 (GOVERN, MAP, MEASURE, MANAGE)과 ISO/IEC 42001 AIMS PDCA 사이클 비교 매핑 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3] NIST AI RMF 1.0 × ISO/IEC 42001 (AIMS) 통합 매핑</strong> — 실무 리스크 프레임워크(NIST)와 제3자 인증 경영시스템(ISO 42001)은 상호 배타적이지 않으며 함께 결합해 운영합니다.</figcaption>
</figure>

* **NIST AI RMF 1.0**: 미국 국립표준기술연구소(NIST)가 제정한 **자발적·비인증** 리스크 프레임워크.
  * **GOVERN** (전 단계를 관통하는 정책·문화·책임) + **MAP** (맥락·위험 식별) → **MEASURE** (정량/정성 평가·TEVV) → **MANAGE** (완화·대응·모니터링).
  * 생성형 AI 특화 프로파일인 **NIST AI 600-1 (Generative AI Profile)** 도 함께 참조합니다.
* **ISO/IEC 42001 (AIMS)**: 세계 최초의 **제3자 공인 인증이 가능한 AI 경영시스템 국제 표준**.
  * `ISO 27001`(정보보안)과 동일한 Annex SL 구조(`Plan-Do-Check-Act`)를 채택해 기존 보안/프라이버시 경영시스템과 통합하기 쉬우며, **Annex A 38개 통제항목**과 **적용성 선언서(SoA)** 를 요구합니다.
* **ISO/IEC 23894**: AI 리스크 관리 세부 가이드라인 (ISO 31000의 AI 확장판, 인증 표준 아님).
"""

DOMAIN3_MD = r"""# 🔄 Domain 3. AI 제품 수명주기 거버넌스 & 설계 내재화 (Governing AI Development — Shift-Left)

> **학습 목표**: 기획 → 데이터 → 모델 학습·평가 → 투명성 문서화에 이르는 전 개발 수명주기에서 **편향·프라이버시·환각·보안 리스크를 사전에 측정하고 완화하는 실무 파이프라인**을 설계할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/04-ai-lifecycle-gates.svg" alt="AI 제품 수명주기 5단계 거버넌스 관문(Envision, Data, Build & Eval, Deploy, Monitor & Retire)과 산출물(AIA, Datasheet, Model Card) 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4] AI 제품 수명주기 5단계 거버넌스 관문 (Shift-Left Lifecycle Gates)</strong> — 각 관문 통과 시 산출물(AIA, Datasheet, Model Card, Red-Team 리포트)을 남겨야 규제 감사와 사후 추적이 가능합니다.</figcaption>
</figure>

---

## 3.1 데이터 거버넌스 & 프라이버시 강화 기술 (PETs)

1. **데이터 계보 (Data Lineage & Provenance)**: 원천 데이터 수집 시점부터 정제, 라벨링, 증강, 학습 버전까지 모든 변환 이력을 추적해 오염·저작권 분쟁·삭제 요청(Right to Erasure) 발생 시 영향 모델을 즉시 특정합니다.
2. **프라이버시 강화 기술 (PETs — Privacy-Enhancing Technologies)**:
   * **익명화(Anonymization) vs 가명화(Pseudonymization)**: 가명화는 추가 키와 결합 시 재식별 가능하므로 **여전히 GDPR/PIPA상 개인정보 규제 대상**입니다. 진정한 익명화만 규제 범위 밖입니다.
   * **차등 프라이버시 (Differential Privacy)**: 학습 과정이나 통계 질의에 수학적으로 보정된 무작위 노이즈($\epsilon$-privacy budget)를 주입해 특정 개인의 레코드가 데이터셋에 포함되었는지 역추론(**Membership Inference**)하는 공격을 방어합니다.
   * **연합 학습 (Federated Learning)**: 병원·지점의 민감 원본 데이터를 중앙 서버로 모으지 않고 로컬에서 학습한 **가중치 기울기(Gradients)** 만 중앙으로 집계합니다.
   * **합성 데이터 (Synthetic Data)**: 원본 통계 분포를 유지하면서 실제 개인 식별자를 포함하지 않는 인공 데이터를 생성해 데이터 부족과 프라이버시 위험을 완화합니다(단, 과적합 시 원본 암기 유출 주의!).

---

## 3.2 알고리즘 공정성(Fairness) 측정 · 편향 완화 · 설명가능성(XAI)

<figure class="textbook-figure">
  <img src="./assets/images/05-fairness-xai-hitl.svg" alt="공정성 3대 지표(Demographic Parity, Equal Opportunity, Equalized Odds), 편향 완화 3단계, SHAP/LIME XAI, HITL 자동화 편향 방어 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5] 알고리즘 공정성 · 설명가능성(XAI) · 인간 감독(HITL) 설계 구조</strong> — 민감 변수를 단순 삭제하는 착시(Fairness Through Unawareness)를 피하고, 수학적 지표 측정과 3단계 완화·로컬 설명가능성을 결합합니다.</figcaption>
</figure>

### 1. 공정성 착시 함정: `Fairness Through Unawareness`
* 성별·인종·연령 컬럼만 데이터셋에서 지우면 공정해질 것이라는 믿음은 **치명적 오답**입니다. 우편번호(`Zip Code`), 출신 학교, 소비 시간대 같은 **대리 변수(Proxy Variables)** 가 민감 속성과 강하게 상관되어 차별(**Redlining**)이 그대로 재현됩니다.
* 오히려 합법적 근거 하에 민감 속성을 활용해 **사전/사후 편향 지표(Disparate Impact)를 정량 감사**하는 것이 EU AI Act(제10조 5항 예외 허용)와 NIST의 권장 원칙입니다.

### 2. 공정성 3대 수학적 지표 (불가능성 정리: 세 지표를 동시에 100% 만족할 수 없으므로 도메인에 맞는 지표를 PM이 선택!)
* **Demographic Parity (인구통계학적 동등성)**: 집단 간 긍정 예측 비율($P(\hat{Y}=1|A)$) 자체를 동일하게 맞춤 (마케팅 노출 등).
* **Equal Opportunity (기회 균등)**: 실제 자격이 있는 사람($Y=1$)이 긍정 판정받을 확률(**진양성률 TPR**)을 집단 간 동일하게 보장 (**채용·대출 승인 실무 1순위 지표**).
* **Equalized Odds (균등화된 오즈)**: **TPR**과 **오탐율(FPR)** 을 모두 집단 간 동일하게 맞춤 (형사 사법·고위험 의료).

### 3. 편향 완화 3단계 개입
* **Pre-processing (전처리)**: 학습 전 데이터 리샘플링(`SMOTE`), 가중치 재조정(`Reweighing`).
* **In-processing (인프로세싱)**: 학습 손실 함수에 공정성 페널티(`Fairness Regularization`) 삽입, 적대적 디바이어싱.
* **Post-processing (후처리)**: 이미 학습된 블랙박스/서드파티 모델의 출력 확률에 대해 집단별 보정된 결정 임계치(`Calibrated Threshold`) 조정. *(단, 실제 자격을 무시한 임의 50:50 강제 할당은 역차별 오답!)*

### 4. 설명가능성 (XAI): Global vs Local & White-Box
* **Global Explainability**: 모델 전체가 어떤 피처를 중요하게 보는지 파악 (임원진·감사 대응).
* **Local Explainability (`SHAP` / `LIME` / `Counterfactuals`)**: **"왜 특정 고객 홍길동의 대출이 거절되었는가?"** 개별 건별 변수 기여도 설명 (금융/의료 이의제기 대응 필수!).
* **White-Box (Glass-Box) 모델 선택 원칙**: 법적으로 추론 경로의 완전한 투명성이 강제되는 신용/보험 영역에서는 블랙박스 딥러닝보다 **의사결정트리, 로지스틱 회귀, GAM** 등 본질적 해석 가능 모델이 정답입니다.

---

## 3.3 AI Red Teaming (적대적 모의 해킹) & 투명성 문서화

* **AI Red Teaming**: 보안·법무·도메인·윤리 전문가(및 자동화 공격 에이전트)가 출시 전 의도적으로 탈옥(Jailbreak), 편향 유도, 유해 콘텐츠 생성, 기밀 추출을 시도해 취약점을 사전 패치하는 활동.
* **핵심 문서화 3종**:
  * **Datasheet for Datasets**: 데이터의 출처, 수집 맥락, 결측/편향, 라이선스 기록.
  * **Model Card / System Card**: 모델의 의도된 사용 범위(Intended Use), 금지된 오용(Out-of-Scope), 하위 집단별 성능 지표, 알려진 한계 명시.
  * **영향평가 (DPIA / AIA / FRIA)**: 개인정보(DPIA), 알고리즘 전반(AIA), 기본권 영향(FRIA — EU AI Act 고위험 의무).
"""

DOMAIN4_MD = r"""# 🛡️ Domain 4. 프로덕션 배포 · 에이전트 보안 · 모니터링 및 사고 대응 (Governing AI Deployment)

> **학습 목표**: 서드파티 AI 조달 계약부터 안전한 점진적 출시, 인간 감독(HITL) UX 설계, OWASP LLM/Agentic AI 보안 방어, Day-2 드리프트 감시 및 긴급 Kill-Switch까지 운영 거버넌스를 완벽히 설계할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/06-llm-agent-security.svg" alt="LLM 및 Agentic AI 심층 방어 파이프라인: 입력 가드레일, RAG ACL, Contextual Grounding, Deterministic Policy Engine, Step-Up Auth, Kill-Switch" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 6] LLM &amp; Agentic AI 심층 방어 아키텍처 (Defense-in-Depth)</strong> — 확률적 LLM에 보안 판단을 맡기지 않고 입력 격리·RAG 권한 필터·출력 사실성 검증·결정론적 실행 통제를 다층으로 배치합니다.</figcaption>
</figure>

---

## 4.1 서드파티 AI 조달 및 벤더 거버넌스 (Third-Party AI Risk)

AI PM이 외부 모델 API(OpenAI, Anthropic, AWS Bedrock 등)나 AI SaaS를 도입할 때 **계약서에 반드시 확인해야 할 5대 필수 조항**:
1. **Zero Base-Model Training & Zero-Data-Retention (ZDR)**: 당사의 입출력 프롬프트와 고객 데이터가 벤더의 파운데이션 모델 재학습에 **절대 사용되지 않으며** 로그도 즉시 파기됨을 계약으로 보장.
2. **Copyright Indemnity (저작권 면책)**: 벤더 모델이 생성한 결과물로 제3자 저작권 소송이 발생했을 때 벤더가 법적 방어·배상을 책임지는 조항.
3. **Sub-processor & Data Residency**: 데이터가 어느 국가 리전(예: EU/서울 리전)에서 처리되며 어떤 하위 벤더로 넘어가는지 명시.
4. **Model Deprecation & Drift 통지**: 벤더가 기반 모델 버전을 몰래 교체(Silent Model Update)하거나 종료할 때 사전 통지 기한 보장.
5. **감사권 및 사고 통지 SLA**: 보안 사고 발생 시 24~72시간 내 통지 의무.

---

## 4.2 안전한 출시 전략 & 인간 감독(HITL) UX 설계

* **Shadow Deployment (섀도우 배포)**: 실제 고객에게 노출하지 않고 프로덕션 트래픽을 복제(Mirroring)해 신규 모델의 지연시간·환각·편향을 무위험 비교 검증.
* **Canary Rollout + Automated Rollback**: 전체 트래픽의 1~5%에만 먼저 적용하고, 오류율·환각 지표가 임계치를 넘으면 자동 롤백.
* **Confidence-Based HITL vs Automation Bias (자동화 편향)**:
  * 모든 건을 사람이 100% 수동 검수하면 확장성이 무너집니다. **신뢰도 임계치 미달(예: <85%) 또는 고위험 예외 건만 인간 전문가에게 라우팅**하는 것이 정답입니다.
  * **Rubber-Stamping(무비판적 도장 찍기) 방지**: 검수자가 피로와 AI 맹신으로 1초 만에 승인 버튼만 누르는 현상을 막기 위해, **AI 확신도 숨기기 · 원문 근거 단락 클릭 강제(Cognitive Friction) · 블라인드 오답 샘플 삽입 감사**를 UI/프로세스에 녹여야 합니다.

---

## 4.3 OWASP Top 10 for LLM & Agentic AI 핵심 위협과 방어

| 공격 유형 | 공격 메커니즘 | 실전 방어 아키텍처 (Green Flag) |
| :--- | :--- | :--- |
| **Direct / Indirect Prompt Injection** | 사용자가 직접 탈옥하거나, AI가 읽은 **외부 이메일·PDF·웹페이지 안에 숨겨진 악성 지시**가 실행됨 | 시스템 지시와 외부 데이터 경계 분리(**Spotlighting/Delimiters**), 입출력 가드레일, 에이전트 권한 격리 |
| **Excessive Agency (과도한 대행 권한)** | 자율 에이전트에 DB 쓰기·환불·이메일 발송 전체 권한을 주어 인젝션 시 대형 사고 발생 | **최소 권한 원칙(PoLP, 기본 Read-Only)** + 고위험 작업(예: \$500 초과 환불) 시 **결정론적 정책 엔진 & Step-Up 인간 승인** 강제 |
| **RAG ACL Leak (검색 권한 누수)** | 벡터 DB에 전사 문서를 다 넣어두어 일반 직원 챗봇이 임원 급여·인사 기밀을 검색해 답변 | 벡터 검색 쿼리 단계에서 호출 사용자의 **Document-Level RBAC/ACL 사전 필터링** 강제 |
| **Hallucination & Grounding Failure** | 근거 없는 약관·법률·의료 정보를 자신감 있게 생성 | **Contextual Grounding Check**(검색 문서 근거 대조) + **Automated Reasoning**(정책 논리 검증) + 출처 인용 UI |
| **Data Poisoning / Model Inversion** | 오픈소스 데이터셋 백도어 주입 / API 반복 질의로 학습 데이터 개인정보 복원 | 출처 서명 + Golden Validation Set 검증 / **Differential Privacy**, 출력 Logits 제한, Rate Limiting |

---

## 4.4 Day-2 운영 모니터링 · Kill-Switch · 규제 사고 보고

* **Data Drift vs Concept Drift**:
  * **Data (Covariate) Drift**: 입력 데이터 분포가 바뀜 (예: 신규 20대 고객층 급증으로 과거 40대 중심 학습 데이터와 괴리).
  * **Concept Drift**: 입력과 정답 간의 **근본 관계 자체가 변함** (예: 팬데믹·금리 급등으로 과거 소비 패턴의 의미가 완전히 바뀜) ➔ 정기 재학습(Retraining) 및 임계치 재보정 필수.
* **Kill-Switch & Circuit Breaker**: 프로덕션 AI가 심각한 환각·기밀 유출·토큰 비용 폭주를 일으킬 때 **코드 재배포 없이 1초 내 AI 경로를 차단하고 기존 안전한 결정론적 규칙/상담원으로 우회(Graceful Degradation)** 하는 비상 스위치.
* **법정 사고 보고 기한 (실무 & AIGP 필수 암기!)**:
  * **GDPR & 한국 PIPA (개인정보 유출)**: 인지 후 **72시간 이내** 감독기구 보고.
  * **EU AI Act (고위험 AI 중대 사고)**: 일반 중대 사고 **최대 15일**, 사망 사고 **10일**, 광범위 침해/핵심 인프라 중단은 **2일 이내** 관할 당국 통보!
"""
