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
---

## 15. 엔터프라이즈 디자인 시스템 팀 토폴로지(Team Topologies)와 RACI 매트릭스

디자인 시스템은 기술 프로젝트이기 전에 **조직 커뮤니케이션 구조(Conway's Law)의 산물**입니다. 팀 규모와 성숙도에 맞는 팀 토폴로지와 책임 분담(RACI) 없이는 아무리 훌륭한 컴포넌트도 사내에서 외면받습니다.

### 15.1 Team Topologies 3가지 상호작용 모드 적용

| 팀 역할 | Team Topologies 유형 | 주력 상호작용 모드 | 핵심 미션 |
| :--- | :--- | :--- | :--- |
| **Core DS Team** (코어 플랫폼팀) | **Platform Team** | **X-as-a-Service** (문서·패키지·CI 셀프서비스 제공) + 신규 패턴 시 **Collaboration** | 토큰 파이프라인, 코어 컴포넌트 API, 접근성/성능 SLA, Codemod 유지 |
| **Product Squads** (제품 스쿼드) | **Stream-Aligned Team** | Platform 소비 + **Contribution RFC** 제안 | 비즈니스 가치 전달, 도메인 특화 Recipe 관리, 실전 버그·요구사항 피드백 |
| **DS Advocates / Guild** | **Enabling Team** | **Facilitating** (Office Hours, 페어 코딩, 온보딩 워크숍) | 스쿼드 내부의 마이그레이션 장애물 제거, 디자인 시스템 역량 상향 평준화 |

### 15.2 코어팀 vs 제품 스쿼드 RACI 책임 분담표

| 활동 항목 | Core DS Team | Product Squad | DS Guild / Advocates | UX / A11y Lead |
| :--- | :---: | :---: | :---: | :---: |
| **Tier 1~2 토큰 체계 변경 & SemVer 배포** | **A / R** | I | C | C |
| **신규 코어 컴포넌트 제안 (RFC 작성)** | C | **R** (또는 공동) | C | C |
| **신규 코어 컴포넌트 최종 API 승인 & 유지** | **A / R** | I | I | C |
| **도메인 특화 Recipe 컴포넌트 관리** | I (컨설팅) | **A / R** | C | I |
| **Major 업그레이드 AST Codemod 제공** | **A / R** | R (실행 및 PR) | C (지원) | I |

---

## 16. 다중 브랜드 M&A 통합 및 화이트라벨(White-Label) 거버넌스 전략

기업 인수합병(M&A)이나 다중 브랜드 확장 시 "각 브랜드의 개성을 살리면서 하나의 코어 시스템을 공유할 것인가, 아니면 따로 갈 것인가"는 가장 어려운 아키텍처 의사결정입니다.

### 16.1 브랜드 자율성 vs UX 일관성 경계 매트릭스 (Locked vs Themeable)

| 레이어 | 허용 여부 | 구체적 항목 | 경계 이유 |
| :--- | :---: | :--- | :--- |
| **Themeable (자유 변경 허용)** | **허용 (Semantic Token)** | Brand Primary/Accent Color, Font Family, Border Radius(각진 vs 둥근), Shadow 톤, 브랜드 일러스트/모션 이징 | 브랜드 정체성(Brand Identity) 표현을 극대화하면서 HTML 구조나 JS 로직을 건드리지 않음 |
| **Constrained (범위 내 선택)** | **제한적 허용** | Density Mode(Compact/Comfortable), 타이포그래피 스케일 비율 | 극단적 밀도 축소로 터치 타겟이 깨지는 것을 막기 위해 사전 정의된 모드 내에서만 선택 |
| **Locked Contract (절대 변경 금지)** | **금지 (Core 계약)** | **WCAG 2.2 명도 대비(4.5:1/3:1)**, 키보드 내비게이션(APG), Focus Ring 가시성, 에러 상태 구조, `4px/8px` 기본 그리드 리듬 | 접근성과 사용성 표준은 브랜드가 바뀌어도 타협할 수 없는 제품 안전 계약 |

### 16.2 다중 브랜드 통합 6개월 3단계 로드맵

1. **Months 1–2 (Token Unification First)**: 각 자회사 제품의 레거시 색상을 억지로 바꾸지 말고, 먼저 동일한 **Semantic Token 이름(`--ds-bg-action-primary`)**을 각 사의 기존 CSS 위에 매핑해 **어휘(Vocabulary)를 100% 통일**합니다.
2. **Months 3–4 (Headless Core 공유)**: 접근성과 상태 로직이 동일한 `Modal`, `Combobox`, `Tabs`, `Toast`를 공통 Headless + Token Styled 패키지로 통합 배포합니다.
3. **Months 5–6 (Brand Switch CI & Visual Matrix)**: Chromatic이나 Playwright에서 단일 PR마다 `Brand A × Dark`, `Brand B × Light` 매트릭스 스냅샷을 자동 비교해 한 브랜드의 수정이 타 브랜드 레이아웃을 깨뜨리지 않도록 방어합니다.

---

## 17. Design System Analytics & Telemetry: Figma + Code Scanner 통합 측정

"디자인 시스템 팀이 1년 동안 열심히 만들었는데 실제로 얼마나 쓰이고 있나?"를 감이 아니라 **디자인(Figma) + 프로덕션 코드(AST) 양면 텔레메트리**로 증명해야 예산을 방어할 수 있습니다.

### 17.1 Figma Library Analytics API + AST Code Scanner 결합 지표

1. **Figma 측 (Design Adoption & Detachment)**:
   - Figma Enterprise의 **Library Analytics API**를 주간 크론잡으로 수집해 컴포넌트별 `Insertions(삽입 수)`, `Detachments(인스턴스 분리 수)`, `Detachment Rate = Detach / (Insert + Detach)`를 추적합니다.
   - 특정 컴포넌트(예: `Card_v2`)의 Detach율이 `15%`를 넘었다면 디자이너가 나태한 것이 아니라 **Slot Prop이 누락되어 강제로 분해하고 있다는 아키텍처 결함 신호**입니다.
2. **Code 측 (`react-scanner` AST 정적 분석)**:
   - 매주 전사 프론트엔드 레포지토리를 AST로 스캔해:
     - **Component Adoption Rate** = $\frac{\text{DS 컴포넌트 인스턴스 수}}{\text{DS 컴포넌트 수} + \text{동등한 레거시/네이티브 DOM 요소 수}}$
     - **Prop Distribution (프롭 사용률 분석)**: `Button`에 `variant="subtle-outline"`이 1년간 전사 코드에서 단 2번만 쓰였다면 다음 Major 버전에서 폐기(Deprecation)할 객관적 근거를 확보합니다.
     - **Zombie Components (좀비 컴포넌트)**: 6개월간 신규 Insert와 코드 Import가 모두 0건인 컴포넌트는 유지보수 부채이므로 아카이브합니다.

---

## 18. AI 시대(2025–2026) 디자인 시스템 거버넌스: AI-Generated UI 품질 통제

LLM과 AI 코딩 에이전트가 프론트엔드 코드의 절반 이상을 생성하는 환경에서, 가장 새로운 디자인 시스템 파괴 요인은 **"AI가 매번 임의의 Tailwind 클래스와 하드코딩 Hex로 새 버튼을 즉석 생성하는 현상"**입니다.

### 18.1 AI-Generated UI 거버넌스 3중 방어막 (Guardrails)

1. **Context Layer (MCP + `llms.txt` / Code Connect)**: 디자인 시스템 문서 사이트 루트에 AI 에이전트용 압축 명세 파일(`llms-full.txt`: 전체 컴포넌트 Props, 금지 안티패턴, 시맨틱 토큰 목록)을 제공하고, Figma MCP를 통해 실제 사내 컴포넌트 시그니처를 컨텍스트로 주입합니다.
2. **Static Guard Layer (Custom ESLint Rules in CI)**: AI가 생성한 PR이라도 `no-restricted-syntax` ESLint 규칙이 **하드코딩 색상(`#...`), Raw `<button>` / `<input>` 직접 사용, 금지된 Legacy Import**를 감지하면 CI 빌드를 즉시 차단하고 에러 메시지에 `"대신 @ds/react의 <Button variant='primary'>를 사용하세요"`라고 자동 교정 힌트를 출력합니다.
3. **Living Documentation Single Source**: 컴포넌트의 TSDoc 주석, TypeScript Prop 타입, `.figma.tsx` Code Connect, Storybook 문서를 단일 소스에서 자동 생성해 **사람과 AI가 보는 문서가 100% 일치**하게 유지합니다.

---

## 19. Design Systems 아키텍트 종합 심사 체크리스트 & 90일 조직 설득 플레이북

신규 디자인 시스템 런칭 또는 전면 리빌딩 시 첫 90일 동안 경영진과 제품 스쿼드의 지지를 동시에 확보하는 실행 플레이북입니다.

| 기간 | 핵심 목표 | 구체적 산출물 & 설득 전략 |
| :--- | :--- | :--- |
| **Day 1–30 (Audit & Alignment)** | UI 파편화 가시화 & 파일럿 선정 | 실제 프로덕션에서 쓰이는 **버튼 14종·회색 27종 스크린샷 콜라주(Interface Inventory)**로 경영진 설득 + 가장 의욕적인 **1개 파일럿 스쿼드** 확보 |
| **Day 31–60 (Tokens + Core 8)** | 최소 실용 시스템(MVDS) 구축 | W3C DTCG 3계층 토큰 + **Core 8 컴포넌트**(Button, Input, Select, Checkbox, Modal, Toast, Badge, Card)를 접근성·다크모드 내장 상태로 배포 |
| **Day 61–90 (Pilot Impact & Governance)** | 정량 성과 입증 & 거버넌스 오픈 | 파일럿 팀의 **화면 구현 속도 단축 + QA 버그 감소 수치** 발표, 주간 Office Hours 및 첫 Contribution RFC 프로세스 개시 |
---

## 20. 디자인 시스템 예산 · 스폰서십 유지 & 엔터프라이즈 위기 대응 플레이북

훌륭하게 구축된 디자인 시스템도 **스폰서 임원이 교체되거나 경기 침체로 플랫폼 팀 구조조정 압박**이 오면 1순위로 축소 대상이 되기 쉽습니다. 장기 생존과 재무적 정당성을 지키는 거버넌스 전략입니다.

### 20.1 경영진 설득용 ROI 화폐 환산 공식 (Forrester / Anova 모델)

단순히 "일관성이 좋아졌다"는 추상적 보고는 통하지 않습니다. **시간 절감(Efficiency) + 결함 감소(Quality) + 출시 단축(Time-to-Market)** 3개 축을 보수적 재무 수치로 환산합니다.

$$\text{Annual Net Savings} = \left(N_{\text{screens}} \times \Delta T_{\text{hours}} \times C_{\text{hourly}}\right) + \left(\Delta B_{\text{QA}} \times C_{\text{bugfix}}\right) - C_{\text{DS\_Team}}$$

- **실전 산출 예시**:
  - 사내 12개 제품 스쿼드가 연간 신규 화면/플로우 `240개`를 구현할 때, 디자인 시스템 + Code Connect 도입으로 화면당 디자인·프론트엔드·QA 왕복 시간이 평균 `14시간 → 5시간`(**화면당 9시간 절감**)으로 단축되었다면: `240 × 9시간 × 보수적 시간당 인건비 7만 원 = 1억 5,120만 원`.
  - 여기에 UI·접근성 회귀 버그 감소분과 다중 브랜드 테마 전환 공수 절감액을 합산해 **보수적 할인 계수(0.7×)**를 곱해도 플랫폼 팀 운영비 대비 명확한 순이익(Positive ROI)을 입증할 수 있습니다.

### 20.2 디자인 시스템 조직의 4대 위기 상황별 대응 매트릭스

| 위기 시나리오 | 징후 (Early Warning) | 즉각 대응 플레이북 |
| :--- | :--- | :--- |
| **1. "디자인 시스템 때문에 신기능 개발이 느려진다"** | 제품 스쿼드들이 코어 팀 PR 리뷰를 우회해 로컬 복제(`Snowflake`) 남발 | 코어 팀의 중앙 승인 병목 해체! **3-Tier 격리(Core / Domain Recipe / Local)**를 선언하고, 제품 스쿼드가 **Office Hours + Self-Serve RFC**로 직접 기여할 수 있게 통로 개방 |
| **2. "디자이너와 개발자의 컴포넌트 버전이 반년째 어긋나 있다"** | Figma에서는 `v3`, 코드 npm은 `v1.8` 사용 중 | 2주간 신규 기능 추가 동결(**Parity Sprint**) 선언 → Code Connect 매핑 점검 → AST Codemod로 제품팀 `v3` 일괄 마이그레이션 지원 |
| **3. "외부 에이전시/신규 입사자가 시스템을 무시하고 새 CSS 작성"** | PR마다 임의의 Tailwind 색상·커스텀 모달 유입 | `eslint-plugin` + CI 게이트로 Raw 태그/하드코딩 색상 차단 + **15분 온보딩 튜토리얼 & AI MCP 규칙 파일** 자동 배포 |
| **4. "경영진이 디자인 시스템 팀 예산을 절반으로 줄이려 함"** | "이제 버튼 다 만들었으니 유지보수 인력 1명만 남기자" 주장 | **Design System Health Scorecard** 제출: 컴포넌트 유지보수가 아니라 **WCAG/EAA 법적 컴플라이언스, AI UI 가드레일, 분기별 스쿼드 개발 속도(+35%)** 유지가 핵심 가치임을 데이터로 증명 |

### 20.3 분기별 Design System Health Scorecard 표준 템플릿

| 지표 영역 | 핵심 KPI | 목표 임계값 (Target) | 데이터 출처 |
| :--- | :--- | :---: | :--- |
| **코드 채택률** | 전사 제품 코드 내 DS 컴포넌트 점유율 | **≥ 75%** | `react-scanner` AST 주간 크론 |
| **디자인 무결성** | Figma 라이브러리 평균 Detachment Rate | **≤ 5%** | Figma Library Analytics API |
| **접근성 준수율** | 코어 컴포넌트 `axe-core` + 키보드 APG 통과율 | **100%** | Storybook / Playwright CI |
| **개발자 경험 (DX)** | 분기별 내부 NPS / CSAT 설문 & RFC 평균 머지 리드타임 | **NPS ≥ +40 / ≤ 5영업일** | 사내 설문 + GitHub Insights |
---

## 21. 오픈소스·인하우스 디자인 시스템 벤치마킹 & 거버넌스 성숙도 자가진단

전 세계 선도 기업들의 디자인 시스템(Polaris, Carbon, Spectrum, Material 3, Radix)이 어떤 거버넌스 문제를 해결하기 위해 특정 아키텍처를 택했는지 비교하고, 자사 조직의 현재 좌표를 진단합니다.

### 21.1 글로벌 레퍼런스 디자인 시스템 4대 아키텍처 비교

| 시스템 (조직) | 아키텍처 핵심 특징 | 배워야 할 실무 거버넌스 패턴 |
| :--- | :--- | :--- |
| **Shopify Polaris** | 강력한 도메인 특화(커머스) + 명쾌한 Do/Don't 문서화 + App Bridge 통합 | 제품 맥락(커머스 관리자)에 맞춘 Opinionated API 설계와 촘촘한 UX 라이팅 가이드 |
| **IBM Carbon** | **Multi-theme(White/g10/g90/g100) + 16컬럼 그리드 + 엔터프라이즈 데이터 테이블** | 대규모 B2B 고밀도 UI, 엄격한 W3C/WCAG 접근성 검증 및 다중 프레임워크(React/Web Components) 병행 |
| **Adobe Spectrum 2** | **Adaptive Color(Leonardo 알고리즘)** + 다중 플랫폼(Web/iOS/Android/Desktop) SSoT | 알고리즘 기반 대비 보장 색상 생성과 광범위한 플랫폼 패리티 관리 |
| **Radix Primitives** | **Zero-Styling Headless + `asChild` Slot + 완전한 WAI-ARIA APG 내장** | 스타일(Design Tokens)과 인터랙션/접근성(Behavior)의 완벽한 관심사 분리(SoC) |

### 21.2 조직 거버넌스 성숙도 자가진단 6대 질문 (Audit Check)

1. 디자인 토큰 값을 변경했을 때 Figma, Web CSS, iOS, Android가 **수동 복사 없이 단일 PR로 자동 동기화**되는가?
2. 제품 스쿼드가 코어 컴포넌트의 버그를 고치거나 새 Variant를 추가하고 싶을 때 **명확한 RFC 템플릿과 5영업일 이내 리뷰 SLA**가 작동하는가?
3. Major 버전 업그레이드 시 제품 팀의 수작업 수정 부담을 줄여주는 **`jscodeshift` Codemod**와 마이그레이션 가이드가 함께 배포되는가?
4. 사내 프론트엔드 코드베이스에서 **디자인 시스템 채택률(Adoption Rate)과 Figma 이탈률(Detachment Rate)**을 매월 정량적으로 추적하고 있는가?
5. AI 코딩 어시스턴트(MCP/Copilot)가 임의의 div와 하드코딩 색상을 생성하지 않도록 **Code Connect + `llms.txt` + ESLint 가드**가 연결되어 있는가?
---

## 22. 글로벌 거버넌스 사례 심층: Contribution 심사 루브릭 & 다중 팀 온보딩

### 22.1 Contribution RFC 승인/반려 4대 평가 루브릭 (Rule of Three 기반)

제품 스쿼드가 새 컴포넌트나 기능을 코어 시스템에 기여(Contribute)하겠다고 RFC를 올렸을 때, 코어 팀은 감정이나 직급이 아닌 아래 4개 객관적 기준표로 5영업일 내 판정합니다.

| 심사 기준 | 코어 편입 승인 (Green) | 도메인 Recipe 또는 로컬 유지 (Yellow/Red) |
| :--- | :--- | :--- |
| **1. 범용성 (Rule of Three)** | 최소 **3개 이상의 독립 제품/도메인**에서 동일한 인터랙션 요구 확인 | 특정 1개 팀의 특수 비즈니스 로직(예: 특정 정산 위젯)에 종속 |
| **2. 토큰·API 일관성** | 기존 DTCG 시맨틱 토큰과 코어 Prop 네이밍 규칙(`variant`, `size`)을 100% 준수 | 독자적 Hex 색상과 타 컴포넌트와 충돌하는 비표준 Prop 구조 사용 |
| **3. 접근성 & 테스트 완결성** | WAI-ARIA APG 키보드 계약 + `vitest-axe` + Storybook 스냅샷 포함 | 마우스 클릭만 되고 키보드·스크린리더 검증 누락 |
| **4. 장기 유지보수 책임** | 최초 기여 후 코어 팀이 유지보수 이관(Handover) 받을 수 있는 명확한 문서·테스트 구비 | "일단 급하니 넣고 나중에 고치자" 식의 테스트 없는 임시 코드 |

### 22.2 신규 스쿼드 온보딩 30분 워크숍 표준 커리큘럼

1. **0~10분 (Token Mindset)**: 하드코딩 금지 원칙, `@theme`/CSS 변수 구조, 다크모드·밀도 모드 자동 전환 데모.
2. **10~20분 (Figma Dev Mode + Code Connect + MCP)**: Figma에서 컴포넌트를 클릭해 실제 JSX 스니펫을 복사하고 ESLint/AI 가드레일을 통과하는 실습.
3. **20~30분 (Escape Hatch & Contribution)**: 코어에 없는 UI가 필요할 때 **Local Snowflake → Domain Recipe → RFC 제안** 순으로 안전하게 확장하는 절차 안내.
