# Domain 2: Figma 컴포넌트 아키텍처, Auto Layout 및 Slot (25%)

![Component & Governance](images/02_ds_governance_components.svg)

- **Variant 조합 폭발 방지**: 핵심 구조 분기만 Variants로 두고, 아이콘 토글(`Boolean`)·교체(`Instance Swap`)·라벨(`Text`)은 Component Properties로 분리합니다.
- **Slot Pattern**: 모달·카드 내부에 Instance Swap 슬롯을 제공해 디자이너가 **Detach Instance** 하지 않고도 자유롭게 콘텐츠를 주입하게 합니다.
- **Auto Layout 충돌 주의**: 부모 `Hug Contents` + 자식 `Fill Container` 조합은 상호 모순으로 자동 해제됩니다.
