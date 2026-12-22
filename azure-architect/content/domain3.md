# Domain 3: Design Business Continuity Solutions (15%)

> **AZ-305 Domain 3**는 장애와 재해를 전제로 **"데이터를 얼마나 잃을 수 있는가(RPO)"**와 **"서비스를 얼마나 빨리 되살려야 하는가(RTO)"**를 정량화하여, 스토리지 복제(LRS/ZRS/GRS/GZRS), 데이터베이스 장애조치(Failover Groups), 컴퓨트 다중 가용영역(Availability Zones), 랜섬웨어 불변 백업(Immutable Vault + MUA), 그리고 리전 DR 오케스트레이션(ASR / Front Door)을 비용 효율적으로 설계하는 도메인입니다.

<figure class="textbook-figure">
  <img src="images/02_azure_data_bcdr_architecture.svg" alt="Azure Data Storage Tiers, Cosmos DB Consistency & BCDR Matrix" />
  <figcaption><strong>[그림 2]</strong> Azure BCDR 복원력 설계 체계 — 스토리지 내구성(LRS/ZRS/GRS/GZRS), SQL Failover Groups, Immutable Backup 및 Azure Site Recovery(ASR)</figcaption>
</figure>

---

## 1. 비즈니스 연속성 핵심 지표: RPO · RTO · SLA 수학

아키텍트는 모든 워크로드에 맹목적으로 Active-Active 다중 리전을 적용해 예산을 탕진하는 것이 아니라, **BIA(Business Impact Analysis)** 기반의 2가지 SLA 지표로 아키텍처를 차등화합니다.

* **RPO (Recovery Point Objective — 목표 복구 시점)**: 재해 발생 시 감내할 수 있는 **최대 데이터 손실 시간** (예: RPO = 0 [동기 복제], RPO = 5분 [비동기 복제/트랜잭션 로그 백업], RPO = 24시간 [일일 야간 스냅샷]).
* **RTO (Recovery Time Objective — 목표 복구 시간)**: 장애 인지 후 서비스를 **정상 재개하기까지 허용되는 최대 다운타임** (예: RTO < 10초 [Front Door Active-Active], RTO = 30분 [ASR Recovery Plan], RTO = 8시간 [Backup Restore / Cold DR]).
* **복합 가용성(Composite SLA) 계산 원리**: 직렬로 연결된 두 서비스의 가용성은 곱셈으로 하락합니다. 예: `App Service (99.95%) × Azure SQL DB (99.99%) = 99.94%` (월 ~26분 다운타임). 이를 **99.99% 이상**으로 끌어올리려면 각 티어에 **Zone Redundancy** 또는 **Multi-Region Active-Active** 병렬화(`1 - (1 - SLA₁) × (1 - SLA₂)`)를 적용해야 합니다.

---

## 2. Azure Storage & Database 고가용성·복제 아키텍처

### 2.1 Azure Storage Redundancy 6대 옵션 완벽 비교

| 복제 유형 | 복제본 수 & 위치 | 내구성 (SLA) | 보호 범위 | 읽기 접근 | RPO & AZ-305 선택 기준 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **LRS** | 동일 DC 내 **3개 사본** | 11 nines (99.999999999%) | 디스크/노드/랙 장애 | 주 리전만 | 개발/테스트, 재생성 가능한 임시 데이터, 로컬 규제 외 최저 비용 |
| **ZRS** | 동일 리전 내 **3개 가용영역(AZ)**에 분산 3사본 | 12 nines (99.9999999999%) | **데이터센터 1개 전체 정전·화재 시에도 Zero RPO 무중단** | 주 리전만 | **프로덕션 기본 권장 표준**: 영역 장애 시 자동 연결·데이터 유실 0 |
| **GRS** | 주 리전 LRS(3) + 페어 리전 LRS(3) = 6사본 | 16 nines | 리전 전체 대재해 | 주 리전만 (페일오버 전까지 보조 리전 불가) | 리전 DR은 필요하나 평소 보조 리전 직접 읽기는 불필요한 경우 |
| **RA-GRS** | GRS + **보조 페어 리전 읽기 엔드포인트(`-secondary`)** | 16 nines | 리전 전체 대재해 | **주(R/W) + 보조(R-Only)** | 주 리전 장애 중에도 앱이 보조 리전에서 읽기 전용으로 서비스 지속 필요 시 |
| **GZRS** | 주 리전 **ZRS(3개 AZ)** + 페어 리전 LRS(3) = 6사본 | 16 nines (최고) | **영역 장애(무중단) + 리전 재해 동시 방어** | 주 리전만 | 미션 크리티컬 금융/의료 스토리지(단일 영역 장애도 용납 불가 + 리전 DR) |
| **RA-GZRS** | GZRS + **보조 페어 리전 읽기 엔드포인트** | 16 nines (최고) | **영역 장애 + 리전 재해 + 상시 읽기 가용성** | **주(R/W) + 보조(R-Only)** | **최고 등급 엔터프라이즈 스토리지 가용성 & 재해복구 아키텍처** |

> **🎯 실전/시험 함정**: GRS/RA-GRS/GZRS/RA-GZRS의 페어 리전 복제는 **비동기(Asynchronous)**입니다! 따라서 리전 전체가 갑자기 붕괴해 Customer-Managed Failover를 실행할 때 최근 **수 분~15분 이내 데이터 유실(RPO > 0)**이 발생할 수 있습니다. 반면 **ZRS는 3개 가용영역 간 동기 복제이므로 영역 장애 시 RPO = 0**입니다. 또한 **Premium Block Blob / Page Blob은 GRS/GZRS를 지원하지 않고 LRS/ZRS만 지원**한다는 제약도 단골 함정입니다!

### 2.2 Azure SQL Auto-Failover Groups vs Active Geo-Replication

| 비교 기준 | **Auto-Failover Groups** | **Active Geo-Replication** |
| :--- | :--- | :--- |
| **지원 대상** | Azure SQL Database **및 Azure SQL Managed Instance** | **Azure SQL Database만 지원** (SQL MI 미지원) |
| **보조 리전 개수** | 1개 보조 리전 (단일 페일오버 그룹 내 다수 DB 일괄 포함) | **최대 4개** 보조 리전 DB (DB 단위 개별 구성) |
| **연결 문자열 (DNS)** | **자동 Read/Write 리스너 엔드포인트** (`<group>.database.windows.net`) 제공 → **장애조치 시 앱 코드/연결문자열 수정 불필요** | 서버별 개별 엔드포인트 → 페일오버 시 앱 연결문자열 변경 또는 수동 DNS CNAME 전환 필요 |
| **장애조치 방식** | **자동(Grace Period 최소 1시간)** 또는 수동 즉시 페일오버 | **수동(Manual) 전용** (자동 페일오버 없음) |
| **AZ-305 선택 기준** | **운영 중단(RTO) 최소화, 다중 DB 동시 장애조치, SQL MI DR** | 전 세계 여러 대륙(예: 미국·유럽·아시아)에 **읽기 전용 스케일아웃 복제본 2~4개** 배치 시 |

```bash
# [Lab 3.1] Azure SQL Auto-Failover Group 구성 (Grace Period 1시간 자동 페일오버 + Read-Only 리스너)
az sql failover-group create \
  --name fg-orders-prod \
  --partner-server sql-orders-koreasouth \
  --resource-group rg-data-prod \
  --server sql-orders-koreacentral \
  --failover-policy Automatic \
  --grace-period 1 \
  --add-db db-orders-core
```

### 2.3 Availability Zones vs Availability Sets (컴퓨트 SLA & SPOF 제거)

* **Availability Zones (AZ — VM SLA 99.99%)**: 동일 Azure 리전 내 전력·냉각·네트워크가 물리적으로 완전히 분리된 **최소 3개 독립 데이터센터**에 VM, AKS 노드풀, App Service Premium v3(`zoneRedundant: true`)를 분산 배치합니다.
  - **SPOF 제거 조건**: VM만 여러 AZ에 배치하고 **Basic Load Balancer**나 **LRS OS 디스크**를 쓰면 네트워크/디스크가 단일 장애점이 됩니다. 반드시 **Standard Load Balancer(Zone-Redundant)**, **Standard Public IP**, **ZRS Managed Disk(또는 존별 VM 분산)**를 결합해야 진정한 99.99% 가용성이 성립합니다.
* **Availability Sets (SLA 99.95%)**: 아직 Availability Zones가 없는 리전이나 레거시 단일 존 내 **Fault Domain(최대 3개 물리 랙)**과 **Update Domain(최대 20개 순차 패치 그룹)**으로만 분리합니다. 신규 아키텍처에서는 항상 **Availability Zones**가 우선입니다.

---

## 3. Azure Backup · 랜섬웨어 3중 방어 · Azure Site Recovery (ASR)

### 3.1 Recovery Services Vault vs Backup Vault & Cross-Region Restore (CRR)

Azure Backup에는 관리 대상 워크로드에 따라 **두 종류의 Vault**가 존재합니다.

| Vault 유형 | 보호 대상 워크로드 | 핵심 기능 & 제약 |
| :--- | :--- | :--- |
| **Recovery Services Vault (RSV)** | Azure VM, 온프레미스 VM/파일(MARS/MABS/DPM), Azure Files, Azure SQL in VM, SAP HANA | **Cross-Region Restore(CRR)** 지원 (Vault가 `GRS`일 때 주 리전 장애 선언 전에도 보조 리전에서 상시 복원 테스트 가능) |
| **Backup Vault** | **Azure Managed Disks**, **Azure Blobs (Operational/Vaulted)**, **Azure Database for PostgreSQL Flexible**, **AKS 클러스터 백업** | 최신 클라우드 네이티브 리소스 백업 전용, Managed Identity RBAC 기반 작동 |

### 3.2 랜섬웨어 대비 사이버 회복탄력성(Cyber Resilience) 3중 방어선

단순히 "GRS 백업을 켠다"는 것은 공격자가 Subscription Owner 계정을 탈취해 백업 정책 보존 기간을 1일로 줄이고 Vault를 삭제하는 내부자/랜섬웨어 공격을 막지 못합니다. AZ-305 보안 DR 정석은 **3중 잠금**입니다:

1. **Soft Delete (영구 활성 / Always-on)**: 백업 데이터를 삭제하더라도 최소 **14일간(최대 180일)** 숨김 상태로 보존되어 복구 가능.
2. **Immutable Vault (`Locked` WORM 정책)**: Vault 불변성 모드를 `Locked`로 설정하면 백업 보존 기간 단축이나 조기 삭제 API 호출 자체를 **Microsoft 지원팀과 Global Admin조차 거부**합니다.
3. **Multi-User Authorization (MUA — Resource Guard)**: `Vault 삭제`, `Soft Delete 해제`, `보존 기간 축소` 같은 치명적 작업 시 **별도의 격리된 구독/테넌트에 위치한 `Resource Guard` 소유자의 2차 교차 승인**을 강제해 단일 관리자 탈취에 의한 백업 파기를 원천 봉쇄합니다.

### 3.3 Azure Site Recovery (ASR) & Recovery Plans (RTO < 30분 오케스트레이션)

* **Azure Backup vs Azure Site Recovery (ASR)**:
  - **Azure Backup**: 특정 과거 시점(Point-in-Time, 예: 7일 전·3년 전)으로 복원해 **데이터 손상/실수 삭제/랜섬웨어**를 복구합니다. 단, 수 TB VM 여러 대를 백업에서 새로 프로비저닝·복원하려면 RTO가 **수 시간~수십 시간** 걸립니다.
  - **Azure Site Recovery (ASR)**: 소스 VM의 디스크 쓰기를 보조 리전 캐시/복제 디스크로 **지속적(Continuous) 복제**하여 **RPO ~30초~5분**, 그리고 복구 시 즉시 부팅하여 **RTO ~15~30분**을 달성합니다. (과거 시점 장기 보관용이 아님!)
* **ASR Recovery Plan의 위력**:
  - 멀티티어 앱(DB → 미들웨어 → 웹 서버)을 복구할 때 **Group 1(SQL VM 부팅 + 대기) → Group 2(앱 서버 부팅 + Automation Runbook으로 Private DNS/IP 갱신) → Group 3(웹 서버 + Front Door 백엔드 전환)** 순서를 코드화하고, 프로덕션 트래픽 중단 없이 격리된 VNet에서 **Test Failover**를 정기 실행해 실제 RTO 달성 여부를 검증합니다.

---

## 4. RTO/RPO별 엔터프라이즈 DR 패턴 스펙트럼 & Chaos Studio

### 4.1 DR 패턴 4단계 트레이드오프 매트릭스

| DR 패턴 | RTO (복구 시간) | RPO (데이터 손실) | 평상시 비용 | 아키텍처 구현 구성 |
| :--- | :--- | :--- | :--- | :--- |
| **Backup & Restore (Cold)** | 수 시간 ~ 24시간 | 수 시간 ~ 24시간 | **최저** (스토리지 비용만) | Bicep/Terraform IaC + Azure Backup CRR + SQL LTR |
| **Pilot Light** | 수십 분 ~ 1시간 | 수 초 ~ 수 분 | **낮음** | 보조 리전에 **핵심 데이터 계층만 상시 가동**(SQL Failover Group), 웹/앱 컴퓨트는 장애 시 스케일아웃 |
| **Warm Standby** | 수 분 ~ 15분 | 수 초 ~ 수 분 | **중간** | 보조 리전에 **최소 사양(1~2 인스턴스) 풀 스택 상시 가동** + Front Door 헬스 프로브 + Autoscale |
| **Active-Active (Hot)** | **거의 0 (수 초)** | **거의 0** | **최고 (~2배+)** | 양 리전 풀 용량 동시 서비스 + **Azure Front Door** + **Cosmos DB Multi-Region Writes** + ACR Geo-replication |

### 4.2 글로벌 DR 라우팅: Azure Front Door vs Traffic Manager

| 구분 | **Azure Front Door (Standard / Premium)** | **Azure Traffic Manager** |
| :--- | :--- | :--- |
| **동작 계층** | **L7 HTTP/HTTPS 리버스 프록시 (Anycast 엣지)** | **DNS 기반 트래픽 라우팅** (데이터 평면 미경유) |
| **페일오버 속도** | **초 단위 즉각 우회** (클라이언트 DNS 캐시와 무관하게 엣지 PoP가 즉시 정상 오리진으로 프록시) | **느림 (DNS TTL 만료 대기)** — ISP·브라우저가 TTL을 무시하고 캐싱하면 수 분~수십 분 지연 |
| **프로토콜 지원** | HTTP / HTTPS / WebSocket 전용 | **모든 프로토콜 (TCP, UDP, SMTP, RDP, 비HTTP)** |
| **보안/가속 통합** | 글로벌 WAF, SSL 오프로딩, Private Link 오리진 직접 연결 | 단순 DNS 응답만 제공 (WAF/암호화 없음) |

* **Multi-Region AKS DR 함정**: 다중 리전 AKS 클러스터와 **Azure Kubernetes Fleet Manager** + Front Door를 구성하더라도, 컨테이너 이미지 레지스트리(**ACR Premium**)에 **Geo-replication**을 켜두지 않으면 주 리전 장애 시 보조 리전 AKS가 새 파드를 스케일아웃할 때 `ImagePullBackOff`로 마비됩니다!

### 4.3 Azure SQL PITR vs LTR (단기 운영 복구 vs 장기 규제 보관)

* **Point-in-Time Restore (PITR)**: 트랜잭션 로그 백업을 통해 **최근 1~35일**(기본 7일) 이내의 임의의 초 단위로 복구합니다. 주의할 점은 실수로 DB를 삭제한 경우 **원래의 논리 SQL Server(`*.database.windows.net`)가 살아 있어야만** 삭제된 DB를 PITR로 복구할 수 있습니다.
* **Long-Term Retention (LTR)**: 금융/의료 법규상 요구되는 **최대 10년** 주간/월간/연간 전체 백업 보관 정책입니다. LTR은 논리 SQL Server가 삭제된 뒤에도 구독 내 동일 리전에 백업이 유지되어 복원 가능합니다.

### 4.4 Azure Chaos Studio (실전 복원력 검증)

이론적 DR 설계에서 가장 많이 실패하는 원인은 "장애 시 보조 리전 Key Vault 접근 권한 누락", "DB 커넥션 풀 DNS 캐싱 고착", "Private Endpoint DNS 미갱신"입니다. **Azure Chaos Studio**로 스테이징/프로덕션 환경에 **가용영역 단절, AKS Pod Kill, Cosmos DB 강제 페일오버, 네트워크 지연**을 통제 하에 주입(Fault Injection + Stop Condition 안전장치)하여 실제 RTO/RPO를 실증해야 합니다.

### 4.5 [실전 아키텍처 랩] Multi-Region BCDR + Private Link DNS 페일오버 검증

리전 DR 설계에서 아키텍트들이 가장 자주 놓치는 부분이 **Private Endpoint와 DNS 페일오버의 결합**입니다. 주 리전(`koreacentral`)의 Azure SQL이 보조 리전(`koreasouth`)으로 Failover Group 전환되더라도, 보조 리전의 Private Endpoint에 연결된 `privatelink.database.windows.net` A 레코드가 정상 전파되지 않으면 앱 서버는 여전히 죽은 주 리전 사설 IP로 연결을 시도합니다!

```bash
# [Lab 3.2] Recovery Services Vault 불변(Immutable) + Soft Delete + Cross-Region Restore(CRR) 활성화
az backup vault backup-properties set \
  --name rsv-core-prod-kc \
  --resource-group rg-bcdr-prod \
  --backup-storage-redundancy GeoRedundant \
  --soft-delete-feature-state AlwaysOn \
  --cross-region-restore-flag true

# Vault Immutable WORM 설정 (초기 Unlocked 테스트 후 프로덕션에서 Locked 전환)
az backup vault update \
  --name rsv-core-prod-kc \
  --resource-group rg-bcdr-prod \
  --immutability-state Unlocked   # 확정 후 'Locked' 전환 시 Owner도 보관기간 단축 불가!
```

#### 워크로드별 AZ-305 BCDR 최적 매칭 매트릭스

| 워크로드 / 요구사항 | RPO / RTO 목표 | 최적 BCDR 아키텍처 조합 | 절대 피해야 할 안티패턴 |
| :--- | :--- | :--- | :--- |
| **단일 리전 내 가용영역(DC) 정전 시 VM + 웹 티어 무중단** | RPO 0 · RTO < 1분 | **Availability Zones(99.99%)** + **Zone-Redundant Standard LB** + **ZRS Managed Disk** | Basic LB 또는 LRS 디스크 사용, 동일 데이터센터 Availability Set(99.95%) |
| **Azure SQL DB 다중 리전 장애 시 앱 수정 없는 자동 페일오버** | RPO ~5초 · RTO ~1분 | **Auto-Failover Groups** (Read/Write 리스너 DNS + Grace Period 1h) | Active Geo-Replication (수동 전환 전용, 연결 문자열 변경 필요) |
| **Azure Storage 영역 장애 무중단 + 리전 재해 시 보조 리전 읽기 유지** | 영역 RPO 0 · 리전 RPO <15분 | **`RA-GZRS`** (3 AZ 동기 + 페어 리전 비동기 + Read-Access 보조 엔드포인트) | 일반 GRS (영역 장애 보호 없음 & 페일오버 전 보조 읽기 불가) |
| **온프레미스/Azure IaaS VM 그룹을 15분 내 의존성 순서대로 DR 부팅** | RPO ~5분 · RTO < 30분 | **Azure Site Recovery (ASR) + Recovery Plan (Runbook 오케스트레이션)** | Azure Backup 복원 (수 TB VM 프로비저닝에 수 시간 소요) |
| **글로벌 결제 API 리전 장애 시 DNS 캐싱 없이 5초 내 자동 우회** | RPO ~0 · RTO < 10초 | **Azure Front Door** + **Cosmos DB Multi-Region Writes (99.999%)** | Traffic Manager (클라이언트 DNS TTL 캐시 만료 전까지 장애 리전 트래픽 지속) |
| **랜섬웨어 감염 후 관리자 계정까지 탈취당해도 7년 보관 백업 무결성 유지** | RPO 24h · 백업 무결성 100% | **Immutable Vault (Locked WORM)** + **Always-on Soft Delete** + **MUA (Resource Guard)** | 동일 구독 내 단순 GRS 백업만 활성화 (탈취된 Owner가 정책 축소·삭제 가능) |

#### BCDR 설계 실패 RCA (시험 시나리오 패턴)
* **시나리오 A**: Recovery Services Vault를 `ZRS`로 생성한 뒤 1년 후 주 리전 전체 자연재해가 발생해 `Cross-Region Restore(CRR)`을 실행하려 했으나 옵션이 비활성화되어 있다.
  - **원인**: `CRR`은 스토리지 복제 유형이 **`GRS`(Geo-Redundant)**인 Vault에서만 지원되며, 백업 데이터가 저장된 이후에는 LRS/ZRS에서 GRS로 전환할 수 없습니다!
* **시나리오 B**: ASR Test Failover(모의 DR 훈련) 중 보조 리전에서 웹 VM은 부팅되었으나 DB 연결에 실패한다.
  - **원인**: ASR **Recovery Plan**에서 웹 티어와 DB 티어의 부팅 순서(Boot Order)를 지정하지 않았거나, 보조 리전 격리 VNet에 Test Failover용 Private DNS / NSG 규칙을 Automation Runbook으로 연결하지 않았기 때문입니다.

---

### 4.6 [심화 Case Study] 금융권 Multi-Region Active-Active + 랜섬웨어 불변성 및 Chaos 검증 랩

글로벌 핀테크 플랫폼이 **"단일 가용영역 장애 시 RPO 0 / 무중단, 리전 전체 장애 시 RTO 1분 이내 / RPO 5초 이내, 그리고 관리자 계정 탈취 시에도 7년 보관 백업 무결성 보장"**을 요구할 때, 아키텍트는 컴퓨트·DB·스토리지·백업·DNS 계층을 빠짐없이 정렬해야 합니다.

```bicep
// [Lab 3.3] Azure SQL Auto-Failover Group + Zone-Redundant 구성 핵심 Bicep 스니펫
resource failoverGroup 'Microsoft.Sql/servers/failoverGroups@2023-05-01-preview' = {
  parent: primarySqlServer
  name: 'fg-fintech-core-prod'
  properties: {
    readWriteEndpoint: {
      failoverPolicy: 'Automatic'
      failoverWithDataLossGracePeriodMinutes: 60   // 자동 페일오버 전 최소 유예 시간 (최소 60분)
    }
    readOnlyEndpoint: {
      failoverPolicy: 'Enabled'                    // 보조 리전 읽기 트래픽 자동 우회
    }
    partnerServers: [
      { id: secondarySqlServer.id }
    ]
    databases: [
      coreOrdersDb.id
    ]
  }
}
```

#### AZ-305 복합 BCDR 아키텍처 점검 체크리스트 (7대 SPOF 제거)
1. **컴퓨트 & LB 계층**: VM/AKS 노드는 3개 **Availability Zones**에 분산하고, 반드시 **Zone-Redundant Standard Load Balancer**와 **Standard Public IP**를 사용(Basic SKU 금지).
2. **스토리지 계층**: VM OS/Data 디스크는 **ZRS Managed Disk**(또는 존별 VM 분산), 공유 Blob/Files는 **`RA-GZRS`**(영역 동기 + 리전 비동기 + 보조 리전 읽기 허용).
3. **데이터베이스 계층**: Azure SQL은 **Zone-Redundant(Business Critical / Hyperscale)** + **Auto-Failover Group**, Cosmos DB는 **Multi-region Writes (99.999% SLA)** + **Bounded Staleness / Session**.
4. **컨테이너 이미지 계층**: 멀티 리전 AKS 배포 시 반드시 **ACR Premium Geo-replication**을 활성화하여 보조 리전 스케일아웃 시 단일 리전 ACR 장애에 의한 `ImagePullBackOff` 방지.
5. **글로벌 진입 계층**: HTTP/API는 DNS TTL 캐싱 지연이 없는 **Azure Front Door**로 초 단위 헬스 프로브 우회, 비HTTP(TCP/UDP)는 **Traffic Manager** 최소 TTL(30초) 구성.
6. **백업 & 랜섬웨어 방어**: Recovery Services Vault(VM/SQL) 및 Backup Vault(Blob/Disk/AKS/PostgreSQL)에 **Soft Delete(AlwaysOn) + Immutable Vault(`Locked` WORM) + MUA(`Resource Guard` 별도 구독 격리)** + **Cross-Region Restore(GRS)** 적용.
7. **정기 실증**: **ASR Test Failover** 및 **Azure Chaos Studio** 실험으로 분기 1회 이상 실제 RTO/RPO 달성 여부와 Private DNS 갱신을 실증 검증합니다.

---

## 5. Domain 3 실전 시험 함정 Top 5 요약

1. **"단일 가용영역(Data Center) 전체가 정전되어도 스토리지가 중단 없이 Zero RPO로 동작해야 하며 비용을 최소화하라"** → GZRS는 리전 복제 비용이 추가로 드므로, 리전 DR 요건이 없다면 **`ZRS`**가 정답입니다.
2. **"Azure SQL Database 리전 장애조치 시 애플리케이션 연결 문자열을 변경하지 않고 자동 전환되게 하라"** → `Active Geo-Replication`은 수동 전환+개별 서버 주소! 반드시 **`Auto-Failover Groups`**가 정답입니다.
3. **"RTO 15분 이내로 온프레미스/Azure 멀티티어 VM 그룹을 의존성 순서대로 보조 리전에 복구하라"** → Azure Backup은 복원 시간이 길어 불가! **`Azure Site Recovery (ASR) + Recovery Plan`**이 정답입니다.
4. **"탈취된 관리자 계정이 백업을 삭제하지 못하게 보호하라"** → 단순 GRS 복제가 아니라 **`Soft Delete` + `Immutable Vault (Locked)` + `Multi-User Authorization (Resource Guard)`** 3중 결합입니다.
5. **"HTTP API 리전 장애 시 클라이언트 DNS 캐시 지연 없이 5초 내 보조 리전으로 우회하라"** → `Traffic Manager`는 DNS TTL 캐싱 지연이 있으므로 **`Azure Front Door`**가 정답입니다.

---

## 6. 공식 문서 레퍼런스
- [Azure Storage Redundancy (LRS, ZRS, GRS, GZRS)](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy)
- [Azure SQL Failover Groups Overview & Best Practices](https://learn.microsoft.com/en-us/azure/azure-sql/database/failover-group-sql-db)
- [Overview of Azure Backup Security Features (Immutable & MUA)](https://learn.microsoft.com/en-us/azure/backup/security-overview)
- [Azure Site Recovery (ASR) Architecture & Recovery Plans](https://learn.microsoft.com/en-us/azure/site-recovery/site-recovery-overview)
