# Domain 4 & 6: IAM 정책 평가, SCP/RCP 및 거버넌스 (34%)

## `SCS-C03` 필수 구분: SCP vs RCP vs Permission Boundary
- **SCP**: Organizations 멤버 계정의 **IAM 주체(Principal)** 최대 권한 경계. (외부 계정 요청에는 미적용)
- **RCP (Resource Control Policy)**: Organizations 내 **리소스(S3·KMS·STS·SQS·Secrets Manager)** 측 최대 경계 — **외부·익명 주체의 접근까지 `aws:PrincipalOrgID`로 일괄 차단!**
- **Permission Boundary**: 특정 IAM User/Role 1개에 붙이는 최대 권한 상한.
- **Confused Deputy 방어**: AWS 서비스는 `aws:SourceArn`/`aws:SourceAccount`, 제3자 SaaS는 `sts:ExternalId`.
