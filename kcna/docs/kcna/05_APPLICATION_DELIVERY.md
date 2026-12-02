# 🚀 Domain 5. 클라우드 네이티브 애플리케이션 전달 · GitOps & 공급망 보안 심층 교재 (Application Delivery)

> **공식 출제 비중**: **8% ~ 16% (현업 배포 자동화와 DevSecOps의 핵심 영역!)**  
> **교재 목표**: 전통적 Push CI/CD의 보안 취약점을 극복하는 **OpenGitOps Pull 아키텍처(Argo CD vs Flux)**, 쿠버네티스 패키징 양대 산맥(**Helm v3 vs Kustomize**), 무중단 **점진적 배포(Rolling · Blue-Green · Canary · Argo Rollouts)**, 그리고 **SLSA · Harbor · Trivy · SBOM · Cosign** 기반 소프트웨어 공급망 보안까지 프로덕션 수준으로 마스터합니다.  
> **공식 1차 참조**: [OpenGitOps Principles ↗](https://opengitops.dev/) | [Argo CD Docs ↗](https://argo-cd.readthedocs.io/) | [Helm v3 Docs ↗](https://helm.sh/docs/) | [SLSA Supply Chain Framework ↗](https://slsa.dev/)

---

<figure class="textbook-figure">
  <img src="./assets/images/10-gitops-cicd-supply-chain.svg" alt="GitOps 지속적 전달(Helm/Kustomize -> CI + Trivy -> Harbor OCI 레지스트리 -> Git Repo -> Argo CD/Flux Pull Reconcile Loop -> Cluster)" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5-1] GitOps 지속적 전달(CD)과 컨테이너 공급망 보안 파이프라인</strong> — CI(빌드·스캔·서명)와 CD(클러스터 내부 GitOps 에이전트 Pull 동기화)를 엄격히 분리해 보안 경계와 감사 추적성을 극대화합니다.</figcaption>
</figure>

## 5.1 CI/CD 패러다임의 진화: Push 기반 배포 vs Pull 기반 GitOps

| 비교 차원 | 전통적 Push 기반 CI/CD (Jenkins/GitHub Actions ➔ `kubectl apply`) | 현대적 Pull 기반 GitOps (`Argo CD` / `Flux`) |
| :--- | :--- | :--- |
| **보안 경계** | 외부 CI 서버에 **운영 클러스터 관리자 자격증명(`kubeconfig`)** 을 보관해야 함 (CI 탈취 시 전체 클러스터 장악!) | 클러스터 내부 에이전트가 외부 Git을 읽기 전용으로 **Pull** 하므로 클러스터 자격증명이 절대 외부로 나가지 않음! |
| **드리프트(Drift) 감지** | 배포가 끝난 뒤 누군가 `kubectl edit`으로 수동 수정해도 CI는 전혀 알지 못함 | 에이전트가 Git과 클러스터 상태를 3분(또는 실시간)마다 비교해 **드리프트 즉시 경보 및 자동 원복(Self-Heal)** |
| **롤백(Rollback)** | 파이프라인 재실행 또는 수동 명령어 입력 | **`git revert <commit>`** 단 한 번으로 전체 인프라·매니페스트가 100% 선언적으로 원복 |
| **감사 추적(Audit)** | 누가 언제 어떤 설정을 바꿨는지 추적 어려움 | 모든 변경이 Git PR 승인, 커밋 서명, Diff 이력으로 영구 보존 (ISO/SOC2/금융 감사 완벽 대응) |

---

## 5.2 OpenGitOps 4대 공식 원칙 & Argo CD vs Flux 심층 비교

CNCF 산하 OpenGitOps 워킹그룹이 제정한 **4대 필수 원칙**:
1. **Declarative (선언적)**: GitOps로 관리되는 전체 시스템의 원하는 상태는 반드시 선언적으로 기술되어야 한다.
2. **Versioned and Immutable (버전 관리 및 불변성)**: 원하는 상태는 완전한 버전 이력과 불변성이 보장되는 Git에 **단일 진실 공급원(Single Source of Truth)** 으로 저장된다.
3. **Pulled Automatically (자동 풀링)**: 클러스터 내부의 소프트웨어 에이전트가 선언된 상태를 Git에서 자동으로 끌어온다.
4. **Continuously Reconciled (지속적 조정)**: 에이전트가 실제 클러스터 상태를 지속 관찰하여 원하는 상태와 차이가 나면 자동으로 일치시킨다.

### 5.2.1 Argo CD vs Flux (양대 CNCF Graduated GitOps 엔진 비교)

| 비교 항목 | **Argo CD** (CNCF Graduated) | **Flux** (CNCF Graduated) |
| :--- | :--- | :--- |
| **아키텍처** | 통합 컨트롤러 + 직관적인 **웹 UI 대시보드**(리소스 토폴로지 그래프) + CLI | **GitOps Toolkit** 기반 경량 모듈형 마이크로서비스 컨트롤러 모음 (`source`, `kustomize`, `helm-controller`) |
| **멀티 클러스터** | 중앙 Argo CD 1대가 수십 개 원격 클러스터를 `ApplicationSet` CRD로 통합 관리 | 각 클러스터 내부에 독립 설치해 분산 관리 (단일 장애점 최소화) |
| **이미지 자동 갱신** | 별도 `Argo CD Image Updater` 플러그인 연동 | `image-reflector` & `image-automation` 컨트롤러 내장 |
| **강점 & 선택 기준** | 시각화 UI, SSO/RBAC, 개발자 셀프서비스 경험이 중요한 엔터프라이즈 | UI 없이 순수 Kubernetes CRD + CLI 중심의 초경량·보안 우선 환경 |

```yaml
# Argo CD Application 선언적 매니페스트 예시
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: checkout-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/askpapa/gitops-manifests.git
    targetRevision: main
    path: apps/checkout/overlays/prod
  destination:
    server: https://kubernetes.default.svc
    namespace: commerce
  syncPolicy:
    automated:
      prune: true       # Git에서 삭제된 리소스를 클러스터에서도 자동 삭제
      selfHeal: true    # 수동 kubectl edit 드리프트 발생 시 Git 상태로 자동 복구!
```

---

## 5.3 패키징과 환경별 구성 관리: Helm v3 vs Kustomize

마이크로서비스 하나를 배포하려면 Deployment, Service, Ingress, HPA, ConfigMap, Secret, NetworkPolicy 등 7~10개의 YAML 파일이 필요하며, `dev / staging / prod` 환경마다 레플리카 수·도메인·리소스 한도가 다릅니다. 이를 해결하는 양대 표준 도구가 **Helm**과 **Kustomize**입니다.

### 5.3.1 Helm v3 (쿠버네티스 패키지 관리자 — CNCF Graduated)
* **Chart 표준 디렉토리 구조**:
  * `Chart.yaml`: 차트 이름, 버전(`version`), 앱 버전(`appVersion`), 하위 의존성(`dependencies`).
  * `values.yaml`: 환경별로 덮어쓸 수 있는 기본 파라미터 값.
  * `templates/`: Go 템플릿 문법(`{{ .Values.replicaCount }}`)으로 작성된 K8s 매니페스트 템플릿.
* **Helm v2 → v3 핵심 진화**: 보안 취약점의 온상이었던 클러스터 내부 서버 컴포넌트 **Tiller를 완전히 제거**하고, 클라이언트가 사용자의 `kubeconfig` RBAC 권한으로 API 서버와 직접 통신하며 릴리스 이력을 네임스페이스 내 `Secret`에 저장합니다.
* **OCI 레지스트리 지원**: Helm Chart를 Harbor 같은 OCI 컨테이너 레지스트리에 이미지와 함께 버전 관리할 수 있습니다.
* **핵심 CLI**: `helm install`, `helm upgrade --install -f values-prod.yaml`, `helm history`, `helm rollback <release> 1`.

### 5.3.2 Kustomize (템플릿 없는 선언적 Overlay 도구 — `kubectl -k` 기본 내장!)
* **철학**: `{{ .Values... }}` 같은 복잡한 템플릿 문법을 배제하고, **그 자체로 완벽히 유효한 순수 YAML(`base/`)** 위에 환경별 차이점(`overlays/dev`, `overlays/prod`)만 패치(Strategic Merge Patch / JSON 6902 Patch)로 덧씌웁니다.
* **실전 디렉토리 구조**:

```text
apps/order-api/
├── base/
│   ├── kustomization.yaml
│   ├── deployment.yaml
│   └── service.yaml
└── overlays/
    ├── dev/
    │   └── kustomization.yaml    # replicas: 1, image tag: dev-latest
    └── prod/
        ├── kustomization.yaml    # replicas: 5, HPA 추가, ConfigMapGenerator(해시 접미사 자동 부여!)
        └── patch-resources.yaml
```

> **🎯 실무 최강 조합**: 외부 서드파티 오픈소스(Prometheus, Cert-Manager, Redis) 설치는 **Helm**을 쓰고, 사내 자체 애플리케이션의 `dev/staging/prod` 환경 분리는 **Kustomize** (또는 Helm 차트를 Kustomize `helmCharts`로 래핑)로 관리하는 것이 업계 표준입니다!

---

## 5.4 점진적 배포(Progressive Delivery) 전략 4대 비교

| 전략 | 트래픽 전환 메커니즘 | 롤백 속도 | 자원 오버헤드 | 대표 구현 도구 |
| :--- | :--- | :---: | :---: | :--- |
| **Rolling Update** | 구버전 파드를 순차 종료하며 신버전 교체 (`maxSurge` / `maxUnavailable`) | 보통 | 낮음 | Kubernetes `Deployment` 기본 내장 |
| **Blue-Green** | 신버전(Green) 전체를 띄워 검증 후 Service/Router 셀렉터를 일괄 전환 | **즉시 (1초)** | **높음 (일시 2배)** | Argo Rollouts, Service Selector 전환 |
| **Canary (카나리)** | 전체 트래픽의 5% → 20% → 50% → 100%로 점진 확대하며 지표 자동 검증 | **즉시** | 낮음 | **Argo Rollouts**, **Flagger** + Istio/Gateway API |
| **Shadow (섀도우)** | 실제 프로덕션 트래픽을 복제(Mirror)해 응답은 버리고 성능·에러만 백그라운드 검증 | 영향 0 | 중간 | Envoy / Istio / Gateway API Mirroring |

* **자동화된 카나리 분석 (Argo Rollouts / Flagger)**: 카나리 5% 단계에서 Prometheus의 `5xx 에러율`과 `p99 지연시간`을 5분마다 자동 조회해, 임계치를 초과하면 **사람의 개입 없이 자동으로 이전 안정 버전으로 롤백**합니다!

---

## 5.5 소프트웨어 공급망 보안 (SLSA · Harbor · Trivy · SBOM · Cosign)

SolarWinds, Log4j 사태 이후 코드·빌드 파이프라인·컨테이너 이미지 변조를 막는 **소프트웨어 공급망 보안(Software Supply Chain Security)** 이 클라우드 네이티브의 필수 요건이 되었습니다.

1. **SLSA (Supply-chain Levels for Software Artifacts — Level 1~4)**:
   * 소스 코드부터 빌드 환경, 산출물까지 변조 불가능한 **출처 증명서(Provenance Attestation)** 를 생성해 "이 컨테이너 이미지가 진짜 우리 회사의 신뢰된 CI 파이프라인에서 특정 Git 커밋으로 빌드되었다"는 사실을 암호학적으로 증명하는 보안 성숙도 프레임워크입니다.
2. **SBOM (Software Bill of Materials — SPDX / CycloneDX)**:
   * 식품 영양성분표처럼 컨테이너 이미지 안에 포함된 모든 OS 패키지·오픈소스 라이브러리와 정확한 버전 목록을 기계 판독 가능한 JSON으로 추출해, 신규 제로데이 취약점(CVE) 발표 시 1초 만에 영향 받는 이미지를 전수 식별합니다.
3. **Trivy (취약점 & IaC 통합 스캐너)**:
   * CI 파이프라인과 레지스트리에서 컨테이너 이미지의 OS/언어 패키지 CVE 취약점, Kubernetes YAML 보안 설정 오류(Root 실행 등), 코드 내 노출된 시크릿을 고속 스캔해 `CRITICAL` 취약점 발견 시 배포 게이트를 자동 차단합니다.
4. **Harbor (CNCF Graduated 엔터프라이즈 OCI 레지스트리)**:
   * 프라이빗 이미지/Helm Chart 호스팅, 프로젝트별 RBAC, Trivy 자동 스캔 연동, 멀티 리전 이미지 복제, **서명되지 않았거나 취약점이 있는 이미지의 Pull 차단 정책**을 제공합니다.
5. **Sigstore / Cosign + Kyverno (이미지 전자서명 및 클러스터 입구 검증)**:
   * 빌드 직후 `cosign sign`으로 OCI 이미지에 암호화 서명을 부착하고, 클러스터 입구(Admission Controller)의 **Kyverno / OPA** 가 서명 검증에 실패한 이미지는 아예 파드 생성 자체를 거부합니다!

---

## 5.6 Domain 5 자가 점검 체크리스트
- [ ] Push 기반 CI/CD 대비 **Pull 기반 GitOps**가 클러스터 보안과 드리프트(Drift) 치유 측면에서 왜 압도적으로 유리한지 설명할 수 있는가?
- [ ] **OpenGitOps 4대 원칙**(Declarative, Versioned & Immutable, Pulled Automatically, Continuously Reconciled)을 정확히 구분할 수 있는가?
- [ ] **Helm v3(템플릿·패키지·릴리스 관리, Tiller 제거)** 와 **Kustomize(템플릿 없는 Base+Overlay, `kubectl -k`)** 의 차이와 결합 패턴을 설명할 수 있는가?
- [ ] **Rolling / Blue-Green / Canary / Shadow** 배포 전략의 자원 비용·롤백 속도·검증 범위 트레이드오프를 비교할 수 있는가?
- [ ] **Trivy(CVE 스캔) → SBOM(구성 명세) → Cosign(전자서명) → Harbor(정책 레지스트리) → Kyverno(클러스터 입구 검증)** 으로 이어지는 공급망 보안 파이프라인을 설명할 수 있는가?
---

## 5.7 심층 실전 랩: Argo Rollouts 카나리 자동 분석 · Kustomize Overlay · 공급망 검증

### Lab 5-A. Argo Rollouts 자동 카나리 분석 및 Prometheus 기반 자동 롤백
```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: checkout-api
  namespace: commerce
spec:
  replicas: 10
  strategy:
    canary:
      steps:
      - setWeight: 10              # 1단계: 트래픽 10%만 신버전으로 라우팅
      - pause: { duration: 5m }    # 5분 관찰
      - analysis:
          templates:
          - templateName: success-rate-check   # Prometheus 5xx < 1% 자동 검증 (실패 시 즉시 자동 롤백!)
      - setWeight: 50
      - pause: { duration: 10m }
      - setWeight: 100
```

### Lab 5-B. CI/CD DevSecOps 공급망 보안 명령 파이프라인 (Build → Trivy → SBOM → Cosign)
```bash
# 1. 불변 OCI 이미지 빌드 및 다이제스트 고정
docker build -t harbor.askpapa.net/commerce/checkout:v3.2.0 .

# 2. Trivy 취약점 스캔 (CRITICAL/HIGH 발견 시 Exit 1로 파이프라인 차단!)
trivy image --exit-code 1 --severity CRITICAL,HIGH harbor.askpapa.net/commerce/checkout:v3.2.0

# 3. SBOM(Software Bill of Materials — CycloneDX) 추출
trivy image --format cyclonedx --output sbom.json harbor.askpapa.net/commerce/checkout:v3.2.0

# 4. Harbor OCI 레지스트리 푸시 및 Sigstore Cosign 암호화 서명 부착
docker push harbor.askpapa.net/commerce/checkout:v3.2.0
cosign sign harbor.askpapa.net/commerce/checkout@sha256:<digest>
```

### Lab 5-C. Helm v3 vs Kustomize 실전 비교 요약표
| 기준 | **Helm v3** | **Kustomize (`kubectl -k`)** |
| :--- | :--- | :--- |
| **핵심 방식** | Go 템플릿(`{{ .Values... }}`) + `values.yaml` 치환 | 템플릿 없이 순수 Base YAML + Overlay 패치 |
| **릴리스/롤백 이력** | 클러스터 내 Secret으로 릴리스 버전 관리 (`helm rollback`) | Git 커밋 이력 자체로 버전·롤백 관리 (GitOps와 완벽 궁합) |
| **최적 사용처** | Prometheus, Harbor, Argo CD 등 서드파티 패키지 설치 | 사내 마이크로서비스의 `dev/staging/prod` 환경별 변형 관리 |

## 5.5 🎯 실전 CBT 문제 은행 핵심 출제 포인트 & 해설 매핑 (Questions & Key Concepts)

이 섹션은 CBT 문제 은행(**questions_kcna_domain5.json 30문항**)의 모든 핵심 개념(`key_concept`), 정답 해설 및 빈출 함정 키워드와 1:1로 일치하도록 정리된 요약본입니다.

| 출제 핵심 개념 (Key Concept) | 공식 출제 의도 및 GitOps/배포 표준 | CBT 대표 오답 함정 & 판별 포인트 |
| :--- | :--- | :--- |
| **GitOps 핵심 원칙** | • **단일 진실의 원천 (Single Source of Truth)**: Git 저장소가 전체 시스템의 원하는 상태(Desired State)를 보관<br>• 선언적 명세, 자동 동기화, 드리프트(Drift) 자동 감지 및 치유 | • 개발자가 클러스터 터미널에 직접 `kubectl apply`를 실행하는 것은 GitOps 원칙에 위배됨. 모든 변경은 Git PR을 통해 수행. |
| **GitOps 대표 도구** | • **Argo CD**: 쿠버네티스 전용 선언적 GitOps CD 도구 (웹 UI, Application CRD)<br>• **Flux**: 모듈식 GitOps 툴킷 | • Jenkins나 GitLab CI는 주로 CI(빌드/테스트) 단계에 사용되며, 클러스터 내부 동기화는 Argo CD/Flux가 담당. |
| **Helm 차트 표준 구조** | • `Chart.yaml`: 차트 메타데이터 (이름, 버전)<br>• `values.yaml`: 기본 설정 값 정의<br>• `templates/`: 매니페스트 템플릿 디렉토리 | • Helm은 쿠버네티스의 패키지 관리자로, 템플릿과 값을 결합하여 릴리스(Release)를 배포하고 손쉬운 롤백 지원. |
| **Harbor & Trivy 보안** | • **Harbor**: CNCF 졸업 오픈소스 프라이빗 컨테이너 레지스트리 (RBAC, 이미지 복제)<br>• **Trivy**: 취약점 스캐너 (CVE 취약점 및 설정 오류 사전 차단) | • 빌드된 컨테이너 이미지를 배포하기 전에 취약점 스캔을 통과해야 배포되도록 파이프라인 구성. |
