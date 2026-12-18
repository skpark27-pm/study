# Domain 2: Figma 컴포넌트 아키텍처, Auto Layout 및 Slot (25%)

확장 가능한 컴포넌트 아키텍처의 목표는 **“유연성(Flexibility)과 일관성(Consistency) 사이의 최적 균형을 유지하면서 Variant 폭발을 막는 것”**입니다.

![Design Systems Governance & Components](images/02_ds_governance_components.svg)

---

## 1. Figma Component Properties 4대 속성과 조합 폭발 방지

과거에는 `Size(3) × State(4) × Icon(2) × Type(3) = 72개`의 Variant를 일일이 복제해 파일이 무거워졌습니다. 현대 Figma 아키텍처는 **4대 Component Properties**로 이를 90% 이상 축소합니다.

| 속성 유형 | 언제 사용하는가? | 실무 예시 |
| :--- | :--- | :--- |
| **Variant** | 시각적 스타일·레이아웃 구조 자체가 크게 달라질 때 | `hierarchy: primary / secondary / ghost`, `state: default / hover / disabled` |
| **Boolean** | 특정 하위 레이어의 표시/숨김(`show/hide`) 제어 | `hasLeadingIcon: true/false`, `showBadge: true/false` |
| **Instance Swap** | 컴포넌트 내부의 아이콘이나 서브 컴포넌트를 교체할 때 | `leadingIcon` (Preferred Values로 허용 아이콘 목록 제한 가능) |
| **Text** | 텍스트 콘텐츠를 레이어 트리 탐색 없이 속성 패널에서 직접 수정 | `label: "확인"`, `helperText: "8자 이상 입력"` |

> **핵심 원칙**: "크기·색상·상태"처럼 시각적 스타일이 변하는 것만 **Variant**로 두고, 요소의 유무는 **Boolean**, 아이콘 교체는 **Instance Swap**, 문구는 **Text Property**로 분리하세요.

---

## 2. Auto Layout & 반응형 제약(Constraints) 마스터리

Figma Auto Layout은 CSS **Flexbox** 모델과 1:1로 대응합니다.

| Figma 설정 | CSS Flexbox 대응 | 실무 사용 시 주의사항 |
| :--- | :--- | :--- |
| **Hug contents** | `width: fit-content` / `auto` | 버튼, 배지 등 콘텐츠 길이에 맞춰 늘어나야 하는 요소 |
| **Fill container** | `flex: 1 1 0%` / `width: 100%` | 카드 내부 텍스트, 입력 필드 등 부모 너비를 꽉 채워야 하는 요소 |
| **Fixed width/height** | 고정 `px` (예: `40px`) | 아이콘 박스, 아바타, 고정 높이 컨트롤 |
| **Wrap (Auto Layout)** | `flex-wrap: wrap` | 칩(Chip)/태그 목록이 화면 너비를 넘어가면 자동 줄바꿈 |
| **Min / Max Width** | `min-width` / `max-width` | 모달이나 버튼이 너무 좁아지거나 과도하게 넓어지는 것 방지 |

### 반응형 버그 1위: `Hug` vs `Fill` 충돌
부모 프레임이 `Hug`인데 자식 요소가 `Fill`이면 순환 참조가 깨져 의도치 않게 Fixed로 풀립니다. **부모가 반응형으로 늘어나야 할 때는 부모=`Fixed`(또는 화면 `Fill`), 자식=`Fill` + 텍스트 `Truncate` 또는 `Wrap`**을 설정해야 합니다.

---

## 3. Slot Pattern vs Component Detach

모달(Modal), 카드(Card), 드로어(Drawer) 같은 **컨테이너 컴포넌트**는 내부에 어떤 콘텐츠가 들어올지 미리 다 정의할 수 없습니다.

### 안티패턴: Detach Instance (인스턴스 분리)
디자이너가 커스텀 콘텐츠를 넣기 위해 `Detach Instance`를 누르면 **디자인 시스템과의 연결이 영구히 끊어집니다.** 이후 시스템에서 카드의 모서리 곡률(Radius)이나 그림자 토큰을 업데이트해도 Detach된 화면은 영원히 구버전으로 남습니다.

### 모범 사례: Slot (Placeholder) Pattern
1. 컨테이너 내부에 `Slot` 또는 `ContentPlaceholder`라는 이름의 서브 컴포넌트를 배치하고 **Instance Swap Property**를 연결합니다.
2. 제품 디자이너는 모달을 Detach하지 않고, 로컬에서 만든 커스텀 폼 컴포넌트를 **Slot에 스왑(Swap)**해 넣습니다.
3. 모달의 헤더, 패딩, 푸터 버튼, 닫기 액션은 **시스템 원본과 100% 연결을 유지**합니다.

---

## 4. 접근성과 상태(State)가 내장된 컴포넌트 설계

좋은 컴포넌트는 디자이너가 실수해도 기본 접근성이 보장됩니다.

- **최소 터치 타깃 내장**: 아이콘 버튼이 시각적으로 `16×16px`이라도 투명 패딩을 포함해 **최소 `24×24px` (WCAG 2.2 AA) 또는 `44×44px` (모바일 권장)** 프레임을 컴포넌트로 설계합니다.
- **Focus State 필수 포함**: `Default`, `Hover`, `Active`, `Disabled` 외에 **키보드 `Focus` 상태(2px+ Focus Ring)**를 Variant에 반드시 포함해 개발자가 누락하지 않도록 합니다.

> **🎯 실전/시험 함정**: "모든 경우의 수를 지원하기 위해 Card 컴포넌트 안에 20개의 Boolean 토글과 50개의 Variant를 만들었다"는 것은 **Over-engineering(과잉 설계)**입니다. 컨테이너 내부 구조가 다양하다면 Variant를 늘릴 것이 아니라 **Slot Pattern (Instance Swap)**으로 분리해 컴포저블(Composable)하게 설계해야 합니다.


---

## 5. 실전 Design Tokens Lab: W3C DTCG 3계층 토큰 JSON & 다크 모드 시맨틱 매핑

```json
{
  "color": {
    "primitive": {
      "blue-600": { "$value": "#2563eb", "$type": "color" },
      "blue-400": { "$value": "#60a5fa", "$type": "color" },
      "slate-950": { "$value": "#020617", "$type": "color" },
      "white": { "$value": "#ffffff", "$type": "color" }
    },
    "semantic": {
      "action-primary-bg": {
        "$value": "{color.primitive.blue-600}",
        "$type": "color",
        "$description": "Light mode primary CTA background; Dark mode overrides to blue-400"
      },
      "surface-canvas": {
        "$value": "{color.primitive.white}",
        "$type": "color"
      }
    },
    "component": {
      "button": {
        "primary-bg": { "$value": "{color.semantic.action-primary-bg}", "$type": "color" }
      }
    }
  }
}
```

### Style Dictionary 멀티 플랫폼 빌드 출력
- **Web (CSS Variables)**: `--ds-btn-primary-bg: var(--ds-action-primary-bg);` (라이트/다크 `[data-theme="dark"]` 자동 전환)
- **iOS (SwiftUI)**: `DSColor.Button.primaryBg` (`Asset Catalog` 동적 컬러셋 생성)
- **Android (Jetpack Compose)**: `DSTheme.colors.buttonPrimaryBg` (`MaterialTheme` 매핑)
