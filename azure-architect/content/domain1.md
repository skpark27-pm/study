# Domain 1: Design Identity, Governance, and Monitoring Solutions (25%)

> **AZ-305 Domain 1**은 단순한 리소스 생성 전 단계인 **엔터프라이즈 제어 평면(Control Plane), 신원 경계(Identity Plane), 거버넌스 가드레일(Management Group + Azure Policy + RBAC), 그리고 전사 통합 관측성(AMA + DCR + Log Analytics + Arc + Defender/Sentinel)**을 설계하는 영역입니다. 시험의 모든 Case Study 첫 번째 질문군으로 반드시 출제됩니다.

<figure class="textbook-figure">
  <img src="images/01_azure_landing_zone_governance.svg" alt="Azure Landing Zone: Governance, Identity, Hub-Spoke & Private Link" />
  <figcaption><strong>[그림 1]</strong> Azure Landing Zone 거버넌스·신원·관측성 통합 아키텍처 — Tenant Root Group부터 Subscription 격리, PIM, Policy, AMA/DCR, Log Analytics 흐름</figcaption>
</figure>

---

## 1. Microsoft Entra ID · 무비밀(Secretless) 인증 · 특권 접근 아키텍처

클라우드 아키텍처 보안 사고의 대다수는 자격증명(Connection String, Client Secret, SAS Token) 유출과 과도한 상시 관리자 권한(Standing Privilege)에서 발생합니다. AZ-305 아키텍트는 **"비밀번호를 저장하지 않고, 상시 특권을 부여하지 않으며, 모든 접속을 실시간 신호로 검증한다"**는 제로 트러스트 원칙을 적용해야 합니다.

### 1.1 Managed Identity (System-Assigned vs User-Assigned) vs Service Principal

| 비교 기준 | System-Assigned Managed Identity | User-Assigned Managed Identity | App Registration (Service Principal + Secret) |
| :--- | :--- | :--- | :--- |
| **생명주기** | 연결된 단일 Azure 리소스(VM, AKS, App Service)와 **1:1 종속** (리소스 삭제 시 자동 삭제) | **독립 리소스**로 존재 (여러 VM/App Service가 동일 ID 공유 가능) | 수동 생성·관리, 리소스 삭제와 무관하게 잔존 |
| **자격증명 회전** | Azure 플랫폼이 백그라운드에서 **완전 자동 순환** (시크릿 0개) | Azure 플랫폼이 **완전 자동 순환** (시크릿 0개) | Client Secret(최대 2년) 또는 인증서 수동/자동 교체 필요 |
| **권한 재배포 안정성** | 리소스 재생성 시 Principal ID가 바뀌어 RBAC/KeyVault 재할당 필요 | 리소스 재생성 전후에도 동일 ID 유지 (**IaC/Blue-Green 최적**) | 시크릿 유출 시 공격자 즉시 악용 가능 |
| **AZ-305 최적 선택** | 단일 App Service → Key Vault / SQL 접근 시 | **동일한 권한이 필요한 다수 VM/컨테이너 팜** 및 사전 권한 부여 | 레거시 온프레미스 앱 또는 OIDC 미지원 외부 SaaS 연동 |

```bicep
// [Lab 1.1] User-Assigned Managed Identity + Key Vault Secrets User 최소 권한 부여 (Bicep)
resource uami 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-orders-api-prod'
  location: resourceGroup().location
}

// Key Vault Secrets User Built-in Role ID: 4633458b-17de-408a-b874-0445c86b69e6
resource kvSecretUserRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(keyVault.id, uami.id, '4633458b-17de-408a-b874-0445c86b69e6')
  scope: keyVault
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')
    principalId: uami.properties.principalId
    principalType: 'ServicePrincipal'
  }
}
```

> **🎯 실전/시험 함정**: "외부 GitHub Actions 또는 타 클라우드(AWS/GCP)에서 Azure 리소스에 배포할 때 Client Secret 만료 문제를 해결하라"는 문제에서 `Managed Identity`는 Azure 내부 리소스용이므로 외부 GitHub Actions에는 **`Workload Identity Federation` (OIDC 연합 자격증명)**을 선택해야 합니다! 반면 Azure 내부 App Service/Functions/VM/AKS 워크로드에는 `Managed Identity`가 정답입니다.

### 1.2 Entra ID Privileged Identity Management (PIM) & Conditional Access

1. **Eligible vs Active Assignment (PIM)**:
   - `Global Administrator`, `Subscription Owner`, `User Access Administrator`, `Key Vault Administrator` 등 고권한 역할은 **Permanent Active**로 두지 않고 **Eligible(자격 있음)** 상태로만 할당합니다.
   - 관리자가 긴급 작업이 필요할 때만 PIM 포털에서 **최대 활성 시간(예: 2~4시간) + MFA 재인증 + 승인자 결재 + 변경 티켓 번호(Justification)**를 입력해 일시적으로 승격합니다.
   - **Break-glass(긴급 액세스) 계정 설계**: 조건부 액세스(Conditional Access)나 PIM, IdP 장애 시 테넌트 전체가 잠기는 사태를 막기 위해, 클라우드 전용(`*.onmicrosoft.com`) **2개의 Break-glass 계정**은 Conditional Access에서 제외하고, FIDO2 하드웨어 보안 키로 보호하며, 로그인 발생 시 Log Analytics Alert를 즉각 발동하도록 설계합니다.

2. **Conditional Access (조건부 액세스) & Entra ID Protection**:
   - **신호(Signals)**: 사용자/그룹, IP 위치(Named Locations), 디바이스 플랫폼 및 **Intune 디바이스 준수 상태(Compliant Device)**, 실시간 **로그인/사용자 위험(Sign-in Risk / User Risk — Entra ID Protection)**.
   - **제어(Controls)**: MFA 요구, 준수 디바이스 요구, 비밀번호 변경 강제(High User Risk), 또는 접근 차단(Block).
   - **Report-only Mode**: 전사 조건부 액세스 정책을 바로 `On`으로 켜면 정상 관리자·서비스 계정이 일괄 차단될 수 있으므로 반드시 `Report-only`로 영향도 로그를 먼저 검증한 뒤 활성화합니다.

### 1.3 Entra ID 테넌트 통합 모델: Workforce vs B2B vs Entra External ID (CIAM)

| 시나리오 | 권장 Entra ID 기능 | 핵심 아키텍처 & 과금/보안 이유 |
| :--- | :--- | :--- |
| **임직원 SSO + 사내 앱** | **Microsoft Entra ID (Workforce)** + Conditional Access | 회사 도메인 계정, Intune 기기 준수, PIM 특권 통제 통합 |
| **협력사/파트너 직원 협업** | **Entra B2B Collaboration (Cross-tenant Access)** | 파트너사가 기존 자사 IdP 자격증명을 그대로 사용(계정 중복 발급 0), 자사 RBAC/CA 적용 |
| **수백만 일반 소비자 앱 (B2C)** | **Microsoft Entra External ID (CIAM)** | 소셜 로그인(Google/Apple/Kakao)·자체 회원가입·커스텀 브랜딩 UI, **MAU(월간 활성 사용자) 무료 티어(5만 MAU)**, 사내 직원 디렉터리와 테넌트 완전 격리 |
| **레거시 온프레미스 AD 앱** | **Entra Connect Sync (PHS) + Application Proxy** | Password Hash Sync(PHS)로 클라우드 백업 인증 확보, 인바운드 방화벽 개방 없이 Application Proxy로 내부 IIS/웹앱 게시 |

---

## 2. Management Groups · Azure Policy · RBAC · FinOps 거버넌스

### 2.1 Azure Landing Zone (CAF) 4계층 스코프와 상속

Azure의 모든 거버넌스 통제(RBAC, Azure Policy, Cost Budgets)는 **4단계 스코프 계층**을 따라 위에서 아래로 상속(Inheritance)됩니다:

```
Tenant Root Group (테넌트 루트 — 전체 Azure AD/Entra 테넌트당 1개)
├── Management Group: Platform
│   ├── Identity        ──▶ Sub: Identity (Entra DS / AD DC VM)
│   ├── Management      ──▶ Sub: Management (중앙 Log Analytics / Automation / Sentinel)
│   └── Connectivity    ──▶ Sub: Connectivity (Hub VNet / Azure Firewall / ExpressRoute / DNS Resolver)
├── Management Group: Landing Zones
│   ├── Corp (사내망 연결) ──▶ Sub: ERP-Prod, Core-Banking-Prod
│   └── Online (퍼블릭 노출) ──▶ Sub: Ecommerce-Web-Prod
├── Management Group: Sandbox  ──▶ Sub: RnD-Test (Policy 완화, 엄격한 Cost Budget)
└── Management Group: Decommissioned
```

* **설계 한계치(Limits)**: Root Management Group 아래 최대 **6단계 깊이**까지 중첩 가능하며, 테넌트당 최대 10,000개의 Management Group을 생성할 수 있습니다.
* **Subscription 분리 기준**: 단순 리소스 그룹(Resource Group)은 RBAC/태그/배포 수명주기 묶음일 뿐 **구독 쿼터 한계(VM 코어, VNet, Storage 계정 수), 결제 청구 경계, 과도한 Owner 권한의 Blast Radius를 격리하지 못합니다**. 따라서 환경(Prod vs Dev/Test)이나 사업부, 규정 준수(PCI-DSS vs 일반) 경계는 반드시 **별도 Subscription**으로 분리해야 합니다.

### 2.2 Azure RBAC vs Azure Policy vs Resource Locks 정밀 비교

시험에서 아키텍트가 "특정 조건을 강제하라"는 요구사항을 받으면 이 세 가지 도구를 정확히 골라내야 합니다:

| 구분 | **Azure RBAC** | **Azure Policy** | **Resource Locks (`CanNotDelete` / `ReadOnly`)** |
| :--- | :--- | :--- | :--- |
| **핵심 질문** | **"누가(Who)"** 어떤 리소스에 **"무슨 행위(Action)"**를 할 수 있는가? | 리소스의 **속성·구성 상태**가 회사 규정을 준수하는가? | **Owner 권한자조차** 실수로 리소스를 삭제/변경 못 하게 막는가? |
| **적용 예시** | 특정 개발자 그룹에만 `Virtual Machine Contributor` 부여 | "Korea Central/South 리전만 허용", "Public IP 생성 금지", "모든 리소스에 CostCenter 태그 필수" | 프로덕션 Hub VNet, ExpressRoute 회로에 `CanNotDelete` 설정 |
| **Owner 우회 가능 여부** | Owner가 다른 사람에게 권한 부여 가능 | **Owner도 Deny 정책을 우회 불가** (정책 수정 권한 없는 한) | **Owner도 Lock을 먼저 제거하기 전에는 삭제 불가** |
| **치명적 함정** | RBAC으로는 "리전 제한"이나 "VM SKU 크기 제한"을 걸 수 없음 | 기존 리소스에 `Deny`를 걸어도 **기존 리소스는 삭제되지 않고 Non-compliant로만 표시됨** | `ReadOnly` 잠금을 Storage/KeyVault에 걸면 데이터 쓰기 및 `listKeys()` 등 POST 제어 작업이 차단되어 앱 장애 발생! |

### 2.3 Azure Policy 8대 Effect 선택 기준 (특히 `Modify` vs `DeployIfNotExists`)

```json
{
  "properties": {
    "displayName": "Deploy Diagnostic Settings for Key Vault to Central Log Analytics",
    "policyType": "Custom",
    "mode": "Indexed",
    "parameters": {
      "logAnalyticsWorkspaceId": { "type": "String" }
    },
    "policyRule": {
      "if": {
        "field": "type",
        "equals": "Microsoft.KeyVault/vaults"
      },
      "then": {
        "effect": "deployIfNotExists",
        "details": {
          "type": "Microsoft.Insights/diagnosticSettings",
          "roleDefinitionIds": [
            "/providers/microsoft.authorization/roleDefinitions/749f88d5-cbae-42b8-bcfc-e573ddc7723a"
          ],
          "existenceCondition": {
            "field": "Microsoft.Insights/diagnosticSettings/workspaceId",
            "equals": "[parameters('logAnalyticsWorkspaceId')]"
          },
          "deployment": {
            "properties": {
              "mode": "incremental",
              "template": { "...": "자동 배포할 ARM 템플릿" }
            }
          }
        }
      }
    }
  }
}
```

* **`Deny`**: 신규 생성/수정 시 즉시 API 요청 거부(가장 강력한 예방 가드레일).
* **`Audit` / `AuditIfNotExists`**: 차단은 하지 않고 Compliance 대시보드에 비준수 기록만 남김(프로덕션 파괴 없는 점진적 도입 시 필수).
* **`Modify`**: **대상 리소스 자체의 속성/태그**를 생성·수정 시점에 인라인으로 변조(예: Resource Group의 `CostCenter` 태그를 하위 리소스에 자동 상속). `Managed Identity` 권한 필요.
* **`DeployIfNotExists` (DINE)**: 대상 리소스가 생성된 직후 **별도의 연관 하위/관련 리소스**(예: Diagnostic Settings, Private DNS A 레코드, Defender 에이전트 확장)가 없으면 ARM 템플릿으로 자동 배포. 기존 비준수 리소스는 **Remediation Task** 실행 시 일괄 자동 치유됨.
* **Policy Initiative (Policy Set)**: 개별 정책 50~100개를 하나씩 할당하지 않고 관련 정책(예: `NIST SP 800-53`, `PCI-DSS`, `CAF Foundation`)을 하나의 Initiative로 묶어 Management Group에 단 한 번 할당합니다.

### 2.4 FinOps 비용 최적화 아키텍처 (Reservations vs Savings Plans vs Spot)

| 약정/할인 옵션 | 최대 할인율 | 적용 유연성 | 최적 아키텍처 시나리오 |
| :--- | :--- | :--- | :--- |
| **Azure Reservations (1년/3년 RI)** | **최대 ~72%** | **특정 리전 + 특정 VM/SQL/Cosmos SKU 고정** (인스턴스 크기 유연성은 동일 패밀리 내 제한 적용) | 3년간 리전과 VM 패밀리가 바뀌지 않는 상시 DB, 도메인 컨트롤러, 고정 코어 인프라 |
| **Azure Savings Plan for Compute** | **최대 ~65%** | **전 세계 모든 리전 + 모든 컴퓨트 서비스(VM, AKS 노드, App Service Premium, Container Apps, Dedicated Host)** 시간당 금액 약정 | 리전 이동, VM→ARM64/컨테이너 아키텍처 현대화가 예정된 동적 엔터프라이즈 환경 |
| **Azure Spot VMs** | **최대 ~90%** | 여유 컴퓨트 용량 사용(**30초 사전 통지 후 언제든 선점/중단 가능**) | 상태 없는 배치 렌더링, CI/CD 에이전트, AI 분산 학습 체크포인트 워크로드 |
| **Azure Hybrid Benefit (AHB)** | **최대 ~40~55%** | 온프레미스 Software Assurance(SA) 보유 Windows Server / SQL Server 라이선스 재활용 | 기존 엔터프라이즈 라이선스를 보유한 기업의 Azure IaaS / SQL MI / SQL DB 마이그레이션 |

---

## 3. 통합 관측성 아키텍처 (Azure Monitor · AMA/DCR · Log Analytics · App Insights)

### 3.1 레거시 MMA 폐기 → Azure Monitor Agent (AMA) + Data Collection Rules (DCR)

구형 Log Analytics Agent(MMA/OMS)는 공식 지원이 종료되었으며, 아키텍트는 반드시 **AMA + DCR** 패턴으로 로그 파이프라인을 설계해야 합니다.

* **DCR(Data Collection Rule)의 3대 장점**:
  1. **멀티호밍(Multi-homing) 및 세밀한 라우팅**: 보안 이벤트(`SecurityEvent`)는 중앙 `Sentinel` Workspace로, 앱 성능 로그는 개발팀 Workspace로 단일 에이전트에서 분기 전송.
  2. **Ingestion-time Transformation (수집 시점 KQL 필터링)**: 불필요한 `Information` 등급 로그나 민감 PII 필드를 Log Analytics 스토리지에 적재하기 **직전에 드롭/마스킹**하여 GB당 수집 비용을 40~70% 절감.
  3. **동일 규칙 재사용**: Azure VM과 온프레미스 **Azure Arc-enabled Servers**에 동일한 DCR을 연결(DCR Association)하여 하이브리드 일관성 확보.

```bash
# [Lab 1.2] Azure CLI로 Log Analytics Workspace 생성 및 DCR 기반 Ingestion 필터링 확인
az monitor log-analytics workspace create \
  --resource-group rg-mgmt-prod \
  --workspace-name law-central-sec-prod \
  --location koreacentral \
  --sku PerGB2018 \
  --retention-time 90

# Daily 100GB 이상 대규모 수집 시 Commitment Tier 전환으로 단가 절감
az monitor log-analytics workspace update \
  --resource-group rg-mgmt-prod \
  --workspace-name law-central-sec-prod \
  --capacity-reservation-level 100
```

### 3.2 Log Analytics Workspace 토폴로지 & 비용 티어 설계

* **단일 중앙 Workspace vs 다중 Workspace**:
  - **권장 기본값 (Single Centralized Workspace)**: 크로스 리소스 KQL 조인, Microsoft Sentinel 상관분석, 단일 관리 부담 최소화를 위해 가급적 소수(1개 또는 리전/주권별 최소 수)의 중앙 Workspace를 둡니다.
  - **접근 권한 격리는 Workspace 쪼개기가 아니라 `Resource-Context RBAC`으로 해결**: 개발자가 `rg-app-a`에 대한 `Reader` 권한만 있으면 중앙 Workspace에서 쿼리하더라도 오직 `rg-app-a` 리소스의 로그만 조회되도록 자동 필터링됩니다.
  - **분리가 불가피한 3가지 경우**: ① 법적 데이터 주권(예: 한국 데이터는 반드시 한국 리전 저장, EU 데이터는 EU 리전 저장), ② 대륙 간 대규모 로그 전송 Egress 비용 회피, ③ 법인/청구 완전 분리.
* **테이블 요금 티어(Analytics vs Basic vs Auxiliary vs Archive)**:
  - `Analytics` 티어: 실시간 KQL, Alert, Sentinel 탐지 규칙 사용(고비용, 기본 30~90일 인터랙티브).
  - `Basic` / `Auxiliary` 티어: 고볼륨 네트워크 Flow Log, 컨테이너 stdout 등 단순 포렌식 검색용(수집 단가가 Analytics 대비 최대 80% 이상 저렴, 단 실시간 Alert 제한).
  - `Archive` 티어: 최대 12년 장기 규제 보관(쿼리 전 Search Job / Restore 복원 필요).

### 3.3 Metric Alerts vs Log Search Alerts & Application Insights

| 구분 | **Metric Alerts** | **Log Search Alerts (KQL)** | **Activity Log Alerts** |
| :--- | :--- | :--- | :--- |
| **데이터 소스** | Azure Platform Metrics / Custom Metrics | Log Analytics Workspace (KQL 쿼리) | 구독 제어 평면 변경 이벤트 (`Write`/`Delete`) |
| **감지 지연** | **초 단위 (1분 미만 실시간)** | 수 분~15분 (로그 수집 파이프라인+쿼리 주기) | 거의 실시간 (제어 평면 이벤트) |
| **최적 용도** | CPU > 85%, Service Bus Dead-Letter 급증, **Autoscale 트리거** | 특정 에러 패턴 상관분석, 무차별 로그인 5회 실패 탐지 | **"누군가 NSG 규칙을 0.0.0.0/0으로 열었거나 KeyVault 삭제 시도"** |

* **Application Insights (Workspace-based + OpenTelemetry)**: 분산 트레이싱(`traceparent` W3C 컨텍스트), **Application Map**(의존성 HTTP/SQL 지연 병목 시각화), **Live Metrics**(무부하 1초 실시간 스트림), **Smart Detection**(실패율 급증 자동 이상 탐지)을 제공하며, 고트래픽 API는 **Adaptive Sampling**으로 텔레메트리 비용을 제어합니다.

---

## 4. 하이브리드 제어 평면 (Azure Arc) & 클라우드 보안 태세 (Defender / Sentinel)

### 4.1 Azure Arc (Enabled Servers · Enabled Kubernetes · Data Services)

온프레미스 VMware, 물리 서버, AWS EKS, GCP GKE를 ExpressRoute로 네트워크만 연결하는 것으로는 Azure 거버넌스가 적용되지 않습니다. **Azure Arc**는 외부 자산을 Azure Resource Manager(ARM)의 일급 리소스(First-class Resource)로 투영합니다:

* **Arc-enabled Servers**: 온프레미스 Linux/Windows 서버에 `Connected Machine Agent`를 설치하면 Azure Portal에서 `Azure Policy Guest Configuration`, `Azure Update Manager`(패치 자동화), `AMA` 모니터링, `Defender for Servers`, 그리고 `Microsoft Entra ID Managed Identity`까지 온프레미스 서버에서 동일하게 사용 가능합니다.
* **Arc-enabled Kubernetes**: 온프레미스 OpenShift, EKS, GKE 클러스터에 아웃바운드 TLS(443)만으로 `Flux v2 GitOps` 배포 일관성, `Azure Policy for Kubernetes`(Gatekeeper 기반 Pod 보안 통제), `Defender for Containers`를 일괄 강제합니다.

### 4.2 Microsoft Defender for Cloud vs Microsoft Sentinel

| 비교 축 | **Microsoft Defender for Cloud (CSPM + CWPP)** | **Microsoft Sentinel (SIEM + SOAR)** |
| :--- | :--- | :--- |
| **핵심 역할** | **사전 예방적 보안 태세(Secure Score, Attack Path)** 및 **워크로드 특화 위협 탐지**(SQLi, 컨테이너 이상행위, Blob 악성코드 스캔) | **전사 멀티소스 로그 상관분석(SIEM)**, 위협 헌팅(KQL), **자동 대응 플레이북(SOAR Logic Apps)** |
| **멀티클라우드 범위** | Azure, AWS, GCP 리소스의 Misconfiguration 통합 점수화 | Azure + AWS CloudTrail + GCP + 온프레미스 방화벽/EDR(M365 Defender) 전수 통합 |
| **AZ-305 설계 정석** | **Defender CSPM**으로 외부 노출→DB 공격 경로(Attack Path) 사전 제거 + **Defender for Storage/SQL/Containers** 활성화 | Defender 경보 + Entra Sign-in + Firewall 로그를 **Sentinel**로 모아 SOAR로 침해 계정 즉시 비활성화 |

---

## 5. Domain 1 실전 시험 함정 Top 5 요약

1. **"Resource Group으로 환경(Dev/Prod)과 청구·쿼터를 격리한다"** → ❌ 오답! 청구·쿼터·Owner 블라스트 반경 격리는 반드시 **Subscription** 단위로 분리하고, 관리 정책은 **Management Group**에 할당합니다.
2. **"Azure RBAC으로 특정 리전(Korea Central)에만 리소스 생성을 허용한다"** → ❌ 오답! 리전·SKU·태그·암호화 속성 강제는 RBAC이 아니라 **Azure Policy (`Deny` / `Modify` / `DeployIfNotExists`)**입니다.
3. **"Storage Account에 `ReadOnly` Lock을 걸어 데이터 변조를 막는다"** → ❌ 위험! `ReadOnly` ARM 잠금은 데이터 평면 쓰기 및 `listKeys`까지 차단해 애플리케이션 장애를 유발합니다. 삭제 방지는 **`CanNotDelete` Lock**, 데이터 불변성은 **Storage Immutable Policy(WORM)**입니다.
4. **"기존 MMA/OMS 에이전트로 로그를 수집한다"** → ❌ 구버전 오답! 항상 **Azure Monitor Agent(AMA) + Data Collection Rules(DCR)**가 정답입니다.
5. **"GitHub Actions에서 Azure로 배포할 때 Managed Identity를 쓴다"** → ❌ 오답! GitHub Actions/외부 K8s는 **`Workload Identity Federation`(OIDC)**, Azure 내부 리소스(VM/App Service/AKS) 간 인증은 **`Managed Identity`**입니다.

---

## 6. 공식 문서 레퍼런스
- [Microsoft Entra ID Managed Identities Overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview)
- [Azure Landing Zones — Management Group and Subscription Organization](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org)
- [Azure Policy Effects Reference (Deny, Modify, DeployIfNotExists)](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effects)
- [Azure Monitor Agent & Data Collection Rules (DCR)](https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-overview)
