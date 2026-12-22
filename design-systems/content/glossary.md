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
