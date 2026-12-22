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

---

## 6. 장애 유형별 보조기술(Assistive Technology) 아키텍처 (IAAP CPACC 핵심)

IAAP CPACC 자격과 실무 포용 설계에서는 장애를 "영구적(Permanent), 일시적(Temporary), 상황적(Situational)" 스펙트럼으로 이해하고, 각 장애 군이 사용하는 보조기술의 작동 원리를 정확히 알아야 합니다.

### 6.1 4대 장애 영역별 보조기술 & UI 대응 매트릭스

| 장애 영역 | 대표 세부 유형 | 주요 보조기술(AT) | UI/코드 설계 시 필수 고려사항 |
| :--- | :--- | :--- | :--- |
| **시각 (Visual)** | • 전맹(Blindness)<br>• 저시력(Low Vision)<br>• 색각 이상(Protanopia/Deuteranopia) | • **Screen Reader**: NVDA, JAWS, VoiceOver, TalkBack<br>• **점자 디스플레이**(Refreshable Braille)<br>• **Screen Magnifier**(ZoomText) & 고대비 모드 | • 정확한 `alt` 텍스트 및 AccName<br>• 4.5:1 / 3:1 명도 대비 및 Reflow(400% 확대)<br>• 색상 단독 정보 전달 금지(`1.4.1`) |
| **청각 (Auditory)** | • 농/난청(Deaf / Hard of Hearing) | • 보청기 / 인공와우<br>• 실시간 자막기 / 수어 통역 | • 영상 동기화 **자막(Captions)** 및 오디오 대본(Transcript)<br>• 시각적/진동 알림 병행(소리 경고만 금지) |
| **운동/지체 (Motor)** | • 사지마비, 파킨슨병(떨림), 관절염, 한 손 사용 | • **Switch Device** (1~2개 스위치 스캔 입력)<br>• **Sip-and-Puff**(호흡 스위치), Eye-Tracker, Head Pointer<br>• **음성 제어**(Voice Control / Dragon) | • 키보드 완전 운용(`2.1.1`) & 적은 Tab 횟수(Skip Link)<br>• **`2.5.3 Label in Name`**(음성 명령 일치)<br>• **`2.5.7` 드래그 대안** & **`2.5.8` 24px+ 타깃** |
| **인지/신경다양성 (Cognitive)** | • 난독증(Dyslexia), ADHD, 기억력 저하, 광과민성 발작 | • 읽기 모드(Reader View), 텍스트 음성 변환(TTS)<br>• 비밀번호 관리자, 줄간격/폰트 커스텀 확장프로그램 | • 평이한 언어(Plain Language) & **1.4.12 Text Spacing**<br>• **`3.3.7` 중복 입력 방지** & **`3.3.8` 붙여넣기/Passkey**<br>• 초당 3회 이상 번쩍임 금지(`2.3.1`) |

### 6.2 Persona Spectrum (일시적·상황적 장애와 Curb-Cut Effect)
- **Curb-Cut Effect (연석 경사로 효과)**: 휠체어 사용자를 위해 보도블록 턱을 낮춘 경사로가 유모차, 여행용 캐리어, 배달 카트 모두에게 혜택을 준 것처럼, 접근성 기능(자막, 다크모드, 키보드 단축키, 큰 터치 버튼)은 시끄러운 지하철에서 영상 보는 비장애인, 한 손에 커피를 든 출근자, 햇빛 아래 스마트폰 사용자 모두의 UX를 끌어올립니다.

---

## 7. Universal Design 7원칙 & UDL(보편적 학습 설계) 3원칙 심화

Ronald Mace(노스캐롤라이나 주립대)가 정립한 **Universal Design 7대 원칙**은 CPACC 시험에서 사례 매칭 문제로 단골 출제됩니다.

| # | 원칙명 | 핵심 하위 기준 및 디지털 제품 적용 예시 |
| :---: | :--- | :--- |
| **1** | **Equitable Use (공평한 사용)** | 모든 사용자에게 **동일하거나(불가능 시) 동등한** 수단 제공, 낙인(Segregation) 방지. (예: 일반 로그인 옆에 분리된 "장애인 전용 버전" 링크를 두지 않고 하나의 사이트에서 모두 지원) |
| **2** | **Flexibility in Use (사용의 유연성)** | 개인의 선호·속도·왼손/오른손 잡이에 맞춘 선택권. (예: 키보드/마우스/음성/터치 멀티모달 입력, 영상 재생 속도 `0.5x~2.0x` 조절) |
| **3** | **Simple and Intuitive Use (간단하고 직관적인 사용)** | 경험·언어 능력·집중력과 무관하게 이해 가능. (예: 불필요한 복잡성 제거, 일관된 배치, 작업 완료 피드백) |
| **4** | **Perceptible Information (인지 가능한 정보)** | 주변 환경(소음·조명)이나 감각 능력과 무관하게 정보 전달. (예: 시각+청각+촉각 다중 수단, 충분한 명도 대비) |
| **5** | **Tolerance for Error (오류에 대한 포용력)** | 위험과 우발적 실수 결과를 최소화. (예: 실행 취소 `Undo`, 위험 요소 격리, 자동 저장, 확인 대화상자) |
| **6** | **Low Physical Effort (적은 물리적 노력)** | 최소한의 피로로 효율적이고 편안하게 사용. (예: 자동 채움 `autocomplete`, 반복 동작 최소화, 드래그 없이 클릭 지원) |
| **7** | **Size and Space for Approach and Use** | 신체 크기·자세·이동성과 무관하게 적절한 크기와 공간 확보. (예: `44×44px` 이상 넉넉한 터치 타깃, 충분한 버튼 간 여백) |

- **UDL (Universal Design for Learning) 3원칙 (CAST)**: 교육·문서·온보딩 콘텐츠 설계 시 **① Multiple Means of Engagement (참여 수단의 다양화: Why)**, **② Representation (표현 수단의 다양화: What — 텍스트+오디오+도표)**, **③ Action & Expression (행동·표현 수단의 다양화: How — 객관식/음성/서술 선택)**을 적용합니다.

---

## 8. 2025–2026 글로벌 접근성 법규, 판례 & 한국 KWCAG 2.2 상세 비교

### 8.1 글로벌 4대 핵심 법규 심층 분석

| 법규 / 표준 | 상세 적용 범위 및 기한 | 기술 기준 & 제재/판례 핵심 |
| :--- | :--- | :--- |
| **EU EAA (Directive 2019/882)** | **2025.06.28 전면 시행**. 컴퓨터·스마트폰 OS, 키오스크/ATM, **전자상거래(E-commerce), 소비자 금융/뱅킹, 여객 운송(항공·철도), 전자책, 시청각 미디어** | **EN 301 549** (WCAG 2.1/2.2 AA 준용). 서비스 제공 기업 기준 **직원 10명 미만 & 연매출 200만 유로 미만** 초소기업(Microenterprise)만 서비스 분야 면제. 한국 기업도 EU 소비자 대상 서비스 시 직접 규제 대상! |
| **미국 ADA Title II (2024.04 최종 규칙)** | 주(State) 및 지방정부(시·공립대학·교통·병원) 웹/모바일 앱 | 인구 5만 이상 지자체는 **2026년 4월 24일**, 5만 미만은 **2027년 4월 26일**까지 **WCAG 2.1 Level AA** 법적 준수 의무화! |
| **미국 ADA Title III & Section 508** | **Title III**: 민간 상업시설(Public Accommodation) / **Section 508**: 연방정부 및 납품 벤더 | **Domino's Pizza v. Robles (2019)**: 민간 웹사이트·모바일 앱도 ADA Title III 적용 대상임을 대법원 상고 기각으로 사실상 확정. 508은 조달 시 **ACR(VPAT)** 제출 필수 |
| **대한민국 KWCAG 2.2 & 장차법** | **장애인차별금지법(장차법)** 적용 대상 공공·민간 웹/모바일 + **KWCAG 2.2 (KS X OT0003)** | 기존 KWCAG 2.1의 **24개 검사항목 → 33개 검사항목**으로 대폭 확장! (`단일 포인터 입력`, `포인터 입력 취소`, `레이블과 네임`, `동작 기반 작동`, `고정된 참조 위치`, `반복 입력 정보`, `접근 가능한 인증` 등 WCAG 2.1/2.2 핵심 반영) |

---

## 9. VPAT 2.5 / ACR 작성 실무 & 조직 접근성 성숙도 모델

### 9.1 VPAT 2.5 에디션 4종 & Conformance Level 작성 규칙
VPAT(양식)을 채워 발행한 보고서가 **ACR(Accessibility Conformance Report)**입니다.
- **4대 에디션**: `WCAG` (웹 기준만), `508` (미국 연방 조달), `EU` (유럽 EN 301 549), **`INT` (International — WCAG + 508 + EN 301 549 통합, 글로벌 SaaS 권장)**.
- **정확한 적합성 판정 5단계**:
  - `Supports`: 해당 기준을 기능 전반에 걸쳐 예외 없이 충족.
  - `Partially Supports`: 일부 페이지·기능이 미충족 (반드시 `Remarks and Explanations` 칸에 어느 부분이 안 되는지 구체적 명시).
  - `Does Not Support`: 대부분의 기능에서 기준 미충족.
  - `Not Applicable`: 제품에 해당 요소가 없음(예: 영상이 없는 순수 텍스트 앱의 자막 기준).
  - `Not Evaluated`: Level AAA 등 평가 범위에서 제외된 항목.

### 9.2 Shift-Left Accessibility & Overlay 위젯의 함정
- **Shift-Left (초기 내재화)**: 배포 직전 QA 단계에서 접근성 결함을 고치면 기획·디자인·코드 전체를 뜯어고쳐야 해 비용이 30배 이상 치솟습니다. **디자인 토큰 대비 검증(Figma) → 스토리북 a11y 테스트(개발) → Playwright/axe-core CI(PR) → 분기별 스크린리더 수동 감사**로 파이프라인 왼쪽으로 이동시켜야 합니다.

> **🎯 실전/시험 함정 — Accessibility Overlay Widget 안티패턴**: 화면 구석에 떠 있는 휠체어 아이콘의 상용 "1줄 JS 설치 접근성 오버레이 위젯"을 달면 자동으로 법적 컴플라이언스가 해결된다는 주장은 **완전한 거짓**입니다. 오버레이는 깨진 ARIA 구조, `<label>` 누락, 키보드 트랩, 모달 포커스 복귀 실패를 고치지 못하며, 오히려 실제 스크린리더 사용자의 자체 보조기술과 충돌을 일으켜 미국 내 소송 피고 기업들이 오버레이를 설치하고도 대거 패소했습니다. 접근성은 반드시 **원천 소스 코드(HTML/ARIA/CSS) 수준에서 해결**해야 합니다.

---

## 10. 한국형 웹 콘텐츠 접근성 지침(KWCAG 2.2) 33개 검사항목 완전 해부

대한민국 국가표준 **KS X OT0003 (KWCAG 2.2)**은 기존 KWCAG 2.1의 24개 검사항목에 글로벌 WCAG 2.1/2.2 핵심 기준 9개를 추가하여 **총 33개 검사항목**으로 전면 개편되었습니다. 국내 공공·금융·대기업 웹 접근성 품질인증(WA) 및 장애인차별금지법 대응 시 2.1 체크리스트를 쓰면 반드시 탈락합니다.

### 10.1 KWCAG 2.1(24개) → KWCAG 2.2(33개) 신규 추가·확대 9대 항목

| 원칙 | KWCAG 2.2 신규 검사항목 | 대응 WCAG 기준 | 실무 구현 및 심사 통과 핵심 포인트 |
| :--- | :--- | :---: | :--- |
| **인식** | **콘텐츠의 선형화 & 표 구성 확장** | `1.3.2` / `1.3.1` | CSS 제거 시에도 논리적 읽기 순서 유지, 데이터 표 제목·요약·`scope` 완벽 연결 |
| **운용** | **단일 포인터 입력 지원** | `2.5.1` Pointer Gestures | 두 손가락 핀치 줌, 스와이프 제스처 외에 단일 클릭 버튼(`+`/`-`, `<`/`>`) 병행 |
| **운용** | **포인터 입력 취소** | `2.5.2` Pointer Cancellation | 누르는 순간(`mousedown`/`touchstart`) 실행 금지, 뗄 때(`click`) 실행 또는 밖으로 드래그 시 취소 |
| **운용** | **레이블과 네임** | `2.5.3` Label in Name | 화면에 보이는 버튼/링크 텍스트가 코드상 Accessible Name(`aria-label`)에 그대로 포함 |
| **운용** | **동작 기반 작동** | `2.5.4` Motion Actuation | 흔들기/기울이기 기능에 UI 버튼 대안 제공 + 모션 감지 끄기 설정 지원 |
| **운용** | **누르기 동작 지원 / 타깃 크기** | `2.5.8` Target Size | 터치·클릭 컨트롤 최소 크기(국내 WA 및 WCAG 2.2 `24×24px` 이상 + 인접 여백 확보) |
| **이해** | **고정된 참조 위치** | `3.2.6` Consistent Help | 고객센터·도움말·챗봇 등 반복 지원 수단의 페이지 간 상대적 위치 일관성 유지 |
| **이해** | **반복 입력 정보** | `3.3.7` Redundant Entry | 동일 프로세스(회원가입·결제) 내 기입력 정보 자동 채움 또는 `[동일]` 선택 지원 |
| **이해** | **접근 가능한 인증** | `3.3.8` Accessible Auth | 비밀번호 암기·왜곡 CAPTCHA 강제 금지 → 붙여넣기 허용, 간편인증·Passkey·이메일 인증 제공 |

> **국내 실무 특이사항**: 국내 전자정부/금융 서비스에서는 특히 **① 가상 키패드(보안 키보드)의 스크린리더 초점 및 음성 안내 지원**, **② PDF/한글(HWP) 첨부파일의 대체 텍스트·뷰어 접근성**, **③ 본인확인(휴대폰/공동인증서/간편인증) 팝업 모달의 포커스 트랩 및 복귀**가 품질인증(WA) 심사에서 가장 높은 감점 비율을 차지합니다.

---

## 11. W3C 접근성 성숙도 모델(AMM) & IAAP CPACC 최종 함정 총정리

단발성 접근성 감사와 수정은 6개월 뒤 새 기능이 출시되면 다시 깨집니다. 조직이 지속적으로 접근성을 유지하기 위한 체계가 **W3C Accessibility Maturity Model**입니다.

### 11.1 W3C Accessibility Maturity Model 7대 평가 차원

| 차원 (Dimension) | 핵심 구축 과제 | 성숙(Optimized) 상태 증거 |
| :--- | :--- | :--- |
| **1. Communications** | 내·외부 접근성 선언문, VPAT/ACR 공개, 피드백 채널 | 푸터에 공식 접근성 문의 핫라인 및 개선 SLA 명시 |
| **2. Knowledge & Skills** | 기획·디자인·개발·QA 직군별 맞춤형 정기 교육 | 신입 입사 온보딩에 WCAG/ARIA 실습 필수 포함, IAAP 자격 지원 |
| **3. Support** | 장애인 고객 전담 지원 창구 및 임직원 보조기기 지원 | 고객센터 수어/채팅 지원 및 사내 직원용 스크린리더 라이선스 즉시 지급 |
| **4. ICT Development Lifecycle** | 기획→디자인→개발→테스트 전 주기 접근성 게이트 | Figma 대비 검증 + PR `axe-core` 차단 + 배포 전 수동 스크린리더 QA |
| **5. Personnel** | 접근성 전담 챔피언(Accessibility Champions) 네트워크 | 각 제품 스쿼드마다 훈련된 접근성 챔피언 1명 이상 배치 |
| **6. Procurement** | 외부 SaaS·라이브러리·에이전시 구매 시 접근성 계약 조항 | 벤더 선정 시 **ACR(VPAT 2.5)** 제출 의무화 및 미달 시 수정 약정(Remediation Roadmap) |
| **7. Culture** | 경영진 후원 및 포용적 제품 문화 | 접근성을 "법무 리스크"가 아닌 "제품 품질과 시장 확장" OKR로 관리 |

### 11.2 Domain 4 & IAAP CPACC 실전/시험 고난도 함정 6선

| 오답 함정 명제 (❌) | 정확한 정답 원리 (✅) |
| :--- | :--- |
| "Medical Model은 장애인을 돕는 가장 현대적인 디지털 접근성 철학이다." | **Social Model**이 현대 접근성의 핵심 철학이다. Medical Model은 장애를 개인의 결함으로만 보아 환경 장벽을 방치한다. |
| "EU EAA(2025.06.28 시행)는 유럽 공공기관에만 적용된다." | 공공기관 대상이었던 WAD와 달리 **EAA는 EU 시장의 민간 기업(이커머스·은행·SaaS 등)까지 법적 강제 대상**이다. |
| "Universal Design과 Inclusive Design은 완전히 똑같은 뜻이다." | Universal은 **모두를 위한 단일 보편 설계**에 가깝고, Inclusive는 **다양한 사용자에게 맞춤형 선택지·유연성을 제공**하는 과정에 초점을 둔다. |
| "자동화 도구(Lighthouse 100점) 통과 시 VPAT 전 항목에 `Supports`를 적어도 된다." | 자동화 도구는 전체 기준의 약 30~50%만 검증하므로, 수동 키보드/스크린리더 테스트 없이 `Supports` 기재는 허위 보고다. |
| "접근성은 장애인 사용자만을 위한 기능이므로 비즈니스 ROI가 낮다." | **Curb-Cut Effect**로 모바일 한 손 사용자·고령층·저조도 환경·SEO·전환율까지 동시에 개선된다. |
| "미국 ADA Title III에는 WCAG 수치가 안 적혀 있으니 민간 웹사이트는 소송 대상이 아니다." | Domino's Pizza 판례 등 수많은 연방 법원 판결을 통해 민간 웹/앱도 ADA Title III 적용 대상이며 사실상 WCAG AA를 준수 기준으로 삼는다. |

---

## 12. 실전 ACR (VPAT 2.5) 작성 예제 & 글로벌 컴플라이언스 운영 로드맵

B2B SaaS나 엔터프라이즈 솔루션을 미국·유럽 공공기관 및 대기업에 납품할 때 조달(Procurement) 심사에서 실제로 요구되는 **ACR 작성 표본**과 법적 방어 체계입니다.

### 12.1 VPAT 2.5 INT Edition 작성 실전 표본 (Table 1: Level A & AA)

| Success Criteria | Conformance Level | Remarks and Explanations (구체적 근거 및 예외 범위) |
| :--- | :--- | :--- |
| **`1.1.1` Non-text Content (A)** | **Supports** | 모든 UI 아이콘은 장식용(`aria-hidden="true"`)으로 처리되었으며, 정보성 차트에는 동등한 데이터 테이블과 `alt` 텍스트가 제공됩니다. |
| **`1.4.3` Contrast (Minimum) (AA)** | **Partially Supports** | 기본 라이트/다크 테마의 본문 및 컨트롤은 4.5:1 이상을 준수하나, 레거시 리포트 빌더의 일부 커스텀 배지(#94A3B8)는 2.6:1로 Q3 패치 예정입니다(JIRA-412). |
| **`2.4.11` Focus Not Obscured (AA)** | **Supports** | 상단 고정 헤더 높이(64px)에 맞춰 `scroll-padding-top: 80px`이 전역 적용되어 모든 포커스 요소가 가려지지 않습니다. |
| **`1.2.4` Captions (Live) (AA)** | **Not Applicable** | 본 SaaS 애플리케이션은 실시간 오디오/비디오 스트리밍 기능을 제공하지 않습니다. |

> **신뢰성 원칙**: 모든 항목에 `Supports`만 도배된 ACR은 경험 많은 조달 심사관에게 "실제 테스트를 안 했구나"라는 불신만 줍니다. 알려진 결함을 **`Partially Supports`로 투명하게 밝히고 수정 로드맵(Remediation Plan)을 첨부**하는 것이 법적·계약적 신뢰를 얻는 표준입니다.

### 12.2 지속 가능한 엔터프라이즈 접근성 4단계 로드맵
1. **1분기 (Baseline & Quick Wins)**: 핵심 고객 여정(로그인·검색·결제)에 대해 자동(`axe-core`) + 수동(키보드·VoiceOver/NVDA) 통합 감사를 수행하고 Blocker/Critical 결함 우선 해결.
2. **2분기 (Design System & CI Gate)**: 디자인 시스템 토큰의 명도 대비 쌍 검증 자동화 + GitHub PR에 `@axe-core/playwright` CI 게이트 도입(신규 결함 유입 차단).
3. **3분기 (Enablement & Champions)**: 각 스쿼드에 접근성 챔피언을 임명하고, 기획자·디자이너·개발자 대상 실무 교육 및 Figma Accessibility Annotations 의무화.
4. **4분기 (Compliance & User Testing)**: 장애인 당사자 참여 사용성 테스트(Usability Testing with PwD) 정례화 + VPAT 2.5 ACR 갱신 발행 및 EU EAA / KWCAG 2.2 / ADA Title II 상시 모니터링 체계 완성.

---

## 13. 글로벌 확장 법규(캐나다 ACA/AODA · 영국 PSBAR · 일본) & 조달 계약 체크리스트

북미·유럽·아시아 멀티 리전 서비스를 운영할 때 추가로 점검해야 하는 주요 국가별 규제입니다.

| 국가 / 법규 | 적용 대상 및 기술 기준 | 실무 유의사항 |
| :--- | :--- | :--- |
| **캐나다 AODA / ACA** | 온타리오주 직원 50인 이상 민간·공공(AODA) 및 연방 규제 산업(ACA) — **WCAG 2.0 Level AA** | 정기적 접근성 준수 보고서(Accessibility Compliance Report) 제출 의무 및 미제출 시 일일 벌금 부과 |
| **영국 Equality Act & PSBAR 2018** | 공공부문(PSBAR: **WCAG 2.2 AA** 의무화), 민간 서비스(Equality Act 2010: 합리적 조정 의무) | 공공 웹사이트는 접근성 선언문(Accessibility Statement)에 미준수 항목과 대체 연락처를 반드시 공개 |
| **일본 개정 장애인차별해소법 (2024.04)** | 공공뿐 아니라 **민간 사업자에게도 합리적 배려 제공 의무화** (JIS X 8341-3 기반) | 웹·앱 접근성 미비로 이용 거절 시 시정 권고 및 기업명 공표 리스크 존재 |

### 글로벌 엔터프라이즈 조달(Procurement) 계약 필수 체크리스트
1. 서드파티 UI 라이브러리(차트·에디터·캘린더) 도입 전 벤더에게 **최신 VPAT 2.5 ACR**을 요구하고 실제 키보드 Tab 테스트로 교차 검증했는가?
2. 계약서에 "납품 후 발견되는 WCAG 2.2 AA Blocker/Critical 결함에 대한 무상 수정 SLA" 조항을 포함했는가?
