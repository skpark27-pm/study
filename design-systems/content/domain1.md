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
