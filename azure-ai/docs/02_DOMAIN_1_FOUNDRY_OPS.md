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
