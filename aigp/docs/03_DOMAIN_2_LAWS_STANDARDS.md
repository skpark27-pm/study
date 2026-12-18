# ⚖️ Domain 2. 글로벌 AI 규제 · 법무 · IP 및 국제 표준 (Laws, Standards & Frameworks)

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


---

## 5. 실전 AIGP 거버넌스 프레임워크: EU AI Act 4단계 위험 등급 & 생애주기 게이트

| EU AI Act 등급 | 대표 AI 시스템 예시 | 핵심 법적 의무 & 위반 시 과징금 |
| :--- | :--- | :--- |
| **1. Unacceptable Risk (금지)** | 사회적 신용 점수(Social Scoring), 잠재의식 조작, 직장/학교 감정 인식, 무차별 얼굴 스크래핑 | **시장 출시·사용 전면 금지** (과징금 최대 **3,500만 유로** 또는 전 세계 매출 **7%**) |
| **2. High-Risk (고위험)** | 채용·승진 평가, 신용대출·보험 심사, 의료기기, 핵심 인프라(전력/수도), 법집행/출입국 | **Conformity Assessment + CE 마킹**, QMS, 기술 문서, 데이터 거버넌스, **Human Oversight**, **FRIA(배포자)**, EU DB 등록 (과징금 최대 **1,500만 유로 / 3%**) |
| **3. Limited Risk (투명성 의무)** | 챗봇(AI 상호작용 고지), 딥페이크/합성 미디어(워터마크·라벨링) | 사용자가 AI와 대화 중이거나 합성 콘텐츠임을 **명확히 고지(Transparency)** |
| **4. Minimal Risk (최소 위험)** | 스팸 필터, AI 비디오 게임, 추천 최적화 | 법적 강제 의무 없음 (자율 행동강령 권장) |

### 엔터프라이즈 AI 생애주기 5단계 Go/No-Go 거버넌스 게이트
1. **Gate 1 (Intake & Risk Triage)**: AI 사용 사례 등록 → EU AI Act 위험 등급 분류 + Shadow AI 여부 점검.
2. **Gate 2 (Data & Privacy Review)**: 학습 데이터 라이선스·저작권 확인, **DPIA(GDPR)** 및 PII 비식별화 검증.
3. **Gate 3 (Pre-Deployment Testing)**: 편향성/공정성 메트릭(Demographic Parity, Equalized Odds), **AI Red Teaming**, 환각률 검증.
4. **Gate 4 (Human Oversight & Release)**: **Human-in-the-Loop(HITL)** 승인 플로우, Model Card / Transparency Notice 발행, Kill-Switch 준비.
5. **Gate 5 (Post-Market Monitoring)**: 데이터/개념 드리프트 감시, 중대 사고 15일 내 규제기관 보고(EU AI Act Art. 73), 정기 재감사.


---

## 6. 실전 AIGP 글로벌 AI 규제 비교 매트릭스 (EU AI Act vs US NIST/State Laws vs ISO 42001)

| 비교 차원 | EU AI Act (법적 강제) | 미국 (NIST AI RMF · 주법: CO/CA/NYC) | ISO/IEC 42001 (국제 인증 표준) |
| :--- | :--- | :--- | :--- |
| **성격 / 구속력** | 역외 적용되는 **경성 법률(Hard Law)** (위반 시 최대 매출 7% 과징금) | NIST는 **자율 프레임워크(Soft Law)**, 콜로라도 AI Act·NYC Local Law 144(채용 편향 감사)는 **주/시 강제 법규** | 제3자 심사 인증이 가능한 **경영시스템 표준(AIMS)** |
| **핵심 접근법** | **위험 기반 4단계 분류** (금지 / 고위험 / 제한적 / 최소 위험) | **Govern – Map – Measure – Manage** 4대 순환 기능 | **PDCA 사이클** + 38개 Annex A 통제 항목 |
| **고위험 핵심 의무** | Conformity Assessment + CE 마킹 + FRIA + EU DB 등록 | 알고리즘 영향 평가(AIA) + 차별 방지 주의 의무 + 소비자 고지 | AI Policy + SoA(적용성 선언서) + 내부 감사 |
| **시험 핵심 함정** | EU 밖 미국/한국 기업이라도 **AI 출력물이 EU 내에서 사용되면 EU AI Act 적용 대상!** | NYC Local Law 144는 채용/승진 AEDT 도구에 대해 **연간 독립 편향 감사(Bias Audit) 및 결과 공개** 의무화 | ISO 42001은 GDPR/EU AI Act를 자동 면제해 주지 않으나 컴플라이언스 증적의 강력한 뼈대 제공 |
