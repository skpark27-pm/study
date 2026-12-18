# 🛡️ Domain 3: 보안 컴플라이언스 · SRE 관측성 · FinOps 및 CI/CD (25%)

> **핵심 목표**: Google Cloud의 SRE 문화(**SLI/SLO/Error Budget**), Observability 3축, **CMEK/EKM/Confidential Computing**, **Binary Authorization** 공급망 보안, 무중단 배포(**Cloud Deploy**), 그리고 **FinOps** 비용 최적화 전략을 실전 수준으로 마스터합니다.

<figure class="textbook-figure">
  <img src="./assets/images/06_gcp_observability_finops.svg" alt="Google Cloud Observability (SRE/SLO) 및 FinOps 비용 최적화" />
  <figcaption><strong>[그림 4]</strong> Google Cloud Observability(Monitoring/Logging/Trace), SRE Error Budget, Binary Authorization 및 FinOps 비용 거버넌스 파이프라인</figcaption>
</figure>

---

## 1. SRE 원칙: SLI · SLO · SLA · Error Budget

| 개념 | 정의 | 실무 및 시험 적용 |
| :--- | :--- | :--- |
| **SLI (Service Level Indicator)** | 서비스 품질을 측정하는 **정량적 지표** | 예: `HTTP 200 응답 비율`, `P99 지연시간 < 250ms` |
| **SLO (Service Level Objective)** | 내부 엔지니어링 팀이 지향하는 **목표 달성치** | 예: `30일간 99.95% 가용성` (**항상 외부 SLA보다 엄격!**) |
| **SLA (Service Level Agreement)** | 고객과 맺은 **법적/금전적 배상 기준 계약** | 예: `99.9% 미만 시 크레딧 환불` |
| **Error Budget (오류 예산)** | `100% - SLO`로 허용된 실패 여유분 | 99.95% SLO면 0.05%(월 ~21.6분) 실패 허용. **예산 소진 시 신규 기능 배포 동결(Freeze)하고 안정화 작업만 수행!** |

---

## 2. Cloud Observability · Audit Logs · 암호화(CMEK/EKM)

### 2.1 Cloud Logging & Audit Logs
* **Admin Activity Logs**: 리소스 생성/삭제, IAM 정책 변경 기록 — **항상 활성화, 무료, 400일 보관**.
* **Data Access Logs**: BigQuery 쿼리, GCS 객체 읽기(`storage.objects.get`) 기록 — **기본 비활성화(BigQuery만 예외로 일부 활성)**, 활성화 시 대용량 로그 비용 발생 주의!
* **Log Router (Sinks)**: 규제상 7년 장기 보관이 필요하면 **Cloud Storage(Archive Class + Bucket Lock)** 로, 보안/BI SQL 분석은 **BigQuery**로, 외부 SIEM(Splunk/Datadog) 연동은 **Pub/Sub**으로 라우팅합니다.

### 2.2 데이터 암호화 4단계 & Confidential Computing
1. **Google-managed keys (GMEK)**: 기본 자동 암호화 (AES-256).
2. **CMEK (Customer-Managed Encryption Keys)**: Cloud KMS에서 키 생성·순환 주기·폐기 권한을 고객이 직접 제어.
3. **CSEK (Customer-Supplied Encryption Keys)**: 고객이 온프렘에 키를 보유하고 API 호출 시마다 전달 (GCE/GCS 한정).
4. **Cloud EKM (External Key Manager)**: 키 물질 자체가 외부 서드파티 KMS(Thales, Fortanix)에 있어 Google 인프라 내부에 키가 절대 저장되지 않음.
5. **Confidential Computing (Confidential VM / GKE)**: 저장(At-rest)·전송(In-transit)을 넘어 **메모리 실행 중(In-use)** 데이터까지 AMD SEV / Intel TDX 하드웨어 암호화로 보호.

---

## 3. CI/CD 공급망 보안 & 무중단 배포 아키텍처

```
[Git Push] ──▶ [Cloud Build] ──▶ [Artifact Registry] ──▶ [Vulnerability Scan]
                                                                 │ (통과 시 서명)
                                                                 ▼
[GKE / Cloud Run] ◀── [Cloud Deploy (Canary 10%→100%)] ◀── [Binary Authorization Attestor]
```

* **Binary Authorization**: GKE/Cloud Run 배포 직전 Admission Controller에서 **신뢰할 수 있는 서명(Attestation)** 이 없는 이미지나 치명적 CVE가 있는 이미지의 실행을 차단합니다.
* **Cloud Deploy**: 개발 → 스테이징 → 프로덕션 승격(Promotion), 수동 승인 게이트, 그리고 **Canary / Blue-Green 롤아웃**을 선언적으로 관리합니다.

---

## 4. FinOps 비용 최적화 & 마이그레이션 도구

| 최적화 영역 | 핵심 도구 / 전략 | 절감 효과 및 시험 함정 |
| :--- | :--- | :--- |
| **컴퓨트 약정** | **Committed Use Discounts (CUD)**: Resource-based(vCPU/RAM) vs Spend-based(Cloud Run/AlloyDB) | 1년/3년 약정으로 **최대 57~70% 절감**. 비정규 배치는 **Spot VM (최대 91% 절감)** |
| **빅데이터 쿼리** | **BigQuery Partitioning + Clustering** + **Slots(Editions)** | `SELECT *` 금지! 날짜 파티션 필터링 + 필요한 컬럼만 조회해 스캔 바이트 90%+ 절감 |
| **스토리지/네트워크** | **GCS Autoclass**, 동일 리전 내 VM-GCS 통신 (무료), NAT 대신 Private Google Access | **Cross-Region Egress**와 Cloud NAT 대용량 트래픽 비용 주의! |
| **사전/자동 통제** | **Billing Export to BigQuery** + Budget Alerts(Pub/Sub → Cloud Run 자동 차단) + **Recommender** | 유휴 VM·과다 할당 디스크·미사용 IP는 Active Assist Recommender로 자동 식별 |
