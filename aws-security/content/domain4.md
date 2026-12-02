# Domain 5: 데이터 보호 · KMS · 시크릿 · PKI (18%)

- **KMS Key Policy**: 모든 CMK는 Key Policy에서 계정 루트(`:root`)에 위임해야 IAM 정책이 작동합니다.
- **S3 Object Lock (WORM)**: **Governance Mode**(특수 권한으로 우회 가능) vs **Compliance Mode**(보존 기간 내 **루트 계정도 절대 삭제 불가**).
- **Secrets Manager**(RDS 자동 로테이션 내장) vs **SSM Parameter Store**(저비용/무료, 자동 로테이션 미내장).
