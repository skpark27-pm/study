# 🛡️ Domain 3: 보안 · SRE 관측성 & 클라우드 FinOps

> **Google SRE 철학(SLI/SLO · Error Budget)과 VPC-SC 제로트러스트, 그리고 CUD/Spot VMs 비용 공학**  
> 공식 참조: [Cloud Logging](https://cloud.google.com/logging/docs) · [Cloud Monitoring](https://cloud.google.com/monitoring/docs) · [CUDs](https://cloud.google.com/compute/docs/instances/signing-up-committed-use-discounts) · [Spot VMs](https://cloud.google.com/compute/docs/instances/spot)

---

## 1. Google Cloud Observability & FinOps 통합 구조

<figure class="textbook-figure">
  <img src="./assets/images/06_gcp_observability_finops.svg" alt="Google Cloud Observability (SRE/SLO) 및 FinOps 비용 최적화" />
  <figcaption><strong>[그림 6]</strong> Cloud Logging(BigQuery Log Analytics) · Monitoring(SLO/Error Budget) · Trace · Profiler 관측성 스택과 CUDs(70%↓) · Spot VMs(91%↓) FinOps 전략</figcaption>
</figure>

---

## 2. 보안 & 컴플라이언스 핵심 패턴 (HIPAA · PCI-DSS · 공급망 보안)

1. **VPC Service Controls (VPC-SC) — 데이터 반출 최종 방어선**: IAM 권한이 과다하거나 키가 유출되더라도, 보안 경계(Perimeter) 내부의 BigQuery·GCS 데이터를 외부 인터넷이나 비인가 프로젝트로 복사(`bq extract`, `gsutil cp`)하는 행위를 API 게이트웨이 레벨에서 차단합니다.
2. **Workload Identity Federation (장기 키 제거)**: GitHub Actions, AWS, 온프레미스에서 GCP에 접근할 때 유출 위험이 큰 Service Account JSON 키 파일을 다운로드하지 않고 OIDC 단기 토큰 교환으로 안전하게 인증합니다.
3. **소프트웨어 공급망 보안 (Binary Authorization + Artifact Analysis)**: CI 파이프라인에서 취약점 스캔과 암호화 서명(Attestation)을 통과한 컨테이너 이미지만 GKE 프로덕션 클러스터에 배포되도록 강제합니다.
4. **CMEK (Customer-Managed Encryption Keys) & Sensitive Data Protection**: HIPAA/금융 규제 시 Cloud KMS CMEK로 저장 암호화 키를 직접 통제하고, Sensitive Data Protection(구 Cloud DLP)으로 BigQuery·GCS 적재 전 PII를 자동 비식별화(Masking/Tokenization)합니다.

---

## 3. SRE 운영 우수성 & FinOps 3대 레버

- **SRE 핵심 공식**: **SLI**(실측 지표: 200 응답 비율, P99 지연) → **SLO**(목표: 99.9%) → **Error Budget**(허용 오류 예산: 월 0.1% ≈ 43분). 오류 예산이 소진되면 신규 기능 배포를 멈추고 안정성 작업에 집중합니다.
- **Cloud Emulators**: Spanner, Bigtable, Pub/Sub, Firestore를 로컬 개발자 노트북에서 무료 에뮬레이터로 테스트해 개발 환경 비용과 피드백 루프를 단축합니다.
- **FinOps 3대 핵심 레버**:
  1. **Committed Use Discounts (CUDs, 최대 70%↓)**: 상시 베이스라인 워크로드에 1/3년 Resource-based 또는 Flexible Spend-based CUD 적용.
  2. **Spot VMs (최대 91%↓)**: 중단 허용 배치·렌더링·체크포인트 ML 학습에 적용 *(주의: CUD와 중복 불가)*.
  3. **Billing Export to BigQuery + Labels**: 모든 리소스에 `team`/`product`/`env` 라벨을 강제하고, 상세 청구서를 BigQuery로 자동 내보내 Looker Studio로 단위 경제성(Unit Economics)을 추적합니다.
