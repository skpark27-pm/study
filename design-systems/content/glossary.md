# 📖 Design Systems & Figma 대백과 용어사전

### W3C DTCG (Design Tokens Community Group) v2025.10
`$value`, `$type`, `{alias}` 참조, OKLCH/P3 광색역, Resolver 모듈을 규정한 공식 디자인 토큰 JSON 표준입니다.

### Semantic (Alias) Token
원시 색상(`blue.500`) 대신 역할과 의도(`color.bg.action.primary`)를 표현하는 중간 계층 토큰으로, 다크모드와 멀티 브랜드 전환의 핵심입니다.

### Slot Pattern
컴포넌트 내부에 Instance Swap 플레이스홀더 영역을 두어 인스턴스를 Detach(연결 해제)하지 않고도 자유로운 콘텐츠를 삽입할 수 있게 하는 패턴입니다.

### Figma Code Connect
Figma 컴포넌트와 실제 프로덕션 코드베이스(React/Vue/Swift 등)의 컴포넌트·Props를 1:1 매핑해 정확한 import 스니펫을 제공하는 핸드오프 브리지입니다.

### Detach Rate
라이브러리 컴포넌트가 화면에 삽입된 뒤 연결 해제(Detach)되는 비율. 디자인 부채(Design Debt)와 컴포넌트 유연성 부족을 진단하는 핵심 지표입니다.
