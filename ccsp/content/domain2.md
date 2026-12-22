# Domain 2: Cloud Data Security (20%)

> **CCSP Domain 2**는 전체 CCSP 시험 6개 도메인 중 **단일 도메인 최고 비중(20%)**을 차지하는 핵심 영역입니다. 클라우드에서 데이터가 태어나 폐기되기까지의 **6단계 수명주기(Create → Store → Use → Share → Archive → Destroy)**, 물리 폐기가 불가능한 멀티테넌트 스토리지의 유일한 완전 소거법 **`Crypto-shredding`**, 암호화 키 양육권(**CSP-Managed vs BYOK vs HYOK**), **Tokenization / FPE / DLP / CASB / E-DRM**, 그리고 클라우드 스토리지 유형별 위협을 마스터합니다.

<figure class="textbook-figure">
  <img src="images/01_ccsp_architecture_data_lifecycle.svg" alt="CCSP Architecture, Shared Responsibility & Data Security Lifecycle" />
  <figcaption><strong>[그림 1]</strong> 클라우드 데이터 보안 수명주기(Create→Store→Use→Share→Archive→Destroy) 및 키 양육권·비식별화·CASB 통제 매핑</figcaption>
</figure>

---

## 1. 클라우드 데이터 보안 수명주기 6단계 & 폐기 (`Crypto-Shredding`)

### 1.1 Cloud Data Lifecycle 6단계 통제 매핑

```
 [1. Create] ──▶ [2. Store] ──▶ [3. Use] ──▶ [4. Share] ──▶ [5. Archive] ──▶ [6. Destroy]
  데이터 생성      저장/복제      조회/연산       외부/내부공유    장기/규제보관      완전 소거
  • 자동 발견      • AES-256      • 메모리보호    • CASB/DLP      • WORM 잠금      • Crypto-
  • 분류/태깅      • 키 분리      • App/API인가   • E-DRM/IRM     • 미디어가독성      shredding
```

1. **Create (생성)**: 데이터가 클라우드에 처음 생성되거나 온프레미스에서 이관되는 순간. **데이터 분류(Classification: Public/Internal/Confidential/Restricted)**와 메타데이터 라벨링이 반드시 이 단계에서 수행되어야 이후 단계의 암호화·DLP·보존 정책이 자동 작동합니다.
2. **Store (저장)**: 생성된 직후 저장 매체에 기록. Object/Block/DB 암호화, 키 관리(KMS/HSM), 그리고 **데이터와 암호화 키의 물리적/논리적 분리 보관**이 핵심입니다.
3. **Use (사용)**: 애플리케이션, 분석 엔진, 브라우저에서 데이터를 읽고 처리. **TDE/SSE 저장 암호화는 사용 중(`Use`) 위협을 막지 못하므로** RBAC, API 인가, Endpoint DLP, Confidential Computing(TEE)이 필요합니다.
4. **Share (공유)**: 협업 파트너, 고객, 외부 SaaS로 데이터 전달. 전송 암호화(TLS 1.3), **CASB**, **Network/API DLP**, 그리고 파일이 나간 뒤에도 열람·인쇄를 제어하는 **E-DRM / IRM**이 적용됩니다.
5. **Archive (보관)**: 활성 사용은 끝났으나 법규(7~10년) 준수를 위해 장기 보존. **WORM 불변 잠금**, **기후/재해 격리**, 그리고 10년 뒤에도 구버전 포맷을 읽을 수 있는지 **Media/Format Readability** 및 **장기 암호화 키 보존**이 핵심입니다.
6. **Destroy (폐기)**: 보존 만료 또는 GDPR 삭제 요청에 따라 데이터를 복구 불가능하게 완전 파기.

### 1.2 왜 클라우드에서는 `Crypto-Shredding` (암호학적 소거)이 표준인가?

전통적 NIST SP 800-88 데이터 완전 삭제(Media Sanitization)에는 **Clear(덮어쓰기) · Purge(자기장 소거/암호화 키 삭제) · Destroy(물리 파쇄/소각)** 3단계가 있습니다.
* **클라우드 멀티테넌트의 딜레마**: 퍼블릭 클라우드 스토리지는 수천 개 고객의 데이터가 같은 물리 SSD/HDD 풀에 분산(Striping)되어 있고, 백업과 스냅샷에 여러 가용영역으로 복제되어 있습니다. 고객 한 명이 계약을 해지했다고 CSP가 가동 중인 SSD를 꺼내 물리 파쇄(Destroy)하거나 타 고객 영역까지 덮어쓸 수 없습니다!
* **유일한 실용 해법 — `Crypto-shredding` (Cryptographic Erasure)**:
  1. 데이터를 저장할 때부터 강력한 알고리즘(AES-256)과 고객/테넌트 전용 **데이터 암호화 키(DEK)** 및 **키 암호화 키(KEK)**로 암호화합니다.
  2. 폐기 시점에 해당 **암호화 키(KEK/DEK) 자체와 모든 키 백업 사본을 HSM/KMS에서 영구 파기**합니다.
  3. 키가 사라지면 전 세계 복제본·스냅샷·SSD 잔여 블록에 남은 암호문은 수학적으로 복구 불가능한 무작위 쓰레기 데이터(NIST SP 800-88 **Purge** 충족)가 됩니다.

---

## 2. 암호화 키 관리 아키텍처 (`CSP-Managed` vs `BYOK` vs `HYOK`) & 저장 암호화

### 2.1 키 양육권(Key Custody) 3단계 모델 비교

| 키 관리 모델 | 키 생성 및 저장 위치 | 장점 | 단점 / 트레이드오프 |
| :--- | :--- | :--- | :--- |
| **CSP-Managed Keys** | CSP KMS 내부에서 자동 생성·보관·회전 | 운영 오버헤드 0, 모든 클라우드 PaaS 기능 100% 호환 | CSP 관리자나 정부 영장(CLOUD Act)으로부터 키 주권 분리 불가 |
| **BYOK (Bring Your Own Key)** | **고객 온프레미스 HSM에서 키 생성** → CSP HSM으로 안전하게 임포트(Import) | 키 엔트로피 품질 보장, **고객이 언제든 즉시 키 철회(Revoke)/Crypto-shredding 가능** | 클라우드 내부에서 암복호화 시 CSP 메모리에 일시적으로 키가 적재될 수 있음 |
| **HYOK (Hold Your Own Key / External Key Store)** | **키가 절대 CSP 클라우드로 반입되지 않고 고객 온프레미스/전용 HSM에만 상주** | **최고 수준의 키 주권**: CSP 직원이나 역외 영장으로도 복호화 절대 불가 | 클라우드 서버 측 검색·인덱싱·일부 PaaS 기능 제한, 고객 HSM 가용성·네트워크 지연 책임 |

* **Key Management 모범 규범**:
  - **분리 보관**: 암호화된 데이터와 복호화 키를 절대 같은 클라우드 계정/스토리지에 함께 두지 않습니다.
  - **직무 분리 (Separation of Duties) & Split Knowledge (M of N)**: 마스터 키 복구·삭제는 1인 관리자가 단독 수행할 수 없도록 다중 관리자 쿼럼(Dual Control / M-of-N)으로 통제합니다.

### 2.2 클라우드 스토리지 암호화 4가지 구현 위치 비교

1. **Server-Side Encryption (SSE / Storage-Managed)**: CSP 스토리지 엔진이 디스크에 쓰기 직전 암호화. 구현이 가장 쉽지만 CSP가 평문을 볼 수 있음.
2. **Database TDE (Transparent Data Encryption)**: DB 파일(.mdf/.ldf)과 백업 파일을 자동 암호화. **주의: DB 메모리 내 쿼리 결과와 권한 있는 DBA의 `SELECT` 조회는 평문으로 보이므로 악의적 DBA나 SQLi 방어에는 무력함!**
3. **Proxy-based Encryption (CASB / 암호화 게이트웨이)**: 사내망과 클라우드 사이 프록시 장비가 데이터를 암호화·토큰화해 클라우드로 전송. (클라우드는 암호문만 저장하되 검색/정렬 제한 발생 가능).
4. **Client-Side / Application-Level / Always Encrypted**: 클라이언트 앱이 클라우드로 보내기 전 직접 암호화하고 **클라이언트만 키를 보유**. 클라우드 DBA나 CSP 관리자조차 평문을 절대 볼 수 없음!

---

## 3. 비식별화 · DLP · CASB · E-DRM · 스토리지 위협

### 3.1 Tokenization vs FPE vs Masking vs Anonymization / Pseudonymization

| 기법 | 원리 및 가역성 | 핵심 목적 & CCSP 시험 포인트 |
| :--- | :--- | :--- |
| **Tokenization (토큰화)** | 실제 민감값(신용카드 PAN)을 수학적 관계가 없는 **무작위 참조 토큰**으로 치환하고, 원본 매핑 테이블은 분리된 고보안 **Token Vault**에만 보관 | **PCI-DSS 감사 범위(Scope) 대폭 축소**: 클라우드 앱/DB에는 토큰만 있으므로 해킹당해도 카드번호 유출 없음 |
| **FPE (Format-Preserving Encryption)** | 16자리 숫자/형식을 입력하면 **동일한 16자리 형식의 암호문**을 출력 (AES 기반) | **레거시 DB 스키마(길이/타입 제약) 수정 없이** 암호화를 적용해야 할 때 |
| **Data Masking (Static / Dynamic)** | 비프로덕션 DB 복제 시 가짜 데이터로 덮어쓰기(Static) 또는 권한 낮은 사용자 화면에 `****-1234` 가림(Dynamic) | 개발/QA 클라우드 환경에 실제 고객 PII 유출 방지 |
| **Anonymization vs Pseudonymization** | **익명화(Anonymization)**: 원본 복구/재식별 **영구 불가능** (GDPR 적용 제외)<br>**가명화(Pseudonymization)**: 추가 매핑 정보 결합 시 **재식별 가능** | **함정**: GDPR상 **가명화 데이터는 여전히 개인정보 규제를 받음!** 완전 규제 면제는 진정한 익명화만 해당 |

### 3.2 DLP (Data Loss Prevention) & CASB (Cloud Access Security Broker)

* **DLP 3대 배치 위치**:
  1. **Endpoint DLP**: 사내 노트북의 USB 복사, 클립보드 붙여넣기, 로컬 브라우저 업로드 차단.
  2. **Network / Proxy DLP**: 사내망 경계를 나가는 HTTP/SMTP 트래픽 내 주민번호·소스코드 패턴 실시간 차단.
  3. **Cloud API / Storage Discovery DLP**: 재택근무자가 사내망을 거치지 않고 집에서 직접 회사 SaaS/S3에 올리거나 이미 방치된 **Dark Data(미분류 PII)**를 API로 스캔·격리.
* **CASB 4대 핵심 기둥 (Four Pillars)**:
  1. **Visibility (가시성)**: 방화벽/프록시 로그 분석으로 미인가 **Shadow IT** SaaS 목록 및 위험도 스코어링.
  2. **Compliance (규정 준수)**: SaaS/IaaS 설정 오류(SSPM/CSPM) 및 GDPR/HIPAA 준수 감사.
  3. **Data Security (데이터 보안)**: DLP, 암호화/토큰화, 외부 공개 링크 자동 회수.
  4. **Threat Protection (위협 방어)**: UEBA 기반 비정상 대량 다운로드, 불가능한 이동(Impossible Travel) 계정 탈취 탐지.
* **CASB 3가지 배포 모드**: **Forward Proxy**(사내/에이전트 단말 제어), **Reverse Proxy**(IdP SSO 연동으로 **에이전트 없는 비관리 BYOD 단말**까지 인라인 제어 가능!), **API Mode**(저장된 SaaS 파일 비동기 스캔, 지연 0).

### 3.3 E-DRM / IRM (Persistent Data Protection)

TLS나 DLP는 데이터가 조직 내부·클라우드에 있거나 전송되는 순간만 통제합니다. 반면 **E-DRM (Enterprise Digital Rights Management) / IRM**은 파일이 다운로드되어 외부 이메일이나 USB로 반출된 **이후에도** 암호화와 정책(인쇄/복사/캡처 금지, 만료일, **원격 권한 철회 Revocation**)을 파일 자체에 따라다니게(**Persistent Protection**) 만듭니다.

### 3.4 클라우드 스토리지 4대 유형별 보안 위협 & 통제

| 스토리지 유형 | 대표 클라우드 형태 | 주요 보안 위협 | 필수 방어 통제 |
| :--- | :--- | :--- | :--- |
| **Object Storage** | S3, Azure Blob, GCS | **잘못된 버킷/ACL 권한(`AllUsers` 공개)** — 클라우드 대형 유출 1위! | Public Access Block, Default Encryption, Object Lock(WORM), Access Analyzer |
| **Block / Volume** | EBS, Managed Disk | **퍼블릭 공유된 Volume Snapshot**, 미암호화 디스크, 삭제 시 잔류 | 스냅샷 암호화 & 비공개 강제, **Crypto-shredding** |
| **File Storage** | EFS, Azure Files | 과도한 NFS Export(`*`), 평문 SMBv1/v2 전송 | SMB 3.1.1 암호화, Kerberos/IAM 인증, POSIX/NTFS ACL |
| **Ephemeral Storage** | 호스트 로컬 임시 디스크 | VM 종료/재할당 시 **Object Reuse**로 타 테넌트에 잔류 노출 | 하이퍼바이저 제로화(Zeroing), OS 레벨 임시 디스크 암호화, 민감 데이터 저장 금지 |

---

## 4. 클라우드 데이터 파이프라인 · PET(동형암호/TEE) · 로그 보호

* **Data Lakehouse 세밀한 접근 제어 (ABAC)**: 분석가에게 부서별 추출 테이블 사본을 계속 복사해 주면 **Data Sprawl(데이터 확산)**이 일어납니다. 단일 레이크하우스 위에 **ABAC 태그 기반 Row-Level Security(지사/부서 행 필터) + Column-Level Masking**을 적용해야 합니다.
* **Privacy-Enhancing Technologies (PET)**:
  - **Homomorphic Encryption (동형암호)**: 데이터를 복호화하지 않고 암호문 상태에서 직접 덧셈/곱셈 연산 수행(최고 프라이버시이나 FHE는 현재 연산 부하가 매우 커 실시간 대용량 처리에는 한계).
  - **Confidential Computing (Hardware TEE)**: CPU 하드웨어 암호화 메모리 enclave 안에서 연산(실용적 고속 AI/금융 공동 분석 가능).
* **감사 로그 보호 (SIEM / Log Scrubbing)**: 에러 로그에 비밀번호/카드번호가 찍히지 않게 **Log Scrubbing(PII 마스킹)**을 수행하고, 로그는 워크로드와 분리된 중앙 계정에 **WORM(Append-only) + Hash Chaining(변조 검증) + 직무 분리(Separation of Duties)**로 보관합니다. 또한 Git 저장소에 키가 한 번이라도 푸시됐다면 커밋 히스토리 삭제만으로는 안전하지 않으므로 **즉시 키를 폐기/회전(Revoke & Rotate)**해야 합니다.

### 4.1 [실전 아키텍처 랩] KMS Envelope Encryption + WORM Object Lock + S3/Blob Public Block 구현

```json
// [Lab 2.1] 클라우드 스토리지 WORM(Compliance) + SSE-KMS + 퍼블릭 차단 정책 조합 예시 (Lifecycle & Key Policy)
{
  "ObjectLockEnabled": "Enabled",
  "Rule": {
    "DefaultRetention": {
      "Mode": "COMPLIANCE",     // COMPLIANCE 모드: 루트 관리자조차 보존 만료 전 삭제/기간 단축 불가!
      "Days": 2555              // 금융/의료 7년 규제 보관
    }
  }
}
```

```json
// [Lab 2.2] 직무 분리(Separation of Duties)가 반영된 KMS Key Policy:
// SysAdmin은 키 관리(ScheduleKeyDeletion/PutKeyPolicy)만, App Role은 암복호화(Encrypt/Decrypt)만 허용!
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowKeyAdminsMetadataOnly",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::123456789012:role/SecurityKeyAdmin" },
      "Action": ["kms:Create*", "kms:Describe*", "kms:Enable*", "kms:Disable*", "kms:ScheduleKeyDeletion"],
      "Resource": "*"
    },
    {
      "Sid": "AllowAppUsageOnlyNoAdmin",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::123456789012:role/OrdersAppRole" },
      "Action": ["kms:Encrypt", "kms:Decrypt", "kms:GenerateDataKey*"],
      "Resource": "*"
    }
  ]
}
```

#### 클라우드 데이터 보호 기법 종합 의사결정 매트릭스

| 비즈니스 / 보안 요구사항 | 오답 (흔한 함정) | CCSP 최적 데이터 통제 선택 | 핵심 기술 근거 |
| :--- | :--- | :--- | :--- |
| **GDPR 삭제권 요청 또는 계약 해지 시 전 세계 백업/스냅샷 포함 완전 폐기** | 파일 삭제(`rm`) 또는 표준 덮어쓰기 | **`Crypto-shredding`** (데이터 암호화 키 KEK/DEK 영구 파기) | 멀티테넌트 분산 블록/스냅샷 물리 파쇄 불가 → NIST SP 800-88 Purge 충족 |
| **PCI-DSS 카드번호(PAN) 저장 시 클라우드 앱/DB 감사 범위 최소화** | 일반 AES 저장 암호화(TDE/SSE) | **`Tokenization`** (외부 고보안 Token Vault 분리) | 앱/DB에는 수학적 역산 불가능한 무작위 토큰만 저장되어 감사 범위 축소 |
| **기존 DB 컬럼(16자리 숫자 고정) 스키마 변경 없이 카드/주민번호 암호화** | SHA-256 해시 또는 AES-GCM(길이 증가) | **`FPE` (Format-Preserving Encryption)** | 원래 길이·문자 집합을 유지한 채 복호화 가능한 암호문 생성 |
| **권한 있는 클라우드 DBA가 고객 PII 컬럼 평문을 조회하지 못하게 차단** | Database **TDE** | **`Always Encrypted` / Client-Side Encryption** | TDE는 디스크 탈취만 방어; DBA 쿼리 메모리 평문 노출 막으려면 클라이언트 키 보유 필수 |
| **재택근무자가 비관리 개인 노트북(BYOD)으로 회사 SaaS 기밀 다운로드 시 실시간 차단** | 사내 Network DLP / CASB Forward Proxy | **`CASB Reverse Proxy`** (IdP SSO 연동 인라인 제어) | 에이전트 설치 없이 모든 외부 브라우저 세션을 프록시로 경유시켜 다운로드 차단 |
| **이미 외부 파트너 USB로 반출된 기밀 PDF 문서의 인쇄 차단 및 만료 후 원격 회수** | Network/Endpoint DLP | **`E-DRM / IRM`** (Persistent Data Protection) | 파일 자체에 암호화·권한 정책이 내장되어 조직 경계 밖에서도 사후 철회 가능 |
| **미국 CLOUD Act 역외 영장에서도 클라우드 보관 기밀 데이터의 복호화 원천 차단** | CSP-Managed KMS / 일반 BYOK | **`HYOK` (Hold Your Own Key / External Key Store)** | 키가 고객 온프레미스 HSM에만 상주하여 CSP 메모리에 평문 키가 반입되지 않음 |

#### 클라우드 데이터 유출 RCA (Root Cause Analysis) 2대 패턴
1. **패턴 A — 스냅샷 및 백업 잔류 유출**: 프로덕션 Object Storage는 암호화와 `Public Access Block`을 켰으나, 개발자가 트러블슈팅용으로 떠둔 **Block Volume Snapshot**에 `AllUsers` 읽기 권한을 실수로 부여해 전체 DB 볼륨이 유출됨.
   - **대응**: Volume Snapshot 자동 암호화 강제 + 퍼블릭 스냅샷 공유 차단 가드레일(CSPM/SCP) + 생성 시 자동 데이터 분류 태깅.
2. **패턴 B — `COMPLIANCE` vs `GOVERNANCE` WORM 오해**: WORM Object Lock을 `GOVERNANCE` 모드로 걸어두었다가 침해된 관리자 계정이 `s3:BypassGovernanceRetention` 권한으로 감사 로그를 삭제함.
   - **대응**: 법적 규제 및 랜섬웨어 최종 방어선은 루트도 우회할 수 없는 **`COMPLIANCE` 모드**여야 합니다.

---

### 4.2 [심화 Case Study] 헬스케어·결제 복합 클라우드 데이터 파이프라인 & 키 수명주기 설계

대형 디지털 헬스케어·결제 플랫폼이 **① 환자 진료 기록(PHI — HIPAA/GDPR 대상)의 안전한 저장 및 7년 보존 후 완전 폐기**, **② 신용카드 결제 정보(PAN — PCI-DSS 대상)의 클라우드 앱 처리**, **③ 외부 연구 기관과의 비식별 임상 통계 공동 분석**을 동시에 요구하는 상황을 설계해 봅시다.

1. **결제 데이터 (`PCI-DSS`) 처리 — Tokenization 아키텍처**:
   - 클라우드 웹/모바일 앱과 데이터 레이크에는 절대 실제 16자리 카드번호(PAN)를 저장하지 않습니다.
   - 결제 게이트웨이 경계에서 PAN을 수신하는 즉시 분리된 CDE(Cardholder Data Environment) 내 **Token Vault**에서 무작위 토큰(예: `tok_9f8a2b...`)으로 치환하고, 클라우드 DB/분석 파이프라인 전체에는 토큰만 흘려보내 PCI-DSS 감사 범위를 극소화합니다.
2. **환자 PHI 보관 & 삭제권 (`GDPR Right to Erasure` vs `7년 보관 의무`)**:
   - 활성 및 보존 데이터는 고객이 생성한 키(**BYOK** 또는 **HYOK**)로 AES-256 Envelope Encryption(데이터 키 DEK + 마스터 키 KEK)하여 저장하고, 감사 증적용 파일은 **WORM `COMPLIANCE` Object Lock**으로 보호합니다.
   - 보관 기한이 만료되거나 적법한 삭제 요청이 승인되면, 모든 가용영역 백업과 스냅샷에 흩어진 데이터를 물리 파쇄하는 대신 해당 환자/테넌트의 **DEK/KEK를 KMS/HSM에서 영구 파기(`Crypto-shredding`)**하여 NIST SP 800-88 Purge 수준으로 즉시 복구 불능화합니다.
3. **외부 공동 연구 — 진짜 `Anonymization` vs `Confidential Computing` 결합**:
   - 단순 이름/주민번호만 지우는 **가명화(Pseudonymization)**는 희귀질환 나이·우편번호·진료일 조합으로 재식별될 수 있어 여전히 GDPR 규제 대상입니다.
   - 따라서 통계 데이터셋은 $k$-익명성/차등 프라이버시(Differential Privacy) 기반 **영구 익명화(Anonymization)**를 적용하거나, 원본 결합이 불가피할 때는 **Hardware TEE (Confidential Computing)** 내부에서 양 기관의 암호화 데이터를 연산 후 통계 결과만 방출합니다.
4. **지속적 DLP & CASB 결합**:
   - 직원이 사내 PC에서 데이터를 꺼낼 때는 **Endpoint DLP**, 클라우드 SaaS에 비관리 BYOD 단말로 접속할 때는 **CASB Reverse Proxy**, 이미 S3/ADLS에 쌓인 미분류 Dark Data는 **Storage Discovery API DLP**로 3중 방어합니다.

---

## 5. Domain 2 실전 시험 함정 Top 5 요약

1. **"클라우드 고객이 계약 종료 시 모든 데이터가 물리적으로 파쇄(Destroy)되기를 원한다"** → ❌ 멀티테넌트 스토리지에서는 물리 파쇄 불가! **`Crypto-shredding` (암호화 키 영구 파기 — NIST 800-88 Purge)**이 정답입니다.
2. **"Database TDE(Transparent Data Encryption)를 적용해 악의적 DBA가 고객 주민번호를 `SELECT`하지 못하게 막는다"** → ❌ TDE는 디스크/백업 파일 유출만 막을 뿐, DB 메모리 내 쿼리와 DBA 조회는 평문입니다! **Always Encrypted / Client-Side Encryption / Column Tokenization**이 필요합니다.
3. **"데이터를 가명화(Pseudonymization)했으므로 GDPR 개인정보 규제 대상에서 완전히 벗어난다"** → ❌ 추가 정보와 결합해 재식별 가능하므로 **여전히 GDPR 규제 대상**입니다. 오직 재식별 불가한 **익명화(Anonymization)**만 면제됩니다.
4. **"비관리 개인 단말(BYOD)이 에이전트 설치 없이 회사 SaaS에 접속할 때 민감 파일 다운로드를 실시간 차단하라"** → ❌ Forward Proxy는 에이전트 필요, API 모드는 다운로드 후 사후 탐지! IdP 연동 인라인 **`CASB Reverse Proxy`** 모드가 정답입니다.
5. **"Git 저장소에 API 키가 실수로 커밋·푸시되어 `git rebase`로 히스토리를 지웠으니 안전하다"** → ❌ 이미 봇이 스크래핑했거나 캐시되었을 수 있으므로 **반드시 즉시 해당 API 키를 폐기(Revoke)하고 재발급**해야 합니다.

---

## 6. CCSP Domain 2 고난도 시나리오 오답 소거 드릴 (Decision Drills)

* **Drill 1 (데이터 수명주기 단계별 최우선 통제)**: 직원이 영업 제안서 PDF를 생성한 뒤 클라우드 드라이브에 올렸고, 3개월 뒤 경쟁사 이직을 앞두고 개인 Gmail로 반출하려 한다. 어떤 단계에서 어떤 조합이 막아주는가?
  - **정답**: `Create` 단계의 **자동 데이터 분류(Confidential 태깅)**가 선행되어야 `Use/Share` 단계의 **Network/Endpoint DLP + CASB + E-DRM(외부 유출 후에도 파일 열람 철회)**가 자동 발동합니다.
* **Drill 2 (Bit-Splitting / Secret Sharing — 분할 지식)**: 극고위험 클라우드 마스터 키(KEK)를 복구하거나 삭제할 때 단일 임원 1명이 악의적으로 단독 실행하지 못하게 막으려면?
  - **정답**: **Split Knowledge & Dual Control (Shamir's Secret Sharing: M-of-N 쿼럼)** — 예: 5명의 임원 중 최소 3명의 HSM 스마트카드 키 조각이 동시에 모여야 마스터 키 복구/파기가 가능하도록 직무 분리(Separation of Duties)를 설계합니다.
* **Drill 3 (클라우드 검색 기능 vs 암호화 트레이드오프)**: 고객이 SaaS 클라우드 이메일/문서 검색(Full-text Search) 기능을 100% 유지하면서도 CSP 관리자가 키를 무단 접근하지 못하게 하려면 BYOK와 HYOK 중 무엇을 택해야 하는가?
  - **정답**: **BYOK (Bring Your Own Key)**. HYOK는 키가 클라우드로 전혀 반입되지 않아 CSP 서버 측 인덱싱/전체 검색 기능이 깨지지만, BYOK는 고객이 생성·통제·즉시 철회권을 쥐면서도 클라우드 HSM 내부 연동 검색 기능을 유지할 수 있습니다.
* **Drill 4 (Ephemeral vs Object Storage 잔류 데이터)**: IaaS VM 종료 시 로컬 임시 NVMe 스크래치 디스크에 저장되었던 임시 결제 캐시 파일이 타 테넌트에게 노출되는 위협(`Object Reuse`)을 어떻게 막는가?
  - **정답**: 민감 데이터는 가급적 임시 디스크에 쓰지 않되, 불가피할 경우 OS/볼륨 레벨 **임시 디스크 암호화**와 종료 시 **하이퍼바이저 메모리/디스크 블록 Zeroing** 보증을 확인해야 합니다.
* **Drill 5 (Dynamic vs Static Data Masking)**: 개발/QA 팀에게 프로덕션 DB의 스키마와 분포는 유지하되 실제 고객 이름·전화번호가 복구 불가능한 가짜 값으로 치환된 테스트 DB를 제공하려면?
  - **정답**: **Static Data Masking (정적 마스킹)** — 비프로덕션 환경에 복제본을 넘기기 전 영구 치환(Irreversible Substitution)하여 개발자가 실제 고객 PII를 조회할 가능성을 원천 차단합니다(Dynamic Masking은 프로덕션 실시간 화면 가림용).

---

## 7. 공식 문서 레퍼런스
- [NIST SP 800-88 Rev.1 — Guidelines for Media Sanitization (Cryptographic Erase)](https://csrc.nist.gov/publications/detail/sp/800-88/rev-1/final)
- [CSA Security Guidance — Data Security Lifecycle & Key Management](https://cloudsecurityalliance.org/)
- [PCI Security Standards Council — Tokenization Guidelines](https://www.pcisecuritystandards.org/)
