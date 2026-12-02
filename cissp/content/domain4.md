# Domain 7 & 8: 보안 운영, 디지털 포렌식 및 SDLC 보안 (23%)

- **RFC 3227 휘발성 수집 순서**: `CPU 레지스터/캐시 → RAM(메모리) → 네트워크 상태/프로세스 → 디스크 → 원격 로그/백업`. (절대 전원부터 끄지 않음!)
- **DB Inference vs Aggregation**: 허용된 질의로 기밀을 간접 유추(Inference)하거나 소량 데이터를 모아 기밀화(Aggregation) → **Polyinstantiation**·셀 억제로 방어.
- **사고 대응(IR)**: 탐지 → **격리(Containment)** → 근절(Eradication) → 복구(Recovery) → 회고(Lessons Learned).
