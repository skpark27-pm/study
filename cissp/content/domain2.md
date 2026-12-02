# Domain 3 & 4: 보안 아키텍처·암호학 및 네트워크 (26%)

| 보안 모델 | 보호 목표 | 핵심 규칙 |
| :--- | :---: | :--- |
| **Bell-LaPadula (BLP)** | **기밀성 (Confidentiality)** | No Read Up / No Write Down (`*`-Property) |
| **Biba** | **무결성 (Integrity)** | No Read Down / No Write Up (`*`-Integrity) |
| **Clark-Wilson** | **상용 무결성** | Well-formed Transaction, 직무분리(SoD), Access Triple |
| **Brewer-Nash (Chinese Wall)** | **이해충돌 방지** | 경쟁 고객사 데이터셋 간 동적 접근 차단 |

- **전자서명**: 송신자 **개인키**로 해시 암호화 → 무결성 + 인증 + **부인방지(Non-repudiation)**. (HMAC은 공유키라 부인방지 불가!)
- **IPSec**: **ESP(50)** = 암호화+NAT-T 가능 / **AH(51)** = 암호화 없음+NAT 깨짐.
