# Microsoft Azure Solutions Architect Expert (AZ-305) 종합 가이드

> **Microsoft Certified: Azure Solutions Architect Expert (AZ-305: Designing Microsoft Azure Infrastructure Solutions)**는 단순한 클라우드 리소스 생성(AZ-104)을 넘어, **엔터프라이즈 거버넌스·신원 보안(25%) · 데이터 스토리지 및 DB 아키텍처(25%) · 고가용성 및 재해 복구 BCDR(15%) · 하이브리드 컴퓨팅·네트워크·마이그레이션(35%)**을 비즈니스 제약(비용·SLA·컴플라이언스·운영 오버헤드)에 맞춰 최적 설계하는 아키텍트 심층 교재 및 **2,000문항 고난도 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_azure_landing_zone_governance.svg" alt="Azure Landing Zone: Governance, Identity, Hub-Spoke & Private Link" />
  <figcaption><strong>[그림 1]</strong> Microsoft Cloud Adoption Framework(CAF) 기반 Azure Landing Zone — Management Group 계층, Entra ID PIM/Managed Identity, Hub-Spoke/Azure Firewall/Private Link, 중앙 Log Analytics 거버넌스 통합 아키텍처</figcaption>
</figure>

---

## 1. AZ-305 시험 구조 · 자격 요건 · 2025–2026 최신 출제 경향

**Exam AZ-305**는 단독 응시가 가능하지만, 공식 **Azure Solutions Architect Expert** 자격 배지를 취득하려면 반드시 **AZ-104 (Azure Administrator Associate)** 자격을 보유하고 있어야 합니다. 시험에서는 Case Study(복합 기업 시나리오), 다중 선택, 드래그 앤 드롭, 그리고 **"최소 운영 오버헤드(Least Operational Effort)"**와 **"최소 비용(Minimize Cost)"**을 동시에 저울질하는 트레이드오프 문항이 핵심 변별력을 가릅니다.

| 평가 항목 | 공식 세부 기준 | 본 포털 매핑 및 학습 비중 |
| :--- | :--- | :--- |
| **문항 수 · 시험 시간** | 약 40~60문항(Case Study 포함) · 100~120분 | **2,000문항 100% 무중복 풀** (55문항 100분 공식 모의고사 지원) |
| **합격 기준** | **700 / 1000점** (약 70% 수준) | 70% 이상 합격 게이트 및 도메인별 취약점 정밀 분석 |
| **D1. ID · 거버넌스 · 모니터링** | 25–30% (Entra ID, PIM, Policy, Log Analytics) | **Domain 1 (25% · 500문항)** |
| **D2. 데이터 스토리지 설계** | 20–25% (Azure SQL, Cosmos DB, Blob/ADLS, Fabric) | **Domain 2 (25% · 500문항)** |
| **D3. 비즈니스 연속성 (BCDR)** | 15–20% (ZRS/GZRS, Failover Groups, Backup, ASR) | **Domain 3 (15% · 300문항)** |
| **D4. 인프라 솔루션 설계** | 30–35% (Compute, Hub-Spoke/vWAN, Private Link, Migrate) | **Domain 4 (35% · 700문항)** |

---

## 2. 4대 핵심 설계 도메인 학습 로드맵

<figure class="textbook-figure">
  <img src="images/02_azure_data_bcdr_architecture.svg" alt="Azure Data Storage Tiers, Cosmos DB Consistency & BCDR Matrix" />
  <figcaption><strong>[그림 2]</strong> Azure 데이터 스토리지 계층(SQL/Cosmos DB/ADLS Gen2), Cosmos DB 5대 일관성 모델, 스토리지 복제(LRS/ZRS/GRS/GZRS) 및 BCDR 복구 체계</figcaption>
</figure>

### Domain 1: Design Identity, Governance, and Monitoring Solutions (25% · 500문항)
- **비밀번호 없는(Secretless) ID 설계**: `Managed Identity`(System vs User-Assigned), `Entra ID PIM`(JIT 특권 승격), `Conditional Access`, `Workload Identity Federation`(OIDC), `Entra External ID`(B2B vs B2C CIAM) 경계 확립.
- **엔터프라이즈 거버넌스 4대 축**: `Management Group`(최대 6계층, Platform/Landing Zones) + Subscription 블라스트 반경 분리, `Azure Policy`(`Deny`/`Modify`/`DeployIfNotExists`) vs `RBAC` 역할 구분, `Resource Locks`(`CanNotDelete` vs `ReadOnly` 부작용), `Reservations` vs `Savings Plans`.
- **중앙 관측성 & 하이브리드 제어**: `AMA` + `Data Collection Rules(DCR)` Ingestion Transformation, 단일/다중 `Log Analytics Workspace`(Resource-Context RBAC), `Application Insights`(OpenTelemetry), `Azure Arc` + `Defender for Cloud` + `Microsoft Sentinel`.

### Domain 2: Design Data Storage Solutions (25% · 500문항)
- **Azure RDBMS 스펙트럼**: `Azure SQL Database`(Single/Elastic Pool/Serverless/Hyperscale) vs `SQL Managed Instance`(VNet 네이티브 인스턴스 호환) vs `SQL on Azure VMs`(OS/COM 제어), `PostgreSQL Flexible Server`(Zone-Redundant HA + PgBouncer + pgvector), `Azure Managed Redis`.
- **Cosmos DB 심층 설계**: 5대 일관성(`Strong`, `Bounded Staleness`, `Session`, `Consistent Prefix`, `Eventual`)과 CAP 트레이드오프, 고카디널리티 `Partition Key`(20GB 논리 파티션 한계 및 Hierarchical Partition Key), RU 과금 손익분기(66% 활용률 규칙), `Change Feed` 및 다중 리전 충돌 해결.
- **스토리지 & 분석·AI 플랫폼**: Blob 계층(`Hot`/`Cool`/`Cold`/`Archive` 조기 삭제 페널티 및 Rehydration), `ADLS Gen2`(HNS + POSIX ACL), `Azure Files + File Sync`, Shared Key 비활성화 + `User Delegation SAS` + `WORM`, `Microsoft Fabric` vs `Databricks`, `Event Hubs` vs `Service Bus` vs `Event Grid`, `Azure AI Search`.

### Domain 3: Design Business Continuity Solutions (15% · 300문항)
- **스토리지·컴퓨트 가용성 수학**: `LRS` vs `ZRS`(영역 무중단 Zero RPO) vs `GRS/RA-GRS` vs `GZRS/RA-GZRS`(16 nines), `Availability Zones`(99.99% SLA) vs `Availability Sets`(99.95% SLA), `Cosmos DB` 99.999% 다중 쓰기 SLA.
- **DB·VM 재해 복구 오케스트레이션**: `Azure SQL Auto-Failover Groups`(자동 리스너 DNS 전환) vs `Active Geo-Replication`, `Recovery Services Vault` vs `Backup Vault`, 랜섬웨어 3중 방어(`Soft Delete` + `Immutable WORM` + `MUA Resource Guard`), `Cross-Region Restore(CRR)`, `Azure Site Recovery(ASR)` Recovery Plan 및 `Azure Chaos Studio`.

### Domain 4: Design Infrastructure Solutions (35% · 700문항)
- **현대적 컴퓨트 선택 트리**: `Azure Container Apps(ACA)` vs `AKS`(Automatic/Karpenter) vs `App Service`(Premium v3 + VNet Integration vs `ASE v3`) vs `Functions`(Consumption/Flex Consumption/Premium/Durable) vs `VMSS Flexible` / `Confidential VM`.
- **글로벌·하이브리드 네트워킹**: `Hub-and-Spoke`(UDR + `Azure Firewall Premium`) vs `Azure Virtual WAN`, `Private Endpoint` vs `Service Endpoints`, `Front Door`(글로벌 Anycast L7/WAF) vs `Application Gateway`(리전 L7/WAF) vs `Standard Load Balancer`(L4), `ExpressRoute`(Global Reach/FastPath) + `VPN`, `Azure DNS Private Resolver`, `APIM`, `DDoS Network/IP Protection`, `Azure Bastion`.
- **마이그레이션 7 Rs & 데이터 이관**: `Azure Migrate`(Performance-based Assessment + Dependency Analysis), `DMS` Online CDC 무중단 이관, `Data Box` vs `AzCopy`/`Storage Mover` 대역폭 손익분기.

---

## 3. AZ-305 아키텍트 의사결정 5대 황금률 (Exam Heuristics)

1. **운영 오버헤드 최소화 (PaaS / SaaS / Serverless 우선)**: IaaS VM을 직접 패치하고 고가용성 클러스터를 구성하는 선택지보다 `Azure SQL`, `App Service`, `Container Apps`, `Azure DNS Private Resolver`, `Azure Bastion` 등 관리형 서비스가 우선 정답입니다.
2. **시크릿 제로 (Secretless by Default)**: 연결 문자열·API 키·Client Secret을 앱 설정에 넣는 보기보다 `Managed Identity` + `RBAC` 또는 `Key Vault` 참조 + `Workload Identity(OIDC)` + `allowSharedKeyAccess: false`가 정답입니다.
3. **사설망 경유 (Private Link > Service Endpoints)**: 온프레미스(ExpressRoute/VPN)에서 PaaS에 접근하거나 데이터 유출(Exfiltration)을 원천 차단해야 한다면 반드시 `Private Endpoint` + `Private DNS Zone`이 정답입니다.
4. **재해 복구 정합성 (RTO vs RPO 분리 검증)**: 데이터 손실 허용치(`RPO`)가 0에 가까워야 하면 동기 영역 복제(`ZRS`)나 `SQL Failover Group`을, 복구 시간(`RTO`)을 수 분 내로 줄여야 하면 백업 복원이 아닌 `Azure Site Recovery(ASR)` 또는 `Front Door` 다중 리전 Active-Active를 선택합니다.
5. **FinOps 손익분기 (예측 가능 vs 변동성)**: 고정 SKU 상시 부하는 `Reservations`, SKU·서비스 변화가 크면 `Savings Plan`, 간헐적 DB는 `Serverless`, 10배 급증 피크는 `Cosmos DB Autoscale`이 최적입니다.

---

## 4. 공식 1차 문서 레퍼런스 (Primary Sources)

- [Microsoft Learn — Study guide for Exam AZ-305](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-305)
- [Azure Architecture Center — Cloud Adoption Framework & Azure Landing Zones](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/)
- [Azure Well-Architected Framework (Reliability · Security · Cost · Ops · Performance)](https://learn.microsoft.com/en-us/azure/well-architected/)
- [Azure Architecture Decision Guides (Compute · Data · Networking · Messaging)](https://learn.microsoft.com/en-us/azure/architecture/guide/)
