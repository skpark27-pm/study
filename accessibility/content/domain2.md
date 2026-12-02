# Domain 2: WAI-ARIA 제1원칙 및 시맨틱 HTML (25%)

![WAI-ARIA & Focus Control](images/02_a11y_aria_focus.svg)

- **First Rule of ARIA**: `<button>`, `<dialog>`, `<nav>` 등 네이티브 HTML로 해결 가능하면 ARIA를 덧씌우지 않습니다.
- **Accessible Name 우선순위**: `aria-labelledby` > `aria-label` > `<label>`/텍스트 > `title`. (`aria-describedby`는 추가 설명 전용)
- **Live Regions**: 일반 토스트·결과 갱신 = `aria-live="polite"` (`role="status"`), 긴급 오류만 `aria-live="assertive"` (`role="alert"`).
