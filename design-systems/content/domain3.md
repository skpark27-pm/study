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

---

## 7. React Headless + Styled 컴포넌트 아키텍처 실전 구현 Lab

프로덕션 디자인 시스템 코드의 핵심은 **동작/접근성(Behavior)과 스타일(Tokens)의 분리** 및 **예측 가능한 Props 합성**입니다.

### 7.1 Polymorphic `asChild` (Slot 병합) 패턴 구현

`<Button>`의 시각적 디자인을 그대로 쓰면서 실제 DOM은 React Router의 `<Link>`나 `<a>` 태그로 렌더링해야 할 때, `as` prop은 TypeScript 제네릭 추론이 무겁고 ref 타입 충돌이 잦습니다. 현대 시스템(Radix UI 기반)은 **`asChild` + `Slot` 패턴**을 사용합니다.

```tsx
import * as React from "react";
import { Slot } from "@radix-ui/react-slot";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  isLoading?: boolean;
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = "primary", size = "md", isLoading = false, asChild = false, className = "", children, disabled, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        ref={ref}
        data-variant={variant}
        data-size={size}
        data-loading={isLoading ? "true" : undefined}
        aria-busy={isLoading || undefined}
        disabled={disabled || isLoading}
        className={`ds-btn ${className}`.trim()}
        {...props}
      >
        {children}
      </Comp>
    );
  }
);
Button.displayName = "Button";

// 사용 예: Button 스타일을 가진 <a> 링크 (중첩 <button><a> 금지 위반 방지!)
// <Button asChild variant="secondary"><a href="/docs">문서 보기</a></Button>
```

### 7.2 TypeScript Discriminated Union으로 잘못된 Prop 조합 컴파일 차단
아이콘만 있는 버튼(`iconOnly`)인데 `aria-label`을 빠뜨리면 접근성 결함이 됩니다. TypeScript 유니온 타입으로 빌드 타임에 이를 강제할 수 있습니다.

```tsx
type IconButtonGuard =
  | { iconOnly: true; "aria-label": string; children?: never }
  | { iconOnly?: false; children: React.ReactNode };
```
이 패턴을 적용하면 개발자가 `<Button iconOnly />`를 쓰면서 `aria-label`을 누락했을 때 VS Code와 CI `tsc`가 즉시 컴파일 에러를 발생시킵니다(**Shift-Left Accessibility**).

---

## 8. 모던 CSS 아키텍처 심화: `@layer`, `@container`, `:has()` & Token Fallback

외부 팀이나 레거시 CSS가 공존하는 대규모 웹 앱에서 디자인 시스템 스타일이 깨지지 않게 보호하는 CSS 엔지니어링 전략입니다.

### 8.1 CSS Cascade Layers (`@layer`) + 3단 토큰 Fallback 체인

```css
/* 1. 레이어 우선순위 최상단 선언 (나중에 선언될수록 우선순위 높음) */
@layer reset, tokens, base, components, utilities;

@layer components {
  .ds-btn {
    /* Tier 3(컴포넌트 오버라이드) -> Tier 2(시맨틱) -> 최후 폴백 */
    background-color: var(--ds-btn-bg, var(--ds-color-bg-brand-default, #2563eb));
    color: var(--ds-btn-fg, var(--ds-color-text-inverse, #ffffff));
    border-radius: var(--ds-btn-radius, var(--ds-radius-md, 0.5rem));
    min-height: var(--ds-control-height-md, 2.5rem);
    padding-inline: var(--ds-space-4, 1rem);
    transition: background-color var(--ds-motion-duration-fast, 120ms) ease;
  }

  .ds-btn[data-variant="secondary"] {
    --ds-btn-bg: var(--ds-color-bg-subtle);
    --ds-btn-fg: var(--ds-color-text-primary);
  }

  .ds-btn:focus-visible {
    outline: 2px solid var(--ds-color-border-focus, #1d4ed8);
    outline-offset: 2px;
  }
}
```
`@layer`를 쓰면 `.ds-btn[data-variant="secondary"]`의 선택자 명시도(Specificity)가 `(0, 2, 0)`이더라도, 뒤쪽 `@layer utilities`에 있는 단일 클래스 `.w-full` `(0, 1, 0)`이 깔끔하게 우선 적용되어 **`!important` 지옥을 완전히 제거**합니다.

### 8.2 Container Queries (`@container`) 기반 자율 반응형 카드

```css
.ds-card-wrapper {
  container-type: inline-size;
  container-name: card;
}

.ds-card {
  display: flex;
  flex-direction: column;
  gap: var(--ds-space-3);
}

/* 뷰포트가 아니라 부모 카드 영역이 420px 이상일 때만 가로 배치로 자동 전환 */
@container card (min-width: 420px) {
  .ds-card {
    flex-direction: row;
    align-items: center;
  }
}
```

### 8.3 스타일링 엔진 선택 트레이드오프 (2025–2026 기준)

| 아키텍처 | 대표 도구 | 장점 | 단점 및 주의사항 |
| :--- | :--- | :--- | :--- |
| **CSS Variables + CSS Modules / Vanilla Extract** | CSS Modules, Vanilla Extract | **Zero-Runtime**, React Server Components(RSC) 100% 호환, 최고 성능 | 동적 스타일 조합 시 `data-*` 속성 설계 필요 |
| **Atomic Zero-Runtime CSS** | Tailwind CSS v4 (`@theme`), Panda CSS, StyleX | 극소형 CSS 번들, 토큰 기반 유틸리티 직관성 | 외부 소비자에게 클래스 충돌 주의(`@layer` 또는 prefix 필수) |
| **Runtime CSS-in-JS** | Emotion, Styled-components | JS props 기반 동적 스타일링 용이 | **RSC 비호환**, 매 렌더링마다 스타일 주입 오버헤드(INP 성능 저하) |

---

## 9. Figma Code Connect 고급 패턴 & 멀티 플랫폼 매핑

단일 버튼 매핑을 넘어, 중첩된 하위 컴포넌트와 다중 플랫폼(iOS/Android)을 1:1로 동기화하는 고급 패턴입니다.

### 9.1 `figma.nestedProps()` & `figma.children()` 실전 매핑

```tsx
// Card.figma.tsx — 중첩된 Header와 Slot children 매핑
import figma from "@figma/code-connect";
import { Card } from "@/components/ui/Card";

figma.connect(Card, "https://www.figma.com/design/xyz/DS?node-id=210-12", {
  props: {
    elevation: figma.enum("Elevation", { Flat: "flat", Raised: "raised" }),
    header: figma.nestedProps("Card Header", {
      title: figma.string("Title"),
      subtitle: figma.string("Subtitle"),
    }),
    bodySlot: figma.children("Body Slot"),
  },
  example: ({ elevation, header, bodySlot }) => (
    <Card elevation={elevation}>
      <Card.Header title={header.title} subtitle={header.subtitle} />
      <Card.Body>{bodySlot}</Card.Body>
    </Card>
  ),
});
```

### 9.2 모바일 네이티브 플랫폼 매핑 (SwiftUI 예시)

```swift
// Button.figma.swift
import Figma
import DesignSystemUI

struct DSButton_doc: FigmaConnect {
    let component = DSButton.self
    let figmaNodeUrl = "https://www.figma.com/design/xyz/DS?node-id=102-45"

    @FigmaEnum("Hierarchy", mapping: ["Primary": .primary, "Secondary": .secondary])
    var variant: DSButton.Variant = .primary

    @FigmaString("Label")
    var label: String = "확인"

    var body: some View {
        DSButton(label, variant: variant) {}
    }
}
```
- **CI 검증 커맨드**: PR마다 `npx figma connect parse`를 실행해 React/Swift/Kotlin 컴포넌트의 실제 타입 정의와 `.figma.*` 매핑 파일 사이에 깨진 Prop이 없는지 자동 검사합니다.

---

## 10. Figma MCP Server AI 에이전트 워크플로우 & Storybook CSF 3.0

### 10.1 Figma MCP Server 기반 Design-to-Code 4단계 프로토콜
1. **컨텍스트 추출 (`get_design_context`)**: AI 에이전트가 Figma 노드 URL에서 레이아웃 트리(Flex direction, gap, padding), 텍스트, 바인딩된 **Variable ID**를 구조화된 JSON/XML로 수신합니다.
2. **토큰 역조회 (`get_variable_defs`)**: 추출된 Variable ID를 실제 CSS 변수(`--ds-color-bg-brand`)와 매핑해 **Hex 하드코딩을 0%로 차단**합니다.
3. **Code Connect 매핑 확인 (`get_code_connect_map`)**: 해당 Figma 노드가 이미 `@company/ui` 패키지의 `<Card>` 또는 `<Button>`과 연결되어 있다면, AI가 새 HTML을 짜지 않고 **기존 라이브러리 컴포넌트를 그대로 `import`해 조립**합니다.
4. **Edge Case 보완**: 디자인 시안에 없는 로딩/에러/키보드 접근성(`aria-live`, `:focus-visible`) 상태를 컴포넌트 계약에 따라 자동 보완하고 Storybook 테스트를 생성합니다.

### 10.2 Storybook CSF 3.0 (`play` Function) + Chromatic 통합 테스트

```tsx
import type { Meta, StoryObj } from "@storybook/react";
import { expect, userEvent, within } from "@storybook/test";
import { Button } from "./Button";

const meta: Meta<typeof Button> = {
  title: "Primitives/Button",
  component: Button,
  tags: ["autodocs"],
};
export default meta;

export const KeyboardInteraction: StoryObj<typeof Button> = {
  args: { variant: "primary", children: "저장하기" },
  play: async ({ canvasElement }) => {
    const canvas = within(canvasElement);
    const btn = canvas.getByRole("button", { name: "저장하기" });
    await userEvent.tab();
    await expect(btn).toHaveFocus();
  },
};
```
Storybook의 `play` 함수는 브라우저 환경에서 실제 키보드 포커스·클릭·상태 변화를 검증하며, `@storybook/addon-a11y`(axe-core)가 접근성 위반을 감지하고, **Chromatic**이 Light/Dark 모드 및 320px/1280px 뷰포트의 픽셀 회귀를 자동 검사합니다.

> **🎯 실전/시험 함정**: "Figma Code Connect를 구축하면 Figma에서 버튼을 수정할 때마다 실제 GitHub의 React 컴포넌트 코드가 자동으로 수정·배포된다"는 인식은 **완전한 오해**입니다. Code Connect는 **단방향 매핑/문서화 브릿지(Dev Mode와 MCP가 올바른 사내 코드 스니펫과 import를 참조하도록 연결)**일 뿐, 프로덕션 컴포넌트 로직 자체를 자동 생성·덮어쓰기하지 않습니다. 실제 토큰 동기화는 **DTCG JSON + Style Dictionary CI 파이프라인**이 담당합니다.

---

## 11. 모노레포 패키지 배포 아키텍처 (Monorepo, Tree-Shaking & Changesets)

엔터프라이즈 디자인 시스템 코드베이스는 토큰, 아이콘, 코어 UI, 도메인 레시피 패키지를 단일 **Monorepo (Turborepo / pnpm workspaces)**로 관리해 버전 정합성을 유지합니다.

### 11.1 패키지 분리 구조 및 `package.json` Exports 계약

```text
packages/
├── tokens/        # @company/ds-tokens (DTCG JSON → CSS, JS, Swift, Kotlin)
├── icons/         # @company/ds-icons  (SVGR React 아이콘, 개별 tree-shakeable 모듈)
├── react/         # @company/ds-react  (Headless + Styled 컴포넌트 라이브러리)
└── eslint-plugin/ # @company/eslint-plugin-ds (하드코딩 토큰/폐기 API 정적 검사)
```

- **Tree-shaking & `sideEffects` 설정**: 소비자가 `<Button>` 1개만 import했는데 거대한 `<DatePicker>`와 `<Chart>` 번들까지 끌려 들어가지 않도록 번들러(tsup / Vite library mode)에서 ESM `preserveModules: true`를 켜고 `package.json`에 `"sideEffects": ["**/*.css"]`를 명시해 JS 코드는 100% Tree-shaking되면서 CSS 파일은 누락되지 않게 합니다.
- **Changesets 기반 자동 릴리즈**: PR 작성자가 `npx changeset`으로 변경 범위(`major`/`minor`/`patch`)와 한국어 릴리즈 노트를 기록하면, CI가 자동으로 `CHANGELOG.md`를 누적하고 `Version Packages` PR을 생성한 뒤 머지 시 npm Registry와 사내 Storybook을 동시 배포합니다.

### 11.2 CSS Subpath Exports & Zero-Conflict 배포
```json
{
  "name": "@company/ds-react",
  "exports": {
    ".": { "import": "./dist/index.mjs", "types": "./dist/index.d.ts" },
    "./styles.css": "./dist/styles.css",
    "./tokens.css": "./dist/tokens.css"
  }
}
```
소비자 앱이 `@company/ds-react/styles.css`를 최상단에서 한 번만 로드하면 내부적으로 `@layer tokens, components`가 적용되어, 소비자 앱의 Tailwind나 CSS Modules와 우선순위 충돌 없이 안전하게 결합됩니다.

### 11.3 Visual Regression Testing (Chromatic) 비용·노이즈 최적화
- **Flaky Test 방지**: 애니메이션(`transition: 0ms` 테스트 모드 강제), 동적 날짜(`MockDate` 고정), 웹 폰트 로딩 완료 대기(`document.fonts.ready`)를 Storybook 데코레이터에 내장하지 않으면 매 PR마다 무고한 픽셀 차이 오탐(False Positive)이 쏟아집니다.
- **뷰포트 매트릭스**: 모든 스토리를 10개 화면 크기로 찍어 비용을 낭비하지 말고, 핵심 반응형 컨테이너 스토리만 `[320px (Reflow), 768px (Tablet), 1280px (Desktop)]` + `[Light, Dark]` 조합으로 선택적 스냅샷을 설정하세요.

---

## 12. 컴포넌트 계약 테스트(Vitest + axe) & 디자인-코드 드리프트(Drift) 감지

시각적 스냅샷(Chromatic)이 "픽셀이 깨지지 않았는가"를 검증한다면, **유닛/통합 계약 테스트**는 "접근성 상태와 키보드 동작이 깨지지 않았는가"를 보장합니다.

### 12.1 Vitest + Testing Library + `vitest-axe` 자동화 테스트 패턴

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { axe } from "vitest-axe";
import { Button } from "./Button";

describe("Button Component Contract", () => {
  it("로딩 상태에서는 aria-busy를 노출하고 중복 클릭을 차단해야 한다", async () => {
    const onClick = vi.fn();
    render(<Button isLoading onClick={onClick}>결제하기</Button>);
    const btn = screen.getByRole("button", { name: "결제하기" });

    expect(btn).toHaveAttribute("aria-busy", "true");
    expect(btn).toBeDisabled();
    await userEvent.click(btn);
    expect(onClick).not.toHaveBeenCalled();
  });

  it("WCAG/axe 자동 접근성 위반이 0건이어야 한다", async () => {
    const { container } = render(<Button variant="primary">확인</Button>);
    const results = await axe(container);
    expect(results.violations).toHaveLength(0);
  });
});
```

### 12.2 Design-Code Drift (디자인-코드 불일치) 상시 감시 루프
- **Prop Parity Check**: Figma Variables/Component Properties API에서 추출한 Variant 이름(`Small`, `Medium`, `Large`)과 TypeScript `ButtonProps["size"]` (`"sm" | "md" | "lg"`) 및 `.figma.tsx` Code Connect 매핑 테이블을 야간 CI 스크립트로 대조해 누락된 옵션이 있으면 자동으로 이슈를 생성합니다.
- **MCP 기반 구현 리뷰**: PR에서 Figma MCP로 생성된 UI 코드를 리뷰할 때, `style={{ color: "#..." }}` 인라인 하드코딩이나 시스템 외부 `<button>` 사용 여부를 ESLint와 함께 자동 체크하면 코드 품질 편차를 획기적으로 줄일 수 있습니다.
