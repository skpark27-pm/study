# Domain 1 & 2: 보안·리스크 관리 및 자산 보안 (26%)

## 핵심 정량 공식 및 DR 지표
- **단일 예상 손실**: `SLE = AV(자산가치) × EF(노출계수)`
- **연간 예상 손실**: `ALE = SLE × ARO(연간발생률)`
- **통제 가치**: `Safeguard Value = (ALE_before - ALE_after) - ACS` (양수일 때만 투자)
- **연속성 부등식**: **`MTD(MTPD) ≥ RTO + WRT`** (복구 + 무결성 검증/업무재개 시간 합이 최대허용중단 이내)
- **NIST SP 800-88**: **Clear**(논리 덮어쓰기·재사용) / **Purge**(Degaussing=자기매체만, **SSD는 Cryptographic Erasure**) / **Destroy**(물리 파쇄).
