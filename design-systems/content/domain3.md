# Domain 3: Code Connect, 핸드오프 및 AI MCP 통합 (25%)

디자인 시스템의 진정한 가치는 Figma 캔버스가 아니라 **사용자가 만나는 프로덕션 코드(React, iOS, Android)**에서 완성됩니다. Domain 3는 디자인과 코드 사이의 번역 손실(Translation Loss)을 제거하는 자동화 파이프라인을 다룹니다.

---

## 1. Figma Code Connect: 추측성 CSS에서 실제 코드로

일반 Dev Mode는 Figma 레이어를 보고 `display: flex; background: #2563EB;` 같은 원시 CSS를 추측해 생성합니다. 하지만 실제 개발자가 필요한 것은 **`<Button variant="primary" size="md">저장</Button>`**이라는 자사 디자인 시스템 패키지 코드입니다.

### Code Connect 매핑 아키텍처 (`.figma.tsx`)

```tsx
import figma from "@figma/code-connect";
import { Button } from "@/components/ui/Button";

figma.connect(
  Button,
  "https://www.figma.com/design/abc123/Design-System?node-id=102-45",
  {
    props: {
      variant: figma.enum("Hierarchy", {
        Primary: "primary",
        Secondary: "secondary",
        Ghost: "ghost",
      }),
      size: figma.enum("Size", {
        Small: "sm",
        Medium: "md",
        Large: "lg",
      }),
      disabled: figma.boolean("Disabled"),
      label: figma.string("Label"),
      icon: figma.instance("Leading Icon"),
    },
    example: ({ variant, size, disabled, label, icon }) => (
      <Button variant={variant} size={size} disabled={disabled} leftIcon={icon}>
        {label}
      </Button>
    ),
  }
);
```

### Code Connect의 3가지 핵심 이점
1. **Prop 1:1 정합성 강제**: Figma의 `Hierarchy` 속성 이름과 React의 `variant` prop 이름이 달라도 `figma.enum()`으로 정확히 번역하며, 불일치 시 CI에서 즉시 감지합니다.
2. **복붙 가능한 실제 import 경로**: 개발자가 Dev Mode에서 클릭 즉시 실제 사내 패키지의 import 문과 prop 조합을 복사합니다.
3. **다중 플랫폼 지원**: React/HTML뿐만 아니라 SwiftUI(`.figma.swift`), Jetpack Compose(`.figma.kt`)까지 플랫폼별 매핑을 지원합니다.

---

## 2. 디자인-코드 토큰 자동화 파이프라인 (CI/CD)

수동으로 Figma 색상을 복사해 CSS에 붙여넣는 순간 SSoT(단일 진실 공급원)는 깨집니다.

```text
[Figma Variables] ──(Tokens Studio / Variables REST API)──▶ [tokens.json (W3C DTCG)]
                                                                    │
                                                          (GitHub PR + Style Dictionary v4)
                                                                    │
                                         ┌──────────────────────────┼──────────────────────────┐
                                         ▼                          ▼                          ▼
                                 [CSS Variables]             [iOS Swift]              [Android Compose]
                              --color-bg-brand             Color.bgBrand              AppColors.bgBrand
```

### Style Dictionary v4 빌드 규칙
- **Platform Transforms**: `dimension` 토큰(`16px`)을 웹에서는 `1rem`으로, iOS에서는 `16.0` (CGFloat), Android에서는 `16.dp`로 자동 변환합니다.
- **Automated PR (GitHub Actions)**: 디자이너가 Figma에서 토큰을 수정하고 Publish하면 웹훅(Webhook)이 GitHub PR을 자동 생성하며, 시각적 회귀 테스트(Chromatic/Storybook) 통과 후 머지됩니다.

---

## 3. Figma MCP Server & AI-Assisted Design-to-Code

2025–2026년 가장 큰 변화는 **AI 코딩 에이전트(Antigravity, Cursor 등)가 MCP(Model Context Protocol)를 통해 Figma 디자인을 직접 읽는 워크플로우**입니다.

| 기존 AI 코드 생성 (스크린샷 기반) | Figma MCP + Code Connect 기반 |
| :--- | :--- |
| 이미지를 보고 색상을 `#2564eb`처럼 근사치 하드코딩 | **Variable 이름(`var(--color-bg-brand)`)을 정확히 추출** |
| 사내 컴포넌트를 모르고 `<div>`, `<button>` 새로 생성 | **Code Connect 매핑을 읽어 `<Button variant="primary" />` 호출** |
| Auto Layout 간격·반응형 의도를 추측해 깨짐 | **Flexbox/Gap/Constraints 메타데이터를 구조적으로 파싱** |

> **🎯 실전/시험 함정**: Figma Dev Mode의 기본 Inspect 패널이 보여주는 CSS 코드를 그대로 프로덕션에 복사해 넣는 것은 **안티패턴**입니다. 기본 CSS는 `position: absolute`, 고정 `width: 342px`, 하드코딩된 Hex 값을 포함할 수 있으므로, 반드시 **Design Token 변수와 Code Connect 컴포넌트**를 통해 시맨틱하게 구현해야 합니다.

---

## 4. 핸드오프(Handoff) 품질 체크리스트

1. **Ready for Dev 상태 표시**: 작업 중인 시안(WIP)과 개발 착수 가능 섹션을 명확히 분리.
2. **Edge Case 명세**: 정상 상태(Happy Path) 외에 **Empty State, Loading(Skeleton), Error State, 2줄 이상 텍스트 Overflow(Truncation)** 시안 필수 포함.
3. **Annotations (주석)**: 키보드 Tab 순서, 스크린리더 대체 텍스트, 애니메이션 이징(Easing)/지속시간 명시.


---

## 5. 실전 Design Systems 거버넌스: 컴포넌트 API 설계 · Versioning · Contribution 모델

### 5.1 컴포넌트 API 설계 5대 원칙 (React/Web Components)
1. **Composition over Configuration**: `title`, `subtitle`, `icon`, `badge` 등 수십 개 Props 나열 대신 **Slots / Children 합성 패턴**(`<Card><Card.Header>...</Card.Header></Card>`) 사용.
2. **Polymorphic `as` / `asChild` 패턴**: 시각적 스타일은 `<Button>`을 유지하되 시맨틱 HTML은 `<a>`(링크) 또는 `<button>`으로 렌더링 가능하게 설계.
3. **Controlled & Uncontrolled 동시 지원**: `value` + `onChange`와 `defaultValue`를 모두 지원해 사용 편의성 극대화.
4. **Accessible by Default**: 컴포넌트 내부에 `aria-expanded`, `aria-controls`, 포커스 링, 키보드 네비게이션을 기본 내장.
5. **Semantic Versioning (SemVer) + Deprecation Codemod**: Breaking Change(`MAJOR` 업데이트) 시 최소 1개 마이너 버전 동안 `@deprecated` 경고와 자동 마이그레이션 스크립트(Codemod) 제공.


---

## 6. 실전 Design Systems 심화: CSS Architecture · Container Queries · Visual Regression Testing

### 6.1 모던 CSS 디자인 시스템 아키텍처
- **Cascade Layers (`@layer tokens, reset, base, components, utilities;`)**: CSS 우선순위(Specificity) 충돌을 원천 제거해 컴포넌트 스타일이 유틸리티 클래스나 오버라이드에 예측 가능하게 동작하도록 계층화.
- **Container Queries (`@container`)**: 뷰포트 크기가 아닌 **부모 카드/사이드바 컨테이너 너비**에 따라 컴포넌트 스스로 레이아웃(가로형 ↔ 세로형)을 전환하는 진정한 모듈형 반응형 컴포넌트 구현.
- **Visual Regression Testing (Chromatic / Playwright)**: Storybook 모든 스토리의 픽셀 스냅샷을 PR마다 자동 비교해 의도치 않은 여백·색상·폰트 깨짐을 배포 전 100% 차단합니다.
