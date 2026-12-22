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


---

## 7. EU AI Act 조항별(Articles) 정밀 실무 매핑

AIGP 시험과 글로벌 컴플라이언스 실무에서는 막연한 원칙이 아니라 **정확한 법 조항(Article)과 의무 주체(Provider vs Deployer), 그리고 기한** 을 연결하는 능력이 요구됩니다.

### 7.1 EU AI Act 핵심 조항 치트시트

| 조항 (Article) | 적용 대상 / 주체 | 핵심 법적 요구사항 & 실무 산출물 | 위반 시 제재 / 주의점 |
| :--- | :--- | :--- | :--- |
| **Art. 2 (Scope)** | 전 세계 기업 | AI 시스템이 EU 시장에 출시되거나 **AI 출력물이 EU 내에서 사용되면 본사 위치와 무관하게 역외 적용** (국방·순수 R&D·개인 비상업 사용은 제외) | EU 외 기업도 역외 적용 회피 불가 |
| **Art. 4 (AI Literacy)** | **Provider & Deployer 모두** | AI를 운영하는 직원·대리인이 기술 역량·위험·한계를 이해하도록 충분한 AI 리터러시 교육 보장 | 2025년 2월 최우선 발효 |
| **Art. 5 (Prohibited AI)** | 모든 주체 | 잠재의식 조작, 취약계층 악용, 사회 신용 점수, 예측 치안(프로파일링 단독), **무차별 얼굴 스크래핑**, **직장/학교 감정 인식**, 민감 속성 생체 분류, 공공 실시간 원격 생체인식(엄격한 법집행 예외 외 금지) | **최대 €3,500만 또는 글로벌 매출 7%** |
| **Art. 6 & Annex III (High-Risk)** | Provider & Deployer | 생체인식, 핵심 인프라, 교육, **채용/인사**, 필수 민간/공공 서비스(**신용/보험**), 법집행, 이민, 사법 | 예외 조항(단순 보조 작업) 주장 시에도 **EU DB 등록 및 근거 문서화 필수** |
| **Art. 9–15 (High-Risk Requirements)** | **Provider** (개발/출시자) | Art.9 위험관리시스템, Art.10 데이터 거버넌스(대표성·비편향), Art.11 기술문서(Annex IV), Art.12 자동 로깅, Art.13 투명성·사용설명서, **Art.14 인간 감독**, Art.15 정확성·견고성·사이버보안 | **최대 €1,500만 또는 글로벌 매출 3%** |
| **Art. 25 (Value Chain Shift)** | **Deployer → Provider 전환** | Deployer가 고위험 AI에 **자사 상표 부착**, 의도된 목적을 고위험으로 변경, 또는 **실질적 수정(Substantial Modification)** 시 Provider 의무 전액 승계 | 미세조정·용도 변경 시 법적 지위 격상 함정! |
| **Art. 26 & 27 (Deployer & FRIA)** | **Deployer** (도입 운영자) | 사용설명서 준수, 입력 데이터 적정성, 인간 감독자 배정, 노동자 대표 사전 고지, 로그 보관(최소 6개월), **Art. 27 기본권 영향평가(FRIA — 공공/은행/보험)** | DPIA와 중복되는 부분 보완 연계 가능 |
| **Art. 50 (Transparency)** | Provider & Deployer | 챗봇 AI 상호작용 고지, 합성 오디오/이미지/영상 기계 판독 **워터마크/라벨링**, 감정인식·생체분류 고지, 딥페이크·공공관심사 텍스트 공개 | **Limited Risk 핵심 의무** |
| **Art. 51–55 (GPAI)** | **GPAI Provider** | 일반 GPAI(기술문서, 저작권 TDM 정책, 학습데이터 요약 공개) + **$10^{25}$ FLOPs 초과 Systemic Risk GPAI**(레드티밍, 시스템 리스크 완화, 중대 사고 보고, 사이버보안) | 오픈소스 GPAI도 **Systemic Risk** 해당 시 면제 불가! |
| **Art. 73 (Serious Incidents)** | 고위험 AI Provider | 중대 사고 인지 시 **광범위 침해/인프라 2일, 사망 10일, 일반 중대사고 15일 이내** 시장감시당국 보고 | GDPR(72시간)과 기한 구분 필수 |

---

## 8. ISO/IEC 42001 (AIMS) 조항 4–10 & NIST AI 600-1 통합 실전 Lab

국제 표준은 서로 대립하는 것이 아니라, **ISO/IEC 42001 (인증 가능한 경영시스템 뼈대) + NIST AI RMF 1.0 & AI 600-1 (기술적 리스크 실행 지침)** 을 결합해 단일 감사 체계를 구축하는 것이 정석입니다.

### 8.1 ISO/IEC 42001 PDCA × NIST AI RMF × Annex A 교차 매핑

| ISO 42001 PDCA 조항 | 핵심 요구사항 & 산출물 | 대응 NIST AI RMF 1.0 기능 | Annex A 대표 통제 영역 |
| :--- | :--- | :--- | :--- |
| **Plan (조항 4, 5, 6)** | 조직 맥락, 이해관계자, **AI Policy**, AI 리스크 평가/영향평가 절차, **SoA(적용성 선언서)** | **GOVERN** + **MAP** | A.2(정책), A.3(내부 조직/역할), A.5(AI 시스템 영향평가) |
| **Do (조항 7, 8)** | AI 리터러시 교육(역량), 데이터/모델 수명주기 통제 실행, 벤더 관리, 문서화 | **MAP** + **MEASURE** + **MANAGE** | A.4(자원), A.6(수명주기), A.7(데이터), A.8(투명성), A.10(제3자) |
| **Check (조항 9)** | KPI/KRI 모니터링(드리프트·편향), **내부 감사(3차 방어선)**, 경영진 검토 | **MEASURE** + **MANAGE** | 정기 성과 측정, 부적합 탐지 |
| **Act (조항 10)** | 부적합 시정 조치(CAPA), Kill-Switch 사후 개선, AIMS 지속 고도화 | **MANAGE** + **GOVERN** | 시정 조치 및 피드백 루프 |

### 8.2 NIST AI 600-1 (Generative AI Profile) 12대 특화 리스크 요약

NIST는 2024년 NIST AI RMF 1.0을 생성형 AI(LLM/멀티모달)에 맞게 확장한 **NIST AI 600-1** 에서 기존 ML에 없던 12대 고유 리스크를 정의했습니다:
1. **CBRN(화생방핵) 정보 및 위험 물질**, 2. **Confabulation (환각/작화)**, 3. **사이버 공격 촉진**, 4. **데이터 프라이버시(암기 유출)**, 5. **환경 영향(전력/물 소비)**, 6. **인간-AI 상호작용(과신·의존)**, 7. **정보 무결성(딥페이크·허위정보)**, 8. **정보 보안(Prompt Injection 등)**, 9. **지식재산권(저작권 침해)**, 10. **유해/편향 콘텐츠(Hate/Toxicity)**, 11. **가치 사슬 및 컴포넌트 통합(공급망)**, 12. **유해/위험 출력 증폭**.

---

## 9. 한국 AI 기본법 · PIPA 제37조의2 · 미국 주법 · IP 법리 심화 비교

### 9.1 자동화된 결정 및 고영향 AI 권리 비교표

| 비교 항목 | 🇪🇺 GDPR Art. 22 & EU AI Act | 🇰🇷 한국 PIPA 제37조의2 & AI 기본법 | 🇺🇸 미국 (NYC LL 144 · Colorado · FTC) |
| :--- | :--- | :--- | :--- |
| **자동화 결정 거부권** | 법적/중대 영향 미치는 완전 자동화 결정 거부권 + 인간 개입·설명·이의제기 요구권 (Art. 22) | **개인정보보호법 제37조의2**: 완전히 자동화된 결정 거부권 + **인간에 의한 재처리·설명 요구권** (이미 시행!) | 연방 일반법은 없으나 **Colorado AI Act** 등에서 고위험 불리한 결정 시 이의제기·정정 권리 보장 |
| **고위험 / 고영향 AI** | Annex III 8대 영역: 적합성 평가, CE 마킹, **FRIA(Art. 27)** 의무 | 생명·신체·기본권 중대 영향 영역(**고영향 AI**): 사전 이용자 고지, 위험관리·영향평가·인간 관리감독 | 분야별 규제: **NYC LL 144**(채용 AEDT 연간 독립 편향 감사 + 요약 공개), **EEOC/FTC** 차별·기만 제재 |
| **생성형 AI 투명성** | AI 챗봇 고지 + 합성물 기계 판독 워터마크 (Art. 50) | AI 기본법상 **생성형 AI 결과물임을 명확히 고지/표시(워터마크 등)** 의무 | 주별 딥페이크/선거법 및 FTC 기만 광고 단속 (FTC Act Section 5) |
| **학습 데이터 저작권** | **EU DSM 지침 Art. 4**: 저작권자가 `robots.txt` 등으로 **TDM Opt-out** 명시 시 상업적 학습 금지 | 저작권법 공정이용 및 TDM 예외 범위 입법·판례 논의 진행 중 | **미국 저작권법 4대 Fair Use 요소** (변형적 이용 여부, 시장 대체 효과 등) 중심 소송 진행 중 |

---

## 10. Domain 2 규제 충돌 트러블슈팅 & AIGP 고난도 함정

### 10.1 다국적 규제 대응 트러블슈팅

| 상황 / 딜레마 | 법리적 충돌 포인트 | 해결 전략 (Green Flag) |
| :--- | :--- | :--- |
| **외부 SaaS 벤더의 범용 AI 모델을 가져와 당사 의료 진단용으로 파인튜닝하고 자사 로고를 붙여 EU 병원에 판매함** | 원래 Deployer였으나 용도 변경 + 상표 부착 + 실질적 수정 발생 | **EU AI Act Art. 25에 의해 `Provider` 로 격상됨**을 즉시 인식하고 Annex IV 기술문서·적합성 평가·CE 마킹·QMS 구축 진행 |
| **오픈소스 GPAI 가중치를 다운로드받아 사용하려는데, 해당 모델 학습량이 $10^{25}$ FLOPs를 초과함** | 일반 오픈소스 모델은 일부 GPAI 투명성 의무 면제 규정이 있으나... | **Systemic Risk ($10^{25}$ FLOPs 초과) GPAI는 오픈소스여도 면제되지 않음!** 적대적 평가·사고 보고·사이버보안 의무 적용 확인 |
| **마케팅팀이 생성형 AI로 만든 광고 이미지에 인간의 수정 없이 그대로 독점 저작권 등록을 신청함** | 순수 AI 자동 생성물은 인간 저작자(Human Authorship) 부재 | USCO 등 주요국 기준 저작권 보호 불가. **인간의 실질적 창작 편집·배치 기여를 결합·기록**하고, 타인 권리 침해 방어용 **Copyright Indemnity** 확보 |
| **회사가 ISO/IEC 42001 인증을 획득했으니 EU AI Act 고위험 적합성 평가도 자동 면제된다고 보고함** | 민간 국제 표준 인증 vs 강행 공법 규제 차이 | ISO 42001은 훌륭한 거버넌스 뼈대지만 **EU AI Act 법적 적합성 평가/CE 마킹을 자동 대체하지 않음** (병행 충족 필요) |


---

## 11. 실전 엔드투엔드 케이스 스터디: 다국적 채용 AI 플랫폼 컴플라이언스 아키텍처

### 11.1 시나리오 요구사항
- **서비스**: EU(독일·프랑스), 미국(뉴욕·콜로라도), 대한민국 기업 고객에게 AI 기반 서류 스크리닝 및 화상 면접 요약 솔루션을 제공하는 SaaS.
- **기능 제안**: 마케팅팀이 "면접 영상에서 지원자의 눈 맞춤과 미소를 분석해 '진정성 및 열정 점수'를 매기는 감정 인식 기능"을 추가하자고 제안함.

### 11.2 글로벌 법제 통합 판정 & 아키텍처 처방

| 기능 / 요구사항 | EU AI Act 판정 | 미국(NYC/CO) & 한국 판정 | 최종 거버넌스 처방 (Go / No-Go) |
| :--- | :--- | :--- | :--- |
| **1. 면접 영상 표정 기반 감정 인식 점수화** | **Art. 5 금지 AI (직장·교육기관 감정 인식 전면 금지)** — 위반 시 최대 €35M / 7% | 한국 PIPA/인권침해 및 미국 ADA 차별 소송 리스크 극대 | **즉시 `NO-GO` (기능 전면 폐기)** — 의료·안전 목적 외 직장 내 감정 인식은 어떤 가드레일로도 합법화 불가! |
| **2. AI 이력서 스크리닝 & 순위 추천** | **Annex III 고위험 AI (채용)** — Art. 9~15 Provider 의무 + 고객사(Deployer) Art. 26 고지 의무 | **NYC Local Law 144** (연간 독립 편향 감사 + 요약 공개) + **Colorado AI Act** (합리적 주의 의무) + **한국 AI 기본법 고영향 AI & PIPA 제37조의2** | **`GO` (조건부 승인)**: ① 적합성 평가·Annex IV·CE 마킹·EU DB 등록, ② 연간 독립 편향 감사(AIR >= 0.80) 결과 웹 공개, ③ 지원자 사전 고지 및 **인간 최종 심사(완전 자동 탈락 금지)** |
| **3. 면접 음성→텍스트 요약 챗봇** | **Art. 50 제한적 위험** (AI 생성·상호작용 고지 및 워터마크) | PIPA 개인정보 처리방침 및 녹음 동의 | **`GO`**: 면접 시작 시 AI 녹취·요약 고지, ZDR LLM 사용, 지원자 열람/정정권 보장 |
| **4. 고객사가 당사 모델을 자체 데이터로 대폭 파인튜닝해 재판매** | **Art. 25 실질적 수정(Substantial Modification)** | — | 계약서에 "고객사가 용도 변경/대폭 수정 시 **Provider 법적 의무가 고객사로 승계됨**" 을 명시하고 기술문서 제공 범위 분리 |

### 11.3 AIGP Domain 2 자가 점검 체크리스트 (Self-Check)

- [ ] **EU AI Act Art. 5 금지 8대 행위**(특히 직장/학교 감정인식, 사회 신용 점수, 무차별 얼굴 스크래핑)와 과징금(**€35M / 7%**)을 정확히 구분할 수 있는가?
- [ ] **Deployer가 Provider로 승격되는 3가지 조건**(자사 상표 부착, 고위험 목적 변경, **Substantial Modification**)을 즉답할 수 있는가?
- [ ] **ISO/IEC 42001(인증 가능 AIMS, SoA 38개 통제)** vs **ISO/IEC 23894(리스크 지침)** vs **NIST AI RMF 1.0 & AI 600-1(자율 프레임워크)** 의 차이를 설명할 수 있는가?
- [ ] **GDPR Art. 22 / 한국 PIPA 제37조의2**(자동화 결정 거부·설명·인간 개입 요구권)와 **TDM Opt-Out / Copyright Indemnity** 를 매칭할 수 있는가?


### 11.4 글로벌 주요 AI 규제 시행 타임라인 & 실무 준비 우선순위

| 규제 / 표준 | 주요 발효 마일스톤 | 기업이 지금 당장 완료해야 할 우선 과제 |
| :--- | :--- | :--- |
| **GDPR (Art. 22 / 35) & 한국 PIPA (제37조의2)** | **현재 전면 시행 중** | 완전 자동화 결정에 대한 **인간 재검토/설명 요구권 UI** 및 **DPIA** 즉시 구비 |
| **NYC Local Law 144** | **현재 전면 시행 중** | 뉴욕시 지원자 대상 채용 AEDT 도구 **연간 독립 편향 감사 및 요약 웹 게시** |
| **EU AI Act — 금지 AI (Art. 5) & AI 리터러시 (Art. 4)** | **2025년 2월 발효** | 직장/학교 감정 인식 등 금지 AI 즉시 폐기 + 전 직원 **AI 리터러시 교육 이수 증적** 확보 |
| **EU AI Act — GPAI 의무 (Art. 51–55)** | **2025년 8월 발효** | 파운데이션 모델 공급자 기술문서·TDM 옵트아웃 정책·학습데이터 요약 확인 |
| **EU AI Act — 고위험 AI (Annex III) & FRIA** | **2026년 8월 본격 적용** *(일부 Annex I 제품 2027년 8월)* | 고위험 시스템 **적합성 평가·CE 마킹·Annex IV 기술문서·FRIA·EU DB 등록** 완료 |
| **한국 AI 기본법 & Colorado AI Act** | **2026년 단계적 시행** | 고영향 AI 사전 고지/위험관리, 생성형 AI 결과물 표시(워터마크), 합리적 주의 의무 통합 |


### 11.5 EU AI Act 고위험 AI 적합성 평가(Conformity Assessment) 2가지 경로

- **경로 A — 내부 통제 기반 자가 적합성 평가 (Annex VI)**: Annex III의 일반 고위험 영역(채용, 신용평가, 교육 등 — 생체인식 제외)은 공급자가 QMS(품질관리시스템)와 Annex IV 기술문서를 완비해 자체 적합성 선언서(EU Declaration of Conformity) 및 CE 마킹을 부착할 수 있습니다.
- **경로 B — 제3자 인증기관(Notified Body) 참여 평가 (Annex VII)**: 원격 생체인식 시스템이나 Annex I 제품 안전 법령(의료기기 MDR 등) 대상 고위험 AI는 반드시 지정된 외부 **Notified Body** 의 심사를 통과해야 시장 출시가 가능합니다.

---

## 12. EU AI Act 금지(Art. 5) · 고위험(Annex I/III) · 투명성(Art. 50) · 과징금 3단계 정밀 해부 및 자동 판정 Decision Tree

EU AI Act를 실무와 시험에서 정확히 적용하려면 조항을 추상적으로 외우는 것이 아니라 **Art. 5(금지) → Art. 6(고위험 Annex I/III + Art. 6(3) 예외) → Art. 51~55(GPAI) → Art. 50(투명성) → Art. 99(과징금)** 순서로 판정하는 결정론적 의사결정 트리를 체화해야 합니다.

### 12.1 EU AI Act 위험 등급 판정 Decision Tree & 법적 분기표

```text
[신규 AI 유스케이스 EU 시장 출시/운영 검토]
  │
  ├─ Q1. Art. 5 금지된 AI 관행 8가지에 해당하는가?
  │      (사회적 신용평가 / 취약성·잠재의식 조작 / 프로파일링 단독 범죄예측 /
  │       무차별 안면인식 스크래핑 / 직장·교육 감정인식[의료·안전 제외] /
  │       민감특성 추론 생체범주화 / 실시간 원격 생체인식[엄격 예외 외])
  │      └─ YES ──▶ [수용 불가 위험: 전면 출시 금지] (위반 시 최대 €35M 또는 전 세계 매출 7%)
  │
  ├─ Q2. Art. 6(1) Annex I(의료기기 MDR·차량·기계류 등 EU 제품안전 조화법령)의 안전 부품인가?
  │      └─ YES ──▶ [고위험 AI — Annex I] (Notified Body 제3자 심사, 2027.08 적용)
  │
  ├─ Q3. Art. 6(2) Annex III 8대 고위험 영역(생체인식·핵심인프라·교육·고용·신용/보험·법집행·이민·사법)에 해당하는가?
  │      ├─ NO ──▶ Q4로 이동
  │      └─ YES ─▶ Art. 6(3) 예외 테스트:
  │                 - 자연인 프로파일링(Profiling)을 수행하는가? ─▶ YES면 [무조건 고위험!]
  │                 - 단순 절차 보조·기존 인간 판단 개선·패턴 탐지(중대 위험 없음)인가?
  │                 └─ 예외 미충족 ──▶ [고위험 AI — Annex III] (Art. 9~15 + CE 마킹 + FRIA, 2026.08 적용)
  │
  ├─ Q4. 범용 AI 모델(GPAI) 자체를 공급하는가?
  │      ├─ 학습 연산량 > 10^25 FLOPs? ─▶ [시스템적 위험 GPAI] (Art. 55 적대적 평가·사고보고·사이버보안)
  │      └─ 일반 GPAI ─────────────────▶ [일반 GPAI] (Art. 53 기술문서·TDM Opt-Out 정책·학습데이터 요약)
  │
  └─ Q5. Art. 50 투명성 의무 대상인가? (챗봇 상호작용 / 딥페이크 / 합성 미디어 / 일반 감정·생체분류)
         ├─ YES ──▶ [제한적 위험] (AI 상호작용 고지 + C2PA/비가시적 워터마크 표기)
         └─ NO  ──▶ [최소 위험] (강제 의무 없음, Art. 4 AI 리터러시 및 자발적 행동강령 권장)
```

### 12.2 EU AI Act 행정 과징금 3단계(Art. 99) 및 중소기업(SME) 특례

| 과징금 등급 | 위반 조항 및 내용 | 일반 대기업 상한 (둘 중 **더 높은 금액**) | SME / 스타트업 상한 (둘 중 **더 낮은 금액**) |
| :--- | :--- | :---: | :---: |
| **Tier 1 (최고)** | **Art. 5 금지 AI 관행** 위반 (직장 감정인식, 사회적 신용평가 등) | **€35,000,000** 또는 전 세계 매출 **7%** | €35M vs 매출 7% 중 **더 낮은 금액** |
| **Tier 2 (중대)** | 고위험 AI 의무(Art. 9–15, 26–27 FRIA), GPAI 의무(Art. 53/55), **Art. 50 투명성 의무** 위반 | **€15,000,000** 또는 전 세계 매출 **3%** | €15M vs 매출 3% 중 **더 낮은 금액** |
| **Tier 3 (정보)** | Notified Body 또는 국가 시장감시당국에 부정확·불완전·오도하는 정보 제공 | **€7,500,000** 또는 전 세계 매출 **1.5%** | €7.5M vs 매출 1.5% 중 **더 낮은 금액** |

- **주의할 실무 포인트**: 연방/역내 **EU 공공기관(Union Institutions)** 에 대해서도 별도 과징금(최대 €1.5M / €750K)을 EDPS(유럽데이터보호감독관)가 부과할 수 있으며, **Art. 50(생성형 AI 워터마크·챗봇 고지)** 위반은 고위험이 아니더라도 Tier 2(3%) 과징금 구간에 속한다는 점이 시험에 자주 출제됩니다.

---

## 13. 미국 연방/주법 및 아시아(한국 · 일본 · 중국) 글로벌 규제 비교 매트릭스

단일 국가 규제만 맞추면 다른 시장에서 불법이 되는 **다국적 규제 모자이크(Regulatory Patchwork)** 현상이 심화되고 있습니다. 아래 매트릭스는 AIGP Domain 2가 요구하는 **미국 연방·주법 및 아시아 주요국 규제** 의 핵심 차별점을 비교합니다.

### 13.1 미국 연방 · 주법 AI 규제 정밀 비교표

| 법령 / 지침 | 관할권 & 적용 대상 | 핵심 법적 의무 (Mandatory Obligations) | 제재 / 집행 특징 |
| :--- | :--- | :--- | :--- |
| **OMB Memo M-24-10 / M-25-21** | 미국 연방 행정기관 (및 연방 조달 벤더 간접 영향) | **CAIO(최고AI책임자)** 지정; 권리·안전 영향 AI에 대해 **AIA, 편향 테스트, 인간 감독, 공공 인벤토리 공개** 등 최소 위험관리 관행 미충족 시 사용 중단 | 연방 조달 계약(FAR)을 통해 GovTech 민간 기업에 사실상 강제 |
| **NYC Local Law 144 (AEDT)** | 뉴욕시 거주자 채용·승진에 쓰이는 자동화 고용 도구 | **연간 독립 편향 감사(Independent Bias Audit)** 실시(성별·인종·교차집단 Impact Ratio), 감사 요약 웹사이트 공개, **10영업일 전** 지원자 고지 및 대안 경로 안내 | 위반 1일/건당 **$500~$1,500** 민사 제재금 (시행 중) |
| **Colorado AI Act (SB 24-205)** | 콜로라도주 고위험 AI 개발자 & 배포자 | **합리적 주의 의무(Duty of Reasonable Care)**, 위험관리 프로그램, 연간 **영향평가**, 소비자 사전 고지 및 불리한 결정 시 **인간 검토 이의제기권** + 주 법무장관 보고(90일 내 차별 발견 시) | **콜로라도 법무장관(AG) 전속 집행** (개인 사적 소송권 Private Right of Action 없음) |
| **California AB 2013 & SB 942** | 캘리포니아 공개 생성형 AI 개발자 (SB 942는 MAU 100만+) | **AB 2013**: 학습 데이터셋 출처·규모·유형·개인정보/저작권 데이터 여부 고수준 요약 웹사이트 공개; **SB 942**: 무료 AI 탐지 도구 + 비가시적/명시적 워터마크 제공 | 소비자 기만·불공정 경쟁법 집행 연계 (2026년 순차 시행) |
| **Utah AI Policy Act** | 유타주 소비자 상대 생성형 AI 배포 기업 | 소비자 상호작용 시 AI 사용 고지; **"AI가 뱉은 말이라 회사 책임이 없다"는 항변 원천 봉쇄**; AI Learning Lab 규제 샌드박스 운영 | 소비자보호국(DCP) 행정 제재 및 민사 손해배상 |
| **FTC / EEOC 기존법 집행** | 미국 전역 모든 기업 | 허위·과장 AI 마케팅(AI Washing) 금지, 편향/부당 AI 모델에 대해 **Algorithmic Disgorgement(모델·데이터 강제 폐기)** 명령, EEOC Title VII(80% 룰) 집행 | 연방 별도 AI법 없이도 가장 강력한 즉각적 법 집행 |

### 13.2 아시아 주요국(한국 · 중국 · 일본) AI 규제 비교표

| 국가 / 법령 | 규제 철학 & 모델 | 핵심 의무 및 특이사항 | 다국적 기업 실무 대응 포인트 |
| :--- | :--- | :--- | :--- |
| **한국 AI 기본법** *(고영향·생성형 AI)* | EU식 위험 기반 + 산업 진흥 균형 | **고영향 AI** 사전 고지·위험관리·이용자 보호 및 **생성형 AI** 결과물 표시(워터마크) 의무; 국내 대리인 지정; **PIPA 제37조의2** 와 결합해 자동화 결정 거부·설명 요구권 보장 | 한국어 LLM·채용/금융 AI 서비스 시 고영향 AI 해당 여부 판정 및 생성물 워터마크/고지 UI 필수 |
| **중국 CAC 생성형 AI 잠행방법 & 알고리즘 규정** | **사전 등록·콘텐츠 통제형** | 대중 대상 생성형 AI 출시 전 **국가 알고리즘 등록(Filing)** 및 **보안평가** 통과 필수; 학습 데이터 적법성, 합성 콘텐츠 이중 워터마크, 이용자 실명 인증 | 중국 본토 B2C AI 출시 시 본사 모델 직결 불가 → 중국 현지 등록 모델/인프라 분리 운영 필수 |
| **일본 AI 추진 전략 & AI 사업자 가이드라인** | **연성 규범·친혁신 자율 규제** | 총무성·경산성 통합 **AI 사업자 가이드라인** 으로 위험 관리·투명성 권고; 저작권법 제30조의4(폭넓은 TDM 예외, 단 저작권자 이익 부당 해침 예외) | OECD/히로시마 프로세스와 정합성 유지하되, EU/미국 진출 제품에는 일본 기준만으로 불충분함 유의 |

---

## 14. ISO/IEC 42001 (Annex A 38개 통제항목) × NIST AI RMF / 600-1 × SR 11-7 교차 매핑표 + Compliance-as-Code YAML 정책 Lab

다국적 감사에 대응할 때 각 프레임워크를 따로 관리하면 비용이 3배로 듭니다. 아래 교차 매핑표는 **ISO/IEC 42001 AIMS 인증을 뼈대로 삼아 NIST AI RMF 1.0, NIST AI 600-1(GenAI), 금융 SR 11-7을 한 번에 충족하는 통합 아키텍처** 입니다.

### 14.1 국제 표준 × 금융 MRM 교차 매핑 매트릭스

| 통제 도메인 | ISO/IEC 42001 Annex A (주요 통제군) | NIST AI RMF 1.0 / AI 600-1 | 금융 SR 11-7 (MRM) | CI/CD 자동화 증적 (CCM Artifact) |
| :--- | :--- | :--- | :--- | :--- |
| **AI 정책·조직·책임** | **A.2 (Policies)** · **A.3 (Internal Org)** | **GOVERN 1–2** (역할·책임·리스크 문화) | 거버넌스 헌장 · 모델 인벤토리 | `registry_id`, 단일 `accountable_owner`, AUP 서명 로그 |
| **자원·데이터 계보** | **A.4 (Resources)** · **A.7 (Data for AI)** | **MAP 2** · **AI 600-1 Data Privacy/IP** | 입력 데이터 품질·대표성 검증 | `Datasheet.json`, TDM Opt-Out 필터 로그, `AI-BOM` |
| **영향평가·문서화** | **A.5 (Assessing Impacts)** · **A.8 (Transparency)** | **MAP 1, 3, 5** (맥락·혜택/피해 매핑) | 개념적 타당성(Conceptual Soundness) | `FRIA_DPIA.json`, `Model_Card.md`, Art. 50 고지 UI |
| **수명주기·검증·보안** | **A.6 (AI System Life Cycle)** | **MEASURE 1–4** · **AI 600-1 CBRN/Confabulation** | **독립 유효성 검증(Effective Challenge)** | Fairness(AIR ≥ 0.80) 리포트, Red Team ASR=0%, Eval Harness |
| **운영·모니터링·제3자** | **A.9 (Use of AI)** · **A.10 (Third-Party)** | **MANAGE 1–4** (모니터링·사고대응·벤더) | **Ongoing Monitoring** & 벤더 MRM 실사 | PSI/Concept Drift 경보, ZDR 계약서, `Kill-Switch` 드릴 로그 |

### 14.2 Compliance-as-Code 다국적 규제 게이트 YAML 정책 Lab

아래 선언적 정책(Policy-as-Code) 스키마는 배포 파이프라인(CI/CD)이 대상 관할권(`jurisdictions`)에 따라 EU AI Act, NYC LL 144, 한국 AI 기본법, ISO 42001 증적을 자동 검사해 미충족 시 빌드를 차단하는 실전 패턴입니다.

```yaml
# policy/aigov-multiregion-compliance.yaml
apiVersion: aigovernance.enterprise/v1
kind: MultiJurisdictionCompliancePolicy
metadata:
  policy_id: "POL-GLOBAL-2026-01"
  aligned_standards: ["ISO/IEC 42001:2023", "EU AI Act 2024/1689", "NIST AI 600-1", "SR 11-7"]

rules:
  - id: "EU-ART5-PROHIBITED-BLOCK"
    condition: "jurisdiction in ['EU', 'GLOBAL'] and use_case.category in ['social_scoring', 'workplace_emotion_recognition', 'untargeted_facial_scraping']"
    action: "DENY_DEPLOYMENT"
    severity: "CRITICAL"
    citation: "EU AI Act Art. 5 (Fine up to 7% / €35M)"

  - id: "EU-ANNEX-III-HIGH-RISK-GATES"
    condition: "jurisdiction in ['EU', 'GLOBAL'] and use_case.domain in ['employment', 'credit_scoring', 'essential_public_services', 'biometric_id']"
    require_artifacts:
      - "annex_iv_technical_documentation"
      - "fria_art27_signoff"
      - "eu_conformity_declaration_ce"
      - "event_logging_retention_min_6_months"
      - "hitl_override_ui_verified"
    action: "BLOCK_UNLESS_ALL_PRESENT"
    citation: "EU AI Act Art. 6, 9-15, 27, 47-48"

  - id: "US-NYC-LL144-AEDT-GATE"
    condition: "jurisdiction in ['US-NYC', 'US-ALL'] and use_case.domain == 'employment'"
    require_checks:
      - "independent_bias_audit_age_days <= 365"
      - "intersectional_impact_ratio >= 0.80"
      - "public_audit_summary_url_live == true"
      - "candidate_advance_notice_days >= 10"
    action: "BLOCK_UNLESS_ALL_PASSED"
    citation: "NYC Local Law 144 (AEDT)"

  - id: "GENAI-TRANSPARENCY-AND-WATERMARK"
    condition: "model.is_generative == true"
    require_checks:
      - "eu_art50_machine_readable_watermark == true"   # C2PA / SynthID
      - "kr_ai_basic_act_disclosure_banner == true"
      - "ca_ab2013_training_summary_published == true"
      - "vendor_zdr_and_tdm_optout_verified == true"
    action: "BLOCK_UNLESS_ALL_PASSED"
    citation: "EU AI Act Art. 50/53, Korea AI Basic Act, CA AB 2013"
```

---

## 15. 고난도 다국적 규제 충돌 사례 및 AIGP Domain 2 심층 시험 함정

### 15.1 다국적 규제 충돌 트러블슈팅 사례 2선

1. **사례 1 — EU 데이터 최소화(GDPR) vs 편향 감사용 민감정보 수집(EU AI Act Art. 10(5) & NYC LL 144)**:
   - *충돌*: GDPR 제9조는 인종·민족 등 민감정보(Special Category Data) 처리를 원칙적으로 금지합니다. 그런데 NYC Local Law 144와 EU AI Act 고위험 AI 공정성 검증은 인종·성별별 편향 측정을 요구합니다.
   - *해법*: EU AI Act **제10조 제5항(Art. 10(5))** 은 고위험 AI의 편향 탐지·시정에 엄격히 필요한 경우에 한해, **강력한 기술적·조직적 보호조치(가명화/암호화, 접근 통제, 편향 테스트 외 용도 재사용 금지, 감사 후 즉시 삭제)** 를 조건으로 민감정보 처리를 명시적으로 허용합니다. 단, 미국/유럽 모두 모델의 **입력 피처(Training Feature)로 직접 넣는 것이 아니라 사후 감사(Audit-only) 목적으로 분리 저장** 해야 합니다.
2. **사례 2 — 미국 "AI의 말을 법적으로 책임지지 않겠다" 면책 약관 vs 소비자 보호법**:
   - *충돌*: 북미 SaaS 스타트업이 AI 약관 요약 챗봇 이용약관에 *"AI 출력은 참고용이며 오류에 대해 회사는 책임을 지지 않음"* 이라고 적고 출시했으나, 유타주·캘리포니아·캐나다(Air Canada 판례)에서 소비자가 AI 챗봇의 잘못된 환불 안내를 믿고 손해를 입었습니다.
   - *해법*: **Utah AI Policy Act** 및 일반 소비자 기만 방지법상, 기업이 고객 응대 인터페이스로 AI를 배포한 이상 면책 문구로 법적 책임을 피할 수 없습니다. 기술적으로는 RAG Groundedness 검증과 확정적 약관 링크 제공으로 오답률을 제어하고, 법적으로는 AI 출력에 대한 책임 범위와 인간 상담원 에스컬레이션을 명확히 설계해야 합니다.

### 15.2 AIGP Domain 2 심층 시험 함정 (Red Flags vs Green Flags)

| 시험 함정 (Red Flag — 오답 유도 패턴) | 실제 AIGP 정답 원리 (Green Flag) |
| :--- | :--- |
| *"미국 본사 서버에서 모델을 돌리므로 EU AI Act 역외 적용 대상이 아니다."* | **Art. 2(1)(c) 역외 적용**: 모델 위치가 미국이어도 **출력물(Output)이 EU 내 자연인에게 사용** 되면 EU AI Act가 전면 적용됩니다. |
| *"오픈웨이트(Open-Weight) LLM을 가져다 자사 상표로 고위험 채용 서비스를 출시하면 원본 모델 개발자만 Provider다."* | **Art. 25 Provider 전환**: 고위험 용도 변경·상표 부착·중대 변경(Substantial Modification)을 한 기업이 **공급자(Provider)** 로 승격됩니다. |
| *"NYC Local Law 144 편향 감사는 벤더 내부 데이터 사이언티스트 팀이 매년 수행해 공시하면 충분하다."* | **독립 감사인 필수**: 벤더·고용주와 이해관계가 없는 **제3자 독립 감사인(Independent Auditor)** 만 법적 요건을 충족합니다. |
| *"EU AI Act Art. 50 생성형 AI 투명성 의무 위반은 고위험이 아니므로 과징금 대상이 아니다."* | **Art. 99 Tier 2 과징금**: Art. 50 투명성 의무 위반 역시 최대 **€15M 또는 전 세계 매출 3%** 과징금 구간에 해당합니다. |
| *"Annex III 고위험 영역에 속하더라도 '단순 보조'라고 자체 판단하면 프로파일링 AI도 예외를 적용받는다."* | **Art. 6(3) 단서 조항**: **자연인 프로파일링(Profiling)** 을 수행하는 AI는 예외 없이 **항상 고위험** 으로 분류됩니다. |

### 15.3 관할권별 사고·편향 보고 및 공개 의무 비교 치트시트 (Domain 2 Quick Reference)

다국적 AI 서비스를 운영할 때 규제기관마다 요구하는 보고 기한과 공개 대상이 다르므로 아래 매트릭스를 법무/사고대응 매뉴얼에 내장해야 합니다.

| 규제 체계 | 사전 공개 / 등록 의무 | 사후 사고 / 차별 보고 기한 | 미준수 시 핵심 리스크 |
| :--- | :--- | :--- | :--- |
| **EU AI Act** | 고위험 AI **EU Database 등록(Art. 49)** + CE 마킹 + FRIA 요약(공공/필수서비스) | 중대 사고 인지 후 **2일**(핵심인프라/광범위), **10일**(사망), **15일**(일반 중대사고) 내 시장감시당국 보고(Art. 73) | Tier 2 최대 **€15M / 3%**, Art. 5 금지 관행 최대 **€35M / 7%** |
| **Colorado AI Act** | 웹사이트에 고위험 AI 유형·알고리즘 차별 관리 방식·소비자 이의제기 경로 공개 | 알고리즘 차별 발견 또는 타 주 통보 시 **90일 이내** 콜로라도 법무장관(AG) 및 영향받는 개발/배포자 통지 | 콜로라도 법무장관(AG) 전속 집행 (소비자보호법 연계) |
| **NYC Local Law 144** | 최근 **1년 이내 독립 편향 감사 요약** 커리어 사이트 공개 + 지원자 **10영업일 전** 사전 고지 | 별도 사후 사고 보고 대신 미공개·미감사 도구 사용 시 일일/건당 적발 과태료 | 위반 1일/건당 **$500~$1,500** 민사 제재금 누적 |
| **한국 AI 기본법 / PIPA** | 고영향 AI 사용 사실 및 생성형 AI 결과물 표시 사전 고지; PIPA 제37조의2 기준·절차 공개 | 개인정보 유출 인지 후 **72시간 내** 개보위 신고 및 정보주체 통지(PIPA 제34조) | 시정명령·과태료 및 개인정보위 전체 매출액 최대 3% 과징금 |
