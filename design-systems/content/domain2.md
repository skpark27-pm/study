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
