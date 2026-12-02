# Domain 1 & 2: 보안 기초, Zero Trust 및 위협·취약점 (34%)

- **Zero Trust 2대 플레인**: Control Plane(**Policy Engine** 결정 + **Policy Administrator** 세션 제어) vs Data Plane(**Policy Enforcement Point** 실제 강제).
- **PKI 폐지 검증**: **CRL**(주기 다운로드, 지연) vs **OCSP**(실시간 CA 조회, 프라이버시 노출) vs **OCSP Stapling**(웹 서버가 CA 서명 응답을 TLS 핸드셰이크에 첨부 — 최선).
- **비밀번호 & 결제정보**: 비밀번호는 **Salt + Key Stretching(Argon2/bcrypt)**, 카드번호(PAN)는 볼트 기반 **Tokenization**, 화면 표시 가림은 **Masking**.
