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
