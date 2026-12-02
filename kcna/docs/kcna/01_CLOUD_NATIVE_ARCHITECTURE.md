# ☁️ Domain 1. 클라우드 네이티브 아키텍처 심층 교재 (Cloud Native Architecture)

> **공식 출제 비중**: 12% ~ 16% (KCNA 핵심 철학 & CNCF 생태계 거버넌스)  
> **교재 목표**: 단순 개념 암기를 넘어, 엔터프라이즈 아키텍트와 AI PM 관점에서 **왜 클라우드 네이티브 아키텍처가 현대 분산 시스템과 AI/ML 서빙 플랫폼의 표준이 되었는지**, 12-Factor 원칙·마이크로서비스 패턴·서버리스(Knative)·플랫폼 엔지니어링·CNCF 오픈 거버넌스까지 완벽히 체화합니다.  
> **공식 1차 참조**: [CNCF Cloud Native Definition v1.1 ↗](https://github.com/cncf/toc/blob/main/DEFINITION.md) | [The Twelve-Factor App ↗](https://12factor.net/) | [CNCF Landscape ↗](https://landscape.cncf.io/) | [Knative Official Docs ↗](https://knative.dev/docs/)

---

<figure class="textbook-figure">
  <img src="./assets/images/08-cloud-native-container-standards.svg" alt="클라우드 네이티브 아키텍처: 리눅스 커널 격리(Namespaces/cgroups), OCI 표준, CRI/CNI/CSI 플러그인 및 12-Factor 원칙" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1-1] 클라우드 네이티브 전체 기술 스택</strong> — 커널 격리에서 개방형 표준(OCI/CRI/CNI/CSI), 불변 인프라, 12-Factor, 서버리스와 서비스 메시로 이어지는 계층 구조입니다.</figcaption>
</figure>

## 1.1 클라우드 네이티브의 본질: '어디서 실행하는가'가 아니라 '어떻게 설계하고 운영하는가'

많은 조직이 온프레미스 가상머신(VM)을 그대로 AWS EC2나 GCP Compute Engine으로 복사하는 **Lift-and-Shift(리호스팅)** 를 수행한 뒤 "우리는 클라우드 네이티브로 전환했다"고 착각합니다. 그러나 **CNCF(Cloud Native Computing Foundation) 공식 정의 v1.1** 은 클라우드 네이티브를 위치가 아닌 **아키텍처와 운영 모델**로 명확히 규정합니다.

> *"Cloud native technologies empower organizations to build and run scalable applications in modern, dynamic environments such as public, private, and hybrid clouds. Containers, service meshes, microservices, immutable infrastructure, and declarative APIs exemplify this approach. These techniques enable loosely coupled systems that are resilient, manageable, and observable. Combined with robust automation, they allow engineers to make high-impact changes frequently and predictably with minimal toil."* — CNCF TOC Official Definition

### 1.1.1 전통적 아키텍처 vs 클라우드 네이티브 아키텍처 심층 비교

| 아키텍처 차원 | 전통적 온프레미스 / 레거시 VM (Pets 모델) | 클라우드 네이티브 (Cattle 모델) |
| :--- | :--- | :--- |
| **서버 관점** | 서버마다 고유한 이름·수동 설정을 부여하고 고장 나면 SSH 접속해 치료 (**애완동물, Pets**) | 동일한 이미지에서 언제든 수십 개를 복제하고 고장 나면 즉시 폐기 후 새 인스턴스로 교체 (**가축, Cattle**) |
| **배포 단위** | 거대한 단일 모놀리스(EAR/WAR/바이너리)를 수동 스크립트로 분기별 배포 | 독립 배포 가능한 **컨테이너 기반 마이크로서비스**를 하루 수십~수백 회 무중단 배포 |
| **인프라 변경** | 운영 중인 서버에 접속해 `apt upgrade`·설정 파일 직접 수정 (**가변 인프라, Mutable**) | Git 커밋 ➔ 새 컨테이너 이미지 빌드 ➔ 기존 인스턴스 통째 교체 (**불변 인프라, Immutable**) |
| **확장 전략** | 고사양 CPU/RAM 서버로 교체 (**수직 확장, Scale-Up** — 물리적 한계 및 단일 장애점) | 트래픽·큐 길이에 따라 파드/노드 수를 자동 증감 (**수평 확장, Scale-Out** / Scale-to-Zero) |
| **장애 대응** | 하드웨어가 절대 고장 나지 않도록 이중화 장비에 막대한 비용 투자 (**MTBF 극대화**) | 모든 노드·네트워크는 언제든 죽는다고 가정하고 초 단위 자동 복구 설계 (**MTTR 최소화**) |
| **제어 방식** | 절차적 명령어 나열 (**명령형, Imperative**: "1단계 설치, 2단계 재시작") | 최종 목표 상태만 YAML로 선언 (**선언형 API, Declarative**: 컨트롤러가 지속 수렴) |
| **벤더 종속성** | 특정 클라우드·상용 미들웨어 독점 API에 강하게 결합 (**Vendor Lock-In**) | **OCI · CRI · CNI · CSI · OpenTelemetry · Gateway API** 등 개방형 표준으로 멀티/하이브리드 이식성 확보 |

### 1.1.2 4대 핵심 품질 속성 (Resilient · Manageable · Observable · Loosely Coupled)

1. **느슨한 결합 (Loosely Coupled)**: 서비스 A의 내부 DB 스키마나 프로그래밍 언어(Go → Rust)를 바꿔도, 잘 정의된 API 계약(OpenAPI, gRPC Protobuf, CloudEvents)만 유지되면 서비스 B는 전혀 영향을 받지 않습니다.
2. **회복성 (Resilient)**: 특정 가용 영역(AZ)이나 노드 1대가 갑자기 전원이 나가도, Kubernetes Controller가 수 초 내에 정상 노드로 파드를 재배치하고, Service Mesh의 Circuit Breaker가 연쇄 장애(Cascading Failure)를 차단합니다.
3. **관리 용이성 (Manageable)**: 선언적 API와 자동화된 제어 루프(Reconciliation Loop)를 통해 사람이 수동으로 서버 1,000대를 관리하는 노가다(**Toil**)를 제거하고 예측 가능한 변경을 반복합니다.
4. **관측 가능성 (Observable)**: 수백 개의 마이크로서비스로 쪼개진 분산 시스템에서는 기존 서버 모니터링만으로는 장애 원인을 찾을 수 없습니다. Metrics · Logs · Distributed Traces의 3대 텔레메트리 신호를 설계 단계부터 내재화합니다.

---

## 1.2 불변 인프라(Immutable Infrastructure)와 선언적 API(Declarative API)

### 1.2.1 구성 드리프트(Configuration Drift)의 공포와 불변 인프라 해법

가변 인프라(Mutable Infrastructure)에서는 시간이 지날수록 "개발 서버에서는 잘 도는데 운영 서버 3번 노드에서만 장애가 나는" **눈송이 서버(Snowflake Server)** 문제가 필연적으로 발생합니다. 누군가 6개월 전 긴급 장애 대응을 위해 SSH로 접속해 `/etc/nginx/nginx.conf`를 한 줄 고치고 Git에 기록하지 않았기 때문입니다.

**불변 인프라(Immutable Infrastructure)** 는 이를 구조적으로 원천 봉쇄합니다:
* 컨테이너 이미지는 빌드 시점에 OS 라이브러리·런타임·애플리케이션 바이너리가 읽기 전용 레이어로 고정(`sha256` 다이제스트)됩니다.
* 운영 중인 컨테이너 파일시스템은 가능하면 `readOnlyRootFilesystem: true`로 잠그고, 설정 변경이 필요하면 새 ConfigMap/Image 태그를 빌드해 **Rolling Update / Blue-Green / Canary** 방식으로 교체합니다.
* 장애 발생 시 이전 이미지 다이제스트(`image: registry.io/app@sha256:9f82...`)로 되돌리면 100% 동일한 상태로 수 초 만에 롤백됩니다.

### 1.2.2 선언적 API와 제어 루프(Reconciliation / Control Loop)의 수학적 구조

쿠버네티스의 모든 자동화는 제어 공학의 **음성 피드백 루프(Closed-Loop Control)** 와 동일합니다.

```text
                ┌────────────────────────────────────────────┐
                │   Desired State (Git / etcd YAML 명세)      │
                │   예: Deployment replicas = 5, image = v2  │
                └─────────────────────┬──────────────────────┘
                                      │ (1) Observe & Diff
                                      ▼
┌─────────────────────┐      ┌─────────────────────┐
│   Current State     │ ───▶ │   Controller Loop   │
│ (클러스터 실제 파드 3개) │      │ (차이 감지: -2개 부족) │
└─────────────────────┘      └──────────┬──────────┘
          ▲                             │ (2) Act (파드 2개 생성 요청)
          └─────────────────────────────┘
```

* **멱등성 (Idempotency)**: `kubectl apply -f deploy.yaml`을 1번 실행하나 100번 연속 실행하나 최종 클러스터 상태는 정확히 동일합니다. 반면 명령형 스크립트(`kubectl create ...`)는 두 번째 실행에서 `AlreadyExists` 오류로 실패합니다.
* **자가 치유 (Self-Healing)**: 사용자가 개입하지 않아도 노드가 다운되면 Controller가 자동으로 `Current != Desired`를 감지해 새 파드를 띄웁니다.

---

## 1.3 Twelve-Factor App (12-팩터 앱) 완전 정복: 실전 쿠버네티스 구현 매핑

Heroku 엔지니어들이 정립한 **12-Factor App 방법론**은 클라우드 네이티브 SaaS 및 AI 백엔드 마이크로서비스 설계의 바이블입니다. 각 원칙이 **쿠버네티스 환경에서 정확히 어떤 리소스로 구현되는지**, 그리고 **현업에서 자주 범하는 안티패턴**까지 12가지 전수를 심층 해부합니다.

### Factor I. Codebase (코드베이스)
* **원칙**: 버전 관리(Git)되는 하나의 코드베이스가 여러 배포 환경(`dev`, `staging`, `prod`)을 생성합니다.
* **안티패턴**: `dev` 브랜치와 `prod` 브랜치의 소스 코드가 영구적으로 갈라져 버리거나, 여러 앱이 동일한 코드베이스에 뒤섞여 독립 배포가 불가능한 상태.
* **K8s 구현**: 단일 Git 저장소에서 빌드된 동일한 OCI 이미지를 환경별 `Kustomize Overlay` 또는 `Helm values-prod.yaml`만 달리해 배포합니다.

### Factor II. Dependencies (종속성)
* **원칙**: 호스트 OS에 Python/Java/OpenSSL이 미리 설치되어 있을 것이라 가정하지 말고, `requirements.txt`, `go.mod`, `Dockerfile`에 모든 의존성을 명시적으로 선언하고 격리합니다.
* **K8s 구현**: 멀티스테이지 `Dockerfile` + 경량 `distroless` / `alpine` 이미지로 애플리케이션과 런타임 의존성을 완벽히 패키징합니다.

### Factor III. Config (설정 분리) ⭐ KCNA 최다 빈출
* **원칙**: 환경마다 달라지는 모든 설정(DB 접속 URL, 외부 API 키, 피처 플래그, 로그 레벨)은 **소스 코드에서 100% 분리**하여 실행 환경 변수나 마운트 파일로 주입합니다. "지금 당장 소스 코드를 GitHub Public으로 공개해도 단 하나의 비밀번호도 유출되지 않아야 한다"가 리트머스 테스트입니다.
* **K8s 실전 YAML 구현**:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-api
spec:
  template:
    spec:
      containers:
      - name: api
        image: ghcr.io/askpapa/order-api:v2.4.0
        envFrom:
        - configMapRef:
            name: order-api-config      # 일반 환경 설정 분리
        - secretRef:
            name: order-api-secrets     # 민감 자격증명(DB 암호, API 키) 분리
```

### Factor IV. Backing Services (백엔드 서비스) ⭐
* **원칙**: MySQL, PostgreSQL, Redis, Kafka, S3, 외부 LLM API 같은 백엔드 서비스는 모두 **네트워크 URL과 자격증명으로 연결·교체 가능한 부착 리소스(Attached Resource)** 로 취급합니다.
* **K8s 구현**: 로컬 PostgreSQL 컨테이너에서 AWS RDS로 교체할 때 **애플리케이션 코드를 단 1줄도 수정하지 않고**, Kubernetes `Secret`의 `DATABASE_URL`이나 `ExternalName Service`만 바꾸어 즉시 전환합니다.

### Factor V. Build, Release, Run (빌드 · 릴리스 · 실행의 엄격한 분리) ⭐
* **3단계 분리**:
  1. **Build**: 소스 코드 + 의존성 ➔ 불변 아티팩트(OCI 컨테이너 이미지 `v1.2.0`).
  2. **Release**: Build 이미지 + 특정 환경 Config(`ConfigMap`/`Secret`) 결합 ➔ 고유 릴리스 ID 부여(예: Helm Release Revision 4).
  3. **Run**: 선택된 릴리스를 클러스터에서 프로세스(Pod)로 실행.
* **안티패턴**: 운영 중인 컨테이너에 들어가 코드를 수정하거나, 런타임에 매번 `npm install`을 실행하는 행위.

### Factor VI. Processes (무상태 프로세스 — Stateless & Share-Nothing) ⭐
* **원칙**: 애플리케이션 프로세스는 **무상태(Stateless)** 여야 합니다. 사용자 로그인 세션, 장바구니, 업로드된 임시 파일을 컨테이너 로컬 메모리나 디스크에 저장하면 안 됩니다. 영속 데이터는 반드시 Redis, RDS, S3 같은 Backing Service에 저장합니다.
* **왜 중요한가?**: Kubernetes HPA가 파드를 3개에서 15개로 늘렸다 줄일 때, 또는 노드 점검(`kubectl drain`)으로 파드가 다른 노드로 이주할 때 로컬 세션에 의존하는 앱은 모든 사용자의 로그인이 풀리는 장애를 일으킵니다.

### Factor VII. Port Binding (포트 바인딩)
* **원칙**: 앱은 외부 아파치/톰캣 웹 서버에 플러그인으로 얹히지 않고, 스스로 HTTP/gRPC 서버 라이브러리(Go `net/http`, Uvicorn, Spring Boot Embedded Tomcat)를 내장해 특정 포트(`containerPort: 8080`)에 직접 바인딩하여 서비스를 노출합니다.

### Factor VIII. Concurrency (동시성 — 프로세스 모델 수평 확장) ⭐
* **원칙**: 거대한 단일 JVM/프로세스 안에서 스레드만 무한정 늘려 수직 확장하는 대신, **역할별로 쪼개진 프로세스(웹 파드, 워커 파드, 배치 잡)를 복제(Scale-Out)** 하여 동시성을 확보합니다.
* **K8s 구현**: `Deployment` + `HorizontalPodAutoscaler(HPA)` + `KEDA`(Kafka/SQS 큐 길이 기반 이벤트 오토스케일링).

### Factor IX. Disposability (폐기 가능성 — 빠른 시작 & 우아한 종료) ⭐ KCNA 최다 빈출
* **원칙**: 프로세스는 언제든 생성되고 폐기될 수 있어야 합니다.
  1. **빠른 시작 (Fast Startup)**: 몇 초 내에 트래픽을 받을 준비가 되어야 트래픽 급증(Spike) 시 HPA와 Knative Scale-from-Zero가 제때 대응할 수 있습니다.
  2. **우아한 종료 (Graceful Shutdown)**: 쿠버네티스가 파드를 종료할 때 보내는 **`SIGTERM`** 시그널을 앱이 정상 수신해, 신규 요청 수신을 멈추고 진행 중이던 DB 트랜잭션·HTTP 응답을 안전히 마무리한 뒤 `Exit Code 0`으로 종료해야 합니다 (기본 `terminationGracePeriodSeconds: 30` 이내).

```yaml
lifecycle:
  preStop:
    exec:
      command: ["sh", "-c", "sleep 5"]  # iptables/EndpointSlice 전파 완료까지 5초 대기 후 SIGTERM 처리
```

### Factor X. Dev/Prod Parity (개발/운영 환경 일치)
* **원칙**: 시간(코드 작성→배포 간격), 인력(개발자가 운영 관여), 도구(개발은 SQLite, 운영은 PostgreSQL 쓰지 않기) 3가지 격차를 최소화합니다. 컨테이너 이미지와 `kind`/`k3d` 로컬 K8s로 격차를 극소화합니다.

### Factor XI. Logs (이벤트 스트림으로서의 로그)
* **원칙**: 애플리케이션은 로컬 디스크에 `/var/log/app.log` 파일을 직접 쓰고 로그 로테이션을 관리하지 않습니다. 오직 **표준 출력(`stdout`)과 표준 에러(`stderr`)** 로 구조화된 JSON 로그 스트림을 쏟아내면, 실행 환경의 수집기(`Fluent Bit` DaemonSet)가 이를 중앙 저장소(`Loki`/`OpenSearch`)로 라우팅합니다.

### Factor XII. Admin Processes (일회성 관리 프로세스)
* **원칙**: DB 스키마 마이그레이션, 일회성 데이터 보정 스크립트는 운영 앱과 **완전히 동일한 컨테이너 이미지·설정 환경**에서 일회성 프로세스(Kubernetes `Job` 또는 Helm `pre-upgrade` Hook)로 실행합니다.

---

## 1.4 마이크로서비스 아키텍처 핵심 설계 패턴과 분산 트레이드오프

마이크로서비스는 은탄환(Silver Bullet)이 아닙니다. 분산 네트워크 호출 지연, 데이터 일관성, 운영 복잡도가 증가하므로 반드시 검증된 클라우드 네이티브 패턴과 함께 도입해야 합니다.

| 패턴 명칭 | 해결하는 분산 시스템 문제 | 클라우드 네이티브 구현 방식 |
| :--- | :--- | :--- |
| **Strangler Fig (교살자 무화과)** | 거대 레거시 모놀리스를 한 번에 엎는 Big-Bang 전환의 실패 위험 | 앞단에 **API Gateway / Ingress / Gateway API**를 두고, 주문·결제 등 특정 URL 경로(`/api/v2/orders`)부터 하나씩 신규 마이크로서비스로 점진 우회 |
| **Circuit Breaker (서킷 브레이커)** | 하위 결제 서비스 지연으로 상위 주문 서비스 스레드가 모두 고갈되는 연쇄 장애 | 연속 오류율 임계치 초과 시 회로 개방(**Open** ➔ 즉시 Fallback 응답), 일정 시간 후 **Half-Open**으로 소수 요청 재탐색 후 복구 |
| **Saga Pattern (사가 패턴)** | 분산된 각 마이크로서비스 DB 간에 전통적 2PC(분산 락)를 쓸 수 없는 문제 | 각 서비스가 로컬 트랜잭션 실행 후 이벤트 발행(Choreography) 또는 오케스트레이터 조율; 실패 시 **보상 트랜잭션(Compensating Transaction)** 으로 역취소 |
| **API Gateway & BFF** | 모바일·웹·파트너 클라이언트가 내부 수십 개 마이크로서비스를 직접 호출하는 복잡성 | 인증·속도 제한(Rate Limit)·라우팅을 게이트웨이로 중앙화하고, 디바이스별 최적화된 집계 계층(**Backend for Frontend**) 제공 |
| **Bulkhead (격벽 패턴)** | 선박의 방수 격벽처럼 한 기능(예: AI 보고서 생성)의 부하가 핵심 결제 기능을 침몰시키는 문제 | 별도 스레드 풀, 별도 Kubernetes Namespace / `ResourceQuota` / 전용 노드 풀로 장애 반경 격리 |

---

## 1.5 클라우드 네이티브 오토스케일링 3축 & 서버리스(Knative)

### 1.5.1 쿠버네티스 오토스케일링 3대 축 비교

| 축 (Dimension) | 대표 컴포넌트 | 동작 메커니즘 및 주의사항 |
| :--- | :--- | :--- |
| **수평 파드 확장 (Horizontal)** | **HPA** (CPU/Mem/Custom) / **KEDA** (이벤트·큐 기반) | 트래픽 증가 시 파드 `replicas` 개수 자동 증감. **KEDA**는 Kafka Lag, SQS 메시지 수, HTTP 요청을 감지해 **0개까지 축소(Scale-to-Zero)** 가능 |
| **수직 파드 확장 (Vertical)** | **VPA** (Vertical Pod Autoscaler) | 파드의 CPU/Memory `requests`/`limits` 값을 자동 최적화. (Kubernetes v1.33에서 **In-place Pod Vertical Scaling**이 Beta로 진화해 재시작 없는 리소스 조정 지원 시작!) |
| **클러스터 노드 확장 (Cluster)** | **Cluster Autoscaler** / **Karpenter** | 파드가 노드 자원 부족으로 `Pending` 상태가 되면 클라우드 VM(EC2/GCE) 노드를 자동 추가하고, 유휴 노드는 자동 반납. **Karpenter**는 Node Group 없이 파드 요구 스펙에 딱 맞는 인스턴스 타입을 초 단위로 직접 프로비저닝 |

> **🎯 KCNA 핵심 함정**: 동일한 워크로드의 **같은 메트릭(CPU/Memory)** 에 대해 **HPA와 VPA를 동시에 활성화하면** 서로 파드 수를 늘리고 크기를 줄이며 충돌(Thrashing)이 발생합니다!

### 1.5.2 서버리스(Serverless / FaaS) & Knative (**2025년 9월 CNCF Graduated!**)

* **서버리스 핵심 특성**: 인프라 프로비저닝 추상화, 이벤트 기반 실행(Event-Driven), 요청이 없을 때 컴퓨팅 자원을 완전히 회수하는 **Scale-to-Zero**, 실제 실행 시간/호출당 과금.
* **Knative (CNCF Graduated — 2025.09.11 졸업)**: 쿠버네티스 위에서 특정 클라우드(AWS Lambda 등)에 종속되지 않고 서버리스 컨테이너 및 AI 추론 워크로드를 실행하는 표준 플랫폼.
  1. **Knative Serving**: HTTP 요청량(Concurrency/RPS) 기반 초고속 오토스케일링, **Scale-to-Zero**, 불변 리비전(Revision) 기반 트래픽 분할(카나리 배포).
  2. **Knative Eventing**: Broker/Trigger 모델과 **CloudEvents** 표준을 기반으로 비동기 이벤트 생산자-소비자 라우팅.
* **Cold Start (콜드 스타트) 트레이드오프**: Scale-to-Zero 상태에서 첫 요청이 들어오면 컨테이너 이미지 로드·런타임 초기화 지연(Cold Start)이 발생합니다. 지연 민감 서비스(실시간 결제, AI 추론)는 `minScale: 1` (Warm Pool)로 최소 1개 파드를 상시 유지해 완화합니다.

---

## 1.6 플랫폼 엔지니어링, 조직 페르소나 & CNCF 오픈 거버넌스

### 1.6.1 클라우드 네이티브 핵심 페르소나 & 플랫폼 엔지니어링 (IDP)
* **플랫폼 엔지니어링 (Platform Engineering)**: 개발자마다 복잡한 Kubernetes YAML, Helm, IAM, Prometheus 설정을 매번 직접 짜는 **인지 부하(Cognitive Load)** 를 줄이기 위해, **내부 개발자 플랫폼(IDP — 예: CNCF Incubating `Backstage`)** 과 **골든 패스(Golden Paths — 보안·관측성이 내장된 셀프서비스 템플릿)** 를 제품처럼 제공하는 조직 모델입니다.
* **핵심 역할 분담**:
  * **Platform / Infrastructure Engineer**: 멀티 클러스터 수명주기, CNI/CSI, IDP 골든 패스, 보안 가드레일 구축.
  * **Application Developer**: 비즈니스 로직, 12-Factor 준수, 컨테이너 이미지 및 API 계약 작성.
  * **SRE (Site Reliability Engineer)**: SLI/SLO/Error Budget 관리, 장애 자동 복구, 카오스 엔지니어링, Toil 제거.
  * **FinOps Practitioner / AI PM**: 클라우드·GPU·토큰 단위 경제성(Unit Economics), OpenCost 기반 Showback/Chargeback 및 비즈니스 가치 정렬.

### 1.6.2 CNCF 생태계 거버넌스 & 프로젝트 성숙도 (2025~2026 최신 기준)

CNCF는 **TOC(Technical Oversight Committee — 기술 감독 위원회)**, **TAGs(Technical Advisory Groups — 보안/런타임/네트워크/관측성 등)**, **End User Community** 로 구성된 개방형 벤더 중립 거버넌스로 운영됩니다.

| 성숙도 단계 | 심사 및 기술 요건 | 2026년 기준 대표 프로젝트 |
| :--- | :--- | :--- |
| **Graduated (졸업)** | 다수 독립 조직의 프로덕션 채택, 독립적 보안 감사 통과, CII Best Practices 배지, 단일 벤더 종속 없는 다양한 메인테이너 거버넌스 | **Kubernetes, containerd, CoreDNS, etcd, Envoy, Prometheus, Jaeger, Fluentd, Helm, Argo, Flux, Harbor, Istio, Cilium, Linkerd, Knative (2025.09 졸업!), OpenTelemetry (2026.05 졸업!), Cert-Manager, SPIFFE/SPIRE** |
| **Incubating (인큐베이팅)** | 활발한 커뮤니티 성장, 최소 3개 이상 프로덕션 채택 사례 입증, 안정적 릴리스 주기 | **OpenCost (2024.10 인큐베이팅), Backstage, Crossplane, Falco, Thanos, Dapr, KEDA, Kyverno, Kubeflow** |
| **Sandbox (샌드박스)** | 초기 실험적 혁신 프로젝트, 생태계 아이디어 검증 및 커뮤니티 형성 단계 | 신규 클라우드 네이티브·AI 인프라 프로젝트 다수 |

---

## 1.7 실전 아키텍처 케이스 스터디 & 자가 점검 체크리스트

### 📌 실전 케이스 스터디: 이커머스 모놀리스의 블랙프라이데이 장애와 클라우드 네이티브 전환
* **사고 배경**: 연 1회 블랙프라이데이 트래픽이 평소의 20배로 급증하자, 로컬 세션 메모리를 쓰던 모놀리스 웹 서버가 OOM으로 연쇄 다운되고, 상품 추천 기능의 DB 지연이 결제 스레드 풀까지 고갈시켜 매출 손실 발생.
* **클라우드 네이티브 해법**:
  1. **Strangler Fig + Bulkhead**: 결제 서비스와 추천 서비스를 독립 마이크로서비스 + 별도 네임스페이스로 분리하고 Circuit Breaker 적용.
  2. **12-Factor VI & IX**: 사용자 세션을 외부 Redis(Backing Service)로 이관해 완전 무상태(Stateless)화하고, `SIGTERM` 우아한 종료 구현.
  3. **HPA + Karpenter + Knative**: 평상시엔 최소 파드로 비용을 아끼고 이벤트 폭주 시 초 단위 수평 확장.

### ✅ Domain 1 마스터 체크리스트
- [ ] Lift-and-Shift와 진정한 클라우드 네이티브(불변 인프라·선언적 API·느슨한 결합)의 차이를 설명할 수 있는가?
- [ ] 12-Factor App 중 특히 **III(Config), IV(Backing Services), V(Build-Release-Run), VI(Stateless), IX(Disposability)** 를 K8s 리소스와 1:1 매핑할 수 있는가?
- [ ] HPA, VPA, Cluster Autoscaler/Karpenter, Knative(Scale-to-Zero & Cold Start)의 적용 시점을 정확히 구분할 수 있는가?
- [ ] CNCF 3단계 성숙도(Sandbox → Incubating → Graduated)와 **Knative(2025 졸업), OpenTelemetry(2026 졸업), OpenCost(Incubating)** 의 위상을 알고 있는가?
---

## 1.8 심층 실전 랩: 12-Factor · Knative · CloudEvents 프로덕션 매니페스트 해부

### Lab 1-A. Knative Service (`serving.knative.dev/v1`) Scale-to-Zero & 카나리 트래픽 분할
```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: ai-embedding-worker
  namespace: ml-serving
spec:
  template:
    metadata:
      annotations:
        autoscaling.knative.dev/min-scale: "0"          # 유휴 시 파드 0개로 축소 (비용 0원!)
        autoscaling.knative.dev/max-scale: "20"         # 스파이크 시 최대 20개 자동 확장
        autoscaling.knative.dev/target: "50"            # 파드당 동시 요청 50건 기준 확장
        autoscaling.knative.dev/scale-down-delay: "60s" # 급격한 Cold Start 반복 방지
    spec:
      containers:
      - image: ghcr.io/askpapa/embedding-svc:v2.1.0
        ports:
        - containerPort: 8080
        resources:
          requests: { cpu: "500m", memory: "1Gi" }
          limits:   { cpu: "2000m", memory: "4Gi" }
  traffic:
  - revisionName: ai-embedding-worker-00001
    percent: 90
  - revisionName: ai-embedding-worker-00002
    percent: 10
    tag: canary
```

### Lab 1-B. 아키텍처 의사결정 시나리오 5선 (AI PM & Architect Deep Review)
1. **시나리오 1 (Cold Start vs 비용)**: 야간에는 트래픽이 0이지만 낮 시간 결제 승인 API는 p99 < 150ms가 필수입니다. ➔ `min-scale: 0` 대신 주간에는 KEDA Cron Scaler로 `minReplicas: 2` Warm Pool 유지, 야간 비핵심 배치만 Scale-to-Zero 적용.
2. **시나리오 2 (Vendor Lock-In 방어)**: AWS EKS에서 GCP GKE로 멀티 클라우드 확장 계획이 있습니다. ➔ AWS 전용 ALB 어노테이션 대신 **Kubernetes Gateway API**, AWS X-Ray 독점 SDK 대신 **OpenTelemetry (CNCF Graduated)**, CloudWatch 독점 알람 대신 **Prometheus + Grafana** 채택.
3. **시나리오 3 (마이크로서비스 과잉 분할 안티패턴 — Distributed Monolith)**: 직원 8명 스타트업이 서비스를 35개로 쪼개 배포할 때마다 12개 서비스를 동시에 재배포해야 합니다. ➔ 느슨한 결합이 깨진 분산 모놀리스! 도메인 경계(Bounded Context)가 명확해질 때까지 **Modular Monolith**로 시작한 뒤 병목 도메인부터 Strangler Fig로 분리하는 것이 정답.
4. **시나리오 4 (Platform Engineering 도입 효과)**: 개발팀이 매번 Ingress TLS, NetworkPolicy, Prometheus ServiceMonitor YAML을 복사·붙여넣기하다 보안 사고가 났습니다. ➔ Backstage IDP에 **Golden Path 템플릿**을 등록해 서비스 생성 시 보안·관측성·GitOps 파이프라인이 자동 프로비저닝되도록 표준화.
5. **시나리오 5 (12-Factor 위반 진단)**: 앱이 로컬 `/tmp/session.db`에 로그인 세션을 쓰고, 로그를 `/var/log/my-app.log`에 저장하며, DB 비밀번호를 `application.yml`에 커밋했습니다. ➔ 각각 **Factor VI(무상태)**, **Factor XI(stdout 로그)**, **Factor III(Config 분리)** 정면 위반!

## 1.6 🎯 실전 CBT 문제 은행 핵심 출제 포인트 & 해설 매핑 (Questions & Key Concepts)

이 섹션은 CBT 문제 은행(**questions_kcna_domain1.json 50문항**)의 모든 핵심 개념(`key_concept`), 정답 해설 및 빈출 함정 키워드와 1:1로 일치하도록 정리된 요약본입니다.

| 출제 핵심 개념 (Key Concept) | 공식 출제 의도 및 CNCF 표준 정의 | CBT 대표 오답 함정 & 판별 포인트 |
| :--- | :--- | :--- |
| **CNCF 클라우드 네이티브 정의** | 회복성(Resilient), 관리 용이성(Manageable), 관측 가능성(Observable)을 갖춘 시스템 구축. 선언적 API(Declarative APIs)와 자동화된 변경 지원 | • "하드웨어 비용 절감"이나 "모놀리식 단일 배포"는 CNCF 클라우드 네이티브의 핵심 정의가 아님. |
| **12-Factor III: Config** | 환경마다 달라지는 설정(DB 주소, API 키 등)은 소스 코드와 엄격히 분리하여 실행 환경 변수로 주입 | • 설정을 코드에 하드코딩하거나 Git 저장소에 커밋하는 것은 12-Factor 위반. (Kubernetes에서는 ConfigMap/Secret 주입). |
| **12-Factor IX: Disposability** | 빠른 시작(Fast Startup)과 우아한 종료(Graceful Shutdown - SIGTERM 대응)로 견고성 극대화 | • 장시간 기동 대기나 비정상 강제 종료는 폐기 가능성 위반. |
| **불변 인프라 (Immutable Infra)** | 배포 후 서버를 직접 수정(패치, SSH 접속)하지 않고, 항상 새로운 이미지로 교체 배포 | • 운영 중인 컨테이너에 직접 들어가서 설정을 고치는 안티패턴 방지. |
| **서버리스 & Knative** | 이벤트 기반 실행, 자동 스케일링 (0으로 축소되는 Scale-to-Zero), 인프라 관리 추상화 | • Knative Serving(Scale-to-Zero)과 Knative Eventing(CloudEvents 기반 이벤트 라우팅)의 역할 분담. |
| **Envoy 프록시 & 서비스 메시** | 고성능 L7 프록시, 사이드카 배포를 통해 마이크로서비스 간 트래픽 제어, mTLS 상호 인증, 분산 관측성 제공 | • 애플리케이션 비즈니스 코드 수정 없이 인프라 계층에서 네트워크 기능 수행. |
