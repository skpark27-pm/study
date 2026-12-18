# Domain 4: 장애 모델(CPACC) 및 글로벌 법규 (25%)

IAAP **CPACC (Certified Professional in Accessibility Core Competencies)** 커리큘럼과 2025–2026년 글로벌 규제 환경은 단순 코딩을 넘어 **"왜 접근성이 필요한가(장애 모델)", "어떻게 보편적으로 설계할 것인가(Universal Design)", "어떤 법적 의무를 지는가(Compliance)"**를 다룹니다.

---

## 1. 장애의 4대 이론적 모델 (Models of Disability)

| 모델명 | 핵심 관점 | 해결책의 초점 | 한계 및 현대적 평가 |
| :--- | :--- | :--- | :--- |
| **Medical Model** (의학적 모델) | 장애를 개인의 신체·정신적 **결함/질병**으로 봄 | 개인의 치료, 교정, 재활 | 사회적·환경적 장벽을 무시하고 개인에게 책임을 돌림 |
| **Social Model** (사회적 모델) | 장애는 개인이 아니라 **접근 불가능하게 설계된 환경과 태도**가 만듦 | 계단 대신 경사로, 웹사이트 키보드/대체텍스트 지원 | **현대 디지털 접근성의 핵심 철학** (단, 개인의 통증·의학적 니즈 간과 우려) |
| **Biopsychosocial Model** (WHO ICF) | 개인의 건강 상태(Bio) + 심리(Psycho) + 환경/사회적 장벽(Social)의 **상호작용** | 의학적 지원과 환경 개선의 통합 | WHO 국제기능분류(ICF)의 공식 표준 모델 |
| **Functional Solutions Model** | 장애의 원인이 아니라 **기능적 한계를 극복할 기술적 해법**에 집중 | 스크린리더, 보청기, 음성인식, 자동 자막 기술 | 실용적 혁신을 촉진하나, 접근성 없는 기본 설계를 방치할 위험 |

---

## 2. Universal Design vs Inclusive Design vs Accessibility

| 개념 | 핵심 철학 및 목표 | 실무 적용 예시 |
| :--- | :--- | :--- |
| **Accessibility (접근성)** | 장애인이 비장애인과 동등하게 접근·이용할 수 있도록 기술적 기준(WCAG) 충족 | 스크린리더용 ARIA, 4.5:1 명도 대비, 키보드 내비게이션 |
| **Universal Design (유니버설 디자인)** | 별도의 수정이나 특수 설계 없이 **모든 사람이 최대한 사용할 수 있는 단일 제품/환경** 설계 (7대 원칙) | 출입문 자동 슬라이딩 도어, 저상버스, 자막이 기본 켜진 공항 안내판 |
| **Inclusive Design (포용적 디자인)** | 한 가지 정답(One-size-fits-all)이 아니라 **다양한 사용자에게 맞춤형 옵션(Flexibility)** 제공 | 다크모드/고대비 모드 선택, 글자 크기 조절, 자막/수어/오디오 선택 제공 |

### Universal Design 7대 원칙 (Ronald Mace)
1. **공평한 사용 (Equitable Use)** / 2. **사용상의 유연성 (Flexibility in Use)** / 3. **간단하고 직관적인 사용 (Simple & Intuitive)** / 4. **인지 가능한 정보 (Perceptible Information)** / 5. **오류에 대한 포용력 (Tolerance for Error)** / 6. **적은 물리적 노력 (Low Physical Effort)** / 7. **접근과 사용을 위한 크기와 공간 (Size & Space)**.

---

## 3. 2025–2026 글로벌 접근성 법규 및 국내 KWCAG 2.2

| 법규 / 표준 | 관할 지역 | 시행일 및 적용 대상 | 핵심 요구사항 |
| :--- | :--- | :--- | :--- |
| **EU EAA (European Accessibility Act)** | 유럽연합 (EU 27개국) | **2025.06.28 전면 시행** — 공공뿐 아니라 **민간 이커머스, 은행/금융, 교통, 전자책, 통신** 포함 | EN 301 549 (WCAG 2.1/2.2 AA 준용) 미준수 시 판매 금지 및 과징금 |
| **KWCAG 2.2** (한국형 웹 콘텐츠 접근성 지침) | 대한민국 | 국가표준 개정 — 기존 24개에서 **33개 검사항목**으로 확대 | WCAG 2.2의 단일 포인터 입력, 고정된 참조 위치, 반복 입력 정보 등 국내 반영 |
| **ADA Title II & III** | 미국 | Title II(주/지방정부: **2026년 4월**부터 WCAG 2.1 AA 의무화), Title III(민간) | 도미노 피자 판례 등 민간 웹사이트·앱 소송 급증 |
| **Section 508** | 미국 연방 | 미국 연방정부 기관 및 납품 소프트웨어/SaaS | WCAG 2.0 AA 준용 (VPAT/ACR 문서 제출 필수) |

> **🎯 실전/시험 함정**: "EU EAA(2025.06.28 시행)는 유럽 공공기관 웹사이트에만 적용된다"는 말은 **완전한 오답**입니다. 기존 Web Accessibility Directive(WAD)가 공공기관 대상이었던 반면, **EAA는 EU 시장에 서비스·제품을 제공하는 민간 기업(이커머스, 핀테크, SaaS, 항공사 등)까지 법적 강제 대상**으로 삼습니다. 한국 기업이라도 EU 소비자에게 온라인 판매를 하면 적용 대상이 됩니다(10인 미만 & 연매출 200만 유로 미만 초소기업만 일부 면제).


---

## 5. 실전 웹 접근성(WCAG 2.2) 자동화·수동 감사(Audit) 6단계 파이프라인

1. **자동 정적/런타임 스캔 (약 30~40% 이슈 탐지)**: CI/CD에 `axe-core` / `eslint-plugin-jsx-a11y` / Lighthouse CI 통합 → 명도 대비(`4.5:1`), 누락된 `alt`, `label` 미연결 폼 자동 차단.
2. **키보드 전용 탐색 테스트 (Mouse Unplugged)**: `Tab`, `Shift+Tab`, `Enter`, `Space`, `Esc`, 화살표 키만으로 모든 기능 100% 완수 여부 및 **포커스 트랩/포커스 가림(2.4.11)** 검증.
3. **200% 텍스트 확대 & 320px Reflow (1.4.4 / 1.4.10)**: 브라우저 400% 확대(=320px 뷰포트) 시 가로 스크롤바 없이 모든 콘텐츠·버튼이 정상 표시되는지 확인.
4. **스크린 리더 실전 검증**: macOS **VoiceOver + Safari**, Windows **NVDA + Firefox/Chrome**, 모바일 **TalkBack/VoiceOver**로 동적 알림(`aria-live`), 모달, 에러 메시지 낭독 확인.
5. **고대비 & 강제 색상 모드 (`forced-colors: active`)**: Windows 고대비 모드에서 SVG 아이콘·포커스 아웃라인(`outline: 2px solid transparent` 활용!)이 사라지지 않는지 확인.
6. **VPAR / ACR (VPAT 2.5) 문서화**: WCAG 2.2 AA 기준 적합성 보고서(Supports / Partially Supports / Does Not Support) 작성 및 지속 모니터링.
