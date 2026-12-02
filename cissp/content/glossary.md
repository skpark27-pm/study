# 📖 ISC2 CISSP 대백과 용어사전

### ALE / SLE / ARO
정량적 리스크 분석 공식. `SLE = AV × EF`, `ALE = SLE × ARO`. 연간 보안 통제 비용(ACS)이 ALE 감소액보다 작아야 투자 타당성이 성립합니다.

### Bell-LaPadula (BLP) vs Biba
BLP는 기밀성 모델(No Read Up, No Write Down), Biba는 무결성 모델(No Read Down, No Write Up)입니다.

### MTD / RTO / WRT / RPO
`MTD ≥ RTO + WRT`. RPO는 최대 허용 데이터 손실량(백업 주기), RTO는 시스템 복구 시간, WRT는 복구 후 검증·업무 재개 시간입니다.

### NIST SP 800-88 (Clear / Purge / Destroy)
미디어 삭제 표준. Degaussing은 HDD 등 자기 매체에만 작동하며, SSD·클라우드에는 **Cryptographic Erasure(암호화 키 파기)** 가 필수입니다.

### SOC 2 Type I vs Type II
SOC 2는 보안·가용성·기밀성 등 신뢰 기준 감사 보고서로, Type I은 특정 시점의 설계, Type II는 6~12개월간의 실제 운영 실효성을 증명합니다.

### RFC 3227 Order of Volatility
디지털 포렌식 증거 수집 시 레지스터·RAM처럼 전원이 꺼지면 즉시 소멸하는 휘발성 데이터부터 우선 확보해야 하는 원칙입니다.
