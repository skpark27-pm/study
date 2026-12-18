# 💻 Domain 2: 컴퓨트 · 스토리지 · 데이터베이스 아키텍처 (25%)

> **핵심 목표**: Google Cloud의 컴퓨트 스펙트럼(**GCE · GKE Autopilot/Standard · Cloud Run**)과 세계 최고 수준의 분산 데이터베이스 포트폴리오(**Cloud SQL · AlloyDB · Cloud Spanner · Bigtable · Firestore · BigQuery**)를 워크로드 특성에 맞게 100% 정확히 매칭합니다.

<figure class="textbook-figure">
  <img src="./assets/images/03_gcp_compute_db_decision.svg" alt="GCP 컴퓨트 및 데이터베이스 선택 매트릭스" />
  <figcaption><strong>[그림 3]</strong> GCP 컴퓨트(GCE / GKE Autopilot·Standard / Cloud Run) 및 데이터베이스(Cloud SQL / AlloyDB / Spanner / Bigtable / Firestore) 선택 의사결정 트리</figcaption>
</figure>

---

## 1. 컴퓨트 플랫폼 선택 의사결정 매트릭스

| 서비스 | 추상화 수준 | Scale-to-Zero | GPU / 특수 커널 | 대표 최적 워크로드 |
| :--- | :---: | :---: | :---: | :--- |
| **Compute Engine (GCE)** | IaaS (VM) | X (MIG 오토스케일) | **O (완전 제어)** | 레거시 리프트앤시프트, 커스텀 OS/커널, SAP/Windows, **Spot VM (최대 91% 할인)** 배치 |
| **GKE Autopilot** | 관리형 K8s (Pod 단위 과금) | Pod 축소 가능 | 제한적 (표준 GPU) | **운영 부담 최소화가 목표인 프로덕션 K8s 마이크로서비스** (구글이 노드·보안 관리) |
| **GKE Standard** | 관리형 K8s (노드 제어) | Cluster Autoscaler | **O (특수 GPU/TPU/DaemonSet)** | 대규모 커스텀 네트워킹, 특권 데몬셋, ML 분산 학습 클러스터 |
| **Cloud Run** | 서버리스 컨테이너 | **O (0으로 축소)** | **O (서버리스 GPU)** | Stateless HTTP/gRPC API, 웹훅, Eventarc 이벤트 처리, 트래픽 급변 앱 |
| **Cloud Run functions** | FaaS (단일 함수) | **O** | X | 경량 이벤트 글루 코드 (GCS 업로드 트리거, Pub/Sub 경량 변환) |

### 1.1 GCE 비용 & 가용성 핵심 기능
- **Live Migration**: 호스트 물리 서버의 커널 패치나 유지보수 시 **VM을 끄지 않고 메모리 상태를 다른 호스트로 실시간 이관** (단, GPU/Local SSD/Spot VM은 Live Migration 불가 → `TERMINATE` 설정).
- **Preemptible / Spot VM**: 유휴 용량을 최대 **60~91% 할인**으로 사용 (선점 시 30초 전 SIGTERM 통지). **MIG(Managed Instance Group)** 나 **Batch / Dataproc Secondary Worker** 와 결합해 내결함성 대량 연산에 활용.

---

## 2. 데이터베이스 선택 의사결정 트리 (시험 최다 빈출!)

```
[데이터가 구조화된 관계형(SQL / ACID)인가?]
  ├── YES ──▶ [글로벌 다중 리전 동시 쓰기(Horizontal Scale) + 99.999% SLA 필요?]
  │             ├── YES ──▶ Cloud Spanner (TrueTime 기반 분산 RDBMS)
  │             └── NO (단일 리전) ──▶ [고성능 PostgreSQL + 실시간 분석(HTAP) + 99.99% SLA?]
  │                                     ├── YES ──▶ AlloyDB for PostgreSQL
  │                                     └── NO  ──▶ Cloud SQL (MySQL / PG / SQL Server)
  └── NO (NoSQL / 분석)
        ├── [초저지연(<10ms) 대용량 시계열·IoT·피처 스토어·HBase 호환?] ──▶ Cloud Bigtable
        ├── [모바일/웹 실시간 동기화 · 오프라인 지원 문서 DB?] ──────────────▶ Firestore (Native Mode)
        ├── [밀리초 미만 인메모리 세션·캐시·리더보드?] ───────────────────▶ Memorystore (Redis/Valkey)
        └── [페타바이트급 OLAP SQL 데이터 웨어하우스?] ──────────────────▶ BigQuery
```

### 2.1 데이터베이스별 핵심 설계 포인트 & 시험 함정

| 데이터베이스 | 핵심 강점 및 한계 | 실전/시험 함정 (반드시 숙지!) |
| :--- | :--- | :--- |
| **Cloud Spanner** | TrueTime 원자시계 기반 **글로벌 강한 일관성** + 무제한 수평 확장 + 99.999% SLA | **단조 증가(Monotonically Increasing) PK(예: Auto-increment ID, Timestamp 선두)를 쓰면 단일 노드에 쓰기가 몰려 Hotspotting 발생!** → UUIDv4, Bit-reversed sequence 또는 해시 프리픽스 사용 필수! |
| **Cloud Bigtable** | 단일 노드당 초당 10,000 QPS, 페타바이트 확장, HBase API 호환 | **SQL JOIN이나 다중 행 ACID 트랜잭션 미지원!** Row Key 설계 시 Reverse Timestamp(`Long.MAX - ts`)나 `device_id#timestamp`를 써야 Hotspotting 방지. |
| **AlloyDB** | 스토리지-컴퓨팅 분리, 표준 PG 대비 4배 OLTP / 100배 OLAP(Columnar Engine) | PostgreSQL 100% 호환 + 99.99% SLA(유지보수 다운타임 <60초)가 필요할 때 Cloud SQL 대신 선택. |
| **Cloud SQL** | MySQL/PG/SQL Server 관리형 (최대 64TB) | **Cross-Region Read Replica**를 만들 수 있고 DR 시 수동 승격(Promote) 가능하나, 자동 Multi-Region Active-Active 쓰기는 불가. |

---

## 3. 스토리지 계층: Cloud Storage · Persistent Disk · Hyperdisk · Filestore

### 3.1 Cloud Storage (GCS) 클래스 & 수명주기
- **Standard** (빈번 접근) → **Nearline** (월 1회 이하, 30일 최소 보관) → **Coldline** (분기 1회 이하, 90일 최소 보관) → **Archive** (연 1회 이하, 365일 최소 보관).
- **핵심 특징**: 모든 클래스가 동일한 **밀리초(ms) 단위 즉시 첫 바이트 접근**을 지원합니다(AWS S3 Glacier처럼 수 시간 복원 대기 없음!). 접근 패턴이 예측 불가능하면 **Autoclass**를 켜서 자동 티어링합니다.
- **Object Versioning + Bucket Lock (Retention Policy)**: 랜섬웨어 및 규정 준수(WORM)를 위해 보존 기간 내 삭제/수정을 영구 잠금(`Lock`)합니다.

### 3.2 블록 & 파일 스토리지
- **Hyperdisk (Extreme / Balanced / Throughput)**: 차세대 블록 스토리지로, 디스크 용량과 독립적으로 **IOPS와 처리량(Throughput)을 동적 조절**할 수 있습니다.
- **Cloud Filestore**: GKE Pod들이 동시에 `ReadWriteMany(RWX)`로 마운트해야 하는 공유 POSIX NFS 파일 시스템이 필요할 때 사용합니다.


---

## 4. 실전 컴퓨트 · 스토리지 · DB 아키텍처 심화 패턴 & CLI Lab

### 4.1 GKE Autopilot vs Standard 네트워크 · 보안 · 비용 심층 비교

| 아키텍처 요소 | GKE Autopilot (Google 완전 관리) | GKE Standard (사용자 노드풀 제어) |
| :--- | :--- | :--- |
| **과금 단위** | 실행 중인 **Pod의 CPU/Memory/Ephemeral Storage 요청량(Requests)** | **노드 VM 전체 용량** (빈 공간이 남아도 VM 전체 과금) |
| **보안 기본값** | **Workload Identity, Shielded Nodes, Rootless, 특권 컨테이너(`privileged`) 기본 차단** | 수동 설정 필요 (특수 eBPF/커널 모듈 필요 시 선택) |
| **업그레이드 & 오토스케일** | Node Auto-Provisioning + 자동 보안 패치 완전 자동 | Cluster Autoscaler / Node Auto-Provisioning 수동 구성 |
| **GPU / TPU 지원** | 표준 GPU (`nvidia-tesla-t4`, `l4`, `a100`) Pod 어노테이션으로 요청 | 커스텀 GPU/TPU 토폴로지, MIG 파티셔닝, 특수 드라이버 |

### 4.2 Cloud Run 트래픽 분할(Canary) · VPC Egress · 최소 인스턴스 Lab

```bash
# 1. Cloud Run 서비스 배포: 최소 인스턴스 1개(Cold Start 제거) + Direct VPC Egress + Secret Manager 연동
gcloud run deploy payment-api \
  --image=asia-northeast3-docker.pkg.dev/my-proj/app/payment:v2.1.0 \
  --region=asia-northeast3 \
  --min-instances=1 \
  --max-instances=100 \
  --concurrency=80 \
  --vpc-egress=private-ranges-only \
  --network=shared-vpc-prod \
  --subnet=asia-ne3-run-subnet \
  --set-secrets="DB_PASS=projects/123456/secrets/prod-db-pass:latest" \
  --no-allow-unauthenticated

# 2. 무중단 Canary 배포 (신규 리비전 v2에 10% 트래픽만 할당 후 검증)
gcloud run services update-traffic payment-api \
  --region=asia-northeast3 \
  --to-revisions=payment-api-00002-xyz=10,payment-api-00001-abc=90
```

### 4.3 Cloud Storage 성능 최적화 & Signed URL / HMAC 키
- **대용량 병렬 전송**: `gcloud storage cp -r` (구 `gsutil -m cp` 대체 — 다중 스레드/프로세스 자동 병렬화로 최대 10배 빠름) + **Composite Upload**로 단일 대용량 파일을 조각내 병렬 업로드.
- **S3 호환 마이그레이션**: 기존 AWS S3 SDK 코드를 당장 고치기 어려울 때 GCS의 **S3 Interoperability (HMAC Keys)** 를 활성화해 엔드포인트(`storage.googleapis.com`)만 교체해 즉시 전환합니다.
- **Signed URL**: 로그인 없는 외부 사용자에게 특정 GCS 객체의 15분 한정 업로드/다운로드 권한을 부여할 때 Service Account 서명 기반 Signed URL을 발급합니다.


---

## 5. 실전 GCP 데이터베이스 · 스토리지 트러블슈팅 & 마이그레이션 의사결정

| 장애 / 요구사항 시나리오 | 원인 진단 & GCP 정석 해법 |
| :--- | :--- |
| **Cloud Spanner CPU 100% 및 쓰기 지연 급증** | 단조 증가 기본 키(`AUTO_INCREMENT` 또는 `TIMESTAMP` 선두)로 인한 **Hotspotting** → `UUIDv4` 또는 `Bit-Reversed Sequence`로 스키마 재설계! |
| **Cloud Bigtable 특정 노드만 과부하** | `Row Key` 설계 오류(예: 날짜 선두) → **Reverse Timestamp (`Long.MAX_VALUE - ts`)** 또는 **`device_id#reverse_ts`** 로 키 분산 |
| **GKE 파드가 Cloud Storage에 접근 시 `403 Forbidden`** | GKE 노드의 기본 Compute Service Account 권한에 의존하지 말고 **GKE Workload Identity** 로 K8s SA ↔ GCP SA 매핑 |
| **Cloud SQL 64TB 한계 임박 및 99.99% SLA 필요** | **AlloyDB for PostgreSQL** 로 온라인 마이그레이션(DMS) 또는 글로벌 분산이 필요하면 **Cloud Spanner** |
