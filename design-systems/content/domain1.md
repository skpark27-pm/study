# Domain 1: 3계층 디자인 토큰 및 W3C DTCG v2025.10 (25%)

- **Primitive**(`blue.500`, 맥락 없음) → **Semantic**(`color.bg.action.primary`, 의도·역할, 테마 전환 핵심) → **Component**(`button.primary.bg`, 필요 시 최소 오버라이드).
- **Figma Variables vs Styles**: **Variables**는 단일 값 + Alias + **Modes(다크모드/브랜드 전환)** 지원; **Styles**는 복합 속성(Typography·다중 Effect) 묶음.
- **SemVer**: 토큰 삭제/이름 변경 = **Major**, 신규 Variant/토큰 추가 = **Minor**, 대비·시각 버그 수정 = **Patch**.
