# 🔐 Domain 1: Azure AI 계획 · 보안 · Microsoft Foundry 운영 (25–30%)

> **엔터프라이즈 Azure AI의 첫 단추: API 키를 없애고(Entra ID), 네트워크를 격리(Private Link)하며, AI Gateway로 토큰·비용을 통제한다**  
> 공식 참조: [Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry) · [Disable Local Auth](https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth) · [Private Endpoints](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-virtual-networks) · [Disconnected Containers](https://learn.microsoft.com/en-us/azure/ai-services/containers/disconnected-containers)

---

## 1. 엔터프라이즈 Azure AI 제로트러스트 보안 & 컨테이너 아키텍처

<figure class="textbook-figure">
  <img src="./assets/images/06_azure_ai_enterprise_security.svg" alt="엔터프라이즈 Azure AI 제로트러스트 보안, 컨테이너 배포 및 AI Gateway 운영" />
  <figcaption><strong>[그림 6]</strong> Entra ID Keyless 인증, Private Link, CMK, Connected/Disconnected Docker 컨테이너, 그리고 APIM AI Gateway 통합 운영 구조</figcaption>
</figure>

### 1.1 인증 전략: Microsoft Entra ID RBAC vs API Keys (시험·실무 최빈출)

| 비교 항목 | Microsoft Entra ID + Managed Identity (✅ 권장) | API Key (`Ocp-Apim-Subscription-Key`) (⚠️ 개발용) |
| :--- | :--- | :--- |
| **보안성** | 단기 OAuth 2.0 토큰 자동 로테이션, 정적 비밀 0 | 정적 문자열, 만료 없음, 유출 시 무제한 악용 |
| **감사 추적** | 호출한 개별 사용자/앱 ID 정확 추적 | 키 공유 시 누가 호출했는지 구분 불가 |
| **강제 적용** | 리소스/Azure Policy에서 **`disableLocalAuth = true`** 설정 | 불가피 시 **Azure Key Vault** 저장 + 주기적 로테이션 |
| **주요 RBAC 역할** | `Foundry User`, `Foundry Owner`, `Foundry Project Manager`, `Cognitive Services User` | — |

### 1.2 Multi-Service Resource vs Single-Service Resource 선택 공식

- **Multi-Service (`Azure AI Services`)**: Vision + Language + Speech + Translator + Document Intelligence를 **단일 엔드포인트·단일 청구서**로 통합 관리. 빠르고 간편하지만, 부여된 키/역할이 묶인 모든 서비스에 접근 가능하므로 Blast Radius가 넓음.
- **Single-Service**: 무료 티어(`F0`)가 필요하거나, 부서/서비스별로 **독립된 최소 권한 RBAC·별도 비용 청구·독립 쿼터**가 필요할 때 선택.

### 1.3 네트워크 격리 & 데이터 프라이버시

1. **Azure Private Link (Private Endpoint)**: AI 리소스에 VNet 사설 IP를 할당하고 `privatelink.cognitiveservices.azure.com` Private DNS Zone을 연결해 퍼블릭 인터넷 노출을 0으로 차단합니다.
2. **Customer-Managed Keys (CMK)**: Azure Key Vault에 보관한 고객 직접 관리 키로 파인튜닝 모델·저장 데이터를 암호화합니다.
3. **Azure OpenAI 엔터프라이즈 프라이버시 보장**: 고객 프롬프트와 응답은 OpenAI 공용 모델 학습에 절대 사용되지 않으며, 기본 30일 남용 모니터링(Abuse Monitoring)도 엔터프라이즈 적격 고객은 승인 후 **옵트아웃(Modified Abuse Monitoring)** 가능합니다.

### 1.4 엣지 · 폐쇄망 Docker 컨테이너 배포 (Connected vs Disconnected)

| 구분 | Connected Containers | Disconnected Containers (Air-Gapped) |
| :--- | :--- | :--- |
| **데이터 처리 위치** | 온프레미스 / AKS / 엣지 로컬 (외부 미전송) | 완전 폐쇄망 로컬 (인터넷 연결 0) |
| **Azure 통신** | 과금 미터링(Billing Telemetry)만 주기 전송 | **통신 없음** (라이선스 파일 + 로컬 사용량 로그) |
| **과금/승인** | 일반 종량제 API 키 | **Commitment Tier** 사전 약정 + Microsoft 승인 필수 |

---

## 2. Azure AI 운영 관측성 & APIM AI Gateway FinOps

- **Azure Monitor Diagnostic Settings**: `Audit`, `RequestResponse`, `Trace` 로그 및 토큰·429 오류·지연 메트릭을 **Log Analytics Workspace / Storage / Event Hubs**로 스트리밍해 SIEM 감사 및 알람을 구성합니다.
- **Azure API Management (AI Gateway 패턴)**:
  - `azure-openai-token-limit` 정책으로 팀/테넌트별 **분당 토큰 한도(TPM)** 강제.
  - 여러 리전의 Azure OpenAI 백엔드에 서킷 브레이커 기반 **멀티 리전 로드 밸런싱** + **PTU 포화 시 Pay-As-You-Go로 자동 Spillover** 구성.


---

## 5. 실전 Microsoft Foundry 운영 & PTU 용량 산정 · APIM AI Gateway 아키텍처

### 5.1 PTU (Provisioned Throughput Units) vs Pay-As-You-Go 산정 기준
- **PTU 선택 기준**: ① 분당 토큰 처리량(TPM)이 일정 이상으로 상시 발생, ② P95 지연시간 SLA 보장 필수, ③ 다른 테넌트 트래픽 폭주(Noisy Neighbor)로부터 완전 격리 필요.
- **Spillover (오버플로우) 패턴**: Azure API Management (APIM)의 **Circuit Breaker + Load Balancing Backend Pool**을 구성해 기본 트래픽은 **PTU**로 보내고, PTU가 `429 Too Many Requests`를 반환하면 초과 트래픽만 **PayGo Global Standard**로 자동 우회해 비용과 가용성을 동시에 잡습니다.

### 5.2 Foundry Project RBAC 최소 권한 분리
| 역할 | 권한 범위 | 대상 사용자 |
| :--- | :--- | :--- |
| **Azure AI Developer / Foundry User** | 모델 추론 호출, Playground, Prompt Flow 실행 (인프라/네트워크 변경 불가) | 앱 개발자, 프롬프트 엔지니어 |
| **Cognitive Services OpenAI Contributor** | 모델 배포(Deployments) 생성·삭제, TPM 할당 조정 | MLOps / 플랫폼 엔지니어 |
| **Cognitive Services OpenAI User** | 추론 API(`chat/completions`, `embeddings`) 호출 전용 (Managed Identity 부여 표준!) | 백엔드 마이크로서비스 (App Service / AKS) |


---

## 6. Microsoft Foundry RBAC · Azure Policy · Entra ID Keyless 실전 Lab

프로덕션 Azure AI 환경에서는 정적 API 키(`Ocp-Apim-Subscription-Key`)를 코드나 환경변수에 두는 순간 보안 감사에서 즉시 부적합 판정을 받습니다. **Azure Policy로 로컬 인증을 차단**하고, **Managed Identity + RBAC + Keyless Python SDK** 로 연결하는 것이 표준입니다.

### 6.1 Keyless 인증 (Entra ID Managed Identity) Python SDK 패턴

```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AzureOpenAI
from azure.ai.contentsafety import ContentSafetyClient

# 로컬 개발 시 Azure CLI / VS Code 로그인 자격 증명 사용,
# 운영(AKS / App Service / Container Apps)에서는 자동으로 Managed Identity 토큰 발급
credential = DefaultAzureCredential()

# 1. Azure OpenAI Keyless 호출 (Cognitive Services OpenAI User RBAC 필수)
token_provider = get_bearer_token_provider(
    credential, "https://cognitiveservices.azure.com/.default"
)
aoai_client = AzureOpenAI(
    azure_endpoint="https://corp-foundry-prod.openai.azure.com/",
    azure_ad_token_provider=token_provider,
    api_version="2025-03-01-preview",
)

# 2. Azure AI Content Safety Keyless 호출 (Cognitive Services User RBAC 필수)
safety_client = ContentSafetyClient(
    endpoint="https://corp-safety-prod.cognitiveservices.azure.com/",
    credential=credential,
)
```

### 6.2 Azure CLI로 로컬 인증 차단 + Private Endpoint + RBAC 할당

```bash
# 1. Azure AI / Foundry 리소스의 API 키 인증(Local Auth) 및 퍼블릭 네트워크 접근 영구 차단
az cognitiveservices account update \
  --name corp-foundry-prod \
  --resource-group rg-ai-prod \
  --custom-domain corp-foundry-prod \
  --api-properties '{"disableLocalAuth": true}' \
  --public-network-access Disabled

# 2. 백엔드 앱의 Managed Identity에 최소 권한 추론 역할(OpenAI User)만 부여
APP_MI_PRINCIPAL_ID="<managed-identity-object-id>"
RESOURCE_ID=$(az cognitiveservices account show -n corp-foundry-prod -g rg-ai-prod --query id -o tsv)

az role assignment create \
  --assignee-object-id "$APP_MI_PRINCIPAL_ID" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "$RESOURCE_ID"
```

### 6.3 Azure Policy를 통한 조직 차원의 예방 통제 (`disableLocalAuth`)

```json
{
  "if": {
    "allOf": [
      { "field": "type", "equals": "Microsoft.CognitiveServices/accounts" },
      { "field": "Microsoft.CognitiveServices/accounts/disableLocalAuth", "notEquals": true }
    ]
  },
  "then": {
    "effect": "deny"
  }
}
```

> **아키텍트 설계 포인트**: `disableLocalAuth = true` 를 켜기 전에 반드시 애플리케이션 코드와 Azure AI Search Skillset(Indexer Managed Identity 연결)이 모두 Entra ID 토큰 기반으로 전환되었는지 확인하세요. 전환 전 활성화하면 기존 API 키 기반 호출이 일제히 `401 Unauthorized` 로 실패합니다.

---

## 7. APIM AI Gateway 정책 XML & PTU-to-PayGo Spillover 아키텍처

여러 사업부가 하나의 Azure OpenAI 리소스를 공유할 때 **Noisy Neighbor(한 부서의 대량 호출로 전사 429 장애 유발)** 를 막고, **PTU 예약 비용을 극대화하면서 피크 트래픽을 무중단 처리**하려면 **Azure API Management (APIM) AI Gateway** 가 필수입니다.

### 7.1 APIM 토큰 제한 + PTU → PayGo 자동 우회(Spillover) 구성 원리

```xml
<!-- APIM Inbound Policy: 테넌트별 TPM 쿼터 강제 + PTU 우선 라우팅 후 429 시 PayGo 우회 -->
<policies>
  <inbound>
    <base />
    <!-- 1. 부서(Subscription ID)별 분당 50,000 토큰 상한 강제 및 응답 헤더 노출 -->
    <azure-openai-token-limit
      counter-key="@(context.Subscription.Id)"
      tokens-per-minute="50000"
      estimate-prompt-tokens="true"
      remaining-tokens-header-name="x-ratelimit-remaining-tokens" />

    <!-- 2. Redis 시맨틱 캐시 조회 (유사 질의는 LLM 호출 생략) -->
    <azure-openai-semantic-cache-lookup
      score-threshold="0.92"
      embeddings-backend-id="aoai-embed-backend"
      embeddings-backend-auth="system-assigned" />

    <!-- 3. Priority 1(PTU) → 429/503 Circuit Breaker 발동 시 Priority 2(Global Standard PayGo)로 자동 Spillover -->
    <set-backend-service backend-id="aoai-ptu-paygo-pool" />
  </inbound>
  <outbound>
    <base />
    <azure-openai-semantic-cache-store duration="3600" />
    <!-- 4. 부서별 비용 차지백(Chargeback)을 위해 토큰 소비 메트릭을 Event Hubs/Monitor로 방출 -->
    <azure-openai-emit-token-metric namespace="ai-finops">
      <dimension name="SubscriptionId" value="@(context.Subscription.Id)" />
      <dimension name="ClientIP" value="@(context.Request.IpAddress)" />
    </azure-openai-emit-token-metric>
  </outbound>
</policies>
```

### 7.2 PTU vs PayGo 용량 산정 및 비용 최적화 의사결정표

| 트래픽 특성 | 권장 배포 전략 | 이유 및 FinOps 효과 |
| :--- | :--- | :--- |
| **예측 불규칙 + 일평균 호출 적음** | **Global Standard (PayGo)** | 유휴 시간 비용 \$0, 글로벌 유휴 용량으로 가장 높은 기본 TPM 한도 확보 |
| **24/7 높은 베이스라인 + P95 초저지연 SLA 필수** | **PTU 예약 (1개월/1년 Reservation)** | 전용 처리량 확보, 타 고객 트래픽 영향(Noisy Neighbor) 제로, 대량 시 PayGo 대비 단가 절감 |
| **평소 100 PTU + 월말 3일간 250 PTU 스파이크** | **100 PTU + APIM Spillover(PayGo)** | 250 PTU를 상시 예약하는 낭비 없이, 3일간 스파이크만 PayGo로 자동 우회 처리 |
| **EU GDPR 등 역내 데이터 처리 엄격 준수** | **Data Zone Standard / Data Zone PTU (EU)** | EU 권역 내 다중 리전 고가용성 유지 + 역외 데이터 반출 방지 |

---

## 8. Connected vs Disconnected Docker 컨테이너 실전 배포 & Azure Monitor 진단

국방·의료 폐쇄망·제조 공장 엣지 등 **데이터를 클라우드로 보낼 수 없는 환경**에서는 Azure AI Services 컨테이너(Read OCR, Language Sentiment/PII, Speech STT/TTS 등)를 로컬 Docker 또는 AKS에 배포합니다.

### 8.1 Connected vs Disconnected 실행 명령 비교

```bash
# 1. Connected Container: 입력 데이터는 로컬 처리, 과금 미터링만 Azure로 전송 (인터넷 필요)
docker run --rm -d -p 5000:5000 --memory 8g --cpus 4 \
  mcr.microsoft.com/azure-cognitive-services/vision/read:latest \
  Eula=accept \
  Billing=https://corp-ai-multi.cognitiveservices.azure.com/ \
  ApiKey="<key-from-keyvault>"

# 2. Disconnected Container: 완전 에어갭 폐쇄망 (사전 승인 + 오프라인 라이선스 파일 마운트)
docker run --rm -d -p 5000:5000 --memory 8g --cpus 4 \
  -v /opt/ai-licenses:/license \
  -v /opt/ai-usage-logs:/logs \
  mcr.microsoft.com/azure-cognitive-services/textanalytics/sentiment:latest \
  Eula=accept \
  DownloadLicense=False \
  LicensePath=/license \
  Mounts:Output=/logs
```

### 8.2 Azure Monitor Log Analytics KQL 운영 장애 진단 쿼리

```kusto
// 지난 24시간 동안 Azure OpenAI / AI Services에서 발생한 429/5XX 오류 및 모델별 토큰 소비량 집계
AzureDiagnostics
| where TimeGenerated > ago(24h)
| where Category == "RequestResponse" or Category == "Audit"
| summarize
    TotalCalls = count(),
    Throttled429 = countif(ResultSignature == "429"),
    AuthErrors401_403 = countif(ResultSignature in ("401", "403")),
    AvgDurationMs = avg(DurationMs)
  by OperationName, ResultSignature
| order by Throttled429 desc
```

---

## 9. Domain 1 트러블슈팅 플레이북 & AI-103/AI-900 시험 함정

### 9.1 엔터프라이즈 운영 장애 진단 플레이북

| 장애 증상 | 근본 원인 | 진단 도구 / 확인 지표 | 해결 조치 |
| :--- | :--- | :--- | :--- |
| **`disableLocalAuth=true` 설정 직후 RAG Indexer가 401 오류로 실패** | Azure AI Search Indexer가 OpenAI/Storage에 API 키 대신 Managed Identity로 인증해야 함 | Indexer Execution History 오류 메시지 | AI Search 리소스의 System-assigned Managed Identity에 `Cognitive Services OpenAI User` 및 `Storage Blob Data Reader` 부여 |
| **Private Endpoint 연결 후 앱에서 공용 IP로 계속 접근 시도** | **Private DNS Zone**(`privatelink.cognitiveservices.azure.com`) VNet 링크 누락 | `nslookup <name>.openai.azure.com` 결과 IP 확인 (10.x 사설 IP여야 함) | VNet에 Private DNS Zone 연결 및 A 레코드 등록 |
| **피크 시간대 `429 Too Many Requests` 급증** | 단일 리전 PayGo TPM 할당량 포화 또는 PTU 한계 초과 | Azure Monitor `TokenTransaction`, `ProcessedPromptTokens` | **APIM AI Gateway 멀티 리전 로드밸런싱 + PTU-to-PayGo Spillover** 구성 또는 Global Standard 전환 |
| **Connected Container가 구동 20분 후 자동 종료됨** | 방화벽이 Azure 과금 엔드포인트(`*.cognitiveservices.azure.com`) 아웃바운드 통신 차단 | `docker logs` 내 `Billing endpoint unreachable` 확인 | 아웃바운드 443 허용 또는 완전 폐쇄망이면 **Disconnected Container** 라이선스 신청 |
| **보안 감사에서 "누가 어떤 프롬프트를 보냈는지 추적 불가" 지적** | 공용 API 키 공유 및 Diagnostic Settings 미구성 | Resource Diagnostic Settings 확인 | **Entra ID 인증 강제** + `Audit` / `RequestResponse` 로그를 Log Analytics로 연동 |

### 9.2 AI-103 / AI-900 Domain 1 시험 최빈출 함정

1. **함정 1 — "부서별로 완전히 분리된 쿼터와 최소 권한 RBAC이 필요할 때 Multi-Service 리소스를 고른다"**:
   - Multi-Service 리소스는 여러 AI 서비스를 한 키/엔드포인트로 묶어 편리하지만 **부서별 독립 쿼터·최소 권한 분리·무료 티어(F0)** 가 필요하면 반드시 **Single-Service 리소스** 를 써야 합니다.
2. **함정 2 — "EU 데이터 주권을 준수하면서 단일 리전보다 높은 용량이 필요할 때 Global Standard를 고른다"**:
   - `Global Standard` 는 전 세계 리전으로 추론 요청을 라우팅하므로 데이터 거주지 규정을 위반합니다. 권역 주권 + 고용량 조합은 **`Data Zone Standard (EU)`** 또는 **`Data Zone PTU (EU)`** 가 정답입니다!
3. **함정 3 — "완전 인터넷이 차단된 잠수함/군사 망에서 Connected Container를 배포한다"**:
   - Connected Container는 최소 15분마다 Azure로 과금 미터링을 전송해야 하므로 인터넷이 없으면 멈춥니다. 완전 에어갭 환경은 반드시 **Disconnected Container + Commitment Tier + 오프라인 라이선스** 입니다.
4. **함정 4 — "AI 리소스의 API 키 사용을 영구 금지하려면 Key Vault에 키를 숨기기만 하면 된다"**:
   - Key Vault에 키를 넣어도 리소스 자체에서 키 인증이 살아 있으면 키 유출 위험이 남습니다. 아예 키 자체를 무력화하려면 **`disableLocalAuth = true` + Azure Policy (`Deny`)** 를 적용해야 합니다.
5. **함정 5 — "백엔드 마이크로서비스에 Azure OpenAI 호출 권한만 줄 때 `Foundry Owner` 나 `Cognitive Services Contributor` 를 부여한다"**:
   - 최소 권한 원칙(PoLP)상 앱 런타임 Managed Identity에는 리소스 관리 권한이 없는 **`Cognitive Services OpenAI User`** (추론 전용)만 부여해야 합니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 금융권 멀티 사업부 Foundry 플랫폼 거버넌스

### 10.1 시나리오 요구사항
- **조직 구조**: 카드, 은행, 보험 3개 사업부가 하나의 Azure 엔터프라이즈 구독 내 **Microsoft Foundry** 를 공동 사용해야 함.
- **보안 요건**: ① 정적 API 키 완전 금지(Entra ID 전용), ② 퍼블릭 인터넷 차단(Private Link), ③ 고객 데이터 및 파인튜닝 가중치는 고객 소유 Key Vault 키(CMK)로 암호화하고 30일 남용 모니터링(Abuse Monitoring)에서도 면제되어야 함.
- **비용/성능 요건**: 챗봇 기본 트래픽(80 PTU)은 P95 지연 1.5초 이하를 보장하되, 월말 청구서 문의 폭주 시 자동 우회하고 사업부별 토큰 비용을 분리 집계(Chargeback)해야 함.

### 10.2 아키텍트 정답 설계 & 구현 체크리스트

| 설계 영역 | 채택 아키텍처 | 검증 기준 (Audit & Verification) |
| :--- | :--- | :--- |
| **1. Foundry 격리 계층** | 단일 **Foundry Resource** 하위에 `proj-card`, `proj-bank`, `proj-ins` 3개 **Foundry Project** 분리 | 각 Project의 AI Search/Storage Connection과 `Foundry User` RBAC을 Entra ID 보안 그룹별로 격리 |
| **2. 네트워크 & 키 통제** | **Private Endpoint** + Private DNS + **`disableLocalAuth=true`** + **CMK(Key Vault)** + **Azure Policy(`Deny`)** | `az cognitiveservices account show` 에서 `publicNetworkAccess: "Disabled"`, `disableLocalAuth: true` 확인 |
| **3. 프라이버시 옵트아웃** | **Data Zone PTU** + **Modified Abuse Monitoring** 승인 | Microsoft 심사 승인을 통해 프롬프트/응답 30일 저장 및 인간 검토 완전 비활성화 |
| **4. 게이트웨이 & FinOps** | **APIM AI Gateway** (`azure-openai-token-limit` + Priority Pool **PTU → PayGo Spillover** + `emit-token-metric`) | 사업부 Subscription ID별 TPM 상한 강제 및 Log Analytics / Power BI 차지백 대시보드 구축 |
| **5. 오프라인 백업 OCR** | 사내 폐쇄망 전산실용 **Disconnected Container (Read OCR)** | 오프라인 `.lic` 라이선스 + Commitment Tier 적용으로 인터넷 단절 상태에서도 문서 전처리 지속 |

### 10.3 AI-103 / AI-900 Domain 1 실전 자가 점검 (Self-Check)

- [ ] `DefaultAzureCredential` + `get_bearer_token_provider` 로 Keyless Azure OpenAI 클라이언트를 초기화할 수 있는가?
- [ ] **Global Standard**, **Data Zone Standard**, **Regional Standard**, **PTU** 중 데이터 주권과 용량 요구사항에 맞는 SKU를 즉답할 수 있는가?
- [ ] **APIM AI Gateway** 의 `azure-openai-token-limit`, 시맨틱 캐시, PTU-to-PayGo Spillover 백엔드 풀 구조를 설명할 수 있는가?
- [ ] **Connected Container** 와 **Disconnected Container** 의 통신·승인·라이선스 차이를 구별할 수 있는가?


### 10.4 Azure OpenAI PTU 용량 산정 & Diagnostic Settings CLI 스니펫

```bash
# 1. Azure Monitor Diagnostic Settings로 Audit 및 RequestResponse 로그를 Log Analytics로 전송
FOUNDRY_ID=$(az cognitiveservices account show -n corp-foundry-prod -g rg-ai-prod --query id -o tsv)
LAW_ID=$(az monitor log-analytics workspace show -n law-ai-sec -g rg-sec-ops --query id -o tsv)

az monitor diagnostic-settings create \
  --name ai-security-audit-diag \
  --resource "$FOUNDRY_ID" \
  --workspace "$LAW_ID" \
  --logs '[{"category":"Audit","enabled":true},{"category":"RequestResponse","enabled":true},{"category":"Trace","enabled":true}]' \
  --metrics '[{"category":"AllMetrics","enabled":true}]'
```

> **PTU 용량 산정 공식 팁**: 피크 분당 입력 토큰($T_{in}$), 출력 토큰($T_{out}$), 출력 토큰 가중치(모델별 Output-to-Input 배율)를 합산해 Microsoft Foundry Capacity Calculator로 최소 PTU를 산정한 뒤, **베이스라인(80%)만 PTU로 예약** 하고 나머지 20% 스파이크는 APIM Spillover로 넘기는 것이 가장 경제적입니다.

---

## 11. Azure API Management AI Gateway 심화 아키텍처 (Circuit Breaker · Redis 캐시 · Chargeback)

실무 엔터프라이즈 Azure AI 플랫폼에서는 단순히 `<azure-openai-token-limit>` 정책 하나를 거는 수준을 넘어, **백엔드 풀(Backend Pool)의 자동 장애 격리(Circuit Breaker)**, **우선순위 기반 PTU→PayGo Spillover**, **Azure Managed Redis 시맨틱 캐싱**, 그리고 **부서별 차지백(FinOps Chargeback)** 을 결합한 다계층 게이트웨이를 설계합니다.

### 11.1 APIM Backend Pool & Circuit Breaker Bicep 구성 (PTU → PayGo 자동 장애 조치)

단일 OpenAI 리소스가 `429 Too Many Requests` 나 `503 Service Unavailable` 을 반환할 때 클라이언트 재시도에만 의존하면 P99 지연이 폭증합니다. APIM 리소스의 **Backend Pool + Circuit Breaker** 를 Bicep으로 선언하면, 특정 백엔드가 지정 시간 내에 임계치 이상의 `429`/`5xx` 를 낼 때 서킷을 열어(Open) 트래픽을 즉시 다음 Priority 백엔드(`Global Standard`)로 넘깁니다.

```bicep
// apim-ai-backends.bicep: PTU(Priority 1) + Multi-Region PayGo(Priority 2) Circuit Breaker 풀
param apimName string
param ptuEndpoint string
param paygoEastUsEndpoint string
param paygoSwedenEndpoint string

resource apim 'Microsoft.ApiManagement/service@2023-09-01-preview' existing = {
  name: apimName
}

// 1. Priority 1: 전용 PTU 백엔드 (Circuit Breaker 적용)
resource backendPtu 'Microsoft.ApiManagement/service/backends@2023-09-01-preview' = {
  parent: apim
  name: 'aoai-ptu-kr-primary'
  properties: {
    url: '${ptuEndpoint}/openai'
    protocol: 'http'
    credentials: {
      managedIdentity: {
        resource: 'https://cognitiveservices.azure.com/'
      }
    }
    circuitBreaker: {
      rules: [
        {
          name: 'ptu-429-breaker'
          failureCondition: {
            count: 3
            interval: 'PT10S'
            statusCodeRanges: [
              { min: 429, max: 429 }
              { min: 500, max: 503 }
            ]
          }
          tripDuration: 'PT30S'
          acceptRetryAfter: true // Azure OpenAI Retry-After 헤더 시간만큼 자동 차단
        }
      ]
    }
  }
}

// 2. Priority 2: Global Standard / Multi-Region PayGo 백엔드
resource backendPaygoA 'Microsoft.ApiManagement/service/backends@2023-09-01-preview' = {
  parent: apim
  name: 'aoai-paygo-eastus'
  properties: {
    url: '${paygoEastUsEndpoint}/openai'
    protocol: 'http'
    credentials: { managedIdentity: { resource: 'https://cognitiveservices.azure.com/' } }
  }
}

resource backendPaygoB 'Microsoft.ApiManagement/service/backends@2023-09-01-preview' = {
  parent: apim
  name: 'aoai-paygo-sweden'
  properties: {
    url: '${paygoSwedenEndpoint}/openai'
    protocol: 'http'
    credentials: { managedIdentity: { resource: 'https://cognitiveservices.azure.com/' } }
  }
}

// 3. Priority + Weighted Pool 통합
resource aoaiPool 'Microsoft.ApiManagement/service/backends@2023-09-01-preview' = {
  parent: apim
  name: 'aoai-ptu-paygo-pool'
  properties: {
    type: 'Pool'
    pool: {
      services: [
        { id: backendPtu.id, priority: 1, weight: 100 }
        { id: backendPaygoA.id, priority: 2, weight: 50 }
        { id: backendPaygoB.id, priority: 2, weight: 50 }
      ]
    }
  }
}
```

> **아키텍트 설계 포인트**: `acceptRetryAfter: true` 를 활성화하면 백엔드가 반환한 `Retry-After` 헤더 시간 동안 서킷이 열려 불필요한 재시도 폭주(Retry Storm)를 막습니다. 또한 `retry` 정책(`<retry condition="@(context.Response.StatusCode == 429 || context.Response.StatusCode >= 500)" count="2" interval="0" first-fast-retry="true">`)을 `<backend>` 섹션에 감싸야 첫 번째 PTU 실패 요청 자체가 사용자에게 에러로 가지 않고 같은 HTTP 트랜잭션 안에서 즉시 Priority 2 PayGo 백엔드로 재전송됩니다.

### 11.2 APIM `<backend>` 재시도 + 시맨틱 캐시 파티션 격리 & FinOps Chargeback KQL

멀티테넌트 환경에서는 **캐시 키 격리** 와 **토큰 메트릭 기반 부서별 차지백** 이 핵심입니다. 아래 패턴은 `X-Tenant-Tier` 에 따라 다른 TPM 한도를 부여하고, Redis 시맨틱 캐시 적중 여부(`cache-hit`)를 응답 헤더로 기록하며, Log Analytics에서 부서별 예상 비용을 산출하는 완성형 흐름입니다.

```xml
<!-- APIM Operation Policy: 테넌트 계층별 동적 TPM + Retry 기반 Spillover -->
<policies>
  <inbound>
    <base />
    <!-- Managed Identity로 백엔드 Azure OpenAI 인증 (API 키 헤더 제거) -->
    <authentication-managed-identity resource="https://cognitiveservices.azure.com" />
    <!-- 부서 구독 메타데이터에 따라 TPM 상한 동적 할당 -->
    <set-variable name="deptTier" value="@(context.Request.Headers.GetValueOrDefault("X-Dept-Tier", "standard"))" />
    <choose>
      <when condition="@(context.Variables.GetValueOrDefault<string>("deptTier") == "vip")">
        <azure-openai-token-limit counter-key="@(context.Subscription.Id)" tokens-per-minute="150000" estimate-prompt-tokens="true" remaining-tokens-header-name="x-ratelimit-remaining-tokens" tokens-consumed-header-name="x-ratelimit-consumed-tokens" />
      </when>
      <otherwise>
        <azure-openai-token-limit counter-key="@(context.Subscription.Id)" tokens-per-minute="30000" estimate-prompt-tokens="true" remaining-tokens-header-name="x-ratelimit-remaining-tokens" />
      </otherwise>
    </choose>
    <!-- 정적 FAQ 엔드포인트에 한해 시맨틱 캐시 조회 (개인화 쿼리는 바이패스) -->
    <choose>
      <when condition="@(context.Request.Headers.GetValueOrDefault("X-Cache-Scope", "none") == "public-faq")">
        <azure-openai-semantic-cache-lookup score-threshold="0.93" embeddings-backend-id="aoai-embed-backend" embeddings-backend-auth="system-assigned" max-message-count="3" />
      </when>
    </choose>
    <set-backend-service backend-id="aoai-ptu-paygo-pool" />
  </inbound>
  <backend>
    <!-- 429/503 발생 시 Circuit Breaker가 열린 백엔드를 건너뛰고 Priority 2로 즉시 재시도 -->
    <retry condition="@(context.Response.StatusCode == 429 || context.Response.StatusCode == 503)" count="2" interval="0" first-fast-retry="true">
      <forward-request buffer-request-body="true" />
    </retry>
  </backend>
  <outbound>
    <base />
    <choose>
      <when condition="@(context.Request.Headers.GetValueOrDefault("X-Cache-Scope", "none") == "public-faq")">
        <azure-openai-semantic-cache-store duration="7200" />
      </when>
    </choose>
    <azure-openai-emit-token-metric namespace="ai-finops">
      <dimension name="SubscriptionId" value="@(context.Subscription.Id)" />
      <dimension name="DeptTier" value="@(context.Variables.GetValueOrDefault<string>("deptTier"))" />
      <dimension name="DeploymentName" value="@(context.Request.MatchedParameters.GetValueOrDefault("deployment-id", "unknown"))" />
    </azure-openai-emit-token-metric>
  </outbound>
</policies>
```

```kusto
// Application Insights customMetrics 기반 부서별 Prompt / Completion 토큰 소비량 및 추정 비용 차지백
customMetrics
| where timestamp > ago(30d)
| where name in ("TotalTokens", "PromptTokens", "CompletionTokens")
| extend SubscriptionId = tostring(customDimensions["SubscriptionId"]),
         Deployment = tostring(customDimensions["DeploymentName"])
| summarize
    PromptTokens = sumif(valueSum, name == "PromptTokens"),
    CompletionTokens = sumif(valueSum, name == "CompletionTokens")
  by SubscriptionId, Deployment
| extend EstimatedCostUSD = round((PromptTokens / 1000000.0) * 2.5 + (CompletionTokens / 1000000.0) * 10.0, 2)
| order by EstimatedCostUSD desc
```

---

## 12. Microsoft Foundry RBAC · Azure Policy · `AIProjectClient` 엔터프라이즈 Bicep & Python Lab

### 12.1 Foundry Resource · Private Link · CMK · Azure Policy 통합 Bicep 패턴

엔터프라이즈 랜딩 존에서는 **Foundry Account(`Microsoft.CognitiveServices/accounts`, `kind: AIServices`)** 와 하위 **Foundry Project** 를 IaC로 배포할 때, `disableLocalAuth: true`, `publicNetworkAccess: 'Disabled'`, `networkAcls.defaultAction: 'Deny'`, Key Vault **CMK(Customer-Managed Keys)**, 그리고 **Private DNS Zone** 연결까지 한 번에 프로비저닝해야 합니다.

```bicep
// foundry-enterprise.bicep: Zero-Trust Microsoft Foundry + CMK + Private Endpoint
param location string = 'koreacentral'
param foundryName string = 'foundry-corp-prod'
param subnetId string
param keyVaultUri string
param cmkKeyName string
param uamiId string // CMK 접근용 User-Assigned Managed Identity

resource foundry 'Microsoft.CognitiveServices/accounts@2025-04-01-preview' = {
  name: foundryName
  location: location
  kind: 'AIServices'
  sku: { name: 'S0' }
  identity: {
    type: 'SystemAssigned, UserAssigned'
    userAssignedIdentities: { '${uamiId}': {} }
  }
  properties: {
    customSubDomainName: foundryName
    allowProjectManagement: true // Foundry Projects 생성 허용
    disableLocalAuth: true       // API 키 인증 전면 차단
    publicNetworkAccess: 'Disabled'
    networkAcls: {
      defaultAction: 'Deny'
      bypass: 'AzureServices'
    }
    encryption: {
      keySource: 'Microsoft.KeyVault'
      keyVaultProperties: {
        keyVaultUri: keyVaultUri
        keyName: cmkKeyName
        identityClientId: reference(uamiId, '2023-01-31').clientId
      }
    }
  }
}

resource defaultProject 'Microsoft.CognitiveServices/accounts/projects@2025-04-01-preview' = {
  parent: foundry
  name: 'proj-finops-rag'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    displayName: 'Finance RAG Production Project'
  }
}

resource privateEndpoint 'Microsoft.Network/privateEndpoints@2023-11-01' = {
  name: 'pe-${foundryName}'
  location: location
  properties: {
    subnet: { id: subnetId }
    privateLinkServiceConnections: [
      {
        name: 'pl-${foundryName}'
        properties: {
          privateLinkServiceId: foundry.id
          groupIds: [ 'account' ]
        }
      }
    ]
  }
}
```

### 12.2 Built-in Azure Policy & Python `AIProjectClient` Connection Management Lab

조직 거버넌스 팀은 구독 루트에 아래의 **Microsoft 공식 Built-in Azure Policy** 를 `Deny` 효과로 할당해 개발팀의 보안 우회 배포를 원천 차단합니다.

| 통제 목적 | Built-in Azure Policy 이름 (요약) | 적용 효과 (Effect) | 검증 대상 속성 |
| :--- | :--- | :---: | :--- |
| **API 키 영구 금지** | `Cognitive Services accounts should have local authentication disabled` | `Deny` | `properties.disableLocalAuth == true` |
| **공용 인터넷 차단** | `Cognitive Services accounts should disable public network access` | `Deny` | `properties.publicNetworkAccess == "Disabled"` |
| **CMK 암호화 강제** | `Cognitive Services accounts should enable data encryption with a customer-managed key` | `Audit` / `Deny` | `properties.encryption.keySource == "Microsoft.KeyVault"` |
| **Private Link 필수** | `Cognitive Services accounts should use private link` | `AuditIfNotExists` | `properties.privateEndpointConnections` 존재 여부 |

```python
# pip install azure-ai-projects azure-identity openai
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import ConnectionType

# 1. Keyless DefaultAzureCredential로 Foundry Project 연결
project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],  # https://<foundry>.services.ai.azure.com/api/projects/<project>
    credential=DefaultAzureCredential(),
)

# 2. 프로젝트에 연결된 모든 Connection(OpenAI, AI Search, Storage) 열거 및 검증
for conn in project_client.connections.list():
    print(f"Connection: {conn.name} | Type: {conn.type} | Auth: {conn.authentication_type}")

# 3. 하드코딩된 키/엔드포인트 없이 기본 Azure AI Search 연결 및 OpenAI 추론 클라이언트 획득
search_conn = project_client.connections.get_default(ConnectionType.AZURE_AI_SEARCH)
openai_client = project_client.get_openai_client(api_version="2024-10-21")

response = openai_client.chat.completions.create(
    model="gpt-4o-prod",
    messages=[{"role": "user", "content": "Foundry Project RBAC 격리 원칙을 3줄로 요약해줘."}],
    temperature=0.0,
)
print(response.choices[0].message.content)
```

---

## 13. Azure AI Evaluation SDK CI/CD 게이트 · OpenTelemetry Tracing · Defender/Purview 보안 연동

### 13.1 Foundry Evaluation SDK (`evaluate()`) + Custom Evaluator CI/CD 품질 게이트

배포 자동화 파이프라인에서 모델 버전 업그레이드나 프롬프트 수정이 발생할 때마다 **정량 품질 게이트(Quality Gate)** 를 통과해야만 프로덕션 승격이 가능하도록 구성합니다.

```python
# eval_gate.py — CI/CD Quality Gate (azure-ai-evaluation)
import os, sys
from azure.identity import DefaultAzureCredential
from azure.ai.evaluation import (
    evaluate,
    GroundednessEvaluator,
    RelevanceEvaluator,
    ToolCallAccuracyEvaluator,
    IndirectAttackEvaluator,
)

# 1. Judge LLM 설정 (Keyless Entra ID 기반 AzureOpenAIModelConfiguration)
model_config = {
    "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
    "azure_deployment": "gpt-4o-judge",
    "api_version": "2024-10-21",
}

# 2. 코드 기반 Custom Evaluator 예시 (한국어 응답 길이 및 금지 문구 규칙)
class PolicyComplianceEvaluator:
    def __call__(self, *, response: str, **kwargs):
        forbidden = ["확실히 보장", "무조건 수익"]
        violated = any(word in response for word in forbidden)
        return {"compliant": 0.0 if violated else 1.0, "violated_rule": violated}

result = evaluate(
    data="tests/golden_eval_dataset.jsonl",  # query, context, response, tool_calls 포함
    evaluators={
        "groundedness": GroundednessEvaluator(model_config=model_config),
        "relevance": RelevanceEvaluator(model_config=model_config),
        "xpia_safety": IndirectAttackEvaluator(
            azure_ai_project=os.environ["PROJECT_ENDPOINT"],
            credential=DefaultAzureCredential(),
        ),
        "policy": PolicyComplianceEvaluator(),
    },
    evaluator_config={
        "groundedness": {"column_mapping": {"query": "${data.query}", "context": "${data.context}", "response": "${data.response}"}},
        "relevance": {"column_mapping": {"query": "${data.query}", "response": "${data.response}"}},
    },
    azure_ai_project=os.environ["PROJECT_ENDPOINT"],
)

metrics = result["metrics"]
print("Evaluation Metrics:", metrics)

# 3. CI/CD 품질 임계치 미달 시 배포 중단 (Exit Code 1)
if metrics.get("groundedness.groundedness", 0) < 4.2 or metrics.get("policy.compliant", 0) < 1.0:
    print("❌ Quality Gate Failed: Groundedness 또는 Compliance 기준 미달")
    sys.exit(1)
```

### 13.2 OpenTelemetry Tracing Span 스키마 & Defender for Cloud AI / Purview DSPM 연동

1. **OpenTelemetry GenAI Span 구조**:
   - 애플리케이션에 `azure-monitor-opentelemetry` 와 `azure-ai-inference[opentelemetry]` 를 설정하면 모든 추론 호출이 Application Insights `dependencies` / `traces` 테이블에 표준 `gen_ai.*` 속성으로 기록됩니다.
   - 핵심 추적 필드: `gen_ai.system` (`az.ai.openai`), `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.response.finish_reasons`.
   - **보안 주의사항**: 프로덕션에서 `AZURE_TRACING_GEN_AI_CONTENT_RECORDING_ENABLED` 를 무조건 `true` 로 두면 고객 프롬프트의 PII까지 Log Analytics에 평문 저장될 수 있으므로, 개발/스테이징에서만 켜거나 PII 마스킹 후 기록해야 합니다.
2. **Microsoft Defender for Cloud — AI Threat Protection**:
   - Azure OpenAI 및 Foundry 런타임 트래픽과 Content Safety 시그널을 실시간 분석해 **Direct/Indirect Prompt Injection 시도**, **이상 대량 토큰 추출(Wallet Abuse / Data Exfiltration)**, **유해 콘텐츠 반복 프로빙** 을 탐지해 Microsoft Sentinel로 인시던트 경보를 전송합니다.
3. **Microsoft Purview DSPM for AI**:
   - 사내 사용자가 AI 앱이나 M365 Copilot에 **기밀(Confidential)** 또는 **신용카드/주민번호(SIT)** 민감 라벨이 붙은 데이터를 입력·생성하는 현황을 Activity Explorer로 감사하고, 비인가 프롬프트 유출을 DLP 정책과 연계해 통제합니다.

---

## 14. 고난도 엔터프라이즈 아키텍처 트레이드오프 & AI-103/AI-900 시험 함정 심화

### 14.1 호스팅 및 컴퓨팅 아키텍처 결정 매트릭스 (Foundry vs Azure ML vs ACA/AKS GPU)

| 비교 기준 | **Azure OpenAI (PayGo / PTU)** | **Foundry Serverless API (MaaS)** | **Foundry / Azure ML Managed Compute** | **ACA Serverless GPU / AKS GPU** |
| :--- | :--- | :--- | :--- | :--- |
| **적합 모델** | GPT-4o, o3, o4-mini, text-embedding-3 | Llama, Mistral, Cohere, DeepSeek (호스팅 API) | 오픈웨이트 커스텀 SFT/DPO 가중치, 비공개 모델 | 자체 컨테이너(vLLM, Triton, PyTorch) 최적화 추론 |
| **과금 방식** | 토큰 종량제 또는 시간당 PTU 예약 | **토큰 종량제** (VM 유휴 비용 \$0) | **전용 GPU VM 시간당 과금** | ACA: 요청 시 **초당 GPU 과금**(0-scale) / AKS: 노드 VM |
| **네트워크 격리** | Private Endpoint 완벽 지원 | 퍼블릭 API 기반 (호스팅 경계 주의) | **Managed VNet / Private Endpoint 완벽 격리** | 사내 VNet 완전 격리 (ACA Internal / AKS) |
| **운영 부담** | Zero (완전 관리형) | Zero (완전 관리형) | 중 (VM SKU 선택, 인스턴스 스케일링) | 중~상 (컨테이너 이미지·GPU 드라이버/스케일러 관리) |

### 14.2 AI-103 / AI-900 Domain 1 고난도 실전 함정 (추가 6선)

1. **함정 6 — "APIM으로 부서별 토큰 소비량을 제한할 때 기존 `rate-limit-by-key` 정책을 적용한다"**:
   - `rate-limit-by-key` 는 HTTP 요청 횟수(Calls/min)만 제한합니다. 프롬프트 길이별 **토큰(TPM) 할당량 제어 및 차지백** 은 반드시 **`azure-openai-token-limit`** 과 **`azure-openai-emit-token-metric`** 을 사용해야 합니다.
2. **함정 7 — "개인화된 급여/연차 조회 API 앞단에 APIM 시맨틱 캐시(`azure-openai-semantic-cache-lookup`)를 전역으로 켠다"**:
   - 시맨틱 캐시는 유사 질문에 대해 이전 응답을 재사용하므로, 사용자별 개인정보가 포함된 응답이 다른 사용자에게 반환되는 치명적 정보 유출 사고가 발생합니다. 시맨틱 캐시는 **공용 정적 지식/FAQ** 에만 적용하거나 캐시 파티션/조건부 바이패스를 둬야 합니다.
3. **함정 8 — "APIM Backend Pool에 PTU와 PayGo를 넣었으니 429가 나면 자동으로 PayGo로 넘어간다"**:
   - Backend Pool과 Circuit Breaker만 선언하고 `<backend>` 섹션에 **`<retry>` 정책** 을 두지 않으면, 첫 실패 요청은 그대로 클라이언트에게 429를 반환하고 *다음* 요청부터만 PayGo로 넘어갑니다. 단일 요청 내 즉시 우회를 원하면 **`<retry>` + Circuit Breaker** 를 함께 써야 합니다.
4. **함정 9 — "Prompt Caching 비용 절감을 위해 시스템 프롬프트 맨 첫 줄에 현재 날짜와 사용자 이름을 넣는다"**:
   - Azure OpenAI Prompt Caching은 **프롬프트 앞부분 1,024+ 토큰의 정확한 Prefix 일치** 를 요구합니다. 동적 값(날짜, 사용자 ID)은 반드시 프롬프트 맨 끝으로 내려야 캐시가 적중합니다.
5. **함정 10 — "Customer-Managed Keys(CMK)로 암호화된 Foundry 리소스에서 Key Vault 키를 삭제(Revoke)해도 기존 모델 호출은 정상 동작한다"**:
   - CMK 접근 권한을 회수하거나 키를 비활성화하면, 해당 Foundry/OpenAI 리소스의 저장 데이터·파인튜닝 모델 가중치 복호화가 즉시 중단되어 접근이 차단됩니다(컴플라이언스 요구사항인 Crypto-shredding 목적).
6. **함정 11 — "Foundry Agent Evaluation에서 `Groundedness` 를 평가할 때 아무 설정 없이 `evaluate()` 를 돌리면 작동한다"**:
   - `GroundednessEvaluator` 및 `RelevanceEvaluator` 는 AI-assisted 평가기이므로 반드시 유효한 **`model_config` (Judge LLM 배포)** 를 전달해야 실행됩니다. 규칙/결정론 기반 코드 평가기만 Judge LLM 없이 동작합니다.
