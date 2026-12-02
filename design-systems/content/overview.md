# Design Systems & Figma UI 아키텍처 종합 학습 가이드

> **W3C DTCG v2025.10 첫 안정판 표준**, **Figma Variables/Modes · Slot Pattern · Code Connect + MCP**, **Hybrid 거버넌스**까지 실무 프로덕트 UI 아키텍처를 총망라한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![W3C DTCG 3-Tier Token Architecture](images/01_ds_token_architecture.svg)

## 1. 2025–2026 디자인 시스템 핵심 변화

| 영역 | 2025–2026 최신 표준 | 실무 핵심 효과 |
| :--- | :--- | :--- |
| **토큰 표준** | **W3C DTCG v2025.10** (`$value`/`$type`/OKLCH/Resolver) | Figma ↔ Web/iOS/Android ↔ AI MCP 단일 진실 공급원 |
| **Figma 기능** | **Variables(Modes/Timing)** + **Slot Pattern** + **Code Connect** | Variant 조합 폭발 방지, Detach 제거, 실제 코드 1:1 매핑 |
| **운영 지표** | **Adoption Rate · Detach Rate · Token Coverage · SemVer** | 컴포넌트 유연성 결함 조기 탐지 및 무중단 버전 업그레이드 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 3계층 디자인 토큰 · W3C DTCG (25%)** — Primitive→Semantic→Component, Variables vs Styles, SemVer
2. **D2: Figma 컴포넌트 · Auto Layout · Slot (25%)** — Boolean/Instance Swap vs Variants, Slot Pattern vs Detach, Hug/Fill 충돌, Atomic Design
3. **D3: Code Connect · 핸드오프 · MCP (25%)** — Code Connect vs Codegen, 상태 매트릭스, Visual Regression(Storybook), Container Queries
4. **D4: 거버넌스 · 기여 모델 · 성과 지표 (25%)** — Centralized/Federated/Hybrid, Adoption vs Detach Rate, Rule of Three, Do/Don't 문서화
