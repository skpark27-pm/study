# 📖 AWS Security Specialty (`SCS-C03`) 대백과 용어사전

### RCP (Resource Control Policy)
AWS Organizations에서 S3·KMS·STS 등 지원 리소스의 최대 허용 권한 경계를 설정하는 정책. SCP와 달리 **조직 외부·익명 주체**의 리소스 접근까지 원천 차단합니다.

### KMS Key Policy & Grants
KMS CMK 접근에는 반드시 Key Policy 허용(또는 루트 위임을 통한 IAM 허용)이 필요하며, KMS Grants는 AWS 서비스 등에 임시·세밀한 키 권한을 동적으로 위임할 때 사용합니다.

### S3 Object Lock (Governance vs Compliance)
WORM 불변 스토리지 기능. Compliance 모드에서는 보존 기간 만료 전까지 AWS 루트 계정을 포함한 누구도 객체를 삭제하거나 기간을 단축할 수 없습니다.

### Confused Deputy (`aws:SourceArn` / `sts:ExternalId`)
권한이 높은 AWS 서비스나 제3자 SaaS가 공격자에 의해 악용되어 내 리소스에 접근하는 취약점. `aws:SourceArn`/`aws:SourceAccount` 및 `sts:ExternalId` 조건으로 방어합니다.

### VPC Lattice
복잡한 VPC 피어링·TGW 라우팅 없이 멀티 계정·VPC 간 L7 서비스 디스커버리와 IAM Auth Policy 기반 제로 트러스트 통신을 제공하는 애플리케이션 네트워킹 서비스입니다.
