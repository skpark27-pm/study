# Domain 3: 키보드 포커스 관리, 복합 위젯 및 감사 (25%)

- **Focus Trapping**: 모달 `<dialog>` 내부에 `Tab` 순환을 가두고 배경을 `inert` 처리, 닫힐 때 원래 트리거 버튼으로 초점 복귀.
- **Roving `tabindex`**: 탭 목록·툴바에서 활성 항목만 `tabindex="0"`, 나머지는 `tabindex="-1"`로 두고 **화살표 키**로 이동. (양수 `tabindex` 절대 금지!)
- **자동 vs 수동 감사**: axe-core/Lighthouse는 전체 이슈의 30~50%만 포착하므로 키보드·스크린리더(NVDA/VoiceOver) 수동 검증이 필수입니다.
