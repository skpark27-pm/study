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

---

## 6. 컴퓨트 플랫폼 심층 의사결정 매트릭스 (MIG · Spot · Sole-Tenant · Cloud Batch · Cloud Run)

### 6.1 워크로드별 컴퓨트 스펙트럼 정밀 비교

| 플랫폼 | 상태 유지 & 실행 한계 | 오토스케일링 메커니즘 | 특수 하드웨어 / 라이선스 | 최적 적용 아키텍처 |
| :--- | :--- | :--- | :--- | :--- |
| **GCE MIG (Stateless/Stateful)** | 무제한 실행, 디스크/이름 보존 가능(Stateful MIG) | CPU/LB 사용률/Cloud Monitoring 커스텀 메트릭, Multi-zone 자동 복구 | GPU, TPU, Local SSD, **Sole-Tenant Nodes (BYOL)** | 레거시 ERP, 고정 라이선스(Windows/Oracle BYOL), Autohealing 클러스터 |
| **Cloud Batch** | 대량 배치 Job (완료 후 VM 자동 종료) | 작업 큐 깊이 기반 자동 프로비저닝 & **Spot VM 자동 재시도** | GPU/TPU, 대용량 Local SSD, HPC MPI | 유전체 분석, 3D 렌더링, 대규모 Monte Carlo 시뮬레이션 |
| **GKE Autopilot** | 장기 실행 컨테이너 + StatefulSet(PD/Filestore) | HPA(Pod) + NAP(Node 자동 프로비저닝, Pod 단위 과금) | 표준 GPU(T4/L4/A100), Arm(Tau T2A) | 운영 인력 최소화가 필요한 프로덕션 마이크로서비스 |
| **GKE Standard** | 장기 실행 + 커널/네트워크 완전 제어 | HPA/VPA + Cluster Autoscaler / NAP | 커스텀 GPU/TPU 토폴로지, Privileged DaemonSet | eBPF 보안 에이전트, 대규모 AI 학습 클러스터, 게임 서버(Agones) |
| **Cloud Run** | HTTP/gRPC **최대 60분** 타임아웃 (Jobs는 24시간) | 요청 동시성(Concurrency) 기반 **0 → N 밀리초 확장** | **서버리스 GPU (L4)** 지원 | 웹 API, BFF, Eventarc 이벤트 소비자, 비동기 백그라운드 Jobs |
| **Cloud Run functions (2nd gen)** | HTTP 60분 / 이벤트 기반 **9분(540초)** | Cloud Run 인프라 기반 동시성 처리(최대 1,000 동시 요청) | X | 경량 이벤트 글루 코드(GCS/Pub/Sub/Firestore 트리거) |

### 6.2 GCE MIG Stateful vs Stateless · Sole-Tenant Nodes 실무 패턴
* **Regional MIG + Autohealing**: 단일 존 장애에도 견디려면 3개 이상 Zone에 인스턴스를 분산하는 **Regional MIG**를 구성하고, TCP 포트 체크가 아닌 실제 HTTP `/healthz` 엔드포인트를 검사하는 **Application Health Check**(`--initial-delay=300` 설정으로 부팅 중 오탐 재시작 방지!)를 연결합니다.
* **Sole-Tenant Nodes (단독 테넌트 노드)**:
  * 물리 서버 한 대를 고객 전용으로 점유하여 **규정 준수(물리적 격리)** 나 **소켓/코어 기반 기존 상용 소프트웨어 라이선스(BYOL: Windows Server Datacenter, SQL Server, Oracle)** 비용을 절감할 때 사용합니다.
  * `Maintenance Policy`: 호스트 OS 라이선스 추적을 위해 `restart-in-place` 또는 `migrate-within-node-group`을 선택합니다.

> **🎯 실전/시험 함정**:
> 1. **Local SSD**가 장착된 GCE VM은 물리 호스트에 직결된 NVMe 디스크이므로 **Live Migration이 불가능**하며(`on-host-maintenance=TERMINATE`), VM 중지(Stop) 시 데이터가 영구 소실됩니다(임시 스크래치/캐시 전용!).
> 2. **Cloud Run Cold Start 제거**: 지연 민감형 API는 `--min-instances=1` 이상으로 설정해 인스턴스를 상시 Warm 유지하고, 비용을 아끼려면 `--cpu-throttling`(기본값, 요청 처리 중에만 CPU 할당) vs 백그라운드 스레드 필요 시 `--no-cpu-throttling`(CPU 상시 할당)을 구분합니다.

---

## 7. GKE 프로덕션 아키텍처 심화 (VPC-Native · Private Cluster · Workload Identity · Binary Auth · Gateway API)

### 7.1 프로덕션 보안 & 네트워킹 4대 표준
1. **VPC-Native Cluster (Alias IP)**: Pod IP와 Service IP를 VPC의 **Secondary IP Ranges**에서 직접 할당합니다.
   * **장점**: Route-based 클러스터(구형)와 달리 VPC 라우팅 테이블 한계(100~200개 노드 한계)에 걸리지 않으며, **Cloud LB가 GKE Pod IP로 직접 트래픽을 쏘는 Container-Native Load Balancing(NEG)** 과 Cloud SQL Private IP/PSC 연동이 가능합니다.
2. **Private Cluster + Master Authorized Networks**:
   * `--enable-private-nodes`로 모든 Worker Node에서 공인 IP를 제거하고(인터넷 아웃바운드는 **Cloud NAT** 사용), Control Plane(API Server) 접근은 `--enable-master-authorized-networks`로 사내 VPN/Bastion/CI Runner IP 대역만 허용합니다.
3. **Workload Identity Federation for GKE**: Pod가 노드의 Compute Engine 기본 서비스 계정을 물려받지 않도록 K8s `ServiceAccount`와 GCP `ServiceAccount`를 1:1 바인딩합니다.
4. **Gateway API (GKE Ingress 대체 차세대 표준)**: `GatewayClass` (`gke-l7-global-external-managed` 또는 멀티클러스터용 `gke-l7-global-external-managed-mc`)와 `HTTPRoute`를 통해 가중치 기반 Canary 트래픽 분할, 헤더 라우팅, 팀별 라우팅 분리를 네이티브로 구현합니다.

```bash
# 1. VPC-Native + Private + Workload Identity + Binary Authorization 활성화 GKE 클러스터 생성
gcloud container clusters create prod-gke-seoul \
  --region=asia-northeast3 \
  --network=projects/host-proj/global/networks/shared-vpc-prod \
  --subnetwork=projects/host-proj/regions/asia-northeast3/subnetworks/gke-nodes-subnet \
  --enable-ip-alias \
  --cluster-secondary-range-name=gke-pods-cidr \
  --services-secondary-range-name=gke-services-cidr \
  --enable-private-nodes \
  --master-ipv4-cidr=172.16.0.0/28 \
  --enable-master-authorized-networks \
  --master-authorized-networks=10.0.0.0/8 \
  --workload-pool=service-proj.svc.id.goog \
  --binauthz-evaluation-mode=PROJECT_SINGLETON_POLICY_ENFORCE \
  --enable-shielded-nodes

# 2. K8s ServiceAccount <-> GCP ServiceAccount Workload Identity 바인딩
gcloud iam service-accounts add-iam-policy-binding \
  order-app-gcp-sa@service-proj.iam.gserviceaccount.com \
  --role="roles/iam.workloadIdentityUser" \
  --member="serviceAccount:service-proj.svc.id.goog[prod-ns/order-ksa]"

kubectl annotate serviceaccount order-ksa -n prod-ns \
  iam.gke.io/gcp-service-account=order-app-gcp-sa@service-proj.iam.gserviceaccount.com
```

### 7.2 Binary Authorization Policy YAML 예시

```yaml
# 허용된 Attestor 서명이 없는 이미지 및 치명적 취약점 이미지 차단
globalPolicyEvaluationMode: ENABLE
defaultAdmissionRule:
  evaluationMode: REQUIRE_ATTESTATION
  enforcementMode: ENFORCED_BLOCK_AND_AUDIT_LOG
  requireAttestationsBy:
    - projects/sec-proj/attestors/vulnz-verified-attestor
admissionWhitelistPatterns:
  - namePattern: "gcr.io/gke-release/*"
  - namePattern: "asia-northeast3-docker.pkg.dev/shared-infra/base/*"
```

> **🎯 실전/시험 함정**:
> * **GKE Pod CIDR 고갈**: 노드당 기본 `/24`(최대 110 Pod)를 할당하므로, 노드가 늘어날 때 Secondary CIDR(`/18` 등)이 부족하면 오토스케일링이 실패합니다 → `--max-pods-per-node=32` 또는 **Multi-pod CIDR** 추가, 그리고 **GKE Autopilot**은 기본적으로 VPC-Native + Workload Identity + Shielded Nodes가 강제 활성화됩니다.

---

## 8. Cloud Spanner 심층 해부: TrueTime · Interleaved Tables · Hotspotting 방지 · Multi-Region

### 8.1 TrueTime과 External Consistency(외부 일관성)
* 분산 데이터베이스의 난제인 글로벌 시계 오차를 해결하기 위해, Google 데이터센터마다 **원자시계(Atomic Clock) + GPS 수신기**를 이중 배치하여 시간 불확실성 윈도우($\epsilon \approx 1\text{--}7\text{ms}$)를 보장하는 **TrueTime API**를 사용합니다.
* 트랜잭션 커밋 시 불확실성 구간($2\epsilon$)만큼 짧게 대기(**Commit Wait**)한 후 응답하므로, 물리적으로 다른 대륙에서 직후에 실행된 읽기가 이전 트랜잭션의 결과를 100% 보장하는 **선형성(Linearizability / External Consistency)** 을 달성합니다.

### 8.2 Interleaved Tables (물리적 코로케이션) & Hotspotting 방지 스키마
* **Interleaved Table**: 부모 테이블(`Users`)의 기본 키를 자식 테이블(`Orders`)의 복합 기본 키 선두에 두어(`INTERLEAVE IN PARENT Users`), 같은 사용자의 주문 행들을 **디스크의 동일한 Split(블록)에 물리적으로 나란히 저장**합니다. JOIN 시 네트워크 홉 없이 로컬 스캔으로 초고속 조회가 가능합니다.
* **Hotspotting 안티패턴**: 기본 키나 보조 인덱스(Secondary Index)의 첫 번째 컬럼이 `AUTO_INCREMENT` 정수나 `CURRENT_TIMESTAMP`처럼 **단조 증가(Monotonically Increasing)** 하면 모든 신규 INSERT가 테이블 맨 끝 단일 Split(단일 서버)에만 몰려 처리량이 1대 서버 한계로 추락합니다!

```sql
-- Cloud Spanner 정석 스키마: Bit-Reversed Sequence + Interleaved Table
CREATE SEQUENCE user_id_seq OPTIONS (sequence_kind = 'bit_reversed_positive');

CREATE TABLE Users (
  UserId INT64 DEFAULT (GET_NEXT_SEQUENCE_VALUE(SEQUENCE user_id_seq)),
  Email STRING(256) NOT NULL,
  CreatedAt TIMESTAMP NOT NULL OPTIONS (allow_commit_timestamp = true),
) PRIMARY KEY (UserId);

CREATE TABLE Orders (
  UserId INT64 NOT NULL,
  OrderId STRING(36) NOT NULL, -- 애플리케이션에서 UUIDv4 생성
  Amount NUMERIC NOT NULL,
  CreatedAt TIMESTAMP NOT NULL OPTIONS (allow_commit_timestamp = true),
) PRIMARY KEY (UserId, OrderId),
  INTERLEAVE IN PARENT Users ON DELETE CASCADE;

-- 주의: 보조 인덱스도 단조 증가 방지 (예: Status + ShardId 조합 또는 Stored Column)
CREATE INDEX OrdersByStatusCreatedAt ON Orders (UserId, CreatedAt DESC);
```

### 8.3 Multi-Region 구성 선택 (`nam3` vs `nam-eur-asia1`) & Stale Read
* **`nam3` (US 다중 리전 — 99.999% SLA)**: Read-Write 복제본이 미국 동부/중부에 근접 배치되어 **낮은 쓰기 지연(수십 ms)** 과 **단일 리전 전체 장애 시에도 RPO=0, RTO < 1분 자동 복구**를 제공합니다.
* **`nam-eur-asia1` (대륙 간 글로벌 구성)**: Paxos Quorum이 대륙을 횡단하므로 Read-Write 트랜잭션 쓰기 지연이 커집니다(100~300ms+). 반면 전 세계 사용자에게 **Read-Only Replica**를 가까이 배치할 수 있어, 강한 최신성이 필요 없는 카탈로그/피드 조회에는 **`Exact Staleness` (예: 15초 전 스냅샷 읽기)** 를 사용해 Lock 없이 글로벌 초저지연 읽기를 구현합니다.

---

## 9. AlloyDB · Cloud SQL · Firestore · Bigtable 심층 설계 & 안티패턴

### 9.1 AlloyDB for PostgreSQL vs Cloud SQL HA 내부 구조
* **Cloud SQL HA**: Primary VM과 동일 리전 타 Zone의 Standby VM이 **Regional Persistent Disk**를 통해 동기식 블록 복제합니다. 장애 시 페일오버 시간은 보통 **60~90초**이며, 최대 스토리지 한도는 **64TB**입니다.
* **AlloyDB**: Google 내부 분산 파일 시스템(Colossus) 기반 **지능형 스토리지 계층**이 Write-Ahead Log(WAL)만 받아 페이지 머터리얼라이즈를 자체 수행하므로, 컴퓨팅 노드가 스토리지 I/O 병목에서 해방됩니다. 유지보수/페일오버 다운타임 **< 60초(99.99% SLA)**, Read Pool 노드 수평 확장, **Columnar Engine** 으로 OLTP와 실시간 분석(HTAP)을 단일 DB에서 처리합니다.

### 9.2 Firestore Native Mode vs Datastore Mode
* **Native Mode**: 모바일/웹 SDK(iOS/Android/Web)의 **실시간 리스너(Snapshot Listeners)** 와 **오프라인 캐시 동기화**, Subcollection 계층 구조가 필요할 때 선택합니다.
* **Datastore Mode**: 대규모 서버 백엔드 워크로드, 기존 App Engine Datastore API 호환성, 높은 초당 쓰기(이전 제한 완화)가 필요할 때 선택합니다. (**중요: DB 생성 후 모드 전환 불가!**)

### 9.3 Cloud Bigtable Row Key 안티패턴 & Multi-Cluster Replication
* **Hotspotting 4대 안티패턴**:
  1. `2026-12-22#device01` (Timestamp 선두) → **금지!**
  2. `1, 2, 3, ...` 순차 증가 ID → **금지!**
  3. `www.example.com/...` 도메인 정방향 → **역도메인 `com.example.www/...`** 로 분산!
* **권장 Row Key**: `device_id#9223372036854775807` (**Reverse Timestamp** `Long.MAX_VALUE - epoch_ms` 사용 시 최신 데이터가 항상 맨 앞에 정렬되어 `LIMIT 10` 최신 센서 조회 시 O(1) 스캔!).
* **Multi-cluster Replication & App Profile**:
  * **Single-cluster routing**: Read-your-own-writes(강한 일관성) 필요 시 모든 트래픽을 1개 클러스터로 고정하고 장애 시 수동/자동 페일오버.
  * **Multi-cluster routing**: 글로벌 최저 읽기 지연 및 자동 장애 우회(단, 클러스터 간 비동기 복제이므로 **Eventual Consistency**).

---

## 10. Cloud Storage 심화: Autoclass · Object Versioning · Retention Lock · Dual-Region Turbo Replication

* **위치 유형(Location Types) 선택 기준**:
  * **Single Region**: 컴퓨트(GKE/Dataproc/Dataflow)와 **동일 리전에 배치해 리전 간 데이터 전송 비용(Egress) 0원** & 최저 지연 달성.
  * **Dual-Region (2개 지정 리전)**: 높은 가용성과 지역 내 복구(예: `asia-northeast3` + `asia-northeast1`)가 필요할 때 선택. **Turbo Replication** 활성화 시 **RPO <= 15분** 이내에 99.9% 객체 복제를 SLA로 보장합니다.
  * **Multi-Region (`US`, `EU`, `ASIA`)**: 전 세계 최종 사용자에게 정적 콘텐츠/미디어를 서빙할 때 최적.
* **랜섬웨어 & 규제 준수 방어 (Versioning + Retention Policy Lock)**:

```bash
# 1. 버전 관리 + Autoclass 활성화 버킷 생성
gcloud storage buckets create gs://corp-compliance-vault \
  --location=asia-northeast3 \
  --enable-autoclass \
  --versioning

# 2. 7년(220752000초) 보존 정책 설정 및 영구 잠금(WORM — 되돌리기 불가!)
gcloud storage buckets update gs://corp-compliance-vault \
  --retention-period=220752000s
gcloud storage buckets lock-retention-policy gs://corp-compliance-vault
```

> **🎯 실전/시험 함정**: Retention Policy가 **Lock(잠금)** 된 버킷은 보존 기간이 만료될 때까지 프로젝트 Owner는 물론 **Google 지원팀도 객체를 삭제하거나 보존 기간을 단축할 수 없으며, 해당 버킷이 속한 프로젝트 자체도 삭제할 수 없습니다!** (랜섬웨어 방어 및 SEC 17a-4 WORM 규정 정답 키워드).

---

## 11. 컴퓨트 · 스토리지 · DB 장애 트러블슈팅 플레이북

| 장애 상황 | 진단 메트릭 / 도구 | 근본 원인 & 정석 해결책 |
| :--- | :--- | :--- |
| **GKE Pod가 `Pending` 상태에서 멈춤** | `kubectl describe pod` + GKE Events | ① Pod Secondary CIDR 고갈 ② PVC가 `ReadWriteOnce`인데 타 Zone 노드에 스케줄링 → Regional PD 또는 Filestore(`RWX`) 사용 ③ Autopilot CPU/Mem 한도 |
| **Cloud Run → Cloud SQL Private IP 연결 타임아웃** | Cloud Logging + VPC Flow Logs | Serverless VPC Access / Direct VPC Egress 미설정 또는 `--vpc-egress=private-ranges-only` 누락, 혹은 `Cloud SQL Auth Proxy` 미사용 |
| **Cloud Bigtable P99 지연 급증 & CPU 불균형** | **Bigtable Key Visualizer** (히트맵 밝은 수평선) | 특정 Row Key 프리픽스(날짜/특정 테넌트)에 트래픽 편중(Hotspot) → `Key` 앞부분에 해시/디바이스ID 배치 + SSD 스토리지 확인(HDD 사용 시 랜덤 읽기 급락) |
| **Cloud SQL 커넥션 폭주로 `Too many connections`** | Cloud Monitoring `database/network/connections` | 서버리스(Cloud Run/Functions)의 급격한 수평 확장 → **Cloud SQL Auth Proxy + PgBouncer/Connection Pooling** 도입 또는 AlloyDB 전환 |
| **GCS `gcloud storage cp` 대용량 전송 속도 저하** | 네트워크 대역폭 / CPU 모니터링 | 단일 스레드 전송 또는 동일 리전 미배치 → `gcloud storage cp`(병렬 Composite Upload 기본 탑재) + 컴퓨트와 동일 리전 버킷 사용 |
---

## 12. GKE Gateway API · Regional Persistent Disk · Cloud Run Jobs & Spot VM 심화 Lab

컨테이너와 서버리스 컴퓨트는 PCA 시험에서 가장 빈번히 등장하는 영역으로, **단일 클러스터 vs 멀티 클러스터 트래픽 제어**, **Stateful 워크로드의 다중 존 스토리지**, 그리고 **비용 효율적 배치 오케스트레이션**이 핵심 변별력입니다.

### 12.1 GKE Multi-Cluster Gateway (MCG) & Regional Persistent Disk (Hyperdisk Balanced HA)

```yaml
# GKE Gateway API HTTPRoute: 단일 글로벌 VIP 뒤에 두 리전(서울/도쿄) 백엔드로 90:10 카나리 분할
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: checkout-global-route
  namespace: prod
spec:
  parentRefs:
  - name: external-global-gateway
    namespace: infra
  rules:
  - matches:
    - path:
        type: PathPrefix
        value: /v2/checkout
    backendRefs:
    - name: checkout-svc-v1
      port: 8080
      weight: 90
    - name: checkout-svc-v2
      port: 8080
      weight: 10
```

* **GKE StatefulSet 다중 존 고가용성**: 일반 Zonal Persistent Disk는 단일 영역(Zone)에 묶여 있어 해당 Zone 장애 시 Pod가 다른 Zone으로 스케줄링되지 못합니다. **Regional Persistent Disk (`pd-balanced` / `hyperdisk-balanced-high-availability`)** 를 쓰면 두 개 Zone 간 동기 복제가 유지되어 Zone 장애 시에도 다른 Zone의 노드에 마운트해 무중단 복구됩니다.

### 12.2 Cloud Run Jobs + Workflows + Cloud Scheduler 서버리스 배치 아키텍처

```bash
# 1. 수 분~최대 24시간까지 실행되는 컨테이너 기반 배치 작업을 Cloud Run Job으로 배포 (서버 관리 0)
gcloud run jobs create nightly-billing-reconcile \
  --image=asia-northeast3-docker.pkg.dev/prod-proj/jobs/billing:v2.1 \
  --tasks=20 \
  --parallelism=5 \
  --task-timeout=3600s \
  --max-retries=2 \
  --region=asia-northeast3

# 2. Cloud Scheduler로 매일 새벽 2시 자동 트리거 또는 즉시 수동 실행
gcloud run jobs execute nightly-billing-reconcile --region=asia-northeast3
```

* **Spot VM (구 Preemptible VM) 30초 선점(Preemption) 안전 종료 패턴**:
  - Spot VM은 최대 **60~91% 할인**되지만 GCP가 용량 회수 시 **30초 전**에 `ACPI G2 Soft Off` 신호를 보냅니다.
  - GCE Shutdown Script(`/etc/init.d/` 또는 메타데이터 `shutdown-script`)를 등록해 SIGTERM 수신 시 현재 작업 체크포인트를 Cloud Storage에 저장하고 큐(Pub/Sub) 메시지를 Nack 처리하면 데이터 손실 없이 재개할 수 있습니다.

---

## 13. 데이터베이스 무중단 이관(DMS · Datastream) · Spanner Change Streams & Domain 2 시험 함정

### 13.1 무중단 DB 마이그레이션 및 실시간 CDC 파이프라인 선택

| 시나리오 | 최적 GCP 서비스 | 아키텍처 핵심 포인트 |
| :--- | :--- | :--- |
| **온프렘/AWS RDS PostgreSQL/MySQL → Cloud SQL 또는 AlloyDB 무중단 이관** | **Database Migration Service (DMS)** | 초기 스냅샷 + Continuous CDC 복제로 수 분 이내의 짧은 Cutover 다운타임만으로 이관 완료 |
| **운영 Oracle/PostgreSQL/SQL Server 변경분을 BigQuery & GCS로 실시간 스트리밍 복제** | **Datastream** (Serverless CDC) | BigQuery와 직접 통합되어 분석용 DW에 운영 DB 부하 없이 실시간 Upsert/Merge 반영 |
| **Cloud Spanner의 모든 Insert/Update/Delete 변경 이벤트를 실시간 다운스트림 전파** | **Spanner Change Streams** + **Dataflow** | 트랜잭션 정합성을 해치지 않고 Spanner 변경분을 BigQuery/Pub/Sub/GCS로 실시간 스트리밍 |

### 13.2 Cloud Spanner TTL (Row Deletion Policy) & Cloud Storage Parallel Composite Uploads

```sql
-- Cloud Spanner: 오래된 감사 로그 행을 애플리케이션 부하 없이 백그라운드에서 자동 만료 삭제!
ALTER TABLE AuditLogs
ADD ROW DELETION POLICY (OLDER_THAN(CreatedAt, INTERVAL 90 DAY));
```

```bash
# 1. 대용량(수십 GB) 파일을 여러 청크로 병렬 업로드한 뒤 GCS 내부에서 Compose 결합 (전송 속도 수 배 가속)
gcloud storage cp ./large-model-weights.tar.gz gs://prod-ml-models/v4/ \
  --no-clobber

# 2. Storage Insights 인벤토리 활성화: 수십억 개 객체의 접근/크기/스토리지 클래스 분포를 BigQuery로 내보내 감사
gcloud storage insights inventory-reports create gs://prod-datalake-raw \
  --location=asia-northeast3 \
  --destination=gs://prod-datalake-reports/insights/ \
  --schedule-repeats-every=WEEKLY
```

### 13.3 Domain 2 컴퓨트 · 스토리지 · DB 시험 최다 출제 함정 8선

1. **Cloud Storage Nearline/Coldline/Archive는 조회 시 수 시간 복원 대기가 필요한가?** → **아니다!** S3 Glacier와 달리 GCP의 **모든 4대 스토리지 클래스는 동일한 밀리초(ms) 단위 즉시 접근 지연시간**을 가지며, 오직 최소 보관 기간(30/90/365일)과 조기 삭제·조회 단가만 다릅니다.
2. **단일 리전 내 PostgreSQL에서 초고속 분석 쿼리(HTAP) + 99.99% SLA + 유지보수 다운타임 <60초 요구**: → Cloud SQL이 아니라 **AlloyDB for PostgreSQL**!
3. **글로벌 다중 리전 동시 쓰기(Active-Active) + 강한 일관성(Strong Consistency) + 관계형 SQL**: → Cloud SQL/Bigtable이 아니라 **Cloud Spanner** (`nam-eur-asia1` 등 멀티 리전 구성)!
4. **IoT 시계열 센서 데이터(초당 수백만 건 쓰기, 한 자릿수 ms 지연, SQL 불필요)**: → **Cloud Bigtable** (Row Key에 타임스탬프를 맨 앞에 두면 Hotspotting 발생 → `device_id#reverse_timestamp` 설계!).
5. **상태 비저장(Stateless) HTTP 컨테이너가 트래픽 없을 때 0원으로 축소(Scale-to-Zero)되어야 함**: → GKE가 아니라 **Cloud Run** (`min-instances=0`)!
6. **GKE에서 수백 개 Pod가 동시에 하나의 NFS 볼륨을 `ReadWriteMany(RWX)`로 공유 마운트해야 함**: → Persistent Disk(`RWO`)가 아니라 **Cloud Filestore** (또는 Lustre)!
7. **Cloud Run에서 같은 프로젝트의 Cloud SQL Private IP로 접속이 안 됨**: → **Direct VPC Egress** 또는 Serverless VPC Access Connector 설정 누락 + Cloud SQL Auth Proxy 사이드카/내장 연동 확인.
8. **Cloud Spanner에서 `INT64` Auto-Increment PK 사용 금지 이유**: → 단조 증가 키는 모든 신규 쓰기가 마지막 Split(단일 서버)에만 몰려 **Hotspotting**을 유발합니다. **UUIDv4** 또는 **`BIT_REVERSED_POSITIVE` 시퀀스**를 사용해야 합니다!
---

## 14. GCE Managed Instance Groups (Stateless vs Stateful) · Sole-Tenant Nodes & Cloud Batch

컨테이너(GKE/Cloud Run)로 즉시 이전할 수 없는 레거시 모놀리식 앱, Windows 라이선스(BYOL) 워크로드, 또는 대규모 HPC 배치 작업에는 Compute Engine(GCE)의 고급 오케스트레이션 기능을 정확히 매칭해야 합니다.

### 14.1 GCE MIG · Sole-Tenant · Cloud Batch 실전 선택 가이드

| 요구사항 / 제약 조건 | 최적 GCE 아키텍처 해법 | 핵심 구성 옵션 & 주의사항 |
| :--- | :--- | :--- |
| **동일 VM이 재기동 시에도 고유 호스트명, 고정 내부 IP, 부팅/데이터 디스크 유지 필요 (레거시 Stateful 앱)** | **Stateful MIG (Managed Instance Group)** | `stateful-disk` & `stateful-internal-ip` 설정으로 Autohealing 재생성 시에도 상태 100% 보존 |
| **Windows/SQL Server/Oracle 코어 기반 BYOL 라이선스 규정 준수 또는 물리적 하드웨어 격리 필수** | **Sole-Tenant Nodes (Node Group)** | 호스트 유지보수 정책(`migrate-within-node-group`)과 CPU Overcommit 설정으로 비용 최적화 가능 |
| **수천 개 병렬 컨테이너/스크립트 기반 유전체·금융 몬테카를로·렌더링 배치 작업** | **Cloud Batch** | 큐 관리 + Spot VM 자동 재시도 + GPU/TPU 프로비저닝 + 완료 후 자동 리소스 삭제 |
| **리전 내 단일 Zone 정전에도 무중단 자동 복구되는 웹/API VM 클러스터** | **Regional MIG** (`distribution-policy-zones=all`) | Proactive/Opportunistic 자동 업데이트 + HTTP Health Check 기반 Autohealing + Predictive Autoscaling |

```bash
# Multi-Zone Regional MIG 생성 + 예측형 오토스케일링(Predictive Autoscaling) 활성화
gcloud compute instance-groups managed create prod-web-rmig \
  --template=web-template-v3 \
  --size=6 \
  --region=asia-northeast3 \
  --zones=asia-northeast3-a,asia-northeast3-b,asia-northeast3-c

gcloud compute instance-groups managed set-autoscaling prod-web-rmig \
  --region=asia-northeast3 \
  --min-num-replicas=3 \
  --max-num-replicas=30 \
  --target-cpu-utilization=0.65 \
  --mode=on
```

### 14.2 Memorystore (Valkey / Redis Cluster / Memcached) & Cloud Firestore 심화 비교

* **Memorystore for Redis Cluster / Valkey**: 샤딩된 클러스터 모드로 초당 수백만 OPS 및 99.99% 가용성(Multi-Zone 자동 페일오버) 제공 — 실시간 게임 리더보드, 분산 락, RAG 세션 캐시 표준.
* **Firestore Native Mode vs Datastore Mode**:
  - **Native Mode**: 모바일/웹 SDK 실시간 리스너(Real-time Listeners)와 오프라인 동기화가 필요한 B2C 앱.
  - **Datastore Mode**: App Engine 레거시 호환 및 서버 측 대용량 백엔드 트랜잭션 문서 DB(실시간 모바일 푸시 불필요).
### 14.3 Hyperdisk Extreme · Balanced · Throughput & Filestore 등급 선택
* **Hyperdisk Balanced / Extreme**: 기존 Persistent Disk(PD-SSD)의 VM vCPU 수에 비례하던 IOPS 한계를 깨고, 디스크 용량·IOPS(최대 350,000 IOPS)·처리량(최대 5,000 MB/s)을 서로 독립적으로 동적 프로비저닝할 수 있는 차세대 블록 스토리지입니다.
* **Cloud Filestore Tier 비교**: 개발/CI용 **Basic**(HDD/SSD), 프로덕션 가용성 **Zonal / Regional**(99.99% SLA), 그리고 HPC/GKE 대규모 병렬 파일 공유용 **Enterprise** 티어를 구분해 선택합니다.
* **시험 함정**: GCE VM에서 대용량 디스크 용량은 500GB만 필요한데 IOPS만 100,000이 필요한 SAP HANA/고성능 DB 시나리오에서는 PD-SSD 대신 **Hyperdisk Extreme**이 정답입니다.
### 14.4 Cloud Run Concurrency · CPU Allocation & Minimum Instances 튜닝
* **Concurrency (기본 80, 최대 1,000)**: 단일 컨테이너 인스턴스가 동시에 여러 HTTP 요청을 처리하므로, Node.js/Go/FastAPI 같은 비동기 I/O 서버는 동시성을 높여 인스턴스 수와 비용을 대폭 줄일 수 있습니다.
* **CPU Always Allocated vs Only During Request**: 요청 처리 중에만 CPU를 할당하면 백그라운드 비동기 작업이 중단되므로, 요청 응답 후에도 비동기 텔레메트리/캐시 워밍을 돌려야 할 때는 `--no-cpu-throttling` (`CPU always allocated`)을 활성화합니다.
