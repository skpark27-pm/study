# Design Systems & Figma UI 아키텍처 종합 학습 가이드

> **W3C Design Tokens Format Module (DTCG v2025.10)**, **Figma Variables & Component Architecture**, **Code Connect & AI MCP Integration**, **System Governance**를 아우르는 엔터프라이즈 디자인 시스템 실무·아키텍처 교과서입니다.

![Design Systems Token Architecture](images/01_ds_token_architecture.svg)

---

## 1. 엔터프라이즈 디자인 시스템 블루프린트

현대 디자인 시스템은 단순한 "Figma UI 키트"가 아니라 **디자인(Figma)과 코드(React/iOS/Android)를 단일 진실 공급원(Single Source of Truth, SSoT)으로 동기화하는 제품 인프라**입니다.

| 핵심 레이어 | 역할 및 책임 | 대표 표준·도구 (2025–2026) |
| :--- | :--- | :--- |
| **Foundation & Tokens** | 색상·타이포·간격·모션의 추상화 및 멀티플랫폼 배포 | **W3C DTCG v2025.10**, Style Dictionary v4, Figma Variables |
| **Component Architecture** | 재사용 가능한 UI 프리미티브, 레이아웃, 상태, 접근성 내장 | Figma Component Properties, Auto Layout, Slot Pattern |
| **Design-to-Code Bridge** | 디자인과 실제 프로덕션 코드의 1:1 매핑 및 AI 컨텍스트 제공 | **Figma Code Connect**, **Figma MCP Server**, Tokens Studio |
| **Governance & Ops** | 버전 관리(SemVer), 기여 모델, 채택률·ROI 측정 | Federated/Hybrid Model, Multi-brand Theming |

### 4대 핵심 영역 및 역량 비중

| 도메인 | 영역명 | 비중 | 핵심 평가 초점 |
| :--- | :--- | :---: | :--- |
| **Domain 1** | 3계층 디자인 토큰 및 W3C DTCG v2025.10 | **25%** | Primitive/Semantic/Component 3티어, `$value`/`$type` 스키마, Multi-mode |
| **Domain 2** | Figma 컴포넌트 아키텍처, Auto Layout & Slot | **25%** | Component Properties 4종, Hug/Fill/Fixed, Slot vs Instance Swap |
| **Domain 3** | Code Connect, 핸드오프 및 AI MCP 통합 | **25%** | Code Connect CLI 매핑, Dev Mode, Figma MCP 서버 기반 AI 코드 생성 |
| **Domain 4** | 거버넌스, 기여 모델 및 성과 지표 | **25%** | Centralized/Federated/Hybrid, SemVer Breaking Change, 채택률 측정 |

---

## 2. 2025–2026 디자인 시스템 핵심 표준

### 2.1 W3C Design Tokens Format (DTCG v2025.10)
- W3C Design Tokens Community Group이 확정한 JSON 기반 교환 표준으로, **`$value`**, **`$type`**, **`$description`** 예약 키워드를 사용합니다.
- `$` 접두사를 통해 토큰 속성과 하위 그룹 이름을 명확히 분리하며, Style Dictionary v4를 통해 CSS Custom Properties, iOS Swift, Android Compose XML로 무손실 변환됩니다.

### 2.2 Figma Variables & Multi-brand / Multi-mode
- 과거 Figma Styles의 한계를 넘어 **Variables**가 Color, Number, String, Boolean 4가지 타입과 **Mode(Light/Dark, Brand A/B, Compact/Cozy)** 전환을 네이티브로 지원합니다.
- **Scoping(범위 지정)** 기능을 통해 `Primitive` 변수가 디자이너의 색상 피커에 직접 노출되지 않도록 차단하고, 오직 `Semantic` 토큰만 선택하도록 강제할 수 있습니다.

### 2.3 Figma Code Connect & AI MCP 시대
- 개발자가 Dev Mode에서 컴포넌트를 클릭했을 때 추측성 CSS가 아니라 **실제 레포지토리의 React/SwiftUI/Compose 코드 스니펫**을 즉시 보여줍니다.
- **Figma MCP Server**를 통해 AI 코딩 에이전트(Cursor, Antigravity 등)가 디자인 토큰, 변수, 컴포넌트 구조를 직접 읽어 **Hallucination 없는 프로덕션 코드**를 생성합니다.

> **🎯 실전/시험 함정**: "디자인 시스템은 한 번 구축하고 나면 끝나는 프로젝트다"라는 인식은 가장 치명적인 실패 원인입니다. Nathan Curtis의 말처럼 **“A design system isn't a project. It's a product serving products.”** — 전담 로드맵, 버전 관리, 기여 프로세스, 폐기(Deprecation) 정책이 없는 시스템은 6개월 내에 레거시화됩니다.

---

## 3. 3단계 마스터 학습 로드맵

### Stage 1: 토큰 아키텍처와 W3C DTCG 스키마 정복 (1~2주차)
- **목표**: 왜 3계층(Primitive → Semantic → Component)으로 분리해야 하는지, 그리고 테마/다크모드가 어떻게 동작하는지 체화.
- **핵심 활동**:
  - `Domain 1`의 W3C DTCG JSON 구조(`$value`, `$type`, Alias `{color.blue.500}`) 직접 작성.
  - Figma Variables에서 `Primitive` 컬렉션의 `Hide from publishing` 및 `Scoping` 설정 실습.

### Stage 2: 확장 가능한 컴포넌트 & Code Connect 파이프라인 (3~4주차)
- **목표**: 수백 개의 Variant 조합 폭발(Combinatorial Explosion)을 막는 컴포넌트 설계 및 코드 연결.
- **핵심 활동**:
  - `Domain 2`의 Boolean / Text / Instance Swap / Variant 4대 속성과 **Slot 패턴** 적용.
  - `Domain 3`의 Code Connect 매핑 파일(`.figma.tsx`) 작성 및 Dev Mode / MCP 워크플로우 이해.

### Stage 3: 거버넌스, SemVer 및 조직 ROI 입증 (5~6주차)
- **목표**: 대규모 조직에서 일관성과 속도를 동시에 유지하는 운영 체계 설계.
- **핵심 활동**:
  - `Domain 4`의 Hybrid 기여 모델, Breaking Change 감지, 채택률(Adoption Rate) vs 이탈률(Detachment Rate) 지표 설계.
  - `Glossary` 35개+ 핵심 용어의 실무 함정 완벽 숙지.
