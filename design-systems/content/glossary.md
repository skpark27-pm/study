# 📖 Design Systems & Figma 대백과 용어사전

---

## 1. 디자인 토큰 및 W3C DTCG 아키텍처 (Tokens & DTCG)

### 1. Design Token (디자인 토큰)
- **핵심 정의**: 색상, 타이포그래피, 여백, 곡률, 그림자, 모션 등 UI의 시각적 속성을 플랫폼 중립적인 이름-값 쌍으로 추상화한 데이터 단위입니다.
- **작동 원리/규칙**: 단일 JSON 소스를 빌드 도구(Style Dictionary)에 통과시켜 Web(CSS Variables), iOS(Swift), Android(Compose/XML)로 동시 배포합니다.
- **실무 예시**: `color.bg.brand` → Web `--color-bg-brand`, iOS `Color.bgBrand`, Android `AppColors.bgBrand`.
- **흔한 함정**: 토큰을 단순 색상 변수 치환(Hex 별칭)으로만 사용해 다크모드나 밀도(Density) 전환 시 확장성이 막히는 오류.

### 2. Primitive Token (Global / Core Token)
- **핵심 정의**: 브랜드의 원시 팔레트와 기본 수치(`blue-500`, `space-4`, `font-size-16`)를 정의하는 최하위(Tier 1) 토큰으로, 사용 맥락이나 의미가 없습니다.
- **작동 원리/규칙**: Semantic 토큰이 참조(`{color.blue.500}`)하는 원천 값 역할을 하며, 일반 제품 디자이너가 UI에 직접 적용하지 못하도록 Scoping으로 숨깁니다.
- **실무 예시**: `"blue": { "500": { "$value": "#2563EB" } }`.
- **흔한 함정**: 디자이너가 `blue-500`을 버튼 배경에 직접 바인딩해, 추후 다크모드 전환 시 일괄 색상 변경이 불가능해지는 것.

### 3. Semantic Token (Alias Token)
- **핵심 정의**: Primitive 토큰을 참조하여 "어디에, 어떤 의도(Intent)로 쓰이는지" 역할을 부여한 중간(Tier 2) 토큰입니다.
- **작동 원리/규칙**: `color.bg.danger`, `color.text.muted`처럼 역할 중심으로 명명하며, 테마(Light/Dark)나 브랜드 Mode에 따라 참조 대상만 바꿉니다.
- **실무 예시**: Light 모드에서 `color.bg.surface` → `{white}`, Dark 모드에서 `color.bg.surface` → `{gray.900}`.
- **흔한 함정**: 시맨틱 토큰 이름에 색상명(`color.text.blue`)을 넣어 나중에 브랜드 색상이 보라색으로 바뀔 때 이름과 실제 색이 모순되는 오류.

### 4. Component Token (Tier 3 Token)
- **핵심 정의**: 특정 컴포넌트의 국소적 속성(`button.primary.bg.hover`)을 제어하기 위해 Semantic 토큰을 한 번 더 감싼 최상위 토큰입니다.
- **작동 원리/규칙**: Semantic 토큰만으로 표현하기 어려운 컴포넌트별 예외 상태나 외부 고객사 화이트라벨(White-label) 커스터마이징 시 제한적으로 사용합니다.
- **실무 예시**: `"input": { "border": { "focus": { "$value": "{color.border.brand}" } } }`.
- **흔한 함정**: 모든 컴포넌트의 모든 padding·radius·color를 Tier 3 토큰으로 만들어 수천 개의 관리 불가능한 토큰(Token Bloat)을 양산하는 것.

### 5. W3C DTCG Format (v2025.10)
- **핵심 정의**: W3C Design Tokens Community Group이 제정한 JSON 기반 디자인 토큰 표준 교환 포맷입니다.
- **작동 원리/규칙**: `$value`, `$type`, `$description`, `$extensions` 예약 키워드를 사용하며, 상위 그룹의 `$type`이 하위 토큰에 상속됩니다.
- **실무 예시**: `{ "spacing": { "$type": "dimension", "md": { "$value": "16px" } } }`.
- **흔한 함정**: 구버전 도구 문법(`value`, `type` without `$`)을 혼용해 Style Dictionary v4 또는 최신 Figma 파서에서 파싱 에러를 일으키는 것.

### 6. Token Alias / Reference
- **핵심 정의**: 한 토큰이 원시 값(Hex/px)을 직접 갖지 않고, 다른 토큰의 경로를 `{group.token}` 문법으로 가리키는 참조 메커니즘입니다.
- **작동 원리/규칙**: SSoT를 유지하면서 계층 간 연결을 형성하며, 순환 참조(Circular Reference: A→B→A)는 빌드 시 차단됩니다.
- **실무 예시**: `"$value": "{color.brand.primary}"`.
- **흔한 함정**: Figma에서 변수 복제 시 Alias 연결이 끊어지고 원시 Hex 값으로 풀려버리는 것을 확인하지 않고 배포하는 것.

### 7. Composite Token (복합 토큰)
- **핵심 정의**: 타이포그래피(`fontFamily`, `fontSize`, `fontWeight`, `lineHeight`)나 그림자(`offsetX`, `offsetY`, `blur`, `color`)처럼 여러 속성이 결합된 토큰입니다.
- **작동 원리/규칙**: `$value`가 단일 문자열이 아닌 JSON 객체로 정의되며, 각 하위 필드 역시 다른 단일 토큰을 Alias로 참조할 수 있습니다.
- **실무 예시**: `typography.heading.lg` 안에 `fontSize: "{font.size.24}"`, `lineHeight: 1.3` 포함.
- **흔한 함정**: Figma Variables는 아직 Composite Shadow/Typography 전체를 단일 변수로 지원하지 않아 Text Style + 개별 변수 바인딩을 병행해야 함을 간과하는 것.

### 8. Style Dictionary (v4)
- **핵심 정의**: Amazon이 개발한 오픈소스 빌드 시스템으로, W3C DTCG JSON 토큰을 웹·iOS·Android 등 다중 플랫폼 코드로 변환합니다.
- **작동 원리/규칙**: `Transform`(단위·이름 변환, 예: `px`→`rem`, `camelCase`)과 `Format`(출력 파일 생성: CSS, Swift, Kotlin) 파이프라인으로 동작합니다.
- **실무 예시**: `tokens.json` → `tokens.css` (`--space-md: 1rem;`) 및 `Tokens.swift` (`static let spaceMd: CGFloat = 16`).
- **흔한 함정**: `px`를 무조건 `rem`으로 변환하도록 설정해, 미디어 쿼리나 `1px` hairline border까지 원치 않게 스케일링되는 것.

### 9. Figma Variables & Modes
- **핵심 정의**: Figma에서 Color, Number, String, Boolean 값을 저장하고, 컬렉션 내 **Mode(예: Light/Dark, Ko/En, Brand A/B)**에 따라 값을 동적 전환하는 기능입니다.
- **작동 원리/규칙**: 프레임에 Mode를 지정하면 내부의 모든 인스턴스가 해당 Mode의 Semantic 값을 즉시 렌더링합니다.
- **실무 예시**: 하나의 화면을 복제해 오른쪽 프레임만 `Dark Mode`로 전환하여 다크모드 QA를 1초 만에 수행.
- **흔한 함정**: Figma 요금제별 Mode 개수 제한(Professional 4개, Org 4개, Enterprise 40개+)을 고려하지 않고 브랜드를 10개 컬렉션으로 설계하는 것.

### 10. Variable Scoping & Hide from Publishing
- **핵심 정의**: 특정 변수가 Figma 속성 패널(Fill, Stroke, Text, Gap, Radius 등) 중 어디에만 노출될지 제한(Scoping)하거나 라이브러리 배포에서 숨기는 기능입니다.
- **작동 원리/규칙**: `color.bg.*`는 Frame Fill에만, `color.text.*`는 Text Fill에만 체크해 디자이너의 토큰 오용을 구조적으로 차단합니다.
- **실무 예시**: `Primitive` 컬렉션 전체를 `Hide from publishing` 처리해 제품 파일에서 원시 팔레트 검색 자체를 막음.
- **흔한 함정**: Scoping을 전혀 설정하지 않아 `color.border.subtle`을 텍스트 색상으로 선택하는 등 시맨틱 규칙이 무너지는 것.

---

## 2. Figma 컴포넌트 아키텍처 & 레이아웃 (Components & Layout)

### 11. Component Properties (4대 속성)
- **핵심 정의**: Variant 폭발을 막기 위해 Figma 컴포넌트의 가변 요소를 **Variant, Boolean, Instance Swap, Text** 4가지 속성으로 분리하는 설계 방식입니다.
- **작동 원리/규칙**: 스타일 변화는 Variant, 레이어 유무는 Boolean, 아이콘/서브 컴포넌트 교체는 Instance Swap, 문구는 Text로 매핑합니다.
- **실무 예시**: 버튼 컴포넌트에서 `hasLeftIcon` Boolean + `leftIcon` Instance Swap을 조합해 수십 개 Variant를 1/4로 축소.
- **흔한 함정**: 아이콘 유무까지 Variant(`Icon=True/False`)로 만들어 불필요한 변형 조합을 2배, 4배로 폭증시키는 것.

### 12. Variant Combinatorial Explosion (변형 조합 폭발)
- **핵심 정의**: 모든 속성(`Size × State × Type × Icon × Theme`)을 Variant 축으로만 설계해 하나의 컴포넌트 세트 안에 수백~수천 개의 변형이 생기는 안티패턴입니다.
- **작동 원리/규칙**: 메모리 사용량 급증, 파일 로딩 지연, 유지보수 불가능을 초래하며, Boolean/Instance Swap/Variables Mode로 분해해야 합니다.
- **실무 예시**: Light/Dark 테마까지 Variant 축(`Theme=Light/Dark`)으로 넣는 대신 Figma Variables Mode로 분리.
- **흔한 함정**: "모든 경우를 한눈에 보겠다"며 500개짜리 Variant Matrix를 만들어 팀 전체 Figma 성능을 저하시키는 것.

### 13. Auto Layout (Hug / Fill / Fixed)
- **핵심 정의**: CSS Flexbox와 유사하게 프레임 내부 요소의 방향, 간격(Gap), 패딩, 정렬 및 크기 반응 방식(`Hug`, `Fill`, `Fixed`)을 정의하는 기능입니다.
- **작동 원리/규칙**: `Hug`는 내용물 크기에 맞추고(`fit-content`), `Fill`은 부모의 남은 공간을 채우며(`flex: 1`), `Fixed`는 고정 px를 유지합니다.
- **실무 예시**: 카드 내부 제목 텍스트를 `Fill container`로 설정해 카드 너비가 줄어들면 텍스트가 자동 줄바꿈(Wrap)되도록 구성.
- **흔한 함정**: 부모 프레임은 `Hug`인데 자식을 `Fill`로 설정해 반응형이 깨지거나, 절대 배치(`Absolute position`)를 남발하는 것.

### 14. Slot Pattern (Placeholder Pattern)
- **핵심 정의**: 모달, 카드, 드로어 같은 컨테이너 컴포넌트 내부에 교체 가능한 빈 자리(`Slot`)를 두고 `Instance Swap`으로 커스텀 콘텐츠를 주입하는 패턴입니다.
- **작동 원리/규칙**: 컨테이너의 껍데기(헤더, 패딩, 푸터, 그림자)는 시스템 원본과 연결을 유지하면서 내부 콘텐츠만 무한히 확장할 수 있습니다.
- **실무 예시**: `Modal` 컴포넌트 본문 영역에 `Slot` 컴포넌트를 배치하고, 제품 디자이너가 만든 `PaymentForm` 로컬 컴포넌트로 Swap.
- **흔한 함정**: Slot 없이 모달을 설계해 디자이너들이 커스텀 본문을 넣으려고 매번 `Detach Instance`를 누르게 만드는 것.

### 15. Detach Instance (인스턴스 분리)
- **핵심 정의**: 디자인 시스템 컴포넌트의 인스턴스를 일반 프레임으로 해체해 마스터 컴포넌트와의 연결(업데이트 수신)을 영구히 끊는 행위입니다.
- **작동 원리/규칙**: Detach된 요소는 이후 시스템에서 토큰·패딩·접근성 패치를 배포해도 전혀 반영되지 않는 기술 부채(Design Debt)가 됩니다.
- **실무 예시**: 테이블 셀에 배지를 하나 추가하려다 지원되지 않아 테이블 전체를 Detach하는 사례.
- **흔한 함정**: Detach 비율이 높은데도 디자이너 탓만 하고, 정작 컴포넌트에 `Slot`이나 필요한 Prop이 빠져 있음을 개선하지 않는 것.

### 16. Preferred Values (선호 값 제한)
- **핵심 정의**: `Instance Swap` 속성에서 디자이너가 선택할 수 있는 교체 대상 컴포넌트 목록을 미리 지정된 집합(예: `Icons/*` 또는 `Slot/*`)으로 제한하는 기능입니다.
- **작동 원리/규칙**: 수천 개의 라이브러리 컴포넌트 중 엉뚱한 컴포넌트(예: 아이콘 자리에 대형 테이블 삽입)를 선택하는 실수를 방지합니다.
- **실무 예시**: `Button`의 `leadingIcon` Instance Swap에 `16px/20px` 규격 아이콘 세트만 Preferred Values로 등록.
- **흔한 함정**: 라이브러리 규모가 커졌는데 Preferred Values를 설정하지 않아 디자이너가 아이콘 찾기에 매번 1분씩 허비하는 것.

### 17. Nested Instances (중첩 인스턴스 노출)
- **핵심 정의**: 부모 컴포넌트(예: `Card`) 안에 포함된 자식 컴포넌트(예: `Button`, `Badge`)의 속성을 부모 선택 상태에서 바로 조작할 수 있게 노출(Expose)하는 기능입니다.
- **작동 원리/규칙**: 레이어 트리를 여러 단계 깊게 파고들지 않고도 최상위 속성 패널에서 자식 버튼의 라벨과 상태를 제어합니다.
- **실무 예시**: `Dialog` 컴포넌트를 클릭한 상태에서 우측 패널에 `Primary Button > Label`, `Secondary Button > Disabled`가 바로 표시됨.
- **흔한 함정**: 모든 자식의 속성을 무분별하게 노출해 우측 패널 스크롤이 끝없이 길어지는 것.

### 18. Component State Machine (상태 모델)
- **핵심 정의**: 인터랙티브 컴포넌트가 가질 수 있는 모든 상태(`Default`, `Hover`, `Focus-Visible`, `Active/Pressed`, `Disabled`, `Loading`, `Error`)의 시각적·행동적 명세입니다.
- **작동 원리/규칙**: 특히 키보드 접근성(`Focus-Visible`)과 비동기 피드백(`Loading` 시 중복 클릭 방지) 상태가 반드시 포함되어야 합니다.
- **실무 예시**: `Button`에 `isLoading=true` 시 텍스트 너비를 유지한 채 스피너만 표시해 레이아웃 시프트(CLS) 방지.
- **흔한 함정**: `Hover`만 그리고 키보드 `Focus` 상태를 빠뜨려 개발자가 브라우저 기본 파란 윤곽선을 지우거나 방치하게 만드는 것.

### 19. Constraints (고정 제약 조건)
- **핵심 정의**: Auto Layout이 아닌 일반 프레임 내부에서 부모 프레임 크기가 변할 때 자식이 어느 모서리에 붙을지(`Left`, `Right`, `Scale`, `Center`) 정하는 규칙입니다.
- **작동 원리/규칙**: 주로 모달 닫기 버튼(`Top + Right`), 플로팅 배지, 배경 장식 요소(`Absolute position`)에 사용됩니다.
- **실무 예시**: 카드 우상단 `찜하기(하트)` 아이콘에 `Auto Layout > Absolute position` + `Constraints: Top, Right` 적용.
- **흔한 함정**: 반응형 레이아웃 전체를 Auto Layout 대신 Constraints만으로 잡으려다 다국어 번역 시 텍스트가 겹치는 것.

### 20. Layout Grid & Spacing Scale (8pt Grid)
- **핵심 정의**: 모든 여백, 크기, 그리드 거터를 `4px` 또는 `8px`의 배수(`4, 8, 12, 16, 24, 32, 48, 64`)로 규격화하여 시각적 리듬과 개발 예측성을 높이는 체계입니다.
- **작동 원리/규칙**: 레티나 디스플레이(1x, 2x, 3x) 및 Android `dp`/iOS `pt` 배율 변환 시 소수점 픽셀(Sub-pixel) 깨짐을 방지합니다.
- **실무 예시**: `4px`은 아이콘-텍스트 간격 같은 미세 조정(Micro-spacing), `8px` 단위는 카드 패딩·섹션 간격(Macro-spacing)에 사용.
- **흔한 함정**: `13px`, `17px`, `22px` 같은 임의의 숫자를 토큰 없이 하드코딩해 화면 간 시각적 일관성이 무너지는 것.

---

## 3. Code Connect, 핸드오프 및 AI MCP (Design-to-Code)

### 21. Figma Code Connect
- **핵심 정의**: Figma 컴포넌트와 실제 프로덕션 코드베이스(React, SwiftUI, Jetpack Compose 등)를 CLI/설정 파일(`.figma.tsx`)로 1:1 연결하는 도구입니다.
- **작동 원리/규칙**: Dev Mode에서 컴포넌트 선택 시 자동 생성된 가짜 CSS 대신 실제 사내 UI 라이브러리의 import 문과 prop 조합을 렌더링합니다.
- **실무 예시**: `figma.enum("Size", { Small: "sm" })` 매핑을 통해 Figma의 `Small`이 코드의 `size="sm"`으로 정확히 번역됨.
- **흔한 함정**: Figma 컴포넌트 속성명과 코드 Prop명이 전혀 다른데 Code Connect 없이 구두로만 전달해 개발자가 잘못된 Prop을 추측하는 것.

### 22. Figma MCP Server (Model Context Protocol)
- **핵심 정의**: AI 코딩 에이전트(Antigravity, Cursor 등)가 Figma 파일의 노드 트리, Variables, Auto Layout, Code Connect 정보를 구조화된 컨텍스트로 직접 조회하게 해주는 프로토콜 서버입니다.
- **작동 원리/규칙**: 스크린샷 이미지 추측에 의존하던 기존 AI 코딩과 달리, 정확한 디자인 토큰 이름과 컴포넌트 구조를 읽어 프로덕션 코드를 생성합니다.
- **실무 예시**: AI 에이전트에게 Figma URL을 주면 MCP를 통해 `var(--color-bg-brand)`와 `<Card>` 컴포넌트를 정확히 조합해 PR 생성.
- **흔한 함정**: Figma 파일에 Auto Layout과 Variables가 적용되지 않은 채 그룹(`Group`)과 Hex 값으로만 그려져 있어 MCP가 시맨틱한 코드를 추출하지 못하는 것.

### 23. Dev Mode & Ready for Dev
- **핵심 정의**: 디자이너의 작업 캔버스에서 개발자가 필요한 스펙(토큰명, 간격, 에셋, Code Connect, 변경 비교)만 안전하게 열람할 수 있는 읽기 전용 모드입니다.
- **작동 원리/규칙**: `Ready for Dev` 상태 태그를 섹션에 부여해 진행 중인 시안(WIP)과 개발 확정 시안을 명확히 구분합니다.
- **실무 예시**: Dev Mode의 `Compare Changes` 기능으로 이전 커밋 대비 패딩이 `16px → 20px`로 바뀐 부분만 하이라이트 확인.
- **흔한 함정**: `Ready for Dev` 표시 없이 한 페이지에 수십 개의 탐색 시안을 섞어두어 개발자가 구버전 시안을 구현하는 것.

### 24. Single Source of Truth (SSoT, 단일 진실 공급원)
- **핵심 정의**: 디자인 토큰, 컴포넌트 명세, 아이콘 등의 데이터가 단 하나의 권위 있는 원천에서 관리되고, 나머지는 그로부터 자동 파생(Sync)되는 원칙입니다.
- **작동 원리/규칙**: 보통 Git 저장소(또는 Figma Variables → GitHub PR 자동화)가 코드와 디자인을 잇는 SSoT 역할을 수행합니다.
- **실무 예시**: 토큰 JSON을 Git에서 수정하면 CI가 npm 패키지와 Figma Variables를 동시에 업데이트.
- **흔한 함정**: Figma 파일, 노션 위키, 코드베이스 3곳에 각각 수동으로 색상표를 적어두어 1달 만에 3곳의 값이 모두 달라지는 것.

### 25. Visual Regression Testing (시각적 회귀 테스트)
- **핵심 정의**: 코드나 토큰 변경 후 컴포넌트의 실제 렌더링 스크린샷을 이전 기준 이미지(Baseline)와 픽셀 단위로 비교해 의도치 않은 UI 깨짐을 자동 검출하는 테스트입니다.
- **작동 원리/규칙**: Storybook + Chromatic(또는 Playwright Screenshot)을 CI 파이프라인에 연동해 PR마다 모든 Variant·다크모드·반응형 상태를 검증합니다.
- **실무 예시**: `spacing.md` 토큰을 `16px → 12px`로 수정했을 때 영향받는 42개 컴포넌트의 스크린샷 Diff를 PR에서 즉시 리뷰.
- **흔한 함정**: 단위 테스트(Unit Test)만 통과하면 안전하다고 믿고 시각적 회귀 테스트를 생략해 프로덕션 버튼 텍스트가 잘리는 버그 배포.

### 26. Headless UI / Unstyled Primitives
- **핵심 정의**: Radix UI, React Aria, Headless UI처럼 **접근성(ARIA), 키보드 내비게이션, 포커스 관리, 상태 로직**만 제공하고 시각적 스타일은 전혀 없는 UI 프리미티브입니다.
- **작동 원리/규칙**: 디자인 시스템 팀이 복잡한 WAI-ARIA 스펙(예: Combobox, Dialog, Roving Tabindex)을 직접 짜다 버그를 내는 대신, 검증된 Headless 위에 자사 디자인 토큰을 입힙니다.
- **실무 예시**: Radix Dialog 위에 자사의 모달 토큰(`--radius-lg`, `--shadow-xl`)과 Tailwind/CSS를 결합해 사내 `<Modal>` 구축.
- **흔한 함정**: 스타일 없는 `<div>`로 드롭다운을 처음부터 직접 짜다가 스크린리더·Esc 닫기·포커스 트랩을 누락하는 것.

---

## 4. 거버넌스, 버전 관리 및 성과 지표 (Governance & Metrics)

### 27. Centralized vs Federated vs Hybrid Governance
- **핵심 정의**: 디자인 시스템을 누가 만들고, 리뷰하고, 유지보수할지를 정하는 조직 운영 모델입니다.
- **작동 원리/규칙**: **Centralized**(전담팀 독점, 일관성 높으나 병목), **Federated**(제품팀 연합, 빠르나 품질 편차), **Hybrid**(전담 Core Team + 제품팀 기여 모델, 엔터프라이즈 표준).
- **실무 예시**: Core Team 4명이 토큰·인프라·리뷰를 맡고, 10개 제품 스쿼드가 RFC를 통해 신규 컴포넌트를 기여하는 Hybrid 모델.
- **흔한 함정**: 전담 인력 없이 Federated로 시작했다가 모든 팀이 당장 급한 기능 개발에 밀려 6개월 만에 시스템이 방치(Ghost Town)되는 것.

### 28. Contribution Model (RFC 워크플로우)
- **핵심 정의**: 제품팀이 디자인 시스템에 신규 컴포넌트나 개선안을 제안·구현·편입시키는 공식 프로세스입니다.
- **작동 원리/규칙**: **제안(Proposal/RFC) → Core 리뷰 → 설계/코드 구현 → 접근성/시각 QA → 배포** 단계를 거치며, "3곳 이상에서 재사용되는가?"를 편입 기준으로 삼습니다.
- **실무 예시**: 결제팀이 만든 `StepProgress` 컴포넌트를 타 팀(온보딩, 대출)에서도 필요로 함을 입증해 시스템 v2.4에 편입.
- **흔한 함정**: 리뷰 기준 없이 모든 팀의 1회성 특화 컴포넌트를 다 받아주어 시스템이 수백 개 컴포넌트로 비대화(Bloat)되는 것.

### 29. Semantic Versioning (SemVer: MAJOR.MINOR.PATCH)
- **핵심 정의**: 소프트웨어와 디자인 시스템 라이브러리의 변경 영향도를 `주(MAJOR).부(MINOR).수(PATCH)` 3자리 숫자로 표현하는 버전 규칙입니다.
- **작동 원리/규칙**: 하위 호환이 깨지는 변경(Prop 삭제/이름 변경)은 **MAJOR**, 호환되는 기능 추가는 **MINOR**, 버그 수정은 **PATCH**를 올립니다.
- **실무 예시**: `Button`의 `type="primary"`를 `variant="primary"`로 바꾸고 기존 `type`을 제거했다면 반드시 `v3.0.0` (MAJOR)으로 배포.
- **흔한 함정**: Breaking Change를 `MINOR`나 `PATCH` 버전에 몰래 섞어 배포해, `npm update`를 실행한 모든 제품팀 빌드를 터뜨리는 것.

### 30. Breaking Change & Codemod
- **핵심 정의**: **Breaking Change**는 소비자의 기존 코드 수정을 강제하는 호환성 파괴 변경이며, **Codemod**는 이를 AST(추상 구문 트리) 기반으로 자동 치환해 주는 마이그레이션 스크립트입니다.
- **작동 원리/규칙**: Major 업그레이드 시 수백 개 파일의 Prop 이름을 개발자가 수동으로 바꾸게 하지 않고, `npx @company/ui-codemod v2-to-v3` 한 줄로 자동 변환합니다.
- **실무 예시**: `<Button oldProp="x">`를 `<Button newProp="x">`로 안전하게 일괄 변환하는 jscodeshift 스크립트 제공.
- **흔한 함정**: Codemod나 마이그레이션 가이드 없이 Major 버전을 내놓아 제품팀들이 영원히 `v1.x`에 머물며 업그레이드를 거부하는 것.

### 31. Deprecation Policy (폐기 정책)
- **핵심 정의**: 더 이상 권장하지 않는 컴포넌트나 토큰을 즉시 삭제하지 않고, 유예 기간과 대체 경로를 안내하며 점진적으로 퇴출하는 정책입니다.
- **작동 원리/규칙**: 최소 1~2개 버전 동안 Figma 이름에 `[DEPRECATED]` 표기 + 코드 콘솔 경고(`console.warn`)를 출력한 뒤 다음 Major에서 제거합니다.
- **실무 예시**: `LegacyDropdown` 사용 시 개발자 콘솔에 `"LegacyDropdown은 v4에서 제거됩니다. Select 컴포넌트를 사용하세요."` 경고 출력.
- **흔한 함정**: 사전 예고 없이 컴포넌트를 삭제해 제품팀의 디자인 파일과 빌드가 하루아침에 깨지는 것.

### 32. Adoption Rate (채택률)
- **핵심 정의**: 전체 프로덕션 UI 또는 Figma 화면 중 디자인 시스템의 공식 컴포넌트와 토큰이 실제로 사용되고 있는 비율입니다.
- **작동 원리/규칙**: Figma Library Analytics와 코드베이스 AST 스캐너(예: `react-scanner`)를 통해 컴포넌트별·팀별 채택률을 추적합니다.
- **실무 예시**: 핵심 결제·홈 화면의 시스템 채택률이 52%에서 84%로 상승함에 따라 UI QA 결함률 38% 감소.
- **흔한 함정**: 100% 채택률을 강요해 특수 목적의 데이터 시각화나 실험적 마케팅 랜딩까지 시스템에 억지로 끼워 맞추는 것.

### 33. Detachment Rate (이탈률)
- **핵심 정의**: Figma 라이브러리에서 삽입된 컴포넌트 인스턴스가 제품 디자이너에 의해 `Detach Instance` 처리된 비율입니다.
- **작동 원리/규칙**: 채택률만큼이나 중요한 역지표로, 특정 컴포넌트의 이탈률이 높다면 해당 컴포넌트의 유연성(Slot/Props)이나 문서화가 부족하다는 신호입니다.
- **실무 예시**: `Card` 컴포넌트의 주간 Detach가 40건 발생 → 원인 분석 결과 푸터 영역 커스터마이징 불가 → `footerSlot` 추가 후 3건으로 감소.
- **흔한 함정**: Detach 통계를 모니터링하지 않아 겉보기 삽입 수(Insertions)만 보고 시스템이 잘 쓰이고 있다고 착각하는 것.

### 34. Multi-brand / Multi-theme Architecture
- **핵심 정의**: 하나의 공통 컴포넌트 로직과 레이아웃 구조 위에 브랜드별 색상·폰트·곡률 토큰 세트(Theme)만 교체해 여러 서비스를 운영하는 아키텍처입니다.
- **작동 원리/규칙**: 컴포넌트 코드는 Semantic 토큰만 참조하고, 최상위 루트(`data-theme="brand-b"`)에서 CSS 변수 맵만 갈아끼웁니다.
- **실무 예시**: 모회사 이커머스(브랜드 A: 둥근 버튼, 파란색)와 B2B 물류(브랜드 B: 각진 버튼, 남색)가 단일 `@core/ui` 패키지 공유.
- **흔한 함정**: 브랜드마다 다른 레이아웃 요구사항이 생길 때마다 `if (brand === 'B')` 분기를 컴포넌트 내부에 하드코딩해 스파게티 코드가 되는 것.

### 35. Rule of Three (3의 법칙)
- **핵심 정의**: 새로운 UI 패턴이나 컴포넌트를 디자인 시스템에 편입할지 결정할 때, **최소 3개 이상의 서로 다른 제품이나 화면에서 반복적으로 필요한지** 확인하는 휴리스틱입니다.
- **작동 원리/규칙**: 1~2곳에서만 쓰이는 UI는 해당 제품팀의 로컬 컴포넌트로 두고, 3번째 수요가 발생할 때 추상화해 시스템으로 승격시킵니다.
- **실무 예시**: 3개 스쿼드에서 각자 유사한 '파일 업로더'를 만들기 시작할 때 Core Team이 이를 통합해 공식 `FileUploader`로 승격.
- **흔한 함정**: 단 한 번 쓰일 프로모션 배너를 디자인 시스템에 넣어 불필요한 유지보수 비용을 평생 떠안는 것.

### 36. Branching & Merging (Figma 브랜칭)
- **핵심 정의**: Git과 유사하게 디자인 시스템 마스터 파일의 복사본(Branch)을 만들어 안전하게 컴포넌트를 수정·리뷰한 뒤 메인(Main) 파일로 병합하는 기능입니다.
- **작동 원리/규칙**: 작업 중에는 라이브러리에 영향을 주지 않으며, Review & Merge 단계에서 변경된 노드 Diff를 시각적으로 비교해 충돌을 해결합니다.
- **실무 예시**: `feat/button-v2-tokens` 브랜치에서 2주간 토큰 리팩토링 및 QA 완료 후 Main으로 머지 및 Publish.
- **흔한 함정**: 여러 디자이너가 Main 라이브러리 파일에서 직접 동시 편집하다가 실수로 Publish해 전사 제품 파일이 깨지는 것.

---

## 5. 확장 토큰 · 모던 CSS · 컴포넌트 API · 거버넌스 심화 용어 (37~64)

### 37. OKLCH Color Space
- **핵심 정의**: 인간의 눈이 느끼는 명도(**L**ightness), 채도(**C**hroma), 색상각(**H**ue)을 지각적으로 균일(Perceptually Uniform)하게 표현하는 현대 CSS Color 4 색공간입니다.
- **작동 원리/규칙**: 기존 HSL과 달리 같은 `L=60%` 값을 유지한 채 Hue(파랑↔노랑↔초록)를 바꿔도 체감 밝기와 명도 대비가 일정하게 유지되며 Display-P3 광색역까지 지원합니다.
- **실무 예시**: `oklch(62% 0.21 255)`를 기반으로 Lightness 단계만 일정 간격으로 증감해 접근성이 보장된 12단계 브랜드 팔레트 생성.
- **흔한 함정**: 구형 브라우저·PDF 출력 폴백 없이 `oklch()`만 단독 선언하거나, sRGB 범위를 초과하는 극단적 Chroma를 써서 색상이 클리핑(Clipping)되는 것.

### 38. APCA (Accessible Perceptual Contrast Algorithm)
- **핵심 정의**: WCAG 2.x의 단순 휘도 비율(4.5:1) 한계를 보완하기 위해 WCAG 3.0 초안에서 제안된 지각 기반 명도 대비 알고리즘입니다.
- **작동 원리/규칙**: 텍스트 크기, 굵기(Font Weight), 그리고 **극성(Polarity: 밝은 배경 위 어두운 글자 vs 다크모드 어두운 배경 위 밝은 글자)**의 차이를 반영해 `-108 ~ +106` 사이의 `Lc` 점수를 산출합니다.
- **실무 예시**: 본문 16px 일반 텍스트는 최소 `Lc 75`, 큰 제목은 `Lc 45` 이상을 목표로 디자인 토큰 쌍을 검증.
- **흔한 함정**: 현재 법적 규제(EU EAA, ADA, KWCAG 2.2)는 여전히 **WCAG 2.x(4.5:1 / 3:1)** 기준이므로, 법적 감사용 테스트를 APCA만으로 대체하는 것.

### 39. Magic Number Contrast Scale (마법의 숫자 대비 척도)
- **핵심 정의**: USWDS와 Radix Colors 등에서 채택한 설계 기법으로, 0~1000(또는 1~12) 팔레트 단계 간의 **인덱스 차이만으로 WCAG 대비 통과 여부를 즉시 판별**하게 만든 팔레트 규격입니다.
- **작동 원리/규칙**: 두 토큰의 스텝 차이가 `400` 이상이면 최소 `3:1`(UI/큰 글씨), `500` 이상이면 최소 `4.5:1`(일반 텍스트), `700` 이상이면 `7:1`(AAA)을 보장하도록 각 스텝의 명도를 고정합니다.
- **실무 예시**: `gray-50` 배경 위에 `gray-600` 텍스트를 쓰면(`600 - 50 = 550 >= 500`) 별도 대비 계산기 없이도 AA 통과 확신.
- **흔한 함정**: 특정 브랜드 색상(예: 형광 노랑)만 예외적으로 스텝 명도 규칙을 깨고 수동 보정해 Magic Number 신뢰도를 무너뜨리는 것.

### 40. Density Mode (밀도 모드: Compact / Comfortable / Spacious)
- **핵심 정의**: 동일한 컴포넌트 구조를 유지한 채 여백(Padding), 간격(Gap), 컨트롤 높이(Control Height), 폰트 크기를 토큰 Mode로 일괄 조절하는 기법입니다.
- **작동 원리/규칙**: Figma Variables의 Number 컬렉션과 CSS `[data-density="compact"]`를 연결해 B2B 데이터 테이블(고밀도)과 모바일 터치 화면(저밀도)을 하나의 컴포넌트로 지원합니다.
- **실무 예시**: `button.height`를 Comfortable(`40px`)에서 Compact(`32px`)로 전환해 관리자 테이블 한 화면 표시 행 수 30% 증가.
- **흔한 함정**: Compact 모드에서 버튼 높이를 `20px`까지 줄여 WCAG `2.5.8`(24×24px 최소 타깃) 기준을 위반하는 것.

### 41. Cascade Layers (`@layer`)
- **핵심 정의**: CSS 스타일시트 선언 시 선택자 명시도(Specificity) 계산에 앞서 **계층(Layer) 자체의 우선순위**를 명시적으로 정의하는 모던 CSS 표준 기능입니다.
- **작동 원리/규칙**: `@layer reset, tokens, base, components, utilities;` 순서로 선언하면, 뒤쪽 레이어의 단일 클래스가 앞쪽 레이어의 복잡한 ID/속성 선택자를 깔끔하게 이깁니다.
- **실무 예시**: 외부 프로젝트의 레거시 CSS와 디자인 시스템 `.ds-btn`이 충돌할 때 `@layer` 분리로 `!important` 남용 근절.
- **흔한 함정**: `@layer` 바깥에 작성된(Unlayered) 일반 CSS는 **모든 `@layer` 스타일보다 항상 우선순위가 높다**는 규칙을 몰라 의도치 않게 컴포넌트 스타일이 덮여버리는 것.

### 42. Container Queries (`@container`)
- **핵심 정의**: 브라우저 전체 화면 크기(`@media`)가 아니라 **컴포넌트를 감싸는 부모 컨테이너의 실제 너비/높이**에 따라 내부 레이아웃을 스스로 바꾸는 CSS 표준입니다.
- **작동 원리/규칙**: 부모 요소에 `container-type: inline-size`를 지정하고 자식이 `@container (min-width: 400px)`로 반응하므로, 사이드바(좁음)와 메인 영역(넓음) 어디에 놓아도 카드가 깨지지 않습니다.
- **실무 예시**: 동일한 `<ProductCard>` 컴포넌트가 좁은 추천 위젯에서는 세로형으로, 넓은 장바구니 영역에서는 가로형으로 자동 변환.
- **흔한 함정**: `container-type: inline-size`가 적용된 부모는 자식의 크기에 따라 부모 너비가 결정되지 않도록 격리(Containment)되므로, `width: fit-content` 요소에 잘못 걸면 너비가 `0`으로 찌그러지는 현상.

### 43. CSS Logical Properties (`inline` / `block`)
- **핵심 정의**: 물리적 방향(`left`, `right`, `top`, `bottom`) 대신 글쓰기 방향과 흐름에 기반한 논리적 축(`inline-start`, `inline-end`, `block-start`, `block-end`)을 사용하는 CSS 속성군입니다.
- **작동 원리/규칙**: `padding-left` 대신 `padding-inline-start`를 사용하면 아랍어·히브리어(`dir="rtl"`) 전환 시 여백과 테두리 위치가 자동으로 좌우 반전됩니다.
- **실무 예시**: `margin-inline: auto; padding-block: var(--ds-space-3); border-inline-start: 3px solid var(--ds-border-brand);`.
- **흔한 함정**: `padding-inline`을 쓰면서 `border-radius: 4px 0 0 4px` 같은 물리적 모서리 속성을 남겨 RTL에서 모서리가 반대로 깎이는 것(`border-start-start-radius` 사용 필수).

### 44. `asChild` / Polymorphic Component Pattern
- **핵심 정의**: 디자인 시스템 컴포넌트의 시각적 스타일과 동작은 유지하면서, 실제 렌더링되는 HTML 태그(`<a>`, `<button>`, React Router `<Link>`)는 부모가 전달한 자식 요소로 대체하는 합성 패턴입니다.
- **작동 원리/규칙**: `<Button asChild><a href="/home">홈</a></Button>`처럼 사용하면 `Slot` 유틸리티가 `Button`의 `className`, `ref`, 이벤트 핸들러를 `<a>`에 병합해 불필요한 DOM 래퍼와 중첩 인터랙티브 요소를 막습니다.
- **실무 예시**: 버튼 모양을 가진 외부 이동 링크를 `<button><a href="...">`로 잘못 중첩하지 않고 시맨틱 `<a class="ds-btn">`으로 렌더링.
- **흔한 함정**: `asChild`를 받는 커스텀 자식 컴포넌트가 `ref`와 `...props`를 내부 DOM에 전달하지 않아 툴팁 위치 계산이나 클릭 핸들러가 먹통이 되는 것.

### 45. Compound Component Pattern (합성 컴포넌트 패턴)
- **핵심 정의**: 하나의 컴포넌트에 수십 개의 props를 나열하는 대신, `<Tabs>`, `<Tabs.List>`, `<Tabs.Trigger>`, `<Tabs.Content>`처럼 역할을 나눈 하위 컴포넌트들이 React Context로 상태를 공유하며 조립되는 패턴입니다.
- **작동 원리/규칙**: 소비자가 마크업 순서와 중간 데코레이션 요소를 자유롭게 배치할 수 있으면서도 상태·접근성 ID 연결은 부모 Context가 자동 관리합니다.
- **실무 예시**: `<Card><Card.Media /><Card.Header /><Card.Footer /></Card>` 구조에서 필요에 따라 `Media`를 빼거나 순서를 쉽게 변경.
- **흔한 함정**: Sub-component를 부모 `<Tabs>` 밖에서 단독 호출했을 때 Context가 `undefined`여도 명확한 개발자 에러 메시지를 던지지 않는 것.

### 46. Controlled vs Uncontrolled Component
- **핵심 정의**: **Controlled**는 부모 컴포넌트가 `value`와 `onChange`로 상태를 외부 제어하는 방식이고, **Uncontrolled**는 컴포넌트 자신이 내부 상태(`defaultValue`)를 스스로 관리하는 방식입니다.
- **작동 원리/규칙**: 우수한 디자인 시스템 컴포넌트(`useControllableState` 훅 활용)는 단순 폼에서는 `defaultValue`로 편하게 쓰고, 복잡한 검증이 필요할 땐 `value`+`onChange`로 제어할 수 있게 양쪽을 모두 지원합니다.
- **실무 예시**: `<Accordion defaultValue="item-1">` (자율 동작)과 `<Accordion value={tab} onValueChange={setTab}>` (외부 제어) 동시 지원.
- **흔한 함정**: 한 컴포넌트 인스턴스의 생명주기 중간에 `value`가 `undefined`에서 문자열로 바뀌며 React의 Uncontrolled→Controlled 전환 경고를 유발하는 것.

### 47. Zero-Runtime CSS (Vanilla Extract / Tailwind v4 / StyleX)
- **핵심 정의**: JavaScript가 브라우저에서 실행될 때 동적으로 `<style>` 태그를 계산해 삽입하는 런타임 CSS-in-JS와 달리, **빌드 타임에 순수 정적 CSS 파일만 추출**하는 아키텍처입니다.
- **작동 원리/규칙**: React Server Components(RSC) 환경에서 별도 `'use client'` 래퍼 없이 동작하며, 스타일 직렬화 비용을 없애 Core Web Vitals(INP, LCP)를 크게 개선합니다.
- **실무 예시**: Vanilla Extract(`.css.ts`)로 타입 안전한 디자인 토큰 Contract를 만들고 빌드 시 15KB 정적 CSS 번들만 출력.
- **흔한 함정**: Zero-Runtime 도구를 도입해 놓고 인라인 `style={{ color: dynamicProp }}`으로 수십 개 속성을 덮어써 CSS 변수 기반 최적화 이점을 잃는 것.

### 48. Storybook CSF 3.0 & Play Function
- **핵심 정의**: Storybook의 최신 **Component Story Format 3.0** 객체 문법과, 스토리 렌더링 직후 실제 사용자 클릭·키보드 입력·단언(Assertion)을 자동 실행하는 `play` 함수 테스트 기능입니다.
- **작동 원리/규칙**: UI 문서(Story)와 인터랙션 테스트(Interaction Test), 접근성 감사(`addon-a11y`), 시각 회귀 스냅샷(Chromatic)이 하나의 파일로 통합됩니다.
- **실무 예시**: `Modal` 스토리의 `play` 함수에서 열기 버튼 클릭 → `Esc` 키 입력 → 트리거 버튼으로 포커스 복귀까지 자동 검증.
- **흔한 함정**: Storybook을 단순 디자이너 구경용 카탈로그로만 쓰고, CI 파이프라인에서 `test-storybook` 실행을 연동하지 않는 것.

### 49. Tokens Studio for Figma
- **핵심 정의**: Figma의 기본 Variables 기능을 확장해 DTCG JSON 호환, Git(GitHub/GitLab) 양방향 직접 동기화, 수학적 스케일 수식(`{space.base} * 2`), 복합 토큰(Typography/Shadow) 관리를 지원하는 대표적인 서드파티 플러그인입니다.
- **작동 원리/규칙**: Figma 캔버스와 Git 레포지토리의 `tokens.json`을 직접 PR로 연결하므로 Style Dictionary v4 파이프라인의 표준 입구 역할을 합니다.
- **실무 예시**: 디자이너가 Tokens Studio에서 `brand.primary`를 변경하고 `Push to GitHub` 클릭 → 자동으로 Style Dictionary 빌드 PR 생성.
- **흔한 함정**: Figma 네이티브 Variables와 Tokens Studio 동기화 방향(누가 SSoT인가)을 정하지 않고 양쪽을 임의로 수정해 충돌이 발생하는 것.

### 50. Figma Variables REST API
- **핵심 정의**: Figma Enterprise(및 연동 환경)에서 Figma 파일 내부의 Variable 컬렉션, Mode, 값, Alias 구조를 외부 서버가 REST API로 읽고 쓸 수 있게 제공하는 공식 API입니다.
- **작동 원리/규칙**: GitHub Actions 스케줄러나 Webhook이 Figma Variables 상태를 JSON으로 덤프(Pull)하거나, 코드에서 확정된 토큰을 Figma로 역주입(Push)할 때 사용합니다.
- **실무 예시**: 매주 밤 Git의 `tokens.json`과 Figma Variables API 응답을 비교해 불일치 발생 시 Slack 알림 발송.
- **흔한 함정**: Variables REST API의 Write 권한이 Enterprise 플랜에만 제공됨을 확인하지 않고 Organization 플랜에서 자동 Push 파이프라인을 설계하는 것.

### 51. Optical Grid & Keylines (아이콘 광학 정렬)
- **핵심 정의**: 동일한 `24×24px` 캔버스 안에서 원, 정사각형, 삼각형, 가로/세로 직사각형 아이콘이 인간의 눈에 **같은 시각적 크기와 무게**로 보이도록 안내하는 기하학적 가이드라인입니다.
- **작동 원리/규칙**: 정사각형(`18px`)보다 원형(`20px`)의 지름을 키우고, 재생(▶) 삼각형 버튼은 기하학적 중심보다 살짝 오른쪽으로 옮겨(Optical Centering) 시각적 균형을 맞춥니다.
- **실무 예시**: 상단 헤더에 홈(집 모양)과 설정(톱니바퀴 원형) 아이콘을 나란히 배치했을 때 크기가 들쭉날쭉해 보이지 않게 Keyline 준수.
- **흔한 함정**: SVG 아이콘을 수학적 중앙(`align-items: center`)으로만 맞추고 광학 중심(특히 삼각형 Play 아이콘)을 무시해 한쪽으로 쏠려 보이는 것.

### 52. Text Truncation vs Wrapping Strategy
- **핵심 정의**: 텍스트가 컴포넌트 너비를 초과할 때 말줄임표(`...`)로 자를지(Truncation), 다음 줄로 내릴지(Wrapping) 결정하는 다국어·반응형 UI 규칙입니다.
- **작동 원리/규칙**: 사용자의 의사결정에 필수적인 문구(버튼 라벨, 에러 메시지, 가격, 제목)는 **Wrapping**, 테이블 셀 ID나 브레드크럼 중간 경로 등 제한된 슬롯은 **Truncation + 툴팁/확장**을 적용합니다.
- **실무 예시**: 카드 제목은 `max-lines: 2`까지 줄바꿈을 허용한 뒤 초과 시에만 말줄임 처리해 의미 전달력 확보.
- **흔한 함정**: 버튼 라벨에 `white-space: nowrap; overflow: hidden; text-overflow: ellipsis;`를 걸어 독일어 번역 시 `"주문 확..."`으로 잘리는 치명적 UI 결함.

### 53. Snowflakes & Local Overrides (로컬 특화 UI)
- **핵심 정의**: 전사 공통 디자인 시스템에 편입하기에는 너무 특수하거나 1회성(마케팅 이벤트, 특정 도메인 차트)이어서, 개별 제품 코드베이스 내부에만 머무는 커스텀 UI 컴포넌트입니다.
- **작동 원리/규칙**: Rule of Three(3곳 이상 재사용)를 통과하기 전까지는 Snowflake로 유지하되, 내부 색상·간격·폰트만큼은 반드시 시스템의 **Semantic Design Token**을 소비해야 테마·접근성 일관성이 유지됩니다.
- **실무 예시**: 연말 결산 특별 프로모션 배지를 Core 시스템에 넣지 않고 마케팅 앱 로컬 컴포넌트로 구현하되 `--ds-color-bg-brand` 토큰만 참조.
- **흔한 함정**: Snowflake가 생길 때마다 시스템 실패로 간주하고 억지로 Core 라이브러리에 편입해 시스템을 비대화시키는 것.

### 54. Domain / Recipe Layer (2계층 도메인 라이브러리)
- **핵심 정의**: Core 디자인 시스템(`Button`, `Card`, `Input`) 위에서 특정 사업부/도메인(예: 결제, 의료 차트, 물류 지도)에 특화된 조합 패턴을 공유하는 중간 계층 라이브러리입니다.
- **작동 원리/규칙**: Core Team의 병목을 없애면서(Federated 확장) 도메인 스쿼드 간 중복 개발을 방지하는 Hybrid 거버넌스의 핵심 완충 지대입니다.
- **실무 예시**: `@company/ui`(Core)의 `Input`과 `Select`를 조합해 `@company/fintech-recipes`에서 `<CurrencyAmountInput>` 제공.
- **흔한 함정**: Recipe 라이브러리가 Core의 토큰을 무시하고 독자적인 CSS 변수와 디자인 스타일을 만들어 브랜드 일관성이 분열되는 것.

### 55. Design Debt (디자인 부채)
- **핵심 정의**: 일정 압박이나 거버넌스 부재로 인해 시스템 컴포넌트를 Detach하거나, 구버전 토큰을 방치하거나, 유사한 커스텀 컴포넌트를 중복 생성하면서 누적되는 미래 유지보수 비용입니다.
- **작동 원리/규칙**: 기술 부채(Tech Debt)와 마찬가지로 이자가 붙어, 추후 다크모드·접근성·리브랜딩을 시도할 때 부채가 쌓인 화면만 수작업으로 전부 고쳐야 하는 병목이 됩니다.
- **실무 예시**: 3년 전 `Detach`된 결제 모달 12개가 브랜드 컬러 개편 때마다 누락되어 매번 핫픽스 발생.
- **흔한 함정**: 신규 기능 속도만 쫓고 매 분기 15~20%의 부채 상환(Refactoring/Migration) 스프린트 비중을 할당하지 않는 것.

### 56. AST Code Scanner (`react-scanner`)
- **핵심 정의**: 정규표현식 검색의 오탐을 피하기 위해 소스 코드를 **AST(추상 구문 트리)**로 파싱하여 디자인 시스템 컴포넌트의 실제 import 횟수, prop 사용 빈도, deprecated 컴포넌트 잔존량을 정밀 집계하는 정적 분석 도구입니다.
- **작동 원리/규칙**: 전사 레포지토리를 주기적으로 스캔해 팀별·컴포넌트별 **Adoption Rate** 대시보드를 생성하고, 어떤 Prop 조합이 가장 많이/적게 쓰이는지 데이터로 파악합니다.
- **실무 예시**: 스캔 결과 `<Modal size="xl">`이 전체 모달 중 0.2%만 쓰이고 `<Button>`에 `className` 오버라이드가 40%임을 발견해 API 개선.
- **흔한 함정**: 코드베이스 스캔 없이 Figma 삽입 통계만 보고 시스템 채택률이 90%라고 경영진에 보고하는 것.

### 57. Custom ESLint Governance Rules
- **핵심 정의**: 디자인 시스템 팀이 자체 ESLint 플러그인을 제작해 제품 개발자의 IDE와 PR CI 단계에서 **하드코딩된 색상, 금지된 HTML 태그, 폐기 예정 Prop 사용을 실시간 경고/차단**하는 자동화 거버넌스입니다.
- **작동 원리/규칙**: 코드 리뷰어가 매번 댓글로 "여기 `#2563EB` 대신 토큰 써주세요"라고 달아야 하는 감정적·시간적 소모를 자동화합니다.
- **실무 예시**: `eslint-plugin-company-ds`가 `color: "#ff0000"` 입력 시 빨간 밑줄과 함께 `var(--ds-color-text-danger)`로 자동 수정(`--fix`) 제안.
- **흔한 함정**: 기존 레거시 코드 수천 줄에 한꺼번에 `error` 레벨을 켜서 빌드를 마비시키는 것(기존 코드는 `warn` 또는 변경 라인만 검사하는 lint-staged 적용).

### 58. RFC (Request for Comments) Process
- **핵심 정의**: 디자인 시스템에 새로운 컴포넌트, 토큰 구조 변경, Breaking Change를 도입하기 전 이해관계자들에게 설계 의도와 대안을 공개 문서로 공유해 합의를 도출하는 표준 제안 절차입니다.
- **작동 원리/규칙**: "누가, 왜 필요한지, 대안은 무엇인지, 접근성과 마이그레이션 비용은 어떠한지"를 비동기 문서로 리뷰함으로써 회의 시간을 줄이고 의사결정 이력을 남깁니다.
- **실무 예시**: `RFC-042: Combobox 다중 선택 태그 칩 API 제안` 문서를 5일간 전사 개발자·디자이너 채널에 회람 후 승인.
- **흔한 함정**: 사소한 오타 수정이나 패치 버그 수정에까지 무거운 RFC 승인을 강제해 기여 의욕을 꺾는 것.

### 59. Office Hours & Design System Guild
- **핵심 정의**: **Office Hours**는 시스템 Core Team이 매주 정기적으로 열어 제품팀의 질문·기여 상담을 실시간으로 받는 창구이고, **Guild**는 각 제품팀 대표자들이 모여 시스템 방향성을 논의하는 수평적 협의체입니다.
- **작동 원리/규칙**: Hybrid 거버넌스에서 Core Team이 제품 현장과 단절되어 "상아탑 시스템"을 만드는 것을 방지합니다.
- **실무 예시**: 매주 수요일 오후 2시 30분간의 Office Hours에서 결제팀의 신규 필터 UI를 기존 `Popover + Checkbox` 조합으로 해결하도록 컨설팅.
- **흔한 함정**: 질문 창구 없이 티켓 시스템(Jira)으로만 거절 통보를 보내 제품팀이 시스템 팀을 "규제 경찰"로 인식하고 우회하게 만드는 것.

### 60. Sub-theming (부분 테마 중첩)
- **핵심 정의**: 페이지 전체가 라이트 모드이더라도 특정 섹션(예: 어두운 마케팅 배너, 사이드바, 코드 블록) 내부에만 독립적으로 다크 테마나 다른 브랜드 테마를 중첩(Nesting) 적용하는 기법입니다.
- **작동 원리/규칙**: CSS Custom Properties의 캐스케이드 특성을 이용해 하위 컨테이너에 `<section data-theme="dark">`만 붙이면, 그 안의 모든 `<Button>`과 `<Card>`가 자동으로 다크 토큰을 상속받습니다.
- **실무 예시**: 라이트 모드 대시보드 좌측에 항상 어두운 네이비 사이드바(`data-theme="dark-brand"`)를 배치하면서 내부 컴포넌트 재작성 불필요.
- **흔한 함정**: 테마 변수를 `html` 루트에만 정의하고 컴포넌트 CSS에서 `:root` 참조를 가정해 하위 컨테이너 `data-theme` 오버라이드가 먹히지 않는 것.

### 61. Fluid Typography (`clamp()` + `rem`)
- **핵심 정의**: 미디어 쿼리 중단점(Breakpoint)마다 폰트 크기를 계단식으로 바꾸는 대신, CSS `clamp(min, preferred, max)` 함수를 사용해 화면 너비에 따라 글자 크기가 매끄럽게 연속 확장되도록 하는 타이포그래피 토큰 기법입니다.
- **작동 원리/규칙**: 선호값(`preferred`)에 반드시 **`vw`와 `rem`을 혼합(`2vw + 1rem`)**해야 사용자가 브라우저 기본 글꼴 크기를 200%로 키웠을 때(`WCAG 1.4.4`) 글자가 정상적으로 함께 커집니다.
- **실무 예시**: `--ds-font-display: clamp(1.75rem, 2.5vw + 1rem, 3rem);`.
- **흔한 함정**: `font-size: clamp(24px, 4vw, 48px)`처럼 `rem` 없이 `vw`와 `px`만 써서 브라우저 줌/글꼴 확대 접근성을 깨뜨리는 것.

### 62. Surface Elevation (Dark Mode Luminance Stepping)
- **핵심 정의**: 다크모드 환경에서 그림자(Drop Shadow)가 잘 보이지 않는 물리적 한계를 극복하기 위해, Z축 높이가 올라갈수록 표면 배경색의 명도(Luminance)를 한 단계씩 밝게 올리는 엘리베이션 규칙입니다.
- **작동 원리/규칙**: 기저 캔버스(Level 0)가 가장 어둡고, 카드(Level 1), 드롭다운/모달(Level 2~3)로 올라갈수록 미세하게 밝은 회색/슬레이트 톤 + `1px` 테두리를 부여합니다.
- **실무 예시**: 라이트 모드 `shadow.lg` → 다크 모드 `bg.surface.elevated` (`#1E293B`) + `border.subtle` (`rgba(255,255,255,0.1)`).
- **흔한 함정**: 다크모드에서도 검은색 `box-shadow`만 남겨두어 모달과 배경 카드의 경계가 구분되지 않는 것.

### 63. `prefers-reduced-motion` Token Override
- **핵심 정의**: 사용자의 OS 접근성 설정("동작 줄이기")을 감지하는 CSS 미디어 쿼리를 디자인 토큰 레벨에 통합해, 시스템 전체의 애니메이션 지속시간과 이동 거리를 자동으로 축소·비활성화하는 설계입니다.
- **작동 원리/규칙**: 개별 컴포넌트마다 `@media (prefers-reduced-motion)`을 중복 작성하지 않고, 루트 모션 토큰(`--ds-motion-duration-*`) 자체를 `0ms`로 오버라이드합니다.
- **실무 예시**: 슬라이드/줌 모달 애니메이션이 OS 설정 연동 시 0ms 즉시 전환 또는 미세한 불투명도 페이드로 대체됨.
- **흔한 함정**: 모션 토큰을 0ms로 끄려다가 CSS `transitionend` 자바스크립트 이벤트에 의존하던 모달 닫기 로직이 영원히 실행되지 않는 버그.

### 64. Design-to-Code Translation Loss (디자인-코드 번역 손실)
- **핵심 정의**: 디자이너의 Figma 시안(토큰, 간격, 반응형 의도, 상태 명세)이 개발자의 코드로 옮겨지는 과정에서 정보 누락이나 수동 해석 오류로 인해 원래 의도와 다른 UI가 구현되는 현상입니다.
- **작동 원리/규칙**: W3C DTCG 토큰 파이프라인(SSoT), Figma Auto Layout ↔ Flexbox 정렬, Code Connect, Figma MCP Server, Visual Regression Testing의 결합으로 번역 손실을 0에 수렴시킵니다.
- **실무 예시**: 디자이너는 시맨틱 토큰을 썼으나 개발자가 Dev Mode의 Hex 스포이드 값만 보고 하드코딩하여 다크모드에서 깨짐.
- **흔한 함정**: 번역 손실을 줄이겠다고 매주 수동으로 50페이지짜리 PDF 핸드오프 문서를 작성하며 유지보수 불능 상태에 빠지는 것.
## 6. 확장 멀티플랫폼 토큰 · 모던 CSS · Headless · 거버넌스 심화 용어 (65~96)

### 65. W3C DTCG Resolver Module (컨텍스트별 토큰 해석 명세)
- **핵심 정의**: W3C Design Tokens Format 위에 다중 브랜드(Brand), 테마(Light/Dark/High-Contrast), 밀도(Density) 등의 컨텍스트 조건에 따라 여러 토큰 파일(Sets & Modifiers)을 어떤 순서로 병합·해석할지 정의하는 표준 명세입니다.
- **작동 원리/규칙**: `sets`, `modifiers`, `resolutionOrder` 구조를 선언해 빌드 엔진이 조건 조합별 최종 토큰 그래프를 결정론적으로 산출하게 합니다.
- **실무 예시**: `brand=fintech`와 `theme=dark` 모디파이어를 순서대로 적용해 핀테크 다크모드 전용 CSS/Swift/Compose 파일 자동 생성.
- **흔한 함정**: 브랜드×테마 조합마다 별도의 하드코딩 빌드 스크립트를 복제해 규칙 변경 시 일부 조합이 누락되는 것.

### 66. Display-P3 & Wide Gamut Color Fallback (광색역 색상과 폴백)
- **핵심 정의**: 기존 sRGB 색공간보다 약 25~50% 더 선명한 색을 표현할 수 있는 최신 디스플레이용 광색역(`oklch`, `color(display-p3 ...)`) 토큰을 제공하면서, 구형 모니터/브라우저를 위한 안전한 sRGB 대체값을 함께 제공하는 전략입니다.
- **작동 원리/규칙**: CSS `@supports (color: oklch(0 0 0))` 또는 PostCSS 변환기를 이용해 구형 브라우저에서는 가장 가까운 sRGB 근사값으로 우아하게 저하(Graceful Degradation)시킵니다.
- **실무 예시**: 기본 `background: #0066FF;` 선언 후 `@supports` 블록 내부에서 `background: oklch(0.56 0.25 262);`로 덮어쓰기.
- **흔한 함정**: 폴백 없이 최신 P3 문법만 출력해 구형 사내 PC 브라우저에서 버튼 배경이 투명하게 렌더링되는 장애.

### 67. Algorithmic Color Scale (알고리즘 기반 색상 단계 생성)
- **핵심 정의**: 디자이너의 주관적 감각이 아니라 OKLCH·HSLuv 같은 지각 균일 색공간의 수학적 명도(Lightness)·채도(Chroma)·색상(Hue) 곡선을 이용해 50~950 단계 색상 팔레트를 자동 생성하는 방식입니다.
- **작동 원리/규칙**: 모든 색상의 동일 스텝(예: `500`)이 동일한 체감 밝기와 예측 가능한 명도 대비(Magic Number)를 갖도록 제어합니다.
- **실무 예시**: Brand Primary Hue만 바꾸어도 WCAG AA 대비 규칙을 100% 만족하는 11단계 화이트라벨 팔레트를 1초 만에 생성.
- **흔한 함정**: 일반 HSL 색공간에서 Lightness만 등분해 Yellow 500과 Blue 500의 실제 상대 휘도가 4배 이상 차이나는 현상.

### 68. Style Dictionary Transform & Format (커스텀 변환기 및 포맷터)
- **핵심 정의**: Style Dictionary 빌드 파이프라인에서 개별 토큰의 이름·값을 플랫폼 문법에 맞게 가공하는 **Transform**(예: `px → rem`, `oklch → Swift UIColor`)과, 변환된 토큰 집합을 특정 파일 구조로 직렬화하는 **Format**(예: CSS variables, Kotlin Compose Object)입니다.
- **작동 원리/규칙**: DTCG `$type`을 기준으로 적합한 Transform Group을 매칭하고, `preprocessors` 단계에서 `$extensions` 등 커스텀 메타데이터를 해석합니다.
- **실무 예시**: `type === 'dimension'`인 토큰을 웹에서는 `value / 16 + 'rem'`으로, Android에서는 `value + '.dp'`로 변환하는 커스텀 Transform 작성.
- **흔한 함정**: 모든 토큰을 문자열(String)로 취급하는 기본 포맷터에 의존해 모바일 네이티브 타입 안전성(Type Safety)을 잃는 것.

### 69. Tokens Studio vs Native Figma Variables
- **핵심 정의**: Figma의 내장 변수 시스템(**Native Variables**)과 서드파티 플러그인 생태계 표준(**Tokens Studio**) 간의 기능·거버넌스 보완 관계입니다.
- **작동 원리/규칙**: Native Variables는 캔버스 실시간 모드 전환과 Figma REST API 통합에 강하고, Tokens Studio는 타이포그래피·그림자 복합 토큰, 수학적 수식(`{spacing.base} * 2`), Git 직접 푸시, 요금제별 Mode 수 제한 우회에 강점이 있습니다.
- **실무 예시**: Git SSoT에서 Tokens Studio/DTCG JSON으로 복합 토큰을 관리하고, Figma 내에서는 Native Variables로 동기화해 디자이너가 캔버스에서 사용.
- **흔한 함정**: 두 도구를 명확한 SSoT 단방향 규칙 없이 동시에 수동 편집해 토큰 값이 서로 덮어써지는 충돌.

### 70. CSS Anchor Positioning (`position-anchor`, `anchor()`)
- **핵심 정의**: 별도의 JavaScript 위치 계산 라이브러리(Popper.js, Floating UI) 없이 순수 CSS만으로 툴팁·팝오버·드롭다운 메뉴를 기준 버튼(Anchor)에 부착하고, 화면 경계에 부딪히면 자동으로 반대편으로 뒤집히게 하는 최신 CSS 표준 API입니다.
- **작동 원리/규칙**: 기준 요소에 `anchor-name: --my-btn`을 주고, 뜰 요소에 `position-anchor: --my-btn`과 `position-try-fallbacks: flip-block`을 선언합니다.
- **실무 예시**: HTML Popover API(`popover="auto"`)와 Anchor Positioning을 결합해 JS 0바이트로 완벽한 위치 추종 툴팁 구현.
- **흔한 함정**: 구형 브라우저 지원 매트릭스 확인 없이 프로덕션에 단독 적용해 폴리필이나 `@supports` 폴백을 누락하는 것.

### 71. CSS `@scope` (스코프 스타일 격리)
- **핵심 정의**: CSS 선택자의 영향 범위를 특정 DOM 루트(`.ds-card`)부터 하위 경계(`.ds-card-slot` 이전)까지 정밀하게 가두는 네이티브 CSS 아키텍처 기능입니다.
- **작동 원리/규칙**: `@scope (.card) to (.card-content)` 구문을 쓰면 카드 스타일이 Slot 내부에 끼워진 자식 컴포넌트의 스타일을 실수로 오염시키는 "도넛 스코프(Donut Scope)" 문제를 해결합니다.
- **실무 예시**: 레거시 페이지 내부에 신형 디자인 시스템 위젯을 부분 삽입할 때 기존 전역 CSS와 충돌 없이 스타일 경계를 격리.
- **흔한 함정**: 명시도(Specificity) 관리 없이 깊은 후손 선택자(`.card div p`)를 남발해 Slot 내부 콘텐츠까지 깨뜨리는 것.

### 72. Shadow DOM & `::part()` (웹 컴포넌트 스타일 캡슐화)
- **핵심 정의**: Web Components 표준에서 컴포넌트 내부의 HTML/CSS를 외부 페이지 스타일로부터 완벽히 격리하는 **Shadow DOM** 경계와, 외부에서 지정된 내부 요소만 안전하게 스타일링할 수 있게 열어주는 **`::part()`** 가상 요소 선택자입니다.
- **작동 원리/규칙**: Shadow DOM 내부는 외부 전역 CSS가 뚫고 들어가지 못하지만 CSS Custom Properties(`--ds-*`)는 관통하며, `part="label"`이 지정된 요소는 외부에서 `ds-input::part(label) { ... }`로 커스터마이징 가능합니다.
- **실무 예시**: React와 Vue가 혼재된 전사 환경에서 Lit 기반 `<ds-button>`을 배포하고 테마는 CSS 변수로 주입.
- **흔한 함정**: 폼 요소(`<input>`)를 Shadow DOM 안에 가두고 `ElementInternals`를 구현하지 않아 바깥 `<form>` 제출이나 `<label for>` 연결이 끊어지는 것.

### 73. `useControllableState` & `mergeProps` (제어/비제어 상태 및 프롭 병합)
- **핵심 정의**: 디자인 시스템 컴포넌트가 부모의 상태 제어(**Controlled**: `value` + `onChange`)와 자체 내부 상태(**Uncontrolled**: `defaultValue`)를 동시에 지원하게 하는 훅(`useControllableState`)과, `asChild` 슬롯 병합 시 `className`·`style`·이벤트 핸들러를 손실 없이 합치는 유틸리티(`mergeProps`)입니다.
- **작동 원리/규칙**: `prop !== undefined` 여부로 제어 모드를 판별하고, 이벤트 핸들러는 `composeEventHandlers`로 양쪽 콜백을 순차 실행합니다.
- **실무 예시**: `<Tooltip.Trigger asChild><Button onClick={trackClick}>도움말</Button></Tooltip.Trigger>`에서 툴팁 열기 핸들러와 `trackClick`이 모두 실행되도록 병합.
- **흔한 함정**: `...props` 스프레드로 단순 덮어쓰기를 구현해 부모가 넘긴 `onClick`이나 `className`이 내부 핸들러를 지워버리는 버그.

### 74. Discriminated Union Props (판별 유니온 기반 타입 안전 API)
- **핵심 정의**: TypeScript의 판별 유니온 타입을 이용해, 특정 모드나 Variant에서만 유효한 Prop 조합만 허용하고 논리적으로 모순되는 Prop 조합을 **컴파일 타임에 에러로 차단**하는 컴포넌트 API 설계 기법입니다.
- **작동 원리/규칙**: 예컨대 `Button`에서 `as="a"`(링크)일 때는 `href`를 필수로 요구하고 `disabled`를 금지하며, `as="button"`일 때는 `type`과 `disabled`를 허용합니다.
- **실무 예시**: `<IconButton aria-label="..." />` vs `<Button icon={...}>텍스트</Button>` — `iconOnly: true`일 때 TypeScript가 `aria-label` 미전달 시 빌드 에러 발생.
- **흔한 함정**: 모든 속성을 선택적(`?`)으로 열어두어 `<Button loading disabled href="/pay" />` 같은 기형적 조합을 런타임까지 방치하는 것.

### 75. CSS `light-dark()` Function (CSS 네이티브 다크모드 함수)
- **핵심 정의**: `color-scheme: light dark` 선언과 함께 `color: light-dark(#0F172A, #F8FAFC)`처럼 단 한 줄로 라이트/다크모드 값을 동시에 매핑하는 모던 CSS 표준 함수입니다.
- **작동 원리/규칙**: 시스템 설정(`prefers-color-scheme`)이나 특정 컨테이너의 `color-scheme: dark` 선언에 즉각 반응하여 별도의 `@media` 중복 블록을 대폭 줄여줍니다.
- **실무 예시**: Semantic 토큰 레이어에서 `--ds-text-primary: light-dark(var(--slate-900), var(--slate-50));`로 간결하게 다크모드 정의.
- **흔한 함정**: `color-scheme` CSS 속성을 `:root`나 컨테이너에 선언하지 않고 `light-dark()`만 호출해 항상 light 값만 나오는 실수.

### 76. `size-limit` & Bundle Budget (번들 크기 예산 제어)
- **핵심 정의**: CI 파이프라인에서 각 컴포넌트 서브패스나 전체 라이브러리의 **압축(gzip/brotli) 후 실제 번들 크기와 파싱 시간**이 사전 설정한 상한선(Budget)을 초과하면 PR 머지를 차단하는 자동화 도구입니다.
- **작동 원리/규칙**: `import { Button } from '@ds/react'` 단일 임포트의 번들 결과를 실제 esbuild/webpack으로 측정해 Tree-shaking이 정상 작동하는지 검증합니다.
- **실무 예시**: `.size-limit.json`에 `Button <= 4.5 kB` 예산을 걸어두어 누군가 무거운 날짜 라이브러리나 전체 아이콘 세트를 잘못 임포트하는 순간 즉시 차단.
- **흔한 함정**: 개발 빌드 크기만 보고 안심하거나, `barrel export`로 인해 소비자 앱에 사용하지 않는 50개 컴포넌트가 함께 번들링되는 것을 방치하는 것.

### 77. Changesets & Monorepo Release Pipeline
- **핵심 정의**: 모노레포 환경에서 PR 작성자가 자신이 수정한 패키지(`@ds/react`, `@ds/tokens`)와 SemVer 변경 등급(`patch`/`minor`/`major`), 변경 요약을 마크다운 파일로 기록하면, CI가 이를 취합해 자동으로 버전을 올리고 CHANGELOG를 생성해 npm에 배포하는 워크플로우입니다.
- **작동 원리/규칙**: 의존성 그래프(`@ds/tokens`가 Major 업데이트되면 이를 의존하는 `@ds/react` 버전도 연쇄 계산)를 자동으로 풀어냅니다.
- **실무 예시**: PR 머지 시 Changesets GitHub Action이 `"Version Packages"` PR을 자동 오픈하고, 관리자가 이를 승인하면 npm 배포와 Git 태그가 원클릭 완료됨.
- **흔한 함정**: 수동으로 `package.json` 버전을 수정하다가 모노레포 내부 워크스페이스 패키지 간 버전 불일치와 릴리즈 노트 누락을 일으키는 것.

### 78. Subpath Exports (`package.json` `"exports"` 맵)
- **핵심 정의**: 라이브러리의 공개 진입점(Public API)과 내부 비공개 구현 경로를 `package.json`의 `"exports"` 필드로 엄격히 통제하는 Node.js/번들러 표준 계약입니다.
- **작동 원리/규칙**: `"exports"`에 명시되지 않은 내부 파일(`@ds/react/src/internal/utils`)에 소비자가 임의로 Deep Import하는 것을 차단하고, CSS 파일(`./styles.css`)이나 개별 컴포넌트(`./button`) 엔트리를 명확히 노출합니다.
- **실무 예시**: `"./styles.css": "./dist/styles.css"`를 명시해 소비자가 패키지 내부 폴더 구조를 몰라도 안전하게 스타일을 임포트.
- **흔한 함정**: `"exports"` 맵을 정의하면서 `"types"` 조건을 `"import"`/`"default"`보다 뒤에 두어 TypeScript가 타입 정의 파일을 찾지 못하는 오류.

### 79. Chromatic & Visual Snapshot Flakiness (시각적 회귀 테스트 노이즈 통제)
- **핵심 정의**: Storybook 기반 시각적 회귀 테스트(VRT)에서 실제 UI 버그가 아닌 **웹폰트 로딩 지연, CSS 애니메이션 중간 프레임, 안티앨리어싱/날짜 차이**로 인해 가짜 실패(Flaky Diff)가 발생하는 현상을 통제하는 엔지니어링 기법입니다.
- **작동 원리/규칙**: 테스트 환경에서 `prefers-reduced-motion` 또는 애니메이션 일시정지 CSS 주입, `document.fonts.ready` 대기, 고정된 Mock 날짜(`MockDate`), 동적 아바타 이미지 고정 시드 사용이 필수입니다.
- **실무 예시**: `DatePicker` 스토리에서 기준일을 오늘(`new Date()`)로 두지 않고 `2026-06-15`로 고정해 자정이 지날 때마다 스냅샷이 깨지는 현상 방지.
- **흔한 함정**: False Positive가 너무 자주 떠서 개발자들이 VRT Diff 결과를 보지도 않고 습관적으로 `[Accept All]`을 눌러버리는(Alert Fatigue) 상태.

### 80. `vitest-axe` & Automated A11y Contract Testing
- **핵심 정의**: 단위/통합 테스트 환경(Vitest + React Testing Library)에서 렌더링된 컴포넌트 DOM을 `axe-core` 엔진으로 검사해, 접근성 위반(라벨 누락, 잘못된 ARIA 속성, 중복 ID)이 발견되면 테스트를 즉시 실패시키는 회귀 방지 게이트입니다.
- **작동 원리/규칙**: `const { container } = render(<Dialog open />); expect(await axe(container)).toHaveNoViolations();` 단언을 모든 컴포넌트 테스트 스위트에 표준 포함합니다.
- **실무 예시**: `IconButton` 스토리에서 `aria-label`을 실수로 빼먹고 PR을 올리자 `vitest-axe`가 `button-name` 위반으로 1초 만에 차단.
- **흔한 함정**: `vitest-axe`가 통과했으니 접근성이 100% 완벽하다고 착각하는 것(실제 jsdom 환경에서는 CSS 명도 대비나 키보드 포커스 트랩 동작을 완벽히 검증할 수 없으므로 Playwright 실제 브라우저 테스트 병행 필수).

### 81. Figma `documentUrlSubstitutions` (Code Connect 환경 치환)
- **핵심 정의**: Figma Code Connect 설정(`figma.config.json`)에서 로컬/PR 스테이징 브랜치용 Figma 파일 URL과 운영 메인 라이브러리 파일 URL을 치환해 연결할 수 있게 해주는 매핑 설정입니다.
- **작동 원리/규칙**: 프로덕션 파일을 건드리지 않고 Branch/Staging Figma 파일에서 새 `.figma.tsx` 스니펫을 검증한 뒤 메인 URL로 안전하게 승격할 수 있습니다.
- **실무 예시**: PR 테스트 시 메인 라이브러리 키를 임시 복제본 키로 치환해 Code Connect 파싱 오류 사전 검증.
- **흔한 함정**: 특정 디자이너의 개인 Draft 파일 URL을 `.figma.tsx`에 하드코딩해 다른 팀원이 Dev Mode에서 연결을 보지 못하는 것.

### 82. Figma Library Analytics API (디자인 컴포넌트 채택/이탈 분석)
- **핵심 정의**: Figma 조직/엔터프라이즈 환경에서 각 디자인 시스템 컴포넌트·스타일·변수가 팀별 디자인 파일에 얼마나 삽입(Insert), 업데이트(Update), 분리(Detach)되었는지 REST API로 수집하는 분석 기능입니다.
- **작동 원리/규칙**: 컴포넌트별 **이탈률(Detachment Rate)**과 버전 업그레이드 지연 시간을 시계열 대시보드로 추적해 개선 우선순위를 결정합니다.
- **실무 예시**: `DataTable` 컴포넌트의 Detach율이 28%로 급등한 것을 발견하고 디자이너 인터뷰 결과 커스텀 셀 슬롯 부재를 확인해 Slot 패턴으로 v2 개편.
- **흔한 함정**: 총 삽입 횟수(Insertions)만 자랑하고 정작 삽입 후 5분 만에 Detach 되어 버리는 높은 이탈률을 무시하는 것.

### 83. Accessibility Annotation Kit (디자인 단계 접근성 주석 키트)
- **핵심 정의**: 디자이너가 Figma 캔버스 위에서 헤딩 레벨(`H1~H6`), 랜드마크(`main/nav`), 키보드 포커스 순서, 대체 텍스트, `aria-live` 공지 조건을 시각적 스티커/배지로 명시하는 표준 핸드오프 도구입니다.
- **작동 원리/규칙**: 시각 디자인과 시맨틱 구조(Accessibility Tree) 간의 번역 손실을 막기 위해 개발 착수 전(Ready for Dev) 필수 검수 항목으로 운영합니다.
- **실무 예시**: 모달 시안 우측에 A11y Annotation 프레임으로 `초기 포커스: 닫기 버튼(또는 제목)`, `Esc 닫기 후 포커스 복귀: '설정' 버튼`을 명시.
- **흔한 함정**: 주석 키트를 수백 개 세부 속성까지 너무 복잡하게 만들어 디자이너가 귀찮아서 아예 안 쓰게 만드는 것(핵심 5종 위주로 경량화 필수).

### 84. RTL Mirroring & Bidirectional Layout Rules (양방향 레이아웃 미러링)
- **핵심 정의**: 아랍어·히브리어 등 우측에서 좌측으로 읽는 언어권(RTL) 지원을 위해 레이아웃 방향, 스크롤, 방향성 아이콘을 거울처럼 대칭 전환하고 비방향성 아이콘은 유지하는 설계 규칙입니다.
- **작동 원리/규칙**: 코드에서는 물리적 방향(`left`/`right`) 대신 **CSS Logical Properties(`inline-start`/`inline-end`)**를 사용하고, 아이콘 메타데이터에 `flippable: true | false` 속성을 부여합니다.
- **실무 예시**: `ArrowBack` 아이콘은 RTL에서 오른쪽(`→`)을 가리키도록 `scaleX(-1)` 반전하지만, `Checkmark(✓)`나 `Clock(🕒)`은 반전하지 않음.
- **흔한 함정**: 모든 SVG 아이콘을 일괄 `scaleX(-1)`로 뒤집어 시계 숫자나 물음표, 체크표시까지 거꾸로 기형화시키는 것.

### 85. Zombie Component & Deprecation Lifecycle (좀비 컴포넌트 퇴출 수명주기)
- **핵심 정의**: 과거에 만들어졌으나 유지보수 주인이 사라지고 신규 채택도 0에 가까운데 여전히 번들과 문서에 남아 혼란을 주는 **좀비 컴포넌트**를 체계적으로 은퇴시키는 수명주기 프로세스입니다.
- **작동 원리/규칙**: `1. Soft Deprecation (문서 경고 + ESLint warning)` → `2. Codemod 제공 & 마이그레이션 지원` → `3. Hard Removal (다음 Major 릴리즈에서 삭제)`의 최소 1~2분기 유예 절차를 거칩니다.
- **실무 예시**: 구버전 `LegacyDropdown`을 `Combobox`로 통합하기 위해 6개월 공지 후 ESLint 오류 강도를 warning→error로 상향하고 Codemod로 일괄 치환.
- **흔한 함정**: 사전 경고나 대체 경로 없이 Minor 버전에서 컴포넌트를 갑자기 삭제해 프로덕션 빌드를 깨뜨리는 것.

### 86. Strangler Fig Pattern in UI Migration (교살자 무화과 점진적 마이그레이션)
- **핵심 정의**: 거대한 레거시 프론트엔드 전체를 한 번에 갈아엎는 "Big Bang Rewrite" 대신, 기존 앱 껍데기 안에서 신규 디자인 시스템 토큰과 컴포넌트를 **핵심 화면·신규 모듈부터 하나씩 감싸 안으며 점진적으로 대체**하는 마이그레이션 전략입니다.
- **작동 원리/규칙**: CSS Cascade Layers(`@layer`)와 네임스페이스 격리를 통해 구형 Bootstrap/Emotion UI와 신형 `@ds/react`가 동일 페이지 안에서 충돌 없이 공존할 수 있게 설계합니다.
- **실무 예시**: 레거시 어드민의 `결제 설정` 페이지부터 신규 DS 컴포넌트로 교체하고, 6개월에 걸쳐 구 UI 비율을 100%→0%로 축소.
- **흔한 함정**: 경영진에게 `"6개월간 기능 개발을 올스톱하고 전체 UI를 새로 짜겠습니다"`라고 제안했다가 비즈니스 우선순위에 밀려 프로젝트 자체가 취소되는 것.

### 87. Team Topologies: Platform vs Enabling Team (디자인 시스템 팀 구조)
- **핵심 정의**: Matthew Skelton과 Manuel Pais의 Team Topologies 이론을 디자인 시스템 조직에 적용하여, 코어 시스템을 상품처럼 제공하는 **Platform Team**과 제품팀의 채택·기여를 현장 코칭하는 **Enabling Team**의 역할과 상호작용 모드를 정의한 모델입니다.
- **작동 원리/규칙**: 코어 팀이 제품팀을 "통제/감시하는 경찰"이 되면 병목과 우회가 생기므로, 셀프서비스 플랫폼(X-as-a-Service)과 촉진(Facilitating) 중심으로 운영해야 확장됩니다.
- **실무 예시**: 코어 팀원 1명이 분기마다 신규 도입 스쿼드와 2주간 페어 프로그래밍(Enabling)을 진행해 초기 Snowflakes 남발을 방지.
- **흔한 함정**: 코어 팀이 모든 제품 화면의 UI PR을 일일이 승인하는 중앙 집권(Centralized Gatekeeper) 병목을 만들어 제품 배포 속도를 마비시키는 것.

### 88. Cross-Platform Parity vs Platform Idiom (플랫폼 일관성 vs 네이티브 관용)
- **핵심 정의**: Web, iOS, Android 간에 **브랜드 정체성·토큰 어휘·컴포넌트 이름(Parity)**은 통일하되, **OS 고유의 인터랙션 문법(Idiom: iOS Action Sheet/Swipe Back vs Android Bottom Sheet/FAB)**은 존중하는 멀티플랫폼 균형 원칙입니다.
- **작동 원리/규칙**: Tier 1~2 디자인 토큰 이름(`color.bg.danger`)과 컴포넌트 API 개념(`AlertDialog`)은 공유하되, 렌더링 방식과 제스처·모션 물리 법칙은 각 OS 네이티브 HIG/Material 관용을 따릅니다.
- **실무 예시**: 확인 모달 호출 API 이름은 전 플랫폼 동일하지만, Web은 중앙 모달, iOS는 네이티브 하단 Action Sheet로 렌더링.
- **흔한 함정**: 웹에서 만든 커스텀 드롭다운과 토글 스위치 디자인을 iOS/Android에 픽셀 단위로 강제 이식해 앱 사용자에게 "웹뷰 같다"는 이질감과 접근성 결함을 유발하는 것.

### 89. `jscodeshift` AST Codemod (구문 트리 기반 자동 마이그레이션)
- **핵심 정의**: 정규표현식(Regex) 치환의 한계를 넘어, JavaScript/TypeScript 코드를 **추상 구문 트리(AST)**로 파싱해 Major 버전 변경 시 깨지는 컴포넌트 이름·Prop·Value를 100% 정확하게 자동 변환해 주는 코드 변환 스크립트입니다.
- **작동 원리/규칙**: `<Button type="primary" isDisabled />`를 찾아 `<Button variant="solid" disabled />`로 바꾸되, 주석이나 문자열 리터럴, 다른 라이브러리의 `<Button>`은 건드리지 않고 import 출처까지 확인해 변환합니다.
- **실무 예시**: `@ds/codemods` CLI 패키지를 v3.0 릴리즈와 함께 배포해 제품 팀이 `npx @ds/codemods v2-to-v3 ./src` 명령 한 줄로 500개 파일을 10초 만에 업그레이드.
- **흔한 함정**: Codemod 없이 20페이지짜리 마이그레이션 가이드 문서만 던져주고 제품 팀들이 수개월째 v1에 머물러 있다며 불평하는 것.

### 90. Tailwind CSS v4 `@theme` Directive (CSS-first 디자인 토큰 통합)
- **핵심 정의**: JavaScript 설정 파일(`tailwind.config.js`) 대신 순수 CSS 파일 내부의 `@theme { --color-primary: ...; }` 선언만으로 디자인 토큰을 Tailwind 유틸리티 클래스(`bg-primary`, `text-primary`)와 CSS 변수 양쪽으로 동시에 컴파일하는 Tailwind v4 아키텍처입니다.
- **작동 원리/규칙**: Style Dictionary가 W3C DTCG JSON으로부터 `@theme` 블록 CSS 파일을 자동 생성하면, 디자인 토큰과 유틸리티 클래스 간의 SSoT 불일치가 원천 제거됩니다.
- **실무 예시**: `@theme { --color-bg-brand: var(--ds-color-bg-brand); }` 선언 시 에디터 자동완성과 CSS 변수 런타임 테마 전환이 동시에 작동.
- **흔한 함정**: `@theme` 토큰을 정의하지 않고 개발자가 임의 값(`bg-[#2563EB]`, `p-[13px]`)을 남발해 토큰 시스템이 무력화되는 것.

### 91. Vanilla Extract & `createThemeContract` (타입 안전 Zero-Runtime 테마 계약)
- **핵심 정의**: `.css.ts` 파일에 작성한 스타일을 빌드 타임에 정적 CSS로 추출하는 Zero-Runtime CSS-in-TS 도구(Vanilla Extract)에서, 테마가 반드시 채워야 할 CSS 변수 스키마를 타입으로 강제하는 `createThemeContract` API입니다.
- **작동 원리/규칙**: `createTheme(vars, { ... })`로 라이트/다크/브랜드 테마를 구현할 때 토큰 키가 1개라도 빠지면 TypeScript 컴파일 에러가 발생해 테마 누락 버그를 사전 차단합니다.
- **실무 예시**: 화이트라벨 브랜드 5종의 테마 파일이 모두 동일한 `themeVars` 계약을 만족하도록 컴파일 타임 검증.
- **흔한 함정**: `.css.ts` 파일 안에서 런타임 React 상태(`props`)에 직접 접근하려다 정적 빌드 오류를 만나는 것(동적 변형은 `recipes` API 사용).

### 92. Focus Ring Token & `outline-offset` Contract
- **핵심 정의**: 키보드 포커스 시 표시되는 윤곽선(`outline`)의 색상, 두께(`2px`), 간격(`outline-offset: 2px`)을 개별 컴포넌트에 임의로 적지 않고 **글로벌 Focus Semantic Token**으로 표준화한 접근성 계약입니다.
- **작동 원리/규칙**: 배경색이 어두운 버튼 위나 밝은 카드 위 어디서든 WCAG `2.4.11` / `1.4.11` 3:1 명도 대비를 만족하도록 이중 링(Inner white + Outer brand/dark) 또는 `outline-offset: 2px`를 강제합니다.
- **실무 예시**: `--ds-focus-ring: 0 0 0 2px var(--ds-bg-canvas), 0 0 0 4px var(--ds-border-focus);` 토큰을 `:focus-visible`에 일괄 적용.
- **흔한 함정**: `outline: none`만 글로벌 리셋 CSS에 넣고 컴포넌트별 Focus Token을 빠뜨려 키보드 사용자가 현재 포커스 위치를 전혀 못 보게 만드는 것.

### 93. Elevation & Surface Luminance Stepping (다크모드 표면 밝기 단계화)
- **핵심 정의**: 빛이 아래로 그림자를 드리우는 라이트모드와 달리, 어두운 배경에서는 그림자가 잘 보이지 않으므로 **높이(Elevation)가 올라갈수록 표면의 배경 명도(Luminance)를 단계적으로 밝게 만들고 미세한 상단/전체 테두리를 추가**해 깊이감을 표현하는 다크모드 계층 규칙입니다.
- **작동 원리/규칙**: `Canvas (L=10%) < Card Surface (L=14%) < Modal/Popover (L=19%) < Tooltip (L=24%)` 순으로 명도가 높아집니다.
- **실무 예시**: 라이트모드에서 `shadow-lg`로 구분하던 드롭다운 메뉴에 다크모드 시 `bg-elevated` 밝은 회색과 `border-subtle` 1px 테두리를 자동 부여.
- **흔한 함정**: 다크모드에서 모달과 배경 모두 `#000000`에 검정 그림자(`rgba(0,0,0,0.4)`)를 써서 팝업이 배경에 완전히 파묻히는 것.

### 94. Motion Token (`duration` + `easing` + `reduced-motion`)
- **핵심 정의**: UI 애니메이션의 지속 시간(`duration.fast: 120ms`, `duration.moderate: 240ms`)과 가속 곡선(`easing.emphasized: cubic-bezier(0.2, 0, 0, 1)`)을 임의의 숫자 대신 시맨틱 토큰으로 표준화하고, 전정기관 민감 사용자를 위해 `@media (prefers-reduced-motion: reduce)` 시 자동으로 지속 시간을 `0ms`(또는 페이드 전용)로 전환하는 체계입니다.
- **작동 원리/규칙**: W3C DTCG `$type: "duration"`과 `"cubicBezier"`를 조합해 웹·iOS·Android가 동일한 물리적 감각을 유지합니다.
- **실무 예시**: 모션 토큰이 `prefers-reduced-motion` 미디어 쿼리 안에서 `--ds-duration-moderate: 0.01ms`로 일괄 오버라이드되어 모든 컴포넌트가 자동 대응.
- **흔한 함정**: 모달 열기/닫기에 `500ms` 이상의 느린 애니메이션을 하드코딩해 Doherty Threshold(400ms)를 넘기며 앱이 굼떠 보이게 만드는 것.

### 95. Design-Code Drift (디자인-코드 불일치 드리프트)
- **핵심 정의**: 시간이 지나면서 Figma 라이브러리 컴포넌트의 모습·속성·토큰 이름과 실제 프로덕션 React/모바일 코드 구현이 서로 어긋나 **핸드오프 시마다 재확인 및 재작업이 발생하는 엔트로피 현상**입니다.
- **작동 원리/규칙**: DTCG 토큰 CI 파이프라인, Figma Code Connect 매핑, Storybook-to-Figma 동기화, 주간 Drift Audit로 디자인과 코드가 동일한 궤도를 유지하도록 강제합니다.
- **실무 예시**: 코드에서는 `Button`의 `size="xl"`이 이미 배포되었는데 Figma 라이브러리에는 `sm/md/lg`만 있어 디자이너가 매번 수동으로 프레임을 늘려 쓰는 상태.
- **흔한 함정**: 디자인 시스템 런칭 1일 차에만 일치를 맞추고, 이후 코드 핫픽스나 피그마 급수정 시 양쪽 동기화 PR 규칙을 지키지 않아 6개월 만에 완전히 별개의 두 시스템이 되는 것.

### 96. AI MCP Guardrails for Design Systems (AI 에이전트용 디자인 시스템 가드레일)
- **핵심 정의**: AI 코딩 어시스턴트(MCP Client)가 UI 코드를 생성할 때, 임의의 Div/CSS나 하드코딩 색상을 쓰지 않고 **사내 디자인 시스템의 공식 컴포넌트·토큰·접근성 규약만 사용하도록 강제하는 프롬프트·스키마·린트 방어 체계**입니다.
- **작동 원리/규칙**: `Figma MCP + Code Connect + llms.txt + Custom ESLint Rule` 4단 파이프라인으로 AI가 올바른 디자인 시스템 코드 외에는 생성하거나 머지할 수 없게 제약합니다.
- **실무 예시**: AI 에이전트가 Figma 링크를 보고 코드를 짤 때 `get_code_connect_map`을 먼저 조회해 `@ds/react`의 `<DataTable>`을 즉시 임포트하고, 위반 시 ESLint가 수정 방향을 지시.
- **흔한 함정**: AI 에이전트에게 디자인 시스템 문서를 제공하지 않고 스크린샷만 던져줘 매번 중복 Button/Input 코드가 수백 개씩 복제 생성되는 것.
