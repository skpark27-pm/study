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

---

## 6. Atomic Design의 한계와 Composable UI 아키텍처로의 진화

Brad Frost의 **Atomic Design(Atoms → Molecules → Organisms → Templates → Pages)**은 UI를 계층적으로 사고하는 훌륭한 언어였지만, 현대 대규모 디자인 시스템에서는 엄격한 계층 분류가 오히려 발목을 잡습니다.

### 6.1 왜 순수 Atomic Design은 실무에서 충돌하는가?
- **경계 모호성 논쟁**: "`SearchBar`는 Atom인가 Molecule인가? `DatePicker`는 Molecule인가 Organism인가?"라는 분류 논쟁에 팀 에너지를 낭비합니다.
- **경직된 Configuration Props 지옥**: Organism 안에 모든 경우의 수를 props/Variant로 다 구겨 넣으면 컴포넌트가 거대해지고 Detach율이 치솟습니다.

### 6.2 현대 해법: Composable Compound Component 아키텍처
현대 시스템(Radix, Shadcn/ui, Polaris, Spectrum 2)은 **2계층(Primitives + Composable Patterns)**과 **Compound Sub-components**를 채택합니다.

| 계층 | 역할 | Figma 구조 설계 | 코드(React) API 대응 |
| :--- | :--- | :--- | :--- |
| **Primitives (원자 프리미티브)** | Button, Input, Checkbox, Badge, Avatar, Tooltip | 단일 컴포넌트 세트 + 최소 Variant + Boolean/Text | `<Button>`, `<Input>`, `<Badge>` |
| **Compound Containers (합성 컨테이너)** | Card, Dialog, Tabs, Table, Accordion | 껍데기(Padding, Radius, Elevation) + **다중 `Slot` Placeholder** | `<Card><Card.Header /><Card.Body /><Card.Footer /></Card>` |
| **Sub-components (조각 부품)** | CardHeader, DialogFooter, EmptyStateContent | Slot 내부에 `Instance Swap`으로 끼워 넣기 위한 전용 서브 컴포넌트 묶음 | 제품팀이 로컬/도메인 조립용으로 자유 조합 |

> **실무 팁**: Figma에서 `Card`에 `headerSlot`, `bodySlot`, `footerSlot` 3개의 Instance Swap 속성을 두고, `Preferred Values`에 추천 서브 컴포넌트 목록만 지정해 두면 디자이너는 단 1번도 Detach하지 않고 수백 가지 카드 레이아웃을 조합합니다.

---

## 7. Component State Machine & Figma Variables 프로토타이핑

컴포넌트 스펙이 불완전하면 개발자는 Hover·Focus·Loading·Error 상태를 임의로 추측해 구현(Drift)합니다.

### 7.1 인터랙티브 컴포넌트 필수 7대 상태 매트릭스

| 상태 (State) | 시각적 · 토큰 변화 | 키보드 / 접근성 규칙 | 흔한 누락 실수 |
| :--- | :--- | :--- | :--- |
| **Default** | 기본 Semantic 토큰 (`bg.default`, `border.default`) | 기본 대비 4.5:1(텍스트) / 3:1(테두리) | 테두리가 너무 연해 3:1 미달 |
| **Hover** | 배경 밝기/어두움 1스텝 이동 (`bg.hover`) | 마우스 포인터 전용 (`@media (hover: hover)`) | 모바일 터치 후 Hover가 고정되는 Sticky Hover |
| **Focus-Visible** | `2px` 이상 고대비 외곽 링 (`border.focus`) + `2px` offset | **키보드 탐색 시에만 선명히 노출** (`2.4.7`, `1.4.11`) | 디자이너가 시안에서 빼먹어 개발자가 `outline: none` 처리 |
| **Active / Pressed** | 살짝 눌린 톤 (`bg.active`) + 미세 스케일(`0.98`) | 클릭·Space/Enter 누르는 순간 즉각 피드백 | 피드백 없이 멈춘 것처럼 보임 |
| **Disabled** | 채도·투명도 낮춘 전용 토큰 (`bg.disabled`, `text.disabled`) | **주의**: 완전히 클릭 막기보다 `aria-disabled="true"` + 사유 툴팁 패턴 권장 | 왜 비활성인지 설명이 없어 사용자가 고장으로 오해 |
| **Loading** | 인라인 스피너 + 기존 버튼 **너비(Width) 고정** | `aria-busy="true"`, 중복 클릭 차단 | 텍스트가 사라지며 버튼 폭이 좁아져 화면 덜컹거림(CLS) |
| **Error / Invalid** | `border.danger` + **오류 아이콘 + 인라인 메시지** | `aria-invalid="true"` + `aria-describedby` | 빨간 테두리(색상)만으로 오류 표시 (`1.4.1` 위반) |

### 7.2 Interactive Components + Variables 조건부 프로토타이핑
Figma에서는 단순 화면 전환을 넘어 **Boolean/Number Variables와 `Conditional` 액션**을 조합해 상태 머신을 프로토타입에 직접 내장할 수 있습니다:
- 예: `cartCount` Number Variable을 만들어 `[담기]` 클릭 시 `Set cartCount to cartCount + 1`, 배지 레이어의 `Visibility`를 `cartCount > 0` Boolean에 바인딩하면, 수십 장의 중복 아트보드 없이 단 2장의 프레임으로 실제 앱처럼 동작하는 테스트 프로토타입을 구축합니다.

---

## 8. 다국어(i18n), RTL 및 극단적 텍스트 확장 대응 설계

글로벌 제품의 디자인 시스템은 한국어·영어뿐 아니라 독일어(단어 길이 +35% 이상), 일본어(행간 여유 필요), 아랍어/히브리어(RTL: Right-to-Left)까지 깨지지 않고 수용해야 합니다.

### 8.1 텍스트 팽창(Text Expansion) & Overflow 3대 방어 규칙
1. **버튼과 탭의 고정 너비(`Fixed width`) 금지**: 한국어 `"저장"`(2자)을 기준으로 버튼 너비를 `64px`로 고정하면 영어 `"Save changes"`나 독일어 `"Änderungen speichern"`에서 글자가 잘립니다. 반드시 **`Hug contents` + 좌우 `padding` 토큰 + `min-width`**를 사용하세요.
2. **Truncate(말줄임 `...`) vs Wrap(줄바꿈) 결정 트리**:
   - **Wrap 필수**: 오류 메시지, 입력 필드 레이블, 법적 고지, 가격 정보, 버튼 텍스트 (정보가 잘리면 과업 실패!).
   - **Truncate 허용 (`max-lines: 1~2`)**: 테이블의 긴 파일명, 사이드바 프로젝트명 등 공간이 엄격히 제한된 식별자 (단, 마우스 호버·포커스 시 전체 텍스트를 볼 수 있는 수단 제공).
3. **CSS Logical Properties 1:1 매핑**: Figma의 Auto Layout 패딩·정렬은 코드에서 물리 방향(`margin-left`, `padding-right`) 대신 **논리 방향(`margin-inline-start`, `padding-inline-end`, `inset-inline-start`)**으로 변환해야 `dir="rtl"` 전환 시 UI 좌우가 자동으로 거울처럼 반전됩니다.

---

## 9. 아이콘 시스템(Iconography) 규격 및 SVG 파이프라인

아이콘은 크기가 작지만 수가 수백~수천 개에 달해, 규격이 어긋나면 전체 UI의 시각적 완성도가 즉각 무너집니다.

### 9.1 광학 그리드(Optical Grid)와 Keylines
`24×24px` 아트보드 안에 원(Circle), 정사각형(Square), 세로 직사각형(Portrait), 가로 직사각형(Landscape)을 그릴 때 수학적으로 똑같이 `20px`로 채우면 원형 아이콘이 정사각형보다 훨씬 작아 보입니다.
- **Keyline 규격 (`24×24px` 프레임 + `2px` 안전 여백 = `20×20px` 라이브 영역)**:
  - **정사각형**: `18×18px`
  - **원형**: `20×20px` (정사각형보다 조금 크게 그려 광학 면적 일치)
  - **가로/세로 직사각형**: `20×16px` / `16×20px`
- **Stroke vs Fill 규칙**: Outline 아이콘은 `1.5px` 또는 `2px`로 `stroke-width`를 전사 통일하고, Export 전 반드시 **Outline Stroke(면 변환) 금지 vs 허용 여부**를 코드 파이프라인과 합의해야 합니다(CSS로 굵기 제어 시 Stroke 유지, 단순 단색 렌더링 및 `currentColor` 치환 시 Flatten + `fill="currentColor"`).

### 9.2 SVG 최적화(SVGO) & React Icon Wrapper
Figma에서 Export한 날것의 SVG에는 불필요한 `<g id="...">`, 하드코딩된 `fill="#111827"`, 중복 `<defs>`가 가득합니다.
- **자동 빌드 파이프라인**: `SVGO`로 메타데이터 제거 및 `fill="currentColor"` 변환 → `SVGR`로 `<IconSearch size="md" aria-hidden="true" />` React 컴포넌트 자동 생성.
- **접근성 계약**: 텍스트 옆에 장식용으로 붙는 아이콘은 기본 `aria-hidden="true"`, 단독 아이콘 버튼은 부모 `<button aria-label="...">`이 이름을 제공하므로 역시 내부 `<svg>`는 `aria-hidden="true"`를 유지합니다.

---

## 10. 대규모 Figma 파일 아키텍처 & 성능(Memory) 최적화 전략

Figma는 브라우저 기반 WebAssembly(WASM) 환경에서 동작하므로 파일당 **가용 메모리 한계(약 2GB)**를 넘기면 캔버스가 느려지거나 크래시(Out of Memory)가 발생합니다.

### 10.1 라이브러리 분할(Library Splitting) 4계층 아키텍처

```text
[1. Foundations Library]     ──▶ Color/Spacing/Typography Variables & Styles (가장 가벼움, 전사 구독)
        │
[2. Icons & Assets Library]  ──▶ 수백~수천 개 벡터 아이콘 전용 (자주 변하지 않으나 용량 큼 → 반드시 분리!)
        │
[3. Core Components Library] ──▶ Button, Input, Modal, Table 등 공용 UI (Foundations + Icons 참조)
        │
[4. Domain / Pattern Library]──▶ 결제 카드, 차트 위젯, 특화 플로우 (Core 참조, 해당 도메인 팀만 구독)
```

### 10.2 메모리 폭탄 3대 원인 및 차단 규칙
1. **Hidden Layers in Variants**: 50개 Variant 각각 안에 `display: none` 처리된 아이콘·배지 레이어를 10개씩 숨겨두면 실제로는 `50 × 10 = 500개` 이상의 노드가 메모리에 상주합니다. **Boolean으로 숨길 레이어만 남기고 불필요한 중첩 프레임(Wrapper Frame)을 최소화**하세요.
2. **Deeply Nested Instances**: 컴포넌트 안에 컴포넌트 안에 컴포넌트가 5~6단 중첩되면 Variant 수정 시 메모리 재계산 비용이 기하급수적으로 증가합니다(최대 3단 권장).
3. **고해상도 래스터 이미지 직접 삽입**: 컴포넌트 샘플 카드에 4K PNG 사진을 박아두지 말고, `512px` 이하 경량 WebP/JPG 플레이스홀더를 사용합니다.

> **🎯 실전/시험 함정**: "디자이너가 쓰기 편하도록 모든 아이콘, 일러스트, 50개 컴포넌트, 10개 브랜드 테마를 단 하나의 거대한 `Master_UI_Kit.fig` 파일에 전부 모아두어야 SSoT가 지켜진다"는 생각은 **심각한 아키텍처 오류**입니다. 파일이 커지면 모든 제품 디자이너의 작업 파일이 무거운 라이브러리를 매번 로드하느라 마비됩니다. **토큰(Foundations), 아이콘(Icons), 코어 컴포넌트(Core UI), 도메인 패턴(Domain)으로 라이브러리를 모듈화해 분리 게시**하는 것이 엔터프라이즈 표준입니다.

---

## 11. 고난도 복합 패턴 설계 실전: Form Field, Data Table & Combobox

단순한 버튼과 배지를 넘어, 디자인 시스템 성숙도를 결정짓는 것은 복잡한 상태와 계층을 가진 복합 컴포넌트의 구조화입니다.

### 11.1 Form Field 래퍼 패턴 (Label + Control + Helper + Error 통합)
개별 `Input`, `Select`, `Textarea`마다 라벨과 에러 메시지를 따로 복붙하면 간격(`gap`)과 접근성 연결(`aria-describedby`)이 매번 어긋납니다.
- **표준 구조**: `<FormField>` 컨테이너 컴포넌트가 아래 4개 슬롯과 상태를 통합 관리합니다.
  1. **Label Slot** + Optional/Required 배지 (`(선택)`) + 툴팁 아이콘
  2. **Control Slot** (`Instance Swap`: `TextInput`, `NumberInput`, `Select`, `DatePicker` 중 교체)
  3. **Helper Text**: 상시 노출 안내 문구 (`영문·숫자 포함 8자 이상`)
  4. **Error Feedback**: `state="error"`일 때만 Boolean으로 활성화되며 오류 아이콘(`1.4.1`) + 구체적 복구 메시지 표시.

### 11.2 Data Table 셀-기반(Cell-based) 컴포넌트 아키텍처
테이블 전체를 하나의 거대한 컴포넌트로 만들면 열(Column) 수가 4개·7개·12개로 바뀔 때마다 `Detach`가 100% 발생합니다.
- **올바른 Figma 설계 (Column-first + Cell Primitive)**:
  1. **`TableCell` / `TableHeaderCell` 원자 컴포넌트**를 먼저 만듭니다(`Type: Text / Number / Badge / Avatar+Text / ActionMenu`, `Align: Left / Right`, `Density: Compact / Comfortable`).
  2. 디자이너는 `TableRow`가 아니라 **`TableColumn` 오토 레이아웃(Vertical)**을 만들고 그 안에 `TableHeaderCell` 1개 + `TableCell` N개를 쌓습니다.
  3. 여러 `TableColumn` 프레임을 가로(`Horizontal Auto Layout`, `Fill container` 또는 `Fixed` 너비 혼합)로 나란히 배치하면, 열 순서 변경·열 추가·정렬이 `Detach` 없이 3초 만에 가능해집니다.

### 11.3 Combobox (검색 가능한 다중 선택 드롭다운) 상태 설계
- **입력 트리거(Trigger)**: 선택된 태그 칩(`Chip`) 목록 + 텍스트 검색 커서 + `Clear All(X)` 버튼 + Chevron 아이콘.
- **드롭다운 패널(Popover Listbox)**: 검색 중 로딩 스켈레톤, 선택된 항목 체크 표시, `Empty Result` 상태("검색 결과 없음 + 새 태그 생성 옵션"), 그리고 **240px 이상 최대 높이 + 내부 스크롤** 명세 필수 포함.

---

## 12. Figma 컴포넌트 배포 전 품질 감사 루브릭 (Component QA Gate)

Core Library에 신규 컴포넌트를 `Publish`하기 전 반드시 통과해야 하는 8항목 검수 기준입니다.

| 검수 항목 | Pass 기준 (통과 조건) | 불합격 시 발생 장애 |
| :--- | :--- | :--- |
| **1. Token Binding 100%** | 모든 Fill, Stroke, Radius, Padding, Gap이 Hardcoded 값이 아닌 **Variable**에 바인딩됨 | 다크모드·밀도 모드 전환 시 해당 영역만 흰색/고정 여백으로 깨짐 |
| **2. Zero Detach Flex** | 컨테이너 내부 커스텀 콘텐츠를 `Slot` (`Instance Swap`)으로 교체 가능한가? | 제품 디자이너가 매번 인스턴스를 깨고 수작업 복붙 |
| **3. Naming & Prop Align** | Figma Property 이름과 React/Swift/Kotlin Prop 이름이 1:1 일치하는가? | Code Connect 및 AI MCP 코드 생성 시 Prop 번역 오류 |
| **4. Responsive Stress Test** | 1자(짧은 단어), 80자(장문 독일어), 320px 모바일 너비에서 텍스트가 깨지지 않는가? | 다국어 환경 및 모바일 화면에서 글자 겹침·잘림 |
| **5. Focus & Target Size** | 모든 인터랙티브 Variant에 `Focus` 상태가 있고 클릭 영역이 `24×24px`(권장 `44px`) 이상인가? | 개발 시 키보드 포커스 링 누락 및 WCAG 2.2 `2.5.8` 위반 |
| **6. Layer Cleanliness** | 불필요한 빈 프레임/그룹이 없고 모든 레이어가 시맨틱한 이름(`icon-leading`, `label`)을 갖는가? | Dev Mode 및 MCP 컨텍스트 파싱 시 의미 없는 `Frame 412` 노출 |
| **7. Light / Dark QA** | 컴포넌트를 `Dark Mode` 프레임에 드롭했을 때 대비 4.5:1 / 3:1이 유지되는가? | 다크모드에서 아이콘·테두리가 배경에 묻혀 안 보임 |
| **8. Preferred Values** | `Instance Swap` 속성에 허용된 서브 컴포넌트/아이콘만 필터링되어 있는가? | 디자이너가 3,000개 컴포넌트 목록에서 아이콘 찾다 포기 |

---

## 13. 반응형 그리드 시스템 · 브레이크포인트 & 적응형 컨테이너 스펙

개별 컴포넌트 내부는 Auto Layout(`Hug`/`Fill`)과 Container Queries로 반응하지만, 페이지 전체 골격은 **Fluid Column Grid**와 **Adaptive Container(모달 ↔ 바텀시트)** 규칙으로 통제됩니다.

### 13.1 표준 12/8/4 컬럼 반응형 그리드 토큰 매트릭스

| 브레이크포인트 토큰 | 뷰포트 너비 | 컬럼 수 | 거터 (Gutter) | 좌우 여백 (Margin) | 실무 레이아웃 패턴 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`mobile` (`base`)** | `0 ~ 639px` | **4 cols** | `16px` (`space-4`) | `16px` | 1열 수직 스택, 하단 고정 CTA 바 |
| **`tablet` (`md`)** | `640 ~ 1023px` | **8 cols** | `20px` (`space-5`) | `24px` | 2열 카드 그리드, 접이식 드로어 내비게이션 |
| **`desktop` (`lg`)** | `1024 ~ 1279px` | **12 cols** | `24px` (`space-6`) | `32px` | 좌측 240px 고정 사이드바 + 우측 유동 캔버스 |
| **`wide` (`xl`)** | `1280px+` | **12 cols** | `24px` (`space-6`) | `auto` (`max-w: 1440px`) | 대시보드 3~4열 위젯, 본문 최대 읽기 너비 `65~75ch` 제한 |

### 13.2 적응형 오버레이(Adaptive Overlay): Desktop Modal ↔ Mobile Bottom Sheet
- 데스크톱(`1024px+`)에서 화면 중앙에 뜨는 `Dialog`나 `Select Dropdown`을 모바일(`375px`)에 그대로 띄우면 손가락 닿기 어렵고 좁은 팝오버가 잘립니다.
- **시스템 계약**: Figma와 코드 모두에서 동일한 `<Select>` 또는 `<ActionSheet>`를 사용하되, 모바일 뷰포트에서는 자동으로 하단에서 올라오는 **Bottom Sheet (높이 최대 85vh, 상단 드래그 핸들 + 닫기 버튼 `2.5.7` 병행)**로 적응 전환되도록 명세합니다.

### 13.3 Z-Index Elevation 계층 토큰 규격
여러 팀이 `z-index: 9999`와 `z-index: 99999`를 경쟁적으로 올려 모달이 툴팁 아래 깔리는 참사를 막기 위해, 시스템은 6단계 고정 토큰만 허용합니다.
- `z.base (0)` < `z.sticky (100, 헤더)` < `z.dropdown (200)` < `z.drawer (300)` < `z.modal (400)` < `z.toast (500)` < `z.tooltip (600)` (단, 네이티브 `<dialog>.showModal()`과 `popover` API는 브라우저 **Top Layer**를 사용하므로 `z-index` 경쟁 자체에서 완전히 해방됩니다).

### 13.4 Figma Breakpoint Mode를 활용한 반응형 1-Click 검수
Figma Variables에 `Viewport` 컬렉션(`Mobile 375`, `Tablet 768`, `Desktop 1280` 3개 Mode)을 만들고, 페이지 루트 프레임의 `Width`, `Padding`, `Grid Gap`, `Heading Font Size`를 이 변수에 바인딩해 두면, 디자이너가 별도의 3배수 시안을 복제하지 않고도 **프레임 우측 Mode 스위처 클릭 1번으로 모바일 ↔ 데스크톱 레이아웃 변형을 즉시 검수**할 수 있습니다.
---

## 14. Figma Advanced Variables Prototyping & Multi-Mode 상호작용 아키텍처

과거에는 장바구니 수량 `+`/`-`나 탭 3개 전환을 프로토타이핑하기 위해 수십 개의 중복 Frame을 복사해 스파게티 와이어로 연결했습니다. **Variables + Conditional Logic**을 사용하면 단 1~2개의 마스터 프레임만으로 실제 앱과 동일한 상태 기반 프로토타입을 구축할 수 있습니다.

### 14.1 스파게티 프레임 제거를 위한 3대 프로토타입 변수 패턴

1. **String Variable 기반 탭·필터 상태 전환**: `activeTab` 문자열 변수를 만들고, 각 탭 클릭 시 `Set variable activeTab = "billing"` 액션을 부여합니다. 본문 영역 컴포넌트의 Variant 이름(`tab=overview`, `tab=billing`)을 `activeTab` 변수에 바인딩하면 화면 복제 없이 즉시 콘텐츠가 전환됩니다.
2. **Number & Boolean Variable 조건부 장바구니 연산**: `itemCount` 숫자 변수와 `isEmpty` 불리언 변수를 두고, `-` 버튼 클릭 시 `if (itemCount > 1) { itemCount = itemCount - 1 } else { itemCount = 0; isEmpty = true }` 조건문을 실행해 Empty State 전환까지 1프레임 안에서 시연합니다.
3. **Wrap Auto Layout + Min/Max Width 반응형 카드**: Figma 프레임에 `Wrap`을 켜고 카드 컴포넌트에 `Min width: 280px`, `Max width: 420px`, `Fill container`를 지정하면, 부모 프레임 너비를 드래그할 때 CSS Grid `auto-fit / minmax()`와 동일하게 3열 → 2열 → 1열로 자동 줄바꿈됩니다.

---

## 15. 엔터프라이즈 복합 컴포넌트 패턴 심화 II: Date Picker, Toast Queue & Tree Grid

버튼과 배지를 넘어 엔터프라이즈 디자인 시스템의 진정한 난이도를 가르는 **고난도 복합(Composite) 위젯 3종**의 Figma + 아키텍처 설계 표준입니다.

### 15.1 Date Range Picker 6대 필수 상태 및 로컬라이제이션

- **상태 매트릭스**: `Default`, `Today (현재 날짜 강조 링)`, `Selected Start / End (양 끝 원형 강조)`, `In-Range (시작과 끝 사이 연한 배경 띠)`, `Hover Range Preview (끝 날짜 선택 전 마우스 이동에 따른 실시간 범위 미리보기)`, `Disabled / Blackout Dates (선택 불가 날짜)`.
- **글로벌 로케일 변수**: 미국/한국(`일요일` 시작) vs 유럽/ISO-8601(`월요일` 시작) 요일 헤더 순서, 그리고 `YYYY.MM.DD` vs `MM/DD/YYYY` 입력 마스크 포맷을 Component Property 또는 Locale Mode로 전환할 수 있어야 합니다.

### 15.2 Toast Notification Queue & Tree Grid 설계 규칙

- **Toast Queue 규격**: 동시에 최대 **3개**까지만 수직 스택으로 노출(초과분은 큐 대기)하고, 사용자가 마우스를 올리거나 키보드 포커스를 두면 **자동 닫힘 타이머(4~6초)를 일시 정지**합니다. 액션 버튼이 있는 토스트(`실행 취소`)는 자동 소멸 시간을 8초 이상으로 늘리거나 수동 닫기를 보장합니다.
- **Tree Grid (계층형 데이터 테이블)**: 행(Row)마다 `Depth Level(0, 1, 2, 3)`에 따른 좌측 들여쓰기 토큰(`depth * 24px`)과 펼침/접힘 셰브론(`aria-expanded`)을 별도 Cell Sub-component로 캡슐화해, 1,000행 이상에서는 가상 스크롤(Virtualization)이 작동해도 컬럼 너비 정렬이 어긋나지 않도록 `fixed` / `minmax` 컬럼 계약을 유지합니다.

---

## 16. 디자인 파일에서의 접근성 주석(Accessibility Annotation) 표준 규격

접근성을 개발 막바지 QA에 맡기면 수정 비용이 10배 폭증합니다(Shift-Left 실패). 디자이너가 Figma에서 "Ready for Dev"로 넘기기 전에 **접근성 계약(A11y Contract)**을 직접 도면에 명시해야 합니다.

### 16.1 Figma Dev Mode A11y Annotation Kit 5대 필수 주석

1. **Heading Hierarchy (`H1` ~ `H6`)**: 시각적 폰트 크기와 무관하게 스크린리더 아웃라인으로 노출할 논리적 헤딩 태그(`H1: 페이지 제목`, `H2: 섹션 제목`)를 배지로 부착합니다. (예: 디자인상 작은 부제목이지만 구조상 `H2`여야 하는 경우 명시)
2. **Focus Order (Tab 이동 순서 번호)**: 모달 내부나 복잡한 2단 대시보드 카드에서 키보드 `Tab` 이동 순서(`1 → 2 → 3`)를 화살표와 원형 번호로 지정해, Visual Order와 DOM Order의 불일치를 사전에 차단합니다.
3. **Accessible Name (`aria-label`)**: 텍스트 없이 아이콘만 있는 버튼(`✕`, `⚙`, `🔔`) 옆에 실제 스크린리더가 읽어야 할 한국어/영어 라벨(`"알림 설정 열기"`)을 명시합니다.
4. **Landmark Regions**: `<header>`, `<nav aria-label="주 메뉴">`, `<main>`, `<aside>`, `<footer>` 영역 경계를 점선 박스로 구획화합니다.
5. **Dynamic Live Region Trigger**: `"검색 결과 14건 업데이트됨"`이나 `"저장 완료"` 등 화면 전환 없이 동적으로 바뀌어 스크린리더가 즉시 읽어야 하는 영역에 `aria-live="polite"` 주석을 달아줍니다.

---

## 17. 다크모드 · 고대비(Windows Forced Colors) & 다국어 RTL Figma 미러링 규칙

글로벌 서비스와 공공/엔터프라이즈 환경에서 디자인 시스템 컴포넌트가 무너지지 않기 위한 **시각적 극한 환경 대응 설계**입니다.

### 17.1 Windows High Contrast (`forced-colors: active`) 대응 규칙

Windows 고대비 모드에서는 OS가 모든 `background-color`와 `box-shadow`를 강제로 단색으로 덮어씁니다.
- **Shadow 의존 금지**: 카드, 모달, 드롭다운, 입력 필드의 경계를 `box-shadow`로만 구분하고 `border`를 없애면 고대비 모드에서 경계가 완전히 사라져 허공에 글자만 떠다니게 됩니다.
- **해법**: 모든 표면(Surface)과 컨트롤 컴포넌트는 다크모드·고대비 모드에서 투명 border라도 **`border: 1px solid transparent`**(또는 Semantic Border 토큰)를 기본 내장해, OS가 고대비 테두리 색상을 자동으로 그릴 수 있는 물리적 경계를 제공해야 합니다.

### 17.2 RTL (Right-to-Left, 아랍어·히브리어) 레이아웃 & 아이콘 미러링 2분법

CSS Logical Properties(`margin-inline-start`, `padding-inline-end`)를 사용하면 레이아웃은 자동 반전되지만, **아이콘과 비주얼 그래픽**은 디자인 시스템 메타데이터에 미러링 여부를 명시해야 합니다.
- **반전해야 하는 아이콘 (Directional)**: 뒤로/앞으로 화살표(`←`, `→`), 셰브론(`>`), 텍스트 정렬(왼쪽 정렬), 들여쓰기, 진행 표시줄, 사이드바 접기 아이콘.
- **절대 반전하면 안 되는 아이콘 (Non-Directional / Universal)**: 체크마크(`✓`, 왼손잡이·오른손잡이 무관한 보편 기호), 시계(시계 방향 회전), 돋보기, 재생/일시정지(`▶`, 테이프 표준 방향), 숫자·음표·브랜드 로고.

---

## 18. Figma Component Library 리팩토링 및 무중단 교체(Swap Library) 실전 플레이북

기존 레거시 UI 키트에서 신규 v2 디자인 시스템 라이브러리로 전환할 때, 수십 개 제품 팀의 피그마 파일이 한꺼번에 깨지지 않게 안전하게 이전하는 실전 절차입니다.

1. **Prop Parity & Mapping Table 작성**: 구 `Button_Old`의 Variant명(`Style=Solid, Size=M`)과 신 `Button_v2`의 속성명(`variant=primary, size=md`)을 1:1 매핑표로 정리합니다.
2. **Swap Library 전 `Hidden Prefix (_)` 격리**: v2 컴포넌트 내부에서 쓰는 하위 빌딩 블록(예: `_ButtonIcon`, `_TableCell`)은 이름 앞에 `.` 또는 `_`를 붙여 팀 라이브러리 퍼블리싱 목록에서 숨김으로써 디자이너가 내부 파츠를 직접 꺼내 쓰는 사고를 막습니다.
3. **점진적 Deprecated 태깅**: 구 컴포넌트 이름 앞에 `[DEPRECATED — v2 사용 권장]`과 붉은색 배너 설명을 붙이되 **즉시 삭제하지 않고 1~2분기 병행 유지**해 기존 진행 중인 프로젝트 파일의 링크가 끊어지는(Broken Instances) 대참사를 예방합니다.
4. **Figma Branching 활용**: 대규모 컴포넌트 API 변경은 메인 라이브러리 파일에서 직접 수정하지 말고 반드시 **Branch**를 생성해 시범 파일 2~3곳에 적용 테스트 후 PR 리뷰를 거쳐 Merge 합니다.
---

## 19. Figma Component API 인체공학 & 엔터프라이즈 캔버스 운영 표준

코드의 함수 시그니처처럼, Figma 컴포넌트도 디자이너(소비자)가 속성 패널을 열었을 때 **실수 없이 직관적으로 조립할 수 있는 인체공학(API Ergonomics)**이 성패를 가릅니다.

### 19.1 Component Properties 정렬·네이밍 5대 규약

1. **속성 배치 순서 통일**: 모든 컴포넌트에서 속성 패널 순서를 ① `Variant / Appearance` → ② `Size / Density` → ③ `State` → ④ `Boolean Toggles (Show Icon, Has Helper)` → ⑤ `Text / Slot Swap` 순서로 통일해 디자이너의 학습 비용을 0으로 만듭니다.
2. **Boolean Prop은 항상 긍정문(`Has...` / `Show...`)으로 명명**: `Hide Icon = False` 같은 이중 부정은 인지 혼란을 부르므로 `Show Leading Icon = True`, `Is Loading = False`로 표준화합니다.
3. **Preferred Values (선호 값 제한) 필수 적용**: `Icon Slot` 인스턴스 스왑 속성을 열었을 때 전사 1,200개 일러스트와 국기 아이콘까지 다 뜨지 않도록 `Preferred Values`에 `16px/20px UI System Icons` 폴더만 등록해 선택 오류를 차단합니다.
4. **Nested Instances 선택적 노출**: 카드 컴포넌트 안에 들어있는 `Avatar`나 `Badge`까지 무분별하게 최상단 패널에 노출하면 속성 창이 40줄로 길어져 마비됩니다. 제품 팀이 실제로 매번 바꿔 끼워야 하는 **핵심 하위 1~2개 인스턴스만 Expose** 합니다.

### 19.2 복합 데이터 시각화와 모션 스펙 핸드오프 규칙

| 컴포넌트 영역 | Figma 설계 & 스펙 계약 | 개발 전달 시 필수 메타데이터 |
| :--- | :--- | :--- |
| **Chart / Visualization** | 팔레트를 브랜드 색상이 아닌 **Categorical (색각 이상 구분 8색) & Sequential (단계형)** 전용 토큰으로 분리 | 각 시리즈 색상에 패턴/라벨 병행(WCAG `1.4.1`), 호버 툴팁 숫자 고정폭(`font-variant-numeric: tabular-nums`) 명시 |
| **Loading Skeleton** | 실제 최종 콘텐츠의 **라인 수·아바타 원형·여백**과 동일한 Auto Layout 구조로 설계 | Cumulative Layout Shift (`CLS = 0`) 보장을 위한 고정 `min-height` 및 `prefers-reduced-motion` 시 펄스 정지 명세 |
| **Overlay / Modal / Drawer** | 배경 딤드(`scrim`) 토큰, 최대 너비(`sm/md/lg`), 내부 스크롤 영역 vs 고정 푸터 분리 | `Escape` 키 닫힘 여부, 초기 포커스 타겟, 모바일 뷰포트(`375px`)에서의 하단 시트(Bottom Sheet) 전환 기준점 |

### 19.3 디자인 QA를 위한 "Sticker Sheet & Stress Test" 프레임 운영

라이브러리 컴포넌트 옆에는 항상 **Stress Test Frame**을 배치해 3가지 극단 상황을 상시 검증합니다.
1. **Extreme Text Test**: 버튼·카드 제목에 `독일어 45자` 및 `한국어 1줄 vs 3줄`을 넣어 레이아웃이 깨지거나 인접 요소를 밀어내지 않는지 확인.
2. **Dark + High-Contrast Side-by-Side**: 동일 컴포넌트 인스턴스 2개를 나란히 두고 우측 프레임에만 `Mode: Dark`를 걸어 모든 상태(`Hover/Disabled/Error`)의 가독성 동시 검수.
3. **Interactive Focus Ring Check**: `:focus-visible` 상태 Variant가 인접 요소에 잘리지 않도록 컴포넌트 최외곽 프레임의 `Clip content` 체크 해제 여부 확인.
---

## 20. 반응형 타이포그래피 · 컨테이너 기반 변형 & Figma Slot 패턴 고급 실습

단순 버튼이 아니라 대시보드 카드, 내비게이션 셸, 모달 다이얼로그 같은 **컨테이너(Container) 컴포넌트**를 Figma와 코드 양쪽에서 유지보수 가능하게 만드는 실전 설계 표준입니다.

### 20.1 Figma Slot Pattern 3단 계층 구조 (`HeaderSlot` + `BodySlot` + `FooterSlot`)

1. **왜 1개의 Slot이 아니라 구역별 Slot으로 나누는가?**: 모달이나 드로어에서 본문(`BodySlot`)은 콘텐츠가 길어지면 세로 스크롤되어야 하고, 상단(`HeaderSlot`)과 하단 액션바(`FooterSlot`)는 항상 고정(Sticky)되어야 합니다.
2. **Figma 구현 규격**:
   - `_PlaceholderSlot`이라는 점선 테두리 + 연한 보라색 배경의 로컬 컴포넌트를 만들고, 인스턴스 스왑(`Instance Swap`) Prop의 기본값으로 연결합니다.
   - 제품 디자이너는 모달을 Detach하는 대신 자신이 만든 **로컬 콘텐츠 컴포넌트(`_OrderConfirmBody`)**를 만들고 `BodySlot`의 인스턴스 스왑 드롭다운에서 갈아 끼우기만 합니다.
3. **고정 패딩 & 오버플로우 계약**: 모달 셸 컴포넌트가 외부 여백(`padding: 24px`)과 모서리 둥글기(`radius: 12px`), 그림자 토큰을 100% 소유하고, `BodySlot`은 항상 `Fill container` + `Hug contents`로 동작하므로 어떤 제품 콘텐츠가 들어와도 레이아웃 규격이 깨지지 않습니다.

### 20.2 Breakpoint-Agnostic (뷰포트 비의존) 컴포넌트 레이아웃 규격

사이드바가 열리거나 닫힐 때, 혹은 카드가 3열 그리드에 들어갈 때와 좁은 우측 패널에 들어갈 때 **전체 브라우저 화면 너비(`@media`)가 아니라 컴포넌트 자체 부모 너비(`@container`)**를 기준으로 레이아웃이 변해야 합니다.
- Figma에서는 카드 변형을 `Layout=Horizontal` vs `Layout=Vertical`로 분리하되, 코드에서는 `@container (min-width: 420px)` 쿼리로 자동 전환되도록 스펙 테이블에 **Container Width Threshold (`420px`)**를 명시합니다.
- **최소/최대 폭 가드(Min/Max Constraints)**: 모든 입력 컨트롤(`Input`, `Select`, `Button`)에는 최소 너비(`min-width: 80px` 등)와 텍스트 넘침 정책(`white-space: nowrap; text-overflow: ellipsis` vs `line-clamp: 2`)을 컴포넌트 단위 계약으로 고정해 한 줄이 두 줄로 무너지는 버그를 막습니다.
---

## 21. 디자인 시스템 모션 · 피드백 상태 & 복합 패턴 실전 트러블슈팅

### 21.1 Figma Interactive Component 성능 · 상태 충돌 방지 3원칙

1. **Nested Interactive Variant 중첩 최소화**: 부모 `DataTableRow` 안에 `Checkbox`, `Badge`, `DropdownTrigger`가 모두 Interactive Prototype 상태로 엮여 있을 때 한 화면에 30행을 복제하면 Figma 프로토타입 메모리 사용량이 기하급수적으로 증가합니다. 라이브러리에는 핵심 인터랙션 상태(Default/Hover/Selected)만 담고, 30행 대량 데이터 시연 시에는 **정적(Non-interactive) 행 스냅샷 변형**을 병행합니다.
2. **State Layer(상태 오버레이) 아키텍처**: Material 3 및 현대 엔터프라이즈 시스템처럼 `Hover(+8% opacity)`, `Pressed(+12%)`, `Focused(+10%)`를 개별 색상 토큰 200개로 쪼개는 대신, 기반 배경 위에 투명 상태 레이어(`color.state.hover-overlay`)를 얹는 방식으로 토큰 조합 폭발을 70% 이상 줄입니다.
3. **Skeleton ↔ Content 크기 일관성(Zero CLS)**: 스켈레톤 컴포넌트와 실제 데이터 카드 컴포넌트가 동일한 `Header(48px) + Body(auto) + Footer(40px)` 슬롯 높이를 공유해 로딩 완료 시 화면이 덜컹거리며 튀는(Cumulative Layout Shift) 현상을 원천 제거합니다.

### 21.2 복합 컴포넌트 설계 자가 점검 5문항

- **Text Overflow**: 다국어(독일어/러시아어)로 텍스트가 1.5배 길어졌을 때 버튼·탭·테이블 헤더가 인접 요소와 겹치지 않고 안전하게 줄바꿈 또는 말줄임(`ellipsis`) 처리되는가?
- **Keyboard Focus Visibility**: 모든 인터랙티브 변형에 `:focus-visible` 링(3:1 이상 대비)이 디자인 시안으로 정의되어 있는가?
- **Empty & Error States**: 정상 상태(Happy Path)뿐만 아니라 데이터 0건, 로딩 중, 403 권한 없음, 유효성 검증 실패 시안까지 함께 제공되는가?
### 21.3 디자인 시스템 컴포넌트 핸드오프 전 최종 체크리스트 (Figma → Dev Mode)

1. **토큰 바인딩 100% 검증**: 컴포넌트 내부의 모든 Fill, Stroke, Text Color, Spacing, Radius가 Raw Hex/픽셀 숫자가 아닌 **Semantic Variables**에 연결되어 있는가? (Figma Inspect 플러그인으로 Detach/Raw Value 0건 확인)
2. **반응형 Resize 테스트 완료**: 컴포넌트 프레임을 가로 `280px`부터 `960px`까지 드래그했을 때 텍스트가 잘리거나 아이콘이 찌그러지지 않고 Auto Layout `Hug`/`Fill` 계약대로 동작하는가?
3. **다크모드 & 고대비 경계 확인**: Surface 카드와 모달, 입력창에 그림자 외에 Semantic Border 변수가 지정되어 있어 다크모드 및 Windows High Contrast에서도 경계가 명확히 식별되는가?
4. **접근성 주석(A11y Annotation) 부착**: 아이콘 전용 버튼의 `aria-label`, 헤딩 계층, 키보드 Focus Order 및 `:focus-visible` 상태 Variant가 포함되어 있는가?
