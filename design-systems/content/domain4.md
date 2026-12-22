# Domain 4: 거버넌스, 기여 모델 및 성과 지표 (25%)

아무리 완벽한 토큰과 컴포넌트를 만들어도, 조직이 그것을 쓰지 않거나 제각각 포크(Fork)해 수정한다면 디자인 시스템은 실패합니다. Domain 4는 시스템의 **생명주기, 조직 모델, 버전 관리, ROI 측정**을 다룹니다.

---

## 1. 디자인 시스템 조직 및 기여 모델 (Governance Models)

조직의 규모와 성숙도에 따라 3가지 거버넌스 모델 중 하나를 선택합니다.

| 모델 | 구조 및 의사결정 | 장점 | 단점 및 리스크 |
| :--- | :--- | :--- | :--- |
| **Solitary (고립형)** | 특정 제품팀 하나가 자기 필요에 의해 만들고 공유 | 초기 구축 속도 매우 빠름 | 타 팀 니즈 반영 불가, 문서화·유지보수 부실 |
| **Centralized (중앙집중형)** | 전담 Core Team이 모든 컴포넌트 설계·개발·배포 독점 | **일관성·품질 최고 수준**, 명확한 책임 소재 | **병목(Bottleneck)** 발생 — 제품팀 요청 대기 시간 증가 |
| **Federated (연합형)** | 전담팀 없이 각 제품팀 대표자들이 돌아가며 기여·승인 | 제품 현장 니즈 즉각 반영 | 일관성 저하, 우선순위 충돌, 본업에 밀려 방치 위험 |
| **Hybrid (혼합형, 권장)** | **Core Team**(아키텍처·리뷰·배포 전담) + **제품팀 기여(Contribution)** | **일관성(Core) + 확장성(제품팀 기여)** 동시 달성 | 명확한 Contribution 가이드라인 및 PR 리뷰 SLA 필요 |

### Hybrid 모델 기여(Contribution) 5단계 워크플로우
1. **Proposal (RFC)**: 제품팀이 신규 컴포넌트/패턴 필요성 제안 (기존 시스템으로 해결 불가 사유 증빙).
2. **Design & Tech Review**: Core Team과 구조·토큰·접근성 검토 (1회성 특화 UI라면 시스템 편입 거절 → 로컬 컴포넌트로 유지).
3. **Build & Document**: 제안팀(또는 페어링)이 Figma + 코드 + Storybook + Code Connect 작성.
4. **QA & Accessibility Audit**: WCAG 2.2 AA 및 시각적 회귀 테스트 통과.
5. **Release & Changelog**: 버전 태그 배포 및 사내 공지.

---

## 2. Semantic Versioning (SemVer) & Breaking Change 관리

디자인 시스템 패키지(`@company/ui`)는 **MAJOR.MINOR.PATCH** 규칙을 엄격히 따릅니다.

| 버전 단위 | 변경 유형 | 구체적 예시 | 마이그레이션 전략 |
| :--- | :--- | :--- | :--- |
| **MAJOR** (`2.0.0`) | **Breaking Change** (하위 호환 깨짐) | `variant="default"` 삭제, 필수 prop 추가, CSS 변수명 변경 | **Codemod(자동 변환 스크립트)** 제공 + Migration Guide |
| **MINOR** (`1.4.0`) | 하위 호환 가능한 **신규 기능 추가** | `Button`에 `size="xl"` 추가, 신규 `DatePicker` 컴포넌트 출시 | 기존 코드 수정 없이 즉시 업데이트 가능 |
| **PATCH** (`1.4.1`) | 하위 호환 가능한 **버그 수정** | 포커스 링 대비 버그 수정, 오타 수정, 내부 리팩토링 | 자동 패치 권장 |

### Deprecation (폐기) 정책
기존 컴포넌트를 삭제할 때는 **최소 1~2개 마이너/메이저 사이클 동안 `@deprecated` 경고(Console Warning + Figma 이름 `[DEPRECATED]` 접두사)**를 먼저 띄우고, 사용처가 0에 수렴할 때 다음 Major 버전에서 제거합니다.

---

## 3. 디자인 시스템 성과 지표 (Metrics & ROI)

경영진과 이해관계자에게 디자인 시스템의 가치를 입증하려면 **"우리가 컴포넌트를 50개 만들었다"(Output)**가 아니라 **"제품팀의 속도와 품질이 얼마나 올랐는가"(Outcome)**를 측정해야 합니다.

| 지표명 | 측정 방법 | 해석 및 목표 |
| :--- | :--- | :--- |
| **Adoption Rate (채택률)** | 프로덕션 코드 내 시스템 컴포넌트 사용 비중 / 전체 UI 요소 (또는 Figma 라이브러리 삽입률) | 핵심 플로우 기준 75~85%+ 목표 (100%는 비현실적 — 실험적 UI 예외 필요) |
| **Detachment Rate (이탈률)** | Figma에서 디자이너가 시스템 컴포넌트 인스턴스를 `Detach`한 비율 | **높다면 경고 신호!** (시스템 컴포넌트가 유연하지 않거나 Slot이 부족하다는 증거) |
| **Token Coverage** | 하드코딩된 Hex/px 값 대비 Semantic Design Token 사용 비율 | 다크모드·브랜드 확장 준비도 지표 (90%+ 권장) |
| **Time-to-Market / Dev Velocity** | 신규 페이지 개발 소요 시간 단축, UI 관련 QA 버그 감소율 | 시스템 도입 전후 스프린트 리드타임 비교 |

> **🎯 실전/시험 함정**: "디자인 시스템 채택률(Adoption Rate) 100%를 강제해야 한다"는 목표는 **오류**입니다. 모든 비즈니스 실험, 데이터 시각화 차트, 일회성 프로모션 배너까지 시스템에 억지로 우겨넣으면 **System Bloat(시스템 비대화)**가 발생합니다. **"3개 이상의 제품/화면에서 반복 사용되는가?(Rule of Three)"**를 기준으로 시스템 편입 여부를 결정해야 합니다.


---

## 6. 실전 Design Systems 마이그레이션 · 채택률(Adoption) 측정 & Figma Code Connect

### 6.1 디자인 시스템 성공 지표(KPI)
- **Component Adoption Rate**: 전체 프로덕션 UI 화면 중 디자인 시스템 컴포넌트를 사용한 비율 (`Figma Analytics` + 코드베이스 AST 스캔으로 측정).
- **Detached Instance Rate**: 디자이너가 Figma 컴포넌트를 깨고(Detach) 수동 수정한 비율 — 이 수치가 높은 컴포넌트는 **API 유연성 부족이나 실무 요구사항 미반영 신호**이므로 즉시 개선 대상!
- **Figma Code Connect**: Figma의 컴포넌트/Variant와 실제 GitHub React/SwiftUI/Compose 코드 스니펫을 1:1로 연결해 개발자가 Dev Mode에서 실제 프로덕션 props 코드를 즉시 복사할 수 있게 합니다.

---

## 7. 디자인 시스템 성숙도 모델 & 단계별 구축 로드맵

많은 조직이 처음부터 "50개 컴포넌트와 완벽한 문서 사이트를 다 만든 뒤 전사에 배포하겠다(Big Bang Launch)"고 계획했다가 1년 만에 예산 고갈로 좌초됩니다.

### 7.1 디자인 시스템 성숙도 4단계 진단표

| 단계 | 핵심 특징 | 운영 및 기술 상태 | 다음 단계 도약 과제 |
| :--- | :--- | :--- | :--- |
| **Stage 1: Ad-hoc / Style Guide** | 정적 PDF/Figma 스티커 시트만 존재 | 토큰·코드 동기화 없음. 팀마다 버튼 CSS 복붙 | Pilot 제품 1개 선정, Color/Spacing 토큰 JSON 추출 |
| **Stage 2: Foundational (기반)** | 3계층 토큰 + 핵심 10~15개 코어 컴포넌트 배포 | Git 패키지(`@company/ui`) + Storybook 구축 | **Hybrid 기여 모델(RFC)** 및 Code Connect 도입 |
| **Stage 3: Managed / Scaled** | 다중 브랜드·다크모드 지원, 전사 채택률 75%+ | 자동화 CI(axe-core, Chromatic, Codemod) 상시 가동 | AST 기반 채택률 대시보드 및 경영진 ROI 연결 |
| **Stage 4: Self-Healing / Autonomous** | MCP 기반 AI 코드 생성 + 디자인/코드 실시간 양방향 동기화 | Breaking Change 0건에 수렴, 제품팀 자발적 기여 활성화 | 레거시 자동 탐지·치환(AI Codemod) 및 거버넌스 최적화 |

### 7.2 0→1 성공 공식: "Pilot Product First & Core 8" 전략
1. **추상 실험실 금지**: 실제 출시 일정이 있는 **파일럿 제품 1~2개와 나란히** 시스템을 구축하며 실전 엣지 케이스를 흡수합니다.
2. **Core 8 우선 집중**: 전체 화면의 80%를 차지하는 8개 핵심 요소(`Button, Input/Form Field, Select/Dropdown, Checkbox/Radio, Modal/Dialog, Toast/Alert, Card, Typography/Badge`)부터 완성도와 접근성(WCAG 2.2 AA)을 100% 수준으로 끌어올립니다.

---

## 8. 3계층 시스템 격리 아키텍처 & Contribution RFC 운영 모델

모든 UI를 코어 디자인 시스템에 넣으면 시스템이 비대해지고, 아무것도 안 받아주면 제품팀이 자체 포크(Fork)를 만듭니다. 이를 해결하는 구조가 **3-Tier Ecosystem Architecture**입니다.

### 8.1 Core vs Domain Recipes vs Local Snowflakes 격리 규칙

```text
[Tier 1: Core System (@company/ui)]
  - 전사 3개 이상 제품에서 공통 사용 (Rule of Three 충족)
  - 극도로 엄격한 API, WCAG 2.2 AA, SemVer, 다중 테마 100% 보장
        ▲ (3곳 이상 수요 발생 시 승격 / Promotion)
[Tier 2: Domain / Recipe Libraries (@company/commerce-ui, @company/fintech-ui)]
  - Core 컴포넌트를 조합(Compose)해 특정 도메인(예: 장바구니 카드, 계좌 이체 입력기) 특화
  - 도메인 리드 리뷰 후 공유, Core Team 병목 해소
        ▲ (타 팀에서 재사용 요청 시 Recipe로 승격)
[Tier 3: Local Snowflakes (제품 레포지토리 내부)]
  - 단 1개 화면/캠페인 전용 일회성 UI (단, 반드시 Core의 Semantic Token은 재사용!)
```

### 8.2 실전 Contribution RFC 템플릿 & Office Hours
- **RFC 필수 항목**: ① 해결하려는 사용자/제품 문제, ② 기존 Core 컴포넌트로 해결 불가한 구체적 기술 사유(왜 Slot 확장으로 안 되는가?), ③ 제안 API/Props 및 Figma 스펙, ④ 접근성(키보드/ARIA) 계획, ⑤ 유지보수 주체.
- **Design System Office Hours**: 매주 1~2회 30~60분 오픈 세션을 열어 제품팀 디자이너·개발자가 "새 컴포넌트를 만들어야 할지, 기존 `Card`의 Slot을 확장해야 할지"를 초기에 10분 만에 상담받아 **중복 개발과 Detach를 사전 차단**합니다.

---

## 9. Breaking Change 제로 전략: AST Codemod & ESLint 자동 가드

제품팀이 디자인 시스템 v2 → v3 업그레이드를 거부하는 가장 큰 이유는 "수백 개 파일의 prop 이름을 수동으로 고칠 시간이 없어서"입니다.

### 9.1 `jscodeshift` 기반 AST Codemod 동작 예시
정규표현식(`Ctrl+H` 찾아바꾸기)은 주석이나 문자열, 다른 라이브러리 컴포넌트까지 망가뜨립니다. **AST(Abstract Syntax Tree) 기반 Codemod**는 정확히 `@company/ui`에서 `import`된 `<Button>`만 찾아 안전하게 변환합니다.

```javascript
// migrate-button-v3.js (jscodeshift 예시 개념)
// Before: <Button type="primary" fullWidth>저장</Button>
// After:  <Button variant="primary" width="full">저장</Button>
export default function transformer(file, api) {
  const j = api.jscodeshift;
  const root = j(file.source);
  root.find(j.JSXOpeningElement, { name: { name: "Button" } }).forEach((path) => {
    path.node.attributes.forEach((attr) => {
      if (attr.type === "JSXAttribute" && attr.name.name === "type") {
        attr.name.name = "variant";
      }
      if (attr.type === "JSXAttribute" && attr.name.name === "fullWidth") {
        attr.name.name = "width";
        attr.value = j.stringLiteral("full");
      }
    });
  });
  return root.toSource();
}
```

### 9.2 Custom ESLint Governance Rules (PR 자동 차단)
- **`no-hardcoded-colors`**: CSS/TSX 파일에 `#2563eb`나 `rgb(...)` 직접 입력 시 빌드 경고/에러 → `--ds-color-*` 토큰 사용 강제.
- **`prefer-ds-primitive`**: 네이티브 `<button className="my-btn">` 대신 `@company/ui`의 `<Button>` 사용 권장.
- **단계적 Deprecation 4단계**:
  1. `v2.8 (Soft Deprecation)`: JSDoc `@deprecated` 태그 + Storybook 배지 표시.
  2. `v2.9 (Active Warning)`: 개발 모드(`NODE_ENV === 'development'`) 콘솔 경고 + ESLint Warning 활성화.
  3. `v3.0-rc (Codemod Release)`: `npx @company/ds-codemod` 배포 및 파일럿 팀 검증.
  4. `v3.0 (Major Removal)`: 구버전 Prop/컴포넌트 완전 제거.

---

## 10. 디자인 시스템 ROI 정량 측정 파이프라인 & 경영진 보고 대시보드

디자인 시스템 팀이 예산 삭감 위기에서 살아남으려면 "컴포넌트 45개를 만들었습니다"가 아니라 **"전사 개발 비용과 결함을 얼마나 줄였는가"**를 수치로 증명해야 합니다.

### 10.1 AST 코드 스캐너 기반 정량 채택률 산출
`react-scanner` 같은 AST 도구를 전사 GitHub 레포지토리에서 야간 배치로 돌려 **실제 프로덕션 코드 기준 지표**를 수집합니다.

```text
Component Adoption Rate (%) =
  (디자인 시스템 컴포넌트 인스턴스 수) / (디자인 시스템 인스턴스 + 사내 자체 UI 요소 수) × 100

Token Coverage (%) =
  (Semantic CSS Var 참조 수) / (전체 색상/간격/폰트 CSS 선언 수) × 100
```

### 10.2 ROI 화폐 환산 모델 (Forrester / Anova 프레임워크 기반)

| 절감/가치 항목 | 산출 공식 | 보수적 연환산 예시 (개발자 50명, 디자이너 12명 조직) |
| :--- | :--- | :--- |
| **UI 구현 및 QA 공수 절감** | `(신규 화면 수 × 시스템 미사용 시 공수 - 사용 시 공수) × 시급` | 화면당 16시간 → 6시간 단축(10h 절감) × 연 120화면 = **1,200시간 절감** |
| **디자인 스펙 및 리뷰 단축** | `(Figma Auto Layout/Token 재사용으로 절약된 디자인 시간) × 시급` | 디자이너 1인당 주 3시간 절감 × 12명 × 48주 = **1,728시간 절감** |
| **접근성·다크모드 버그 예방** | `(사후 수정 비용 - 코어 1회 수정 비용)` | 15개 서비스가 공통 `<Modal>` 사용 → 접근성 결함 1건 수정으로 15배 중복 공수 제거 |
| **유지보수 투자 차감** | `ROI = (총 절감액 - 전담팀 인건비·인프라) / 전담팀 비용 × 100` | 보통 도입 12~18개월 차에 손익분기점(BEP) 돌파 후 연간 150~300% ROI 달성 |

> **🎯 실전/시험 함정**: "Figma Library Analytics에서 `Button` 컴포넌트가 이번 달에 2,000번 삽입(Insertions)되었으므로 채택률이 매우 높다"고 단정 짓는 것은 **위험한 착시**입니다. 삽입된 2,000개 중 **800개가 이후 `Detach Instance` 되었고(이탈률 40%), 실제 GitHub 프로덕션 코드에서는 개발자가 여전히 자체 `<button class="btn-blue">`를 짜고 있을 수 있기 때문**입니다. 반드시 **Figma Insertions - Detachments**와 **프로덕션 AST Code Adoption Rate**를 교차 검증해야 합니다.

---

## 11. 디자인 시스템 문서화(Documentation) 아키텍처 & 정보 설계

아무리 뛰어난 토큰과 컴포넌트를 만들어도 **"언제 이 컴포넌트를 쓰고, 언제 쓰지 말아야 하는지(Usage Guidelines)"**를 10초 안에 찾을 수 없으면 개발자와 디자이너는 각자 새로 만듭니다.

### 11.1 고품질 컴포넌트 문서 7단 표준 구조 (Polaris / Carbon / Material 벤치마크)
단순히 Storybook Props 표만 자동 생성해 두는 것은 문서화의 절반도 안 됩니다. 모든 공식 컴포넌트 문서는 아래 7개 섹션을 갖춰야 합니다.
1. **Overview & Status Badge**: 한 줄 목적 정의 + 현재 상태 배지(`Stable`, `Beta`, `Deprecated`) + 최신 버전.
2. **When to Use / When Not to Use (의사결정 가이드)**:
   - 예: *Modal Dialog*: "즉각적 결정이나 데이터 손실 확인에만 사용" / *When Not*: "비긴급 저장 알림은 `Toast`를, 복잡한 다단계 입력은 전용 페이지나 `Drawer`를 사용하세요."
3. **Live Interactive Playground**: Props(variant, size, disabled, loading)를 실시간 조작하고 Light/Dark 모드를 즉시 토글해 볼 수 있는 샌드박스.
4. **Anatomy & Variants (해부도)**: 컴포넌트 내부 슬롯(Leading Icon, Label, Counter, Trailing Action) 명칭과 허용 조합.
5. **Do & Don't 시각 가이드**: 잘못된 실제 사례(❌ 버튼 안에 3줄 장문 삽입, Primary 버튼 2개 나란히 배치)와 올바른 사례(✅)를 나란히 대비.
6. **Accessibility Spec (접근성 계약)**: 필수 키보드 단축키 표(`Tab`, `Enter`, `Space`, `Esc`), 지원 WAI-ARIA 속성, 스크린리더 예상 발화 문장.
7. **Tokens & Code API**: 연결된 Semantic Token 목록, Figma 링크, GitHub 소스 및 Changelog.

### 11.2 문서 플랫폼 선택 전략 (Storybook vs Zeroheight vs Custom Docs)

| 플랫폼 | 강점 | 한계 및 권장 조합 |
| :--- | :--- | :--- |
| **Storybook (MDX + Autodocs)** | 코드와 완벽히 동기화, 실제 작동하는 React 컴포넌트 및 `play` 테스트 내장 | 비개발자(디자이너·기획자)가 콘텐츠 작성·편집하기엔 Git PR 장벽 존재 |
| **Zeroheight / Supernova** | Figma와 Git Storybook을 양방향 임베딩, 비개발자 편집 친화적 | 별도 SaaS 비용, 동기화 지연 시 문서가 코드와 어긋날 수 있음 |
| **Custom Docs (Nextra / Docusaurus + Storybook)** | 브랜드 맞춤형 검색·UX 라이팅·아키텍처 문서 통합 (Polaris, Radix 모델) | 초기 구축 및 유지보수 엔지니어링 공수 필요 |

---

## 12. 전사 마이그레이션 플레이북 & 디자인 시스템 실패 안티패턴 6선

기존 레거시 서비스에 디자인 시스템을 도입할 때 한 번에 전체 앱을 갈아엎으려는 **Big Bang Rewrite**는 90% 이상 지연되거나 취소됩니다.

### 12.1 무중단 점진적 마이그레이션: Strangler Fig 패턴 4단계
1. **1단계 — Token Injection First (0% 리스크)**: 컴포넌트 DOM을 뜯어고치지 않고, 먼저 레거시 CSS의 하드코딩 색상/간격 값만 디자인 시스템 CSS Variables(`tokens.css`)로 치환해 다크모드·토큰 기반을 깔아둡니다.
2. **2단계 — Leaf Nodes Replacement (말단 교체)**: 다른 컴포넌트에 의존하지 않는 가장 작은 요소(`Button`, `Badge`, `Tag`, `Avatar`, `Spinner`)부터 신규 `@company/ui`로 교체합니다.
3. **3단계 — Wrapper Adapter & Visual QA**: 레거시 Props(`btnType="submit"`)를 감싸서 내부적으로 신규 `<Button variant="primary">`를 호출하는 얇은 어댑터(Adapter)를 두어 화면 단위로 점진 이관하고 Playwright/Chromatic으로 회귀를 감시합니다.
4. **4단계 — Codemod & Legacy Removal**: 전체 화면의 80% 이상이 이관되면 `jscodeshift` Codemod로 어댑터를 제거하고 구버전 CSS 파일을 완전히 삭제합니다.

### 12.2 엔터프라이즈 디자인 시스템 실패 안티패턴 6선

| 안티패턴 | 발생 징후 | 근본 해결책 |
| :--- | :--- | :--- |
| **1. Ivory Tower Syndrome (상아탑 증후군)** | Core Team이 제품팀의 긴급 일정과 맥락을 모른 채 6개월간 완벽한 이론적 컴포넌트만 설계 | Office Hours 상설화 및 **제품팀 현업 페어링(Embedded Pairing)** 도입 |
| **2. Design System Police (단속 경찰화)** | 리뷰에서 "이건 시스템에 없으니 쓰지 마세요"라고 차단만 하고 대안이나 Slot 확장을 안 해줌 | 제품팀이 **Local Snowflake**로 우선 출시한 뒤 3곳 재사용 시(Rule of Three) 흡수하는 유연한 정책 |
| **3. Abandonware (방치된 유령 시스템)** | 초기 구축 프로젝트 종료 후 전담 인력이 해산되어 1년 뒤 토큰·React 버전이 낡아 아무도 안 씀 | **전담 Product Owner + 연간 로드맵 + 분기별 OKR** 상시 운영 |
| **4. Premature Abstraction (조기 추상화)** | 단 1개 팀에서만 쓰는 복잡한 위젯을 성급하게 Core에 편입해 Props가 40개짜리 괴물 컴포넌트 탄생 | 최소 3개 독립 유스케이스가 검증될 때까지 Domain/Local 계층에 보류 |
| **5. Figma-Code Drift (디자인-코드 표류)** | Figma에서는 `size="medium"`인데 코드에서는 `size="md"`, 색상은 제각각 수동 복사 | **DTCG JSON SSoT + Style Dictionary + Code Connect CI**로 자동 동기화 강제 |
| **6. No Migration Path (출구 없는 메이저 업그레이드)** | Breaking Change를 남발하면서 Codemod 없이 "알아서 고치세요"라고 공지 | SemVer 엄격 준수 + **AST Codemod + 최소 1사이클 Deprecation 유예** 보장 |

---

## 13. 멀티 플랫폼(Web·iOS·Android) 동기화 거버넌스 & 분기별 스코어카드

웹(React)을 넘어 iOS(SwiftUI)와 Android(Jetpack Compose)까지 지원하는 멀티 플랫폼 디자인 시스템에서는 **"어디까지 통일하고, 어디부터 플랫폼 네이티브 관습을 존중할 것인가"**가 거버넌스의 핵심입니다.

### 13.1 Cross-Platform Parity vs Platform Idiom 경계 매트릭스

| 아키텍처 요소 | 통일 원칙 (Strict Parity) | 플랫폼 관습 존중 (Native Idiom) |
| :--- | :--- | :--- |
| **Semantic Design Tokens** | **100% 통일** (`color.bg.brand`, `space.4`, `radius.md` 의미·단계 일치) | 단위·타입 표현만 자동 변환 (`rem` vs `CGFloat` vs `dp`) |
| **컴포넌트 이름 & 개념** | **100% 통일** (Web/iOS/Android 모두 `Button`, `Banner`, `BottomSheet`) | 언어별 문법 스타일 준수 (`variant: .primary` vs `variant="primary"`) |
| **내비게이션 & 피커 UX** | 정보 구조 및 핵심 용어 라벨 일관성 유지 | **플랫폼 고유 패턴 존중**: iOS `ActionSheet`/스와이프 뒤로가기, Android `Material Top/Bottom Bar` & 시스템 Back 버튼, Web `Modal/Popover` |
| **터치 타깃 & 폰트 스케일** | 최소 가독성 및 대비 비율(4.5:1) 동일 보장 | Web `rem` 200% 확대, iOS **Dynamic Type**, Android **sp(Scale-independent Pixels)** 각각 네이티브 지원 |

> **실무 경고**: 웹 디자인 시스템의 커스텀 드롭다운이나 웹식 날짜 선택기(Calendar Grid)를 iOS/Android에 똑같이 억지로 구현하려 들면 네이티브 사용자에게는 이질적이고 VoiceOver/TalkBack 접근성까지 망가집니다. **토큰과 브랜드 감성은 100% 공유하되, 플랫폼 네이티브 인터랙션 관습(Jakob's Law)은 존중**하세요.

### 13.2 분기별 Design System Health Scorecard (경영진 보고용)

| 핵심 지표 (KPI) | 측정 원천 | 현재 (Q1) | 목표 (Q4) | 액션 트리거 (임계치 이탈 시) |
| :--- | :--- | :---: | :---: | :--- |
| **Code Adoption Rate** | 전사 GitHub AST Scanner | `62%` | **`82%+`** | 60% 미만 스쿼드 대상 Office Hours & 마이그레이션 페어링 지원 |
| **Figma Detachment Rate** | Figma Library Analytics | `18%` | **`< 5%`** | 특정 컴포넌트 이탈률 15% 초과 시 즉시 Slot/Props 확장 RFC 착수 |
| **Semantic Token Coverage** | CSS/Swift/Kotlin 정적 분석 | `74%` | **`95%+`** | ESLint `no-hardcoded-colors` 규칙 Warning → Error 승격 |
| **WCAG 2.2 AA Pass Rate** | Storybook `addon-a11y` + 수동 감사 | `88%` | **`100%`** | 미준수 컴포넌트 배포 게이트 차단 및 핫픽스 패치 |
| **PR Lead Time / Upgrade Lag** | npm 배포 후 Major 업그레이드 완료 기간 | `9주` | **`2주 이내`** | `jscodeshift` Codemod 자동 PR 봇 도입 |

### 13.3 Domain 4 실전/시험 최종 체크리스트
1. **거버넌스 모델**: 전사 일관성과 제품팀 확장성을 동시에 잡으려면 Centralized나 Federated 단독이 아닌 **Hybrid (Core Team + Contribution Model)**을 선택했는가?
2. **편입 기준 (Rule of Three)**: 1회성 로컬 UI가 아니라 **3개 이상의 제품/화면**에서 반복 검증된 패턴만 Core System에 편입하는가?
3. **SemVer & Codemod**: Prop 삭제·이름 변경 같은 Breaking Change는 반드시 **MAJOR** 버전을 올리고 **AST Codemod + Deprecation 유예 기간**을 제공하는가?
4. **지표 다각화**: Figma 삽입 수(Insertions)만 보지 않고 **Detachment Rate**와 **코드베이스 AST Adoption Rate**를 함께 측정하는가?

---

## 14. 실전 거버넌스 트러블슈팅 시나리오 3선

| 위기 상황 | 잘못된 대응 (❌) | 올바른 거버넌스 처방 (✅) |
| :--- | :--- | :--- |
| **제품팀이 마감에 쫓겨 `Modal` 30개를 전부 `Detach`함** | "앞으로 Detach 금지" 공지 발송 | 즉시 인터뷰하여 누락된 **Slot(예: 헤더 커스텀 배지 영역)**이나 `size="xl"` 옵션을 Core에 추가 후 재연결 |
| **다수 제품팀이 `@company/ui` v1.x에서 v3.0 업그레이드를 거부함** | 구버전 기술 지원 강제 종료 선언 | 핵심 Prop 변환 **AST Codemod** 배포 + 1~2개 파일럿 팀과 1시간 페어링 마이그레이션 후 사례 전파 |
| **특정 스쿼드가 Core 리뷰 대기를 못 참고 사내 UI 키트를 새로 포크함** | 포크 레포지토리 강제 폐쇄 요청 | Core 팀 **Review SLA(영업일 2일 이내 응답)** 수립 + Domain Recipe 계층 개방으로 자발적 합류 유도 |
