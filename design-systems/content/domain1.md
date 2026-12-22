# Domain 1: 3계층 디자인 토큰 및 W3C DTCG v2025.10 (25%)

디자인 토큰(Design Tokens)은 시각적 디자인 속성(색상, 타이포그래피, 여백, 곡률, 그림자, 모션)을 플랫폼 중립적인 **이름과 값의 쌍(Name-Value Pair)**으로 추상화한 데이터입니다.

---

## 1. 3계층 토큰 아키텍처 (3-Tier Token Architecture)

확장 가능한 엔터프라이즈 시스템은 반드시 **3개 계층(또는 2+1 계층)**으로 토큰을 분리해 **관심사의 분리(Separation of Concerns)**를 달성합니다.

| 계층 (Tier) | 별칭 | 역할 및 명명 규칙 | 예시 | 변경 빈도 / 노출 여부 |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Primitive** | Global / Core / Reference | 브랜드의 원시 팔레트·수치. **의미(Intent) 없음** | `color.blue.500: #2563EB`, `space.4: 16px` | 거의 변하지 않음. **디자이너 UI 노출 차단(Scope 제한)** |
| **Tier 2: Semantic** | Alias / System | **역할과 맥락(Intent)** 부여. 다크모드/브랜드 테마 전환의 핵심 | `color.bg.brand.primary: {color.blue.500}` | 테마(Mode)에 따라 매핑 변경. **실무 기본 사용 계층** |
| **Tier 3: Component** | Specific / Scoped | 특정 컴포넌트의 미세 제어 및 국소 오버라이드 | `button.primary.bg.hover: {color.bg.brand.hover}` | 컴포넌트 리팩토링 시 변경. **과도한 생성 주의** |

### 왜 3계층이어야 하는가? (다크모드 & 멀티 브랜드 예시)
만약 버튼 배경에 Primitive 토큰 `blue-500`을 직접 연결하면, 다크모드에서 버튼을 어두운 파랑(`blue-400`)으로 바꾸고 싶을 때 코드 전체를 찾아 수정해야 합니다. 반면 `Semantic` 계층(`color.action.primary`)을 중간에 두면, **토큰 이름은 그대로 두고 Mode별 매핑 값만 교체**해 0초 만에 테마를 전환할 수 있습니다.

---

## 2. W3C DTCG v2025.10 JSON 스키마 표준

W3C Design Tokens Community Group(DTCG) 표준은 모든 디자인 툴과 빌드 파이프라인(Style Dictionary v4 등)이 호환되는 공식 JSON 포맷입니다.

```json
{
  "color": {
    "$type": "color",
    "blue": {
      "500": {
        "$value": "#2563EB",
        "$description": "Core brand blue primitive"
      }
    },
    "bg": {
      "brand": {
        "$value": "{color.blue.500}",
        "$description": "Primary brand background for CTAs"
      }
    }
  },
  "spacing": {
    "$type": "dimension",
    "md": {
      "$value": "16px"
    }
  }
}
```

### DTCG 핵심 규칙 4가지
1. **`$` 예약어 규칙**: `$value`, `$type`, `$description`, `$extensions`는 반드시 `$`로 시작합니다. 일반 토큰 이름에는 `$`, `{`, `}`, `.`을 사용할 수 없습니다.
2. **타입 상속 (`$type` Inheritance)**: 부모 그룹(`"color": { "$type": "color" }`)에 `$type`을 선언하면 하위 모든 토큰에 자동 상속됩니다.
3. **토큰 참조 (Alias / Reference)**: `{color.blue.500}`처럼 중괄호와 점 표기법으로 상위 티어 토큰을 참조합니다.
4. **복합 토큰 (Composite Tokens)**: `typography` (`fontFamily`, `fontSize`, `fontWeight`, `lineHeight`), `shadow`, `border`는 단일 값이 아닌 객체 형태로 `$value`를 정의합니다.

---

## 3. Figma Variables 아키텍처 & Scoping 전략

Figma Variables는 DTCG 개념을 디자인 툴 내부에 구현한 기능입니다.

| Variable Type | 지원 기능 및 실무 활용 |
| :--- | :--- |
| **Color** | Fill, Stroke, Text 색상. Light/Dark, High-Contrast 모드 매핑 |
| **Number** | Width, Height, Padding, Gap, Border Radius, Opacity (숫자 단위) |
| **String** | 다국어(i18n) 라벨 테스트, 폰트 패밀리/웨이트 바인딩, Variant 속성 제어 |
| **Boolean** | 아이콘 표시 여부(`hasLeadingIcon`), 배지 노출 등 조건부 레이어 토글 |

### 실무 필수 설정: Scoping & Publishing
- **Primitive 컬렉션**: `Hide from publishing`을 체크하거나, 모든 변수의 Scope(배경/텍스트/테두리 체크박스)를 모두 해제하여 **일반 제품 디자이너가 Primitive 색상을 직접 찍지 못하게** 막습니다.
- **Semantic 컬렉션**: `bg.*` 토큰은 Fill에만, `text.*` 토큰은 Text Fill에만, `border.*` 토큰은 Stroke에만 Scope를 허용해 오용을 원천 차단합니다.

> **🎯 실전/시험 함정**: 모든 UI 속성을 무분별하게 **Tier 3 (Component Token)**로 만드는 것은 심각한 안티패턴(Token Bloat)입니다. `card.title.padding.top`처럼 수천 개의 컴포넌트 토큰을 양산하면 유지보수가 불가능해집니다. **Component 토큰은 Semantic 토큰으로 해결되지 않는 예외적 오버라이드나 외부 테마 커스터마이징이 필요한 경우에만** 제한적으로 생성해야 합니다.


---

## 5. 실전 Design Systems 아키텍처: Sub-theming · Spacing Scale · Accessibility Tokens

### 5.1 4px / 8px Spatial Grid & Fluid Typography Scale
- **Spacing Scale**: `4px` 베이스(`0.25rem`, `0.5rem`, `0.75rem`, `1rem`, `1.5rem`, `2rem`, `3rem`, `4rem`)로 일관된 시각적 리듬을 유지하며, 컴포넌트 내부 패딩(`inset`)과 요소 간 간격(`stack`/`inline`) 토큰을 분리합니다.
- **Fluid Typography (`clamp()`)**: `font-size: clamp(1.5rem, 2.5vw + 1rem, 2.5rem);` 로 브레이크포인트 미디어 쿼리 없이 뷰포트에 따라 부드럽게 확장하되, **반드시 `rem` 단위를 혼합해 브라우저 200% 텍스트 확대(WCAG 1.4.4)가 정상 동작하도록 보장**합니다 (`vw` 단독 사용 금지!).

### 5.2 멀티 브랜드 화이트라벨(Multi-Brand) 토큰 계층
- **Core / Primitive Tokens** (고정 팔레트) → **Semantic / Alias Tokens** (`--color-brand-primary`, `--radius-control`) → **Brand Theme Override** (`[data-brand="alpha"]`, `[data-brand="beta"]`) 구조로 단일 컴포넌트 코드베이스에서 다중 브랜드를 0줄 수정으로 지원합니다.

---

## 6. W3C DTCG v2025.10 전체 타입 명세 및 Composite Token 실전 스키마

W3C DTCG 명세는 단순 색상과 크기뿐만 아니라 타이포그래피, 테두리, 그림자, 모션, 그라디언트까지 플랫폼 중립적인 JSON 타입으로 엄격히 정의합니다.

### 6.1 Primitive vs Composite 토큰 타입 전체 매트릭스

| 구분 | `$type` 명칭 | `$value` 구조 및 규격 | 플랫폼 변환 예시 |
| :--- | :--- | :--- | :--- |
| **단일** | `color` | Hex(`#2563EB`), `oklch(...)`, 또는 CSS Color Module 4 객체 | CSS Color, Swift `UIColor`, Compose `Color` |
| **단일** | `dimension` | 숫자 + 단위 문자열 (`"16px"`, `"1rem"`) — **단위 없는 `0` 금지, `"0px"` 필수** | CSS `1rem`, iOS `CGFloat`, Android `dp`/`sp` |
| **단일** | `fontFamily` | 문자열 또는 폴백 배열 (`["Pretendard", "Inter", "sans-serif"]`) | CSS `font-family`, iOS/Android 폰트 매핑 |
| **단일** | `fontWeight` | 숫자(`100`~`900`) 또는 표준 키워드(`"bold"`, `"semibold"`) | CSS `font-weight`, `Font.Weight` |
| **단일** | `duration` | 시간 문자열 (`"200ms"`, `"0.2s"`) | CSS `transition-duration`, Swift `TimeInterval` |
| **단일** | `cubicBezier` | 4개 숫자 배열 (`[0.2, 0.0, 0.0, 1.0]`) | CSS `cubic-bezier(...)`, Android `CubicBezierEasing` |
| **복합** | `typography` | `{ fontFamily, fontSize, fontWeight, letterSpacing, lineHeight }` | CSS 유틸리티 클래스 또는 Mixin/Compose `TextStyle` |
| **복합** | `shadow` | 단일 객체 또는 레이어 배열 `[{ color, offsetX, offsetY, blur, spread, inset }]` | 다중 `box-shadow`, iOS/Android Elevation 매핑 |
| **복합** | `border` | `{ color, width, style }` (`style`: `"solid"` / `"dashed"` 또는 `strokeStyle` 객체) | CSS `border`, Compose `BorderStroke` |
| **복합** | `transition` | `{ duration, delay, timingFunction }` | CSS `transition` 단축 속성 |

### 6.2 실전 Composite + `$extensions` DTCG JSON 예시

```json
{
  "typography": {
    "heading": {
      "lg": {
        "$type": "typography",
        "$description": "페이지 섹션 주요 제목 스타일",
        "$value": {
          "fontFamily": "{font.family.sans}",
          "fontSize": "{font.size.24}",
          "fontWeight": "{font.weight.bold}",
          "lineHeight": 1.35,
          "letterSpacing": "-0.02em"
        },
        "$extensions": {
          "com.figma": { "styleId": "S:9182abc" },
          "org.a11y": { "minContrastLevel": "AA-Large" }
        }
      }
    }
  },
  "elevation": {
    "card": {
      "$type": "shadow",
      "$value": [
        { "color": "rgba(15, 23, 42, 0.06)", "offsetX": "0px", "offsetY": "1px", "blur": "2px", "spread": "0px" },
        { "color": "rgba(15, 23, 42, 0.08)", "offsetX": "0px", "offsetY": "8px", "blur": "24px", "spread": "-4px" }
      ]
    }
  }
}
```

### 6.3 토큰 네이밍 택소노미 (Nathan Curtis CTI+ 모델)
토큰 이름이 일관되지 않으면 자동완성과 코드 리뷰가 무너집니다. 엔터프라이즈 표준 네이밍은 **`[Namespace]-[Category]-[Concept/Role]-[Variant]-[State]`** 5축 규칙을 따릅니다.
- **Category**: `color`, `space`, `radius`, `font`, `motion`, `z`
- **Concept / Role**: `bg`(배경), `text`(글자), `border`(경계), `icon`(아이콘)
- **Variant / Prominence**: `surface`, `canvas`, `brand`, `danger`, `subtle`, `inverse`
- **State**: `default`, `hover`, `active`, `focus`, `disabled`, `selected`
- **실전 조합**: `--ds-color-bg-brand-hover`, `--ds-color-text-danger-default`, `--ds-color-border-focus`

---

## 7. Style Dictionary v4 실전 빌드 파이프라인 구축 Lab

W3C DTCG JSON은 그대로 브라우저에서 실행되지 않으므로, **Style Dictionary v4** 파이프라인을 거쳐 CSS Custom Properties, TypeScript 타입, Swift, Kotlin 파일로 결정론적(Deterministic) 빌드해야 합니다.

### 7.1 `style-dictionary.config.mjs` 완전 구현 코드

```javascript
import StyleDictionary from "style-dictionary";

// 1. 커스텀 px → rem 변환기 (1px 보더/헤어라인은 제외하는 실무 가드!)
StyleDictionary.registerTransform({
  name: "size/pxToRemSafe",
  type: "value",
  filter: (token) =>
    token.$type === "dimension" &&
    typeof token.$value === "string" &&
    token.$value.endsWith("px") &&
    parseFloat(token.$value) > 2,
  transform: (token) => `${parseFloat(token.$value) / 16}rem`,
});

// 2. CSS Cascade Layer(@layer tokens) 래핑 포맷
StyleDictionary.registerFormat({
  name: "css/variables-layered",
  format: ({ dictionary, options }) => {
    const selector = options.selector || ":root";
    const lines = dictionary.allTokens.map((t) => {
      const val = options.outputReferences && dictionary.usesReference(t.original.$value)
        ? `var(--ds-${t.original.$value.slice(1, -1).replaceAll(".", "-")})`
        : t.$value;
      return `    --ds-${t.name}: ${val};`;
    });
    return `@layer tokens {\n  ${selector} {\n${lines.join("\n")}\n  }\n}\n`;
  },
});

export default {
  source: ["tokens/core/**/*.json", "tokens/semantic/light.json"],
  platforms: {
    css: {
      transformGroup: "css",
      transforms: ["attribute/cti", "name/kebab", "size/pxToRemSafe"],
      buildPath: "dist/css/",
      files: [
        {
          destination: "tokens.light.css",
          format: "css/variables-layered",
          options: { selector: ":root, [data-theme='light']", outputReferences: true },
        },
      ],
    },
    ios: {
      transformGroup: "ios-swift",
      buildPath: "dist/ios/",
      files: [{ destination: "DSTokens.swift", format: "ios-swift/class.swift" }],
    },
    android: {
      transformGroup: "compose",
      buildPath: "dist/android/",
      files: [{ destination: "DSTokens.kt", format: "compose/object" }],
    },
  },
};
```

### 7.2 토큰 CI/CD 품질 검증 3대 게이트 (GitHub Actions)
1. **Schema & Naming Lint (`token-lint`)**: DTCG `$type`/`$value` 누락, 금지 문자(`.`, `{`, `$`) 포함, 비표준 네이밍 PR 단계 즉시 차단.
2. **Reference Integrity Check**: 존재하지 않는 토큰 참조(`Broken Alias`) 및 순환 참조(`A -> B -> A`) 탐지.
3. **Output Reference Preservation**: CSS 빌드 시 Semantic 토큰이 하드코딩 Hex(`#2563EB`)로 풀리지 않고 **`var(--ds-color-blue-500)`** 참조를 유지하는지(`outputReferences: true`) 검증 — 그래야 런타임 테마 전환이 작동합니다!

---

## 8. 현대 색공간(OKLCH / Display-P3)과 접근성 대비 보장 팔레트 설계

전통적인 `HSL`이나 `sRGB Hex` 팔레트는 심각한 지각적 결함을 안고 있습니다. 예컨대 HSL에서 명도(`L=50%`)가 똑같은 노랑(`#FFFF00`)과 파랑(`#0000FF`)은 인간의 눈에 밝기가 완전히 다르게 보이며, 파랑 위 흰 글씨는 대비 `8.6:1`로 통과하지만 노랑 위 흰 글씨는 `1.07:1`로 완전히 보이지 않습니다.

### 8.1 OKLCH 색공간의 3대 혁신
- **L (Lightness, 0~1 또는 0%~100%)**: **지각적 균일성(Perceptual Uniformity)** 보장. `L=65%`인 빨강, 초록, 파랑, 보라는 인간의 눈과 WCAG 명도 대비 계산에서 거의 동일한 체감 밝기를 가집니다.
- **C (Chroma, 채도)**: sRGB를 넘어 최신 OLED 디스플레이(MacBook Pro, iPhone)의 **Display-P3 광색역**까지 자연스럽게 표현합니다.
- **H (Hue, 색상각 0~360°)**: 색조를 바꿔도 명도가 틀어지지 않아 다중 브랜드 테마 생성 시 **수학적으로 예측 가능한 대비**를 유지합니다.

### 8.2 Magic Number 접근성 팔레트 스텝 시스템 (USWDS / Radix 원리)
팔레트를 `50, 100, 200, ... 900, 950`의 11~12단계로 설계할 때 각 단계의 `OKLCH Lightness`를 고정하면 **스텝 차이만으로 WCAG 명도 대비를 수학적으로 보장**할 수 있습니다.

| 스텝 조합 규칙 | 보장되는 최소 대비 (WCAG 2.2) | 실무 적용 용도 |
| :--- | :---: | :--- |
| **`step(A) - step(B) >= 400`** (예: `50` 배경 위 `500` 테두리, `900` 위 `500`) | **3 : 1 이상** (`1.4.11` 통과) | 입력창 테두리, 아이콘, 포커스 링, 큰 제목 |
| **`step(A) - step(B) >= 500`** (예: `50` 배경 위 `600` 텍스트, `950` 위 `400`) | **4.5 : 1 이상** (`1.4.3` AA 통과) | 본문 텍스트, 버튼 레이블, 링크 |
| **`step(A) - step(B) >= 700`** (예: `50` 배경 위 `800` 텍스트) | **7 : 1 이상** (`1.4.3` AAA 통과) | 고대비 모드, 장시간 읽기 문서 |

```json
{
  "color": {
    "text": {
      "primary": {
        "$value": "{color.gray.900}",
        "$extensions": { "org.a11y.pairedBg": "{color.bg.canvas}", "org.a11y.minRatio": 4.5 }
      }
    }
  }
}
```
`$extensions`에 `pairedBg` 메타데이터를 기록해 두면 CI 파이프라인에서 Light/Dark/High-Contrast 모든 테마 조합의 명도 대비를 자동 계산해 **접근성 위반 토큰 배포를 0%로 차단**할 수 있습니다.

---

## 9. 모션(Motion), 다크모드 엘리베이션 & 밀도(Density) 토큰 전략

### 9.1 다크모드 엘리베이션의 역설과 해결
라이트 모드에서는 `box-shadow` 그림자로 모달과 드롭다운이 본문보다 위에 떠 있음(Z-axis Elevation)을 표현합니다. 하지만 다크모드의 어두운 배경(`#0B0F19`) 위에서는 검정 그림자가 거의 보이지 않습니다.
- **해결 원칙 (Surface Luminance Stepping)**: 다크모드에서는 높이가 올라갈수록 그림자 대신 **표면 배경색을 점진적으로 밝게(Lighter Surface)** 설정하고, `1px` 반투명 밝은 테두리(`rgba(255, 255, 255, 0.08)`)를 결합합니다.
  - `bg.canvas` (`#090D16`) < `bg.surface.card` (`#111827`) < `bg.surface.popover` (`#1E293B`)

### 9.2 모션 토큰과 `prefers-reduced-motion` 자동 대응
```css
:root {
  --ds-motion-duration-fast: 120ms;
  --ds-motion-duration-normal: 220ms;
  --ds-motion-easing-standard: cubic-bezier(0.2, 0, 0, 1);
}

@media (prefers-reduced-motion: reduce) {
  :root {
    --ds-motion-duration-fast: 0ms;
    --ds-motion-duration-normal: 0ms;
  }
}
```
전정기관 장애나 어지럼증 사용자가 OS에서 "동작 줄이기"를 켜면 토큰 계층에서 지속시간을 일괄 `0ms`로 치환하여(단, 투명도 페이드 10ms 등 미세 전환은 선택적 유지), 모든 컴포넌트가 수정 없이 즉시 WCAG `2.3.3`을 준수합니다.

### 9.3 Density Mode (`Compact` vs `Comfortable` vs `Spacious`)
B2B 어드민(테이블에 50행 한눈에 보기)과 일반 소비자용 온보딩은 동일한 버튼을 쓰더라도 여백 밀도가 달라야 합니다. Figma Variables의 **Number 컬렉션 Mode**로 `--ds-density-pad-y`, `--ds-density-gap`, `--ds-control-height`(`32px / 40px / 48px`)를 분리하면, 단 하나의 `[data-density="compact"]` 속성으로 전체 데이터 그리드의 정보 밀도를 즉시 전환할 수 있습니다.

> **🎯 실전/시험 함정**: 다크모드를 구현할 때 단순히 라이트 모드의 색상을 기계적으로 반전(`filter: invert(1)` 또는 `gray-900`을 `gray-100`으로 1:1 치환)하면 브랜드 컬러 채도가 눈이 부실 정도로 쨍해지거나(Halation 현상), 그림자와 구분선이 사라집니다. **다크모드는 별도의 시맨틱 매핑 테이블과 채도가 살짝 낮춰진 브랜드 컬러(예: `blue-600 → blue-400`), 그리고 Surface Elevation 단계 재설계가 필수**입니다.

---

## 10. 멀티 브랜드 화이트라벨(Multi-Brand) 토큰 전환 실전 Lab

하나의 코드베이스(`@company/ui`)에서 3개의 서로 다른 브랜드(예: `FinBank`, `HealthCare`, `ShopMall`)를 운영하는 엔터프라이즈 토큰 계층 설계 패턴입니다.

### 10.1 브랜드별 오버라이드 파일 구조 (Token Layering)

```text
tokens/
├── 01-primitives/
│   ├── palette-core.json        # 공통 중립 회색 & 상태색(Red/Green/Amber)
│   ├── palette-finbank.json     # Navy/Gold 브랜드 팔레트
│   └── palette-shopmall.json    # Coral/Violet 브랜드 팔레트
├── 02-semantic/
│   ├── base-light.json          # 공통 시맨틱 구조 (bg.canvas, text.primary...)
│   ├── base-dark.json           # 공통 다크모드 시맨틱 매핑
│   ├── brand-finbank.json       # --ds-radius-control: 4px, --ds-color-bg-brand: {navy.600}
│   └── brand-shopmall.json      # --ds-radius-control: 9999px, --ds-color-bg-brand: {coral.500}
└── 03-component/
    └── overrides.json           # 극소수 예외 컴포넌트 오버라이드만 관리
```

### 10.2 CSS Sub-theming & 런타임 0ms 테마 스위칭

```css
/* 빌드 결과물: 브랜드 × 다크모드 매트릭스 조합 */
[data-brand="finbank"] {
  --ds-color-bg-brand: var(--ds-navy-600);
  --ds-radius-control: 0.25rem;
}
[data-brand="shopmall"] {
  --ds-color-bg-brand: var(--ds-coral-500);
  --ds-radius-control: 9999px;
}
[data-brand="finbank"][data-theme="dark"] {
  --ds-color-bg-brand: var(--ds-navy-400);
  --ds-color-bg-canvas: var(--ds-slate-950);
}
```
핵심은 **컴포넌트 CSS(`Button.css`)를 단 한 줄도 건드리지 않고**, 상위 DOM 속성(`[data-brand]`, `[data-theme]`)만 바꿔 0ms 만에 전체 UI의 브랜드 성격(색상·곡률·폰트·그림자)을 전환하는 것입니다.

### 10.3 토큰 아키텍처 실전 감사 체크리스트
1. **원시값 노출 차단**: 제품 코드베이스 및 디자이너 Figma 피커에서 `Primitive` 토큰이 직접 참조되지 않는가?
2. **이름 중립성**: 시맨틱 토큰 이름에 특정 색상명(`blue`, `red`)이나 크기 수치(`16px`)가 박혀 있지 않은가?
3. **단위 일관성**: DTCG `dimension` 값에 단위(`px`/`rem`)가 명시되어 있고 `1px` 보더가 잘못 `rem`으로 스케일링되지 않는가?
4. **대비 쌍 검증**: `text.*`와 `bg.*` 시맨틱 쌍이 Light/Dark/High-Contrast 모든 Mode에서 WCAG 4.5:1 / 3:1을 자동 통과하는가?

---

## 11. DTCG 토큰 무결성 CI 검증 스크립트 & Figma 양방향 동기화 아키텍처

대규모 조직에서 수천 개의 토큰이 Git PR로 들어올 때, 리뷰어가 눈으로 `{color.blue.500}` 오타나 명도 대비 미달을 일일이 찾을 수는 없습니다. CI 파이프라인에서 자동 검증 스크립트를 실행해야 합니다.

### 11.1 토큰 CI 검증 파이프라인 (Node/Python Validator)

```javascript
// scripts/validate-tokens.mjs — 순환 참조 & Semantic 직접 Hex 하드코딩 차단
function resolveToken(path, tokensMap, visited = new Set()) {
  if (visited.has(path)) {
    throw new Error(`[FATAL] 순환 참조 탐지: ${[...visited, path].join(" -> ")}`);
  }
  const node = tokensMap.get(path);
  if (!node) throw new Error(`[FATAL] 존재하지 않는 참조(Broken Alias): ${path}`);

  const raw = node.$value;
  if (typeof raw === "string" && raw.startsWith("{") && raw.endsWith("}")) {
    visited.add(path);
    return resolveToken(raw.slice(1, -1), tokensMap, visited);
  }
  return raw;
}
```

### 11.2 Semantic 계층 하드코딩 금지 & Figma Sync 충돌 방지 규칙
1. **Tier 2/3 Alias 강제 규칙**: `tokens/semantic/**/*.json` 내부의 `$value`가 `{...}` 참조가 아닌 원시 Hex(`#2563EB`)나 픽셀(`16px`)이면 CI 빌드 실패 처리(예외: `opacity: 0` 또는 투명 값만 허용).
2. **SSoT 방향 단일화**: 디자인 변경은 반드시 **Figma Variables → Tokens Studio/REST API → Git PR** 단방향으로 흐르게 하거나, 반대로 **Git → Figma REST API Push**로 고정해야 합니다. 양쪽에서 동시에 같은 토큰을 수정하는 양방향 편집을 허용하면 머지 충돌과 값 덮어쓰기가 발생합니다.
3. **Deprecated Token Alias 유지**: `--ds-color-bg-accent`를 `--ds-color-bg-brand`로 개명할 때 즉시 지우지 말고, 최소 1개 메이저 사이클 동안 기존 이름이 새 이름을 가리키도록 Alias로 유지하고 `$extensions.deprecated: true`를 표기합니다.
---

## 12. W3C DTCG v2025.10 Resolver 명세 & 알고리즘적 색상 생성 파이프라인

단일 JSON 파일에 토큰을 저장하는 단계를 넘어, 다중 브랜드·다크모드·밀도 모드를 선언적으로 조합해 출력하는 **DTCG Resolver 아키텍처**와 **OKLCH 알고리즘 색상 스케일 생성**이 현대 토큰 엔지니어링의 핵심입니다.

### 12.1 DTCG Resolver (`tokens.resolver.json`) 컨텍스트 조합 규칙

W3C DTCG v2025.10 생태계에서는 **Sets(기본 토큰 묶음)**와 **Modifiers(테마/모드별 조건부 오버라이드)**를 분리해 빌드 엔진이 결정론적으로 토큰 그래프를 해석하게 합니다.

```json
{
  "version": "2025.10",
  "sets": {
    "primitives": { "sources": [{ "$ref": "./tokens/core/primitives.json" }] },
    "semantic": { "sources": [{ "$ref": "./tokens/semantic/base.json" }] }
  },
  "modifiers": {
    "theme": {
      "contexts": {
        "light": [{ "$ref": "./tokens/themes/light.json" }],
        "dark": [{ "$ref": "./tokens/themes/dark.json" }],
        "high-contrast": [{ "$ref": "./tokens/themes/high-contrast.json" }]
      }
    },
    "brand": {
      "contexts": {
        "core": [{ "$ref": "./tokens/brands/core.json" }],
        "fintech": [{ "$ref": "./tokens/brands/fintech.json" }]
      }
    }
  },
  "resolutionOrder": [
    { "$ref": "#/sets/primitives" },
    { "$ref": "#/sets/semantic" },
    { "$ref": "#/modifiers/brand" },
    { "$ref": "#/modifiers/theme" }
  ]
}
```

- **해석 우선순위(Resolution Order)**: 나중에 선언된 `theme` 레이어가 앞선 `semantic` 기본값을 덮어쓰므로, 별도의 분기 코드(`if/else`) 없이도 `brand=fintech × theme=dark` 조합의 최종 CSS 변수 파일을 자동 생성할 수 있습니다.

### 12.2 OKLCH 11-Step (50~950) 알고리즘 색상 스케일 & APCA 대비 검증

디자이너가 스포이트로 일일이 찍은 색상 팔레트는 Hue마다 체감 밝기가 달라(예: Yellow 500과 Blue 500의 명도 괴리) WCAG 대비 기준이 깨지기 쉽습니다. OKLCH 색공간에서는 3개 파라미터를 수학적 곡선으로 제어해 균일한 지각 명도를 보장합니다.

1. **Lightness Ramp ($L$)**: `50`($L=0.97$)부터 `950`($L=0.20$)까지 비선형 이징(Easing)으로 배분해 밝은 영역과 어두운 영역 모두에서 구분력을 확보합니다.
2. **Chroma Bell Curve ($C$)**: 극단적으로 밝거나(`50`) 어두운(`950`) 끝단에서는 채도를 낮추고 중간 스텝(`500~600`)에서 채도를 정점으로 올려 색 번짐(Gamut Clipping)을 방지합니다.
3. **Hue Shift 보정 ($H$)**: 노란색이 어두워질수록 올리브·갈색으로 탁해지는 현상(Bezold-Brücke Shift)을 막기 위해 어두운 스텝에서 Hue를 따뜻한 주황 쪽으로 `-4° ~ -8°` 회전시킵니다.
4. **Magic Number 계약 검증**: 생성된 모든 팔레트는 `|StepA - StepB| >= 500`이면 배경/텍스트 조합이 항상 **WCAG AA 4.5:1 이상(APCA $L_c \ge 60$)**을 통과하도록 CI 스크립트에서 자동 단언(Assert)합니다.

---

## 13. 멀티 플랫폼 토큰 변환: iOS(SwiftUI), Android(Jetpack Compose) & Tailwind v4

웹 CSS만 바라보고 만든 토큰은 모바일 네이티브 앱에서 단위·색공간·다크모드 모델이 충돌해 재사용이 불가능해집니다. Style Dictionary v4에서 **Single Source of Truth → 4대 플랫폼 동시 컴파일** 파이프라인을 구축해야 합니다.

### 13.1 플랫폼별 토큰 변환 계약 매트릭스

| 토큰 카테고리 | W3C DTCG 원본 | Web (CSS Variables) | Tailwind v4 (`@theme`) | iOS (SwiftUI) | Android (Compose) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Color** | `{"colorSpace":"oklch","components":[0.55,0.2,250]}` | `oklch(0.55 0.2 250)` + `srgb` 폴백 | `--color-brand-primary` | `Color(UIColor { trait in ... })` | `Color(0xFF2563EB)` (Theme `CompositionLocal`) |
| **Dimension** | `{"value":16,"unit":"px"}` | `1rem` (접근성 글꼴 확대 대응) | `--spacing-4: 1rem` | `16.0` (`CGFloat`) | `16.dp` (`Dp`) |
| **Typography** | `fontSize: 16px, lineHeight: 1.5` | `font: 500 1rem/1.5 var(...)` | `--text-body` | `.font(.system(size: 16))` (`Dynamic Type` 스케일) | `TextStyle(fontSize = 16.sp, lineHeight = 24.sp)` |
| **Cubic Bezier** | `[0.2, 0.0, 0.0, 1.0]` | `cubic-bezier(0.2, 0, 0, 1)` | `--ease-standard` | `Animation.timingCurve(0.2, 0, 0, 1)` | `CubicBezierEasing(0.2f, 0f, 0f, 1f)` |

### 13.2 iOS Dynamic UIColor & Android Dark Theme 자동 생성 패턴

웹에서는 `[data-theme="dark"]` CSS 선택자 하나로 런타임에 변수를 덮어쓰지만, iOS SwiftUI에서는 라이트/다크 RGB 쌍을 하나의 동적 객체로 묶어 내보내야 시스템 다크모드 전환 시 즉시 반영됩니다.

```swift
// Style Dictionary 커스텀 SwiftUI 포맷터 출력 예시
public enum SemanticColor {
  public static let bgSurface = Color(UIColor { traitCollection in
    traitCollection.userInterfaceStyle == .dark
      ? UIColor(red: 0.06, green: 0.09, blue: 0.16, alpha: 1.0) // #0F172A
      : UIColor(red: 1.00, green: 1.00, blue: 1.00, alpha: 1.0) // #FFFFFF
  })
}
```

- **모바일 접근성 단위 함정**: 웹에서 `px` → `rem` 변환이 필수이듯, Android Compose에서 **글꼴 크기는 반드시 `sp`**, **간격·패딩은 `dp`**로 분리해 내보내야 사용자가 OS 설정에서 글꼴을 200% 키웠을 때 레이아웃 여백까지 함께 폭발하는 참사를 막습니다.

---

## 14. Figma Variables REST API & GitHub Actions 양방향 동기화 아키텍처

디자인 팀이 Figma Variables를 수정한 뒤 개발자에게 "색상 바꿨어요"라고 슬랙으로 알리는 수동 프로세스를 제거하는 **Figma ↔ Git 자동화 파이프라인**입니다.

### 14.1 SSoT 방향 결정: Figma-First vs Git-First

| 아키텍처 모드 | 변경의 시작점 (SSoT) | 자동화 흐름 | 장점 및 적합한 조직 |
| :--- | :--- | :--- | :--- |
| **Figma-First (Design-Driven)** | 디자이너가 Figma Variables UI에서 값 수정 | Figma Plugin/Webhook → `GET /v1/files/:key/variables/local` → DTCG 변환 → GitHub PR 자동 생성 | 디자이너의 자율성과 시각적 즉각 피드백 극대화 (초·중기 디자인 시스템) |
| **Git-First (Code-Driven)** | 엔지니어/디자인 엔지니어가 Git DTCG JSON PR 병합 | GitHub Actions → Style Dictionary 빌드(npm 배포) + **`POST /v1/files/:key/variables`** 로 Figma 역동기화 | 엄격한 SemVer 리뷰, CI 대비/스키마 검증 선행 가능 (엔터프라이즈 규모) |

### 14.2 Figma Variables REST API 연동 시 4대 실무 함정

1. **Alias ID 불일치**: Figma REST API는 변수 참조를 이름이 아닌 내부 ID(`VariableID:12:34`)로 반환합니다. 변환 스크립트에서 반드시 `variables` 맵을 1차 순회해 `{id → "color.primitive.blue.600"}` 심볼 테이블을 구축한 뒤 DTCG `{color.primitive.blue.600}` 문법으로 역직렬화해야 합니다.
2. **Mode 개수 제한 (Enterprise 40개 / Organization 4개)**: Figma는 한 Collection당 Mode 수에 요금제 제한이 있습니다. `Brand(5종) × Theme(2종) × Density(3종) = 30개`를 한 컬렉션에 몰아넣으면 조합 폭발이 일어나므로, **Brand/Theme 컬렉션과 Density/Breakpoint 컬렉션을 반드시 분리**해야 합니다.
3. **Tokens Studio vs Native Variables**: 아직 `typography`·`shadow` Composite Token의 완전한 네이티브 변수 바인딩이 부족한 영역이나 무료/Pro 플랜의 Mode 제한을 우회해야 할 때는 Tokens Studio JSON을 Git SSoT로 유지하고 Variables로 동기화(Sync)하는 하이브리드 구성을 취합니다.

---

## 15. 런타임 성능과 CSS Custom Properties 스케일링 최적화

디자인 시스템이 커져서 시맨틱·컴포넌트 토큰이 2,000개를 넘어가면 브라우저의 **Style Recalculation(스타일 재계산)** 비용과 초기 CSS 페이로드 크기가 핵심 웹 바이탈(INP/LCP)에 직접 영향을 미칩니다.

### 15.1 CSS 변수 성능 병목과 3대 최적화 규칙

1. **`:root` 거대 전역 선언 vs 스코프 분산**: `:root`에 3,000개의 컴포넌트 전용 토큰(`--btn-xs-icon-gap`, `--table-cell-hover-bg` 등)을 모두 올리면 DOM 최상단에서 테마 클래스가 바뀔 때 **페이지 내 모든 DOM 노드의 상속 체인이 무효화(Recalc Style)**됩니다. 컴포넌트 전용 토큰은 해당 컴포넌트 클래스(`.ds-button { --_btn-bg: var(--color-action-primary); }`) 또는 `@scope` 내부로 격리하세요.
2. **깊은 `var()` 체인(Indirection) 단축**: 런타임 CSS에서 `Tier4 → Tier3 → Tier2 → Tier1`처럼 4~5단계 `var()` 중첩을 그대로 배포하면 브라우저 스타일 엔진 계산 부하가 커집니다. **빌드 타임(Style Dictionary)에 Primitive/Alias 중 변하지 않는 참조는 정적 해체(Flatten)**하고, 실제 런타임 테마 전환에 필요한 **Semantic 경계 1~2단만 CSS `var()`로 남기는 것**이 모범 사례입니다.
3. **Critical Theme CSS 인라이닝(FOUC 방지)**: 다크모드 사용자에게 초기 로딩 시 흰 화면이 번쩍이는 Flash of Unstyled/Light Theme을 막기 위해, `<head>` 최상단 블로킹 인라인 `<script>`로 `localStorage` / `prefers-color-scheme`를 즉시 읽어 `data-theme` 속성을 0ms 만에 부여합니다.

---

## 16. 실전 토큰 아키텍처 장애 진단(Troubleshooting) 시나리오 5선

| 장애 현상 | 근본 원인 (Root Cause) | 해결 및 예방 가드레일 |
| :--- | :--- | :--- |
| **1. Style Dictionary 빌드 시 `Maximum call stack size exceeded` 에러** | Semantic 토큰 A가 B를 참조하고 B가 다시 A를 참조하는 **순환 참조(Circular Alias)** 발생 | CI 파이프라인에 DFS 그래프 사이클 탐지 스크립트를 넣고, 참조 방향을 `Component → Semantic → Primitive` 단방향 DAG로 강제 |
| **2. Safari 외 구형 사내 PC Chrome에서 브랜드 버튼 색상이 투명하게 사라짐** | `oklch()` / `color(display-p3 ...)` 토큰만 출력하고 sRGB 폴백을 누락 | `@supports (color: oklch(0 0 0))` 미디어/기능 쿼리 분기 또는 PostCSS `postcss-oklab-function`으로 Hex/RGB 폴백 동시 출력 |
| **3. 다크모드 전환 시 모달 카드가 배경과 구분되지 않고 한 덩어리로 뭉개짐** | 라이트모드용 그림자(`box-shadow`)만 쓰고 다크모드의 **Surface Luminance Stepping + 1px Border** 누락 | 다크모드 Semantic Surface 토큰을 `bg-canvas(#0B0F19) < bg-surface(#111827) < bg-elevated(#1F2937)` 순으로 밝아지게 설계 |
| **4. 디자이너가 Figma에서 변수 이름을 바꿨는데 코드 배포 시 버튼 색상이 깨짐** | Figma-to-Git 동기화 시 변수 이름 변경이 Breaking Change로 간주되어 구 CSS 변수명이 삭제됨 | 변수 Rename 시 1 메이저 버전 동안 **Deprecated Alias(`--old-name: var(--new-name)`)**를 자동 유지하는 마이그레이션 레이어 생성 |
| **5. 컴포넌트 토큰이 하드코딩된 Hex 값을 포함해 화이트라벨 브랜드 전환 실패** | 누군가 `--card-bg: #FFFFFF`처럼 Tier 3에서 Tier 1/Hex를 직접 입력 | CI Lint 규칙으로 Tier 2(Semantic)와 Tier 3(Component) 파일 내부에 `#`, `rgb(`, `oklch(` 리터럴 사용 시 PR 빌드 즉시 실패 처리 |
---

## 17. W3C DTCG JSON Schema 검증 스크립트 & 타이포그래피/간격 토큰 심화

실제 운영 환경에서는 디자이너나 개발자가 PR로 올린 DTCG JSON 파일에 오타(`$tpye`), 순환 참조, 접근성 미달 색상이 섞이는 것을 막기 위해 **자동화된 Node.js/Python 토큰 게이트 스크립트**를 실행합니다.

### 17.1 DTCG 토큰 그래프 무결성 검증 스크립트 (Node.js)

```javascript
// scripts/validate-tokens.mjs — CI Pipeline Gate
import fs from 'node:fs';

const ALIAS_RE = /^\{([a-zA-Z0-9._-]+)\}$/;
const HARDCODED_COLOR_RE = /^(#[0-9a-fA-F]{3,8}|rgba?\(|oklch\()/;

function flattenTokens(obj, prefix = [], tier = 'primitive', out = new Map()) {
  for (const [k, v] of Object.entries(obj)) {
    if (k.startsWith('$')) continue;
    const path = [...prefix, k].join('.');
    if (v && typeof v === 'object' && '$value' in v) {
      out.set(path, { ...v, tier });
    } else if (v && typeof v === 'object') {
      flattenTokens(v, [...prefix, k], tier, out);
    }
  }
  return out;
}

export function validateTokenGraph(tokensMap) {
  const errors = [];
  for (const [name, token] of tokensMap.entries()) {
    const val = String(token.$value);
    const match = val.match(ALIAS_RE);

    // 규칙 1: Semantic / Component 레이어에서 Raw 색상 리터럴 직접 사용 금지
    if (token.tier !== 'primitive' && HARDCODED_COLOR_RE.test(val)) {
      errors.push(`[Hardcoding Violation] ${name} uses raw color ${val} instead of alias`);
    }
    // 규칙 2: Alias 대상 존재 여부 & DFS 순환 참조(Cycle) 탐지
    if (match) {
      const visited = new Set([name]);
      let cur = match[1];
      while (cur) {
        if (visited.has(cur)) {
          errors.push(`[Circular Alias] Cycle detected at ${name} -> ${cur}`);
          break;
        }
        if (!tokensMap.has(cur)) {
          errors.push(`[Broken Reference] ${name} references missing token ${cur}`);
          break;
        }
        visited.add(cur);
        const nextVal = String(tokensMap.get(cur).$value);
        const nextMatch = nextVal.match(ALIAS_RE);
        cur = nextMatch ? nextMatch[1] : null;
      }
    }
  }
  if (errors.length) throw new Error(errors.join('\n'));
}
```

### 17.2 Fluid Typography (`clamp()`) & Optical Letter-Spacing 토큰 규칙

- **글로벌 스케일**: 본문(`1rem`)은 고정하되, 디스플레이·히어로 제목은 뷰포트 너비(`375px ~ 1440px`)에 따라 선형 보간되는 `clamp(2rem, 1.5rem + 2.5vw, 3.75rem)` 토큰을 사용합니다. 단, `vw` 단독 사용(`font-size: 4vw`)은 브라우저 글꼴 확대(Zoom 200%, WCAG `1.4.4`)를 무력화하므로 반드시 **`rem` 항을 혼합(`1.5rem + 2.5vw`)**해야 접근성을 통과합니다.
- **Display vs Body 자간(Tracking)**: 폰트 크기가 커질수록(`32px+`) 자간을 `-0.02em ~ -0.03em`으로 좁히고, 아주 작은 캡션(`11~12px`)은 `+0.01em ~ +0.02em`으로 넓혀 가독성을 최적화하는 타이포그래피 복합 토큰을 표준화합니다.
