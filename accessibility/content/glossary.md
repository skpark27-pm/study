# 📖 웹 접근성 (WCAG 2.2 · IAAP) 대백과 용어사전

### POUR (Perceivable · Operable · Understandable · Robust)
W3C WCAG의 4대 핵심 원칙(인식의 용이성·운용의 용이성·이해의 용이성·견고성)입니다.

### 2.5.8 Target Size (Minimum, 24×24 CSS px)
WCAG 2.2 Level AA 신규 기준으로, 포인터 타깃을 최소 24×24px로 제공하거나 인접 타깃 간 24px 지름 원이 겹치지 않는 간격을 확보해야 합니다.

### First Rule of ARIA ("No ARIA is better than Bad ARIA")
네이티브 HTML 요소로 구현 가능한 의미와 키보드 동작을 굳이 `<div>` + `role`/`aria-*`로 재구현하지 말라는 W3C 핵심 원칙입니다.

### Roving `tabindex` vs Focus Trapping
Roving `tabindex`는 탭·툴바 같은 복합 위젯 내부를 화살표 키로 이동(활성만 `0`, 나머지 `-1`)하게 하는 패턴이며, Focus Trapping은 모달 내부에 Tab 순환을 가두는 패턴입니다.

### EAA (European Accessibility Act) 2025 & KWCAG 2.2
2025년 6월 전면 시행된 EU 민간 접근성 의무법(EAA)과 33개 검사항목으로 확대된 한국형 웹 콘텐츠 접근성 지침(KWCAG 2.2)입니다.
