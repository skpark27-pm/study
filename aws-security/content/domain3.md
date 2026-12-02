# Domain 3: 인프라 · 네트워크 · 엣지 보안 (18%)

![AWS SCS-C03 Network Defense](images/02_aws_sec_network.svg)

- **VPC Endpoint Policy 유출 방어**: `aws:PrincipalOrgID` + `aws:ResourceOrgID` 조건으로 프라이빗 서브넷 EC2가 공격자 외부 S3 버킷으로 데이터를 반출하는 경로를 차단합니다.
- **VPC Lattice**(L7 서비스 간 IAM 인증 메시, 피어링 불필요) vs **PrivateLink**(L4 사설 ENI) vs **Gateway Endpoint**(S3/DynamoDB 무료).
