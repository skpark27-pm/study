# Domain II: Process — EVM, 일정 단축, 품질 및 리스크 (41%)

## 핵심 공식 & 혼동 구분
- **EVM**: `CPI = EV / AC`, `SPI = EV / PV` (**1.0 초과 = 양호**), `EAC = BAC / CPI`, `TCPI = (BAC - EV) / (BAC - AC)`.
- **일정 단축**: **Crashing**(자원·비용 추가, 비용↑) vs **Fast-Tracking**(순차 작업 병렬화, 재작업·리스크↑).
- **자원 최적화**: **Resource Leveling**(종료일 연장 가능) vs **Resource Smoothing**(여유시간 Float 내 조정, 종료일 불변).
- **품질→범위 순서**: **Control Quality**(내부 정확성 검증, 선행) → **Validate Scope**(고객 공식 인수, 후행).
- **예비비**: **Contingency Reserve**(Known-Unknowns, Baseline 포함, PM 권한) vs **Management Reserve**(Unknown-Unknowns, Baseline 제외, 스폰서 승인).
