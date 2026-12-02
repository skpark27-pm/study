#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Textbook-Grade KCNA Master Glossary Builder (docs/kcna/06_KCNA_GLOSSARY.md)
Covers all 5 KCNA Official Exam Domains + CNCF Ecosystem Maturity & Exam Decoding Table,
illustrated with 6 architectural SVG figures.
"""

KCNA_GLOSSARY_MD = r"""# 📖 CNCF & KCNA 클라우드 네이티브 완전 정복 대백과 교재 (KCNA Master Textbook & Illustrated Glossary)

> **한 권으로 끝내는 클라우드 네이티브 철학 · 쿠버네티스 원리 · OCI/CRI/CNI/CSI · 관측 가능성 · GitOps 도해 대백과**  
> **KCNA CBT 문제은행 260문항 (5대 공식 영역 42개 세부 유형) 100% 대응** | 6개 챕터 · 75+ 핵심 기술 심층 해부 · 아키텍처 삽화 6종 수록

---

## 🧭 KCNA 교재 목차 (Textbook Chapters)

<div class="textbook-toc">
  <a href="#kcna-ch1" class="toc-chip">☁️ Ch.1 클라우드 네이티브 아키텍처 &amp; 12-Factor</a>
  <a href="#kcna-ch2" class="toc-chip">☸️ Ch.2 쿠버네티스 핵심 컴포넌트 &amp; 오브젝트</a>
  <a href="#kcna-ch3" class="toc-chip">🐳 Ch.3 컨테이너 런타임 · 커널 격리 · OCI/CRI/CNI/CSI</a>
  <a href="#kcna-ch4" class="toc-chip">📊 Ch.4 관측 가능성 3대 기둥 &amp; SRE 지표</a>
  <a href="#kcna-ch5" class="toc-chip">🚀 Ch.5 애플리케이션 전달 · GitOps &amp; 공급망 보안</a>
  <a href="#kcna-ch6" class="toc-chip">🏛️ Ch.6 CNCF 프로젝트 성숙도 &amp; KCNA 실전 함정 사전</a>
</div>

> **💡 KCNA 학습 팁**: KCNA(Kubernetes and Cloud Native Associate)는 직접 터미널을 치는 실기(CKA)와 달리, **기술의 정확한 개념·설계 철학·인터페이스 역할 분담·CNCF 생태계 프로젝트 구분**을 60문항 객관식으로 평가합니다. 각 삽화(클릭 시 확대 🔍)로 전체 그림을 이해하고 **KCNA 시험 출제 함정** 박스를 집중 점검하세요!

---

<a id="kcna-ch1"></a>

## Chapter 1. 클라우드 네이티브 아키텍처, 철학 및 12-Factor App (16%)

클라우드 네이티브는 단순히 "서버를 AWS/GCP로 옮기는 것(Lift-and-Shift)"이 아니라, **클라우드의 탄력성과 분산 환경의 장점을 극대화하도록 애플리케이션을 처음부터 설계·운영하는 접근 방식**입니다.

<figure class="textbook-figure">
  <img src="./assets/images/08-cloud-native-container-standards.svg" alt="클라우드 네이티브 아키텍처: Linux Kernel Namespaces/cgroups, OCI 표준, CRI/CNI/CSI 플러그인 및 12-Factor App 요약 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 1] 클라우드 네이티브 기반 기술 스택 (커널 격리 → OCI 표준 → K8s 인터페이스 → 12-Factor 원칙)</strong> — 리눅스 커널 격리 기술 위에서 개방형 표준과 선언적 API가 결합되는 계층 구조입니다.</figcaption>
</figure>

### 1.1 CNCF 클라우드 네이티브 공식 정의 (Cloud Native Definition)

* **핵심 정의**: 퍼블릭·프라이빗·하이브리드 클라우드 같은 현대적이고 동적인 환경에서 **확장 가능(Scalable)** 하고 **회복성(Resilient)** 있으며 **관리 가능(Manageable)** 하고 **관측 가능(Observable)** 한 느슨하게 결합된 시스템을 구축·실행할 수 있게 해주는 기술 접근 방식입니다.
* **핵심 구성 5대 축**: 컨테이너(Containers), 서비스 메시(Service Meshes), 마이크로서비스(Microservices), **불변 인프라(Immutable Infrastructure)**, **선언적 API(Declarative APIs)**.

> **🎯 KCNA 시험 함정**: "단일 거대 모놀리식 서버 수직 확장"이나 "사내 온프레미스 서버에만 수동 배포"는 클라우드 네이티브의 핵심 정의에 정면 위배되는 오답 보기입니다.

### 1.2 Immutable Infrastructure (불변 인프라) vs Mutable Infrastructure

* **핵심 정의**: 한 번 배포한 서버나 컨테이너 내부에 SSH로 접속해 패키지를 수동 패치하거나 설정 파일을 직접 편집(Mutable, 가변 인프라 → 구성 드리프트 발생!)하지 않고, **변경이 필요할 때마다 새로운 버전의 이미지를 빌드하여 기존 인스턴스를 통째로 교체(Replace)** 하는 운영 원칙입니다.
* **장점**: 환경 일관성 100% 보장, 즉각적인 이전 이미지 롤백, 수평 오토스케일링 용이성.

### 1.3 Twelve-Factor App (12-팩터 앱) 핵심 원칙 총정리

모던 SaaS와 클라우드 네이티브 마이크로서비스가 수평 확장성과 이식성을 갖추기 위해 반드시 지켜야 할 12가지 표준 원칙입니다 (KCNA 빈출!).

| 원칙 번호 및 명칭 | 핵심 기술 내용 & 쿠버네티스 구현 매핑 |
| :--- | :--- |
| **I. Codebase** | 하나의 앱은 하나의 Git 저장소로 추적되며, dev/staging/prod 다수 환경으로 배포 |
| **II. Dependencies** | 시스템 전역 라이브러리에 의존하지 않고 `package.json`/`Dockerfile`로 의존성 명시적 격리 |
| **III. Config ⭐** | 환경별 설정(DB 호스트, API 키)을 소스 코드에 하드코딩하지 않고 **환경변수(`ConfigMap`/`Secret`)로 엄격 분리** |
| **IV. Backing Services ⭐** | DB, 메시지 큐(Kafka), 캐시(Redis) 등을 로컬/서드파티 구분 없이 **교체 가능한 연결 리소스(URL/자격증명)** 로 취급 |
| **V. Build, Release, Run ⭐** | 빌드(이미지 생성) → 릴리스(이미지 + Config 결합) → 실행(컨테이너 기동) 3단계를 엄격히 분리 |
| **VI. Processes ⭐** | 애플리케이션은 **무상태(Stateless) & Share-Nothing** 으로 실행되며, 영속 상태는 외부 DB/스토리지에 저장 |
| **VII. Port Binding** | 외부 웹 서버(Apache/Tomcat 설치)에 기대지 않고 앱 스스로 포트를 바인딩해 서비스 노출 (`ContainerPort` / `Service`) |
| **VIII. Concurrency ⭐** | 스레드 수직 증설이 아닌 **프로세스 모델(파드 레플리카 수평 확장, HPA)** 로 동시 처리량 확장 |
| **IX. Disposability ⭐** | **빠른 시작(Fast Startup)** 과 `SIGTERM` 수신 시 진행 중 요청을 마무리하고 종료하는 **우아한 종료(Graceful Shutdown)** |
| **X. Dev/Prod Parity** | 개발 환경과 운영 환경의 OS·런타임·백엔드 서비스 차이를 최소화 (컨테이너 이미지 동일화) |
| **XI. Logs** | 앱이 로컬 디스크에 로그 파일을 관리/로테이션하지 않고 **`stdout`/`stderr` 이벤트 스트림**으로만 출력 (수집기가 처리) |
| **XII. Admin Processes** | DB 마이그레이션 같은 관리 작업도 앱과 동일한 코드·컨테이너 환경에서 일회성 프로세스(`Job`)로 실행 |

### 1.4 Declarative vs Imperative (선언형 vs 명령형)

* **명령형 (Imperative)**: "파드 1개 만들어라(`kubectl create`), 이미지 바꿔라(`kubectl set image`)"처럼 **절차(How)** 를 단계별로 지시.
* **선언형 (Declarative)**: "나는 nginx:1.26 파드 3개가 항상 떠 있는 상태(Desired State)를 원한다(`kubectl apply -f deploy.yaml`)"처럼 **최종 목표 상태(What)** 만 선언하면 컨트롤러가 현재 상태와 비교(Diff)해 자동으로 맞춥니다. **쿠버네티스와 GitOps의 근간 철학!**

### 1.5 Serverless (FaaS) & Knative & CloudEvents

* **서버리스 (Serverless)**: 개발자가 서버 프로비저닝·OS 패치를 신경 쓰지 않고 비즈니스 코드에만 집중하며, 실제 요청/이벤트가 발생할 때만 컴퓨팅 자원을 할당받아 과금되는 모델입니다.
* **Knative**: 쿠버네티스 위에서 서버리스 워크로드를 구현하는 오픈소스 플랫폼 (CNCF 프로젝트).
  * **Knative Serving**: HTTP 트래픽이 없으면 파드를 **0개까지 축소(`Scale-to-Zero`)** 하고 요청 시 밀리초 단위로 깨워 스케일링.
  * **Knative Eventing**: 이벤트 생산자와 소비자를 느슨하게 연결해 이벤트 기반 라우팅 수행.
* **CloudEvents**: 다양한 클라우드·SaaS·서버리스 시스템 간에 주고받는 이벤트 메타데이터 형식을 단일 표준으로 통일한 CNCF 사양.

### 1.6 Cloud Native Security 4C Model (심층 방어)

쿠버네티스 공식 보안 계층은 바깥에서 안쪽으로 **4개의 C** 로 방어합니다:
1. **Cloud** (클라우드/데이터센터 인프라, IAM, VPC 방화벽)
2. **Cluster** (`kube-apiserver` RBAC, TLS, `NetworkPolicy`, `etcd` 암호화)
3. **Container** (이미지 취약점 스캔 `Trivy`, 비루트 실행 `runAsNonRoot`, Image Signing)
4. **Code** (코드 정적 분석, 의존성 CVE 점검, TLS 통신)

---

<a id="kcna-ch2"></a>

## Chapter 2. 쿠버네티스 핵심 컴포넌트 & 오브젝트 원리 (46% — 최다 비중!)

KCNA 시험의 **거의 절반(46%)** 이 이 영역에서 출제됩니다. 각 제어 평면 컴포넌트가 **무슨 일을 하고 무엇을 하지 않는지**, 5대 워크로드 컨트롤러와 4대 서비스 타입이 어떻게 구분되는지 명확히 암기해야 합니다.

<figure class="textbook-figure">
  <img src="./assets/images/01-k8s-cluster-architecture.svg" alt="쿠버네티스 Control Plane 및 Worker Node 핵심 컴포넌트 상호작용 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 2] 쿠버네티스 제어 평면(Control Plane)과 워커 노드(Worker Node) 컴포넌트 역할 분담</strong> — <code>kube-apiserver</code>만 <code>etcd</code>와 직접 통신하며, 실제 컨테이너 실행은 노드의 <code>kubelet</code>이 담당합니다.</figcaption>
</figure>

### 2.1 Control Plane 4대 핵심 컴포넌트 역할 구분 (KCNA 1순위 빈출!)

* **`kube-apiserver`**: 유일한 REST API 관문. 인증·인가·어드미션 검증 수행. **클러스터에서 유일하게 `etcd`와 직접 통신하는 컴포넌트.**
* **`etcd`**: 클러스터 상태와 구성 데이터를 영구 보관하는 분산 키-값 저장소 (Raft 합의 알고리즘).
* **`kube-scheduler`**: 노드가 지정되지 않은 새 파드를 감지해 리소스·어피니티·테인트 조건에 맞는 최적의 노드를 **선택만** 함 (직접 컨테이너를 띄우지 않음!).
* **`kube-controller-manager`**: Desired State와 Current State를 끊임없이 비교해 복구하는 제어 루프(Node, ReplicaSet, Endpoints 등).
* **`cloud-controller-manager`**: 클라우드 사업자(AWS, GCP, Azure)의 LoadBalancer·디스크·노드 API 연동 전담.

### 2.2 Worker Node 3대 핵심 컴포넌트

* **`kubelet`**: 각 노드에서 `systemd` 데몬으로 실행되며 API 서버의 PodSpec을 받아 컨테이너 런타임(CRI)에 컨테이너 구동 및 헬스체크를 지시하는 현장 에이전트.
* **`kube-proxy`**: 각 노드에서 호스트 `iptables` 또는 `IPVS` 규칙을 관리하여 Service VIP 트래픽을 실제 파드 IP로 포워딩.
* **`Container Runtime` (`containerd` / `CRI-O`)**: 실제 컨테이너 이미지를 풀(Pull)받고 격리 실행하는 엔진.

### 2.3 파드 & 5대 워크로드 컨트롤러 한눈에 비교

<figure class="textbook-figure">
  <img src="./assets/images/02-pod-lifecycle-workloads.svg" alt="Pod 내부 구조와 Deployment, DaemonSet, StatefulSet, Job/CronJob 컨트롤러 비교 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 3] Pod와 5대 워크로드 컨트롤러 선택 기준</strong> — 무상태 웹(<code>Deployment</code>), 모든 노드 에이전트(<code>DaemonSet</code>), 유상태 DB(<code>StatefulSet</code>), 배치(<code>Job/CronJob</code>)의 구조적 차이를 비교합니다.</figcaption>
</figure>

| 리소스 | 핵심 목적 | 시험 문제 키워드 |
| :--- | :--- | :--- |
| **`Pod`** | 쿠버네티스 최소 배포 단위 (네트워크·볼륨 공유 컨테이너 묶음) | `smallest deployable unit`, `shared localhost` |
| **`Deployment`** | 무상태(Stateless) 앱 배포, ReplicaSet 관리, 롤링 업데이트/롤백 | `stateless`, `rolling update`, `rollback` |
| **`DaemonSet`** | 클러스터 모든 노드마다 파드를 **정확히 1개씩** 보장 | `one pod per node`, `logging/monitoring agent` |
| **`StatefulSet`** | 순서 있는 이름(`web-0`), 순차 기동, **영구 PVC + Headless Service** | `stateful`, `database`, `ordered`, `stable network ID` |
| **`Job` & `CronJob`** | 완료 시 종료(`Exit 0`)되는 1회성 또는 주기적 배치 작업 | `batch`, `run to completion`, `cron schedule` |

### 2.4 Service 4대 타입, Ingress & CoreDNS

<figure class="textbook-figure">
  <img src="./assets/images/04-services-ingress-networking.svg" alt="Service 4대 타입, Ingress L7 라우팅, CoreDNS 및 NetworkPolicy 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 4] 쿠버네티스 서비스 추상화와 L7 Ingress 라우팅 구조</strong> — 수시로 바뀌는 파드 IP를 고정 진입점(<code>Service</code>)으로 묶고, <code>Ingress</code>로 호스트/경로 기반 HTTP 트래픽을 분배합니다.</figcaption>
</figure>

* **`ClusterIP` (기본값)**: 클러스터 내부에서만 접근 가능한 고정 가상 IP 부여.
* **`NodePort`**: 모든 워커 노드의 특정 포트(`30000~32767`)를 열어 `<NodeIP>:<NodePort>`로 외부 접속 허용.
* **`LoadBalancer`**: 클라우드 공급자의 외부 퍼블릭 로드밸런서 자동 생성.
* **`ExternalName`**: 외부 DNS 도메인으로 CNAME 매핑 (`Headless`는 `clusterIP: None`으로 개별 파드 IP 직접 반환).
* **`Ingress`**: 클러스터 외부 HTTP/HTTPS 트래픽을 호스트/URL 경로 규칙과 TLS 인증서로 내부 서비스에 라우팅하는 L7 규칙 (**`Ingress Controller` 설치 필수**).
* **`ConfigMap` vs `Secret`**: 일반 설정 텍스트(`ConfigMap`)와 비밀번호·인증서 등 Base64 인코딩 민감 정보(`Secret`)를 컨테이너 이미지와 분리 주입 (12-Factor III 구현).
* **`PV` / `PVC` / `StorageClass`**: 실제 스토리지 볼륨(`PV`), 사용자의 용량/모드 요청서(`PVC`), 요청 시 클라우드 디스크를 자동 생성하는 동적 프로비저닝 템플릿(`StorageClass`).
* **`RBAC`**: `Role` / `ClusterRole` (권한 규칙) + `RoleBinding` / `ClusterRoleBinding` (사용자/ServiceAccount 연결)을 통한 최소 권한 인가.

---

<a id="kcna-ch3"></a>

## Chapter 3. 컨테이너 런타임 · 커널 격리 · 표준 인터페이스 (22%)

쿠버네티스가 특정 벤더(예: Docker 회사)에 종속되지 않고 수많은 컨테이너 엔진·네트워크·스토리지 생태계와 조립(Pluggable)될 수 있는 이유는 리눅스 커널 기술과 **OCI / CRI / CNI / CSI 개방형 표준** 덕분입니다.

### 3.1 Linux 커널 컨테이너 2대 핵심 기술 (`Namespaces` vs `cgroups`)

| 구분 | **Namespaces (네임스페이스)** | **cgroups (Control Groups)** |
| :--- | :--- | :--- |
| **핵심 역할** | **무엇을 볼 수 있는가 (격리 · Isolation)** | **얼마나 쓸 수 있는가 (자원 제한 · Resource Limits)** |
| **구현 내용** | 프로세스(PID), 네트워크(NET), 파일시스템(MNT), 호스트명(UTS), IPC, User ID를 컨테이너별로 독립 뷰 제공 | CPU 시간 할당량, 메모리 상한(OOM), 디스크 Block I/O 대역폭 제한 및 사용량 계측 |
| **KCNA 함정** | "cgroups가 프로세스 PID를 격리한다" ❌ | "Namespaces가 CPU/메모리 사용량을 제한한다" ❌ |

### 3.2 OCI (Open Container Initiative) & 3대 플러그인 인터페이스 (CRI · CNI · CSI)

* **OCI (Open Container Initiative)**: 컨테이너 포맷 파편화를 막기 위해 설립된 개방형 표준 조직:
  * **Image Spec**: 컨테이너 이미지 레이어, 매니페스트 JSON 포맷 표준 (Docker, Buildah, Podman 이미지 상호 호환).
  * **Runtime Spec**: `config.json`과 `rootfs`를 읽어 실제로 리눅스 컨테이너를 실행하는 저수준 표준 (`runc`, `crun`).
* **CRI (Container Runtime Interface)**: `kubelet`이 다양한 고수준 컨테이너 런타임(**`containerd`**, **`CRI-O`**)과 통신하기 위한 gRPC 플러그인 인터페이스. (**K8s 1.24에서 레거시 `dockershim` 완전 제거!**).
* **CNI (Container Network Interface)**: 파드 IP 할당(IPAM) 및 노드 간 오버레이/라우팅 네트워크를 담당하는 플러그인 표준 (`Calico`, `Flannel`, `Cilium`). 미설치 시 노드가 `NotReady` 상태에 머묾.
* **CSI (Container Storage Interface)**: 스토리지 벤더가 쿠버네티스 코어 소스 코드를 건드리지 않고 외부(Out-of-tree) 플러그인으로 블록/파일 스토리지를 연동하게 해주는 표준.

### 3.3 서비스 메시 (Service Mesh — Envoy, Istio, Linkerd)

* **핵심 정의**: 마이크로서비스 애플리케이션 코드를 전혀 고치지 않고 각 파드 옆에 **사이드카 프록시(예: `Envoy`)** 를 주입해 서비스 간 통신을 투명하게 제어하는 전용 인프라 계층입니다.
* **3대 핵심 기능**: **① 자동 상호 TLS(mTLS) 암호화 및 인증**, **② 세밀한 L7 트래픽 분할(카나리 90:10, 재시도, 서킷 브레이커)**, **③ 전 구간 분산 추적·메트릭 자동 수집**.

### 3.4 3대 컨테이너 헬스체크 프로브 (`Startup`, `Readiness`, `Liveness`)

* **`StartupProbe`**: 느리게 뜨는 앱의 초기 부팅이 끝날 때까지 `Liveness` 체크를 대기시킵니다.
* **`ReadinessProbe`**: 실패 시 파드를 죽이지 않고 **Service 엔드포인트 목록에서만 제외해 트래픽 인입 차단**.
* **`LivenessProbe`**: 실패 시 앱이 무한 루프/응답 불능 상태라고 판단해 **컨테이너 강제 재시작**.

---

<a id="kcna-ch4"></a>

## Chapter 4. 관측 가능성(Observability) 3대 기둥 & SRE 지표 (8%)

단순히 "CPU가 90%다"라고 알려주는 **모니터링(Monitoring)** 을 넘어, 외부 출력(Telemetry)만으로 "복잡한 분산 시스템 내부에서 **왜** 특정 요청이 실패했는지 근본 원인을 추론할 수 있는 능력"이 **관측 가능성(Observability)** 입니다.

<figure class="textbook-figure">
  <img src="./assets/images/09-observability-pillars.svg" alt="관측 가능성 3대 기둥 파이프라인: Metrics(Prometheus Pull & PromQL/Grafana), Logs(Fluentd/Bit & Loki), Traces(OpenTelemetry & Jaeger) 및 SRE SLI/SLO/SLA 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 5] 클라우드 네이티브 관측 가능성(Observability) 3대 기둥과 SRE 지표</strong> — <code>Prometheus</code>의 Pull 기반 메트릭 수집, <code>Fluentd/Bit</code> 기반 로그 수집, <code>OpenTelemetry + Jaeger</code> 기반 분산 추적이 하나로 결합되는 아키텍처입니다.</figcaption>
</figure>

### 4.1 관측 가능성 3대 기둥 (Three Pillars of Observability)

| 기둥 (Pillar) | 데이터 성격 & 용도 | 대표 CNCF / 오픈소스 도구 |
| :--- | :--- | :--- |
| **1. Metrics (메트릭)** | 일정 시간 간격으로 집계된 **수치형 시계열 데이터** (CPU, 메모리, QPS, 에러율) — 이상 징후 조기 경보에 최적 | **Prometheus**, **Thanos**, **Grafana** |
| **2. Logs (로그)** | 특정 시점의 개별 이벤트에 대한 불변 **텍스트/JSON 상세 기록** — 에러 메시지 상세 원인 파악 | **Fluentd**, **Fluent Bit**, **Grafana Loki** |
| **3. Traces (분산 추적)** | 단일 사용자 요청이 수십 개 마이크로서비스를 거치는 **전 구간 호출 경로와 구간별 지연시간(Span)** 시각화 | **OpenTelemetry**, **Jaeger**, Zipkin |

### 4.2 Prometheus Pull 아키텍처 & PromQL & Alertmanager

* **Pull (스크래핑) 모델**: 에이전트가 중앙 서버로 데이터를 밀어넣는(Push) 기존 방식과 달리, **Prometheus 서버가 주기적(`scrape_interval`)으로 타깃 파드의 `/metrics` HTTP 엔드포인트에 직접 접속해 메트릭을 당겨와(Pull)** 시계열 데이터베이스(TSDB)에 저장합니다. (단, 금방 종료되는 단기 Batch Job 메트릭은 예외적으로 **`Pushgateway`** 활용).
* **PromQL**: 라벨 기반 다차원 시계열 데이터를 필터링·집계하는 함수형 쿼리 언어 (예: `rate(http_requests_total[5m])`).
* **Alertmanager**: Prometheus 알람 규칙 임계치 초과 시 중복 알람 그룹화, 침묵(Silence), Slack/PagerDuty 라우팅을 담당합니다.

### 4.3 Fluentd vs Fluent Bit & Grafana Loki

* **Fluentd**: 풍부한 플러그인(500+)을 갖춘 통합 로그 수집·변환·전달 엔진 (Ruby 기반).
* **Fluent Bit**: C 언어로 작성된 초경량·고성능 엣지 로그 포워더. 메모리 점유율이 매우 낮아 쿠버네티스 워커 노드의 **`DaemonSet` 로그 수집기**로 압도적으로 많이 쓰입니다.
* **Grafana Loki**: 로그 본문 전체를 무겁게 풀텍스트 인덱싱하지 않고 **쿠버네티스 메타데이터 라벨만 인덱싱**해 비용 효율이 극대화된 클라우드 네이티브 로그 저장소 ("Prometheus for Logs").

### 4.4 OpenTelemetry (OTel) & Jaeger (Trace / Span)

* **OpenTelemetry (OTel)**: 메트릭·로그·트레이스 3대 텔레메트리 신호를 **생성·수집·내보내기(Export)** 하기 위한 벤더 중립 단일 통합 표준 API, SDK 및 **OTel Collector** 프로젝트 (기존 OpenTracing + OpenCensus 통합).
* **Trace vs Span**:
  * **Trace**: 하나의 요청이 시작해서 끝날 때까지의 **전체 여정(DAG 호출 트리)**.
  * **Span**: 그 여정 안에서 개별 서비스나 DB 쿼리 1회 같은 **단일 작업 구간**(시작 시각, 소요 시간, 태그 포함).
* **Jaeger**: CNCF Graduated 분산 추적 백엔드 & 워터폴 UI 플랫폼.

### 4.5 SRE 핵심 지표: `SLI` · `SLO` · `SLA` · `Error Budget`

* **SLI (Service Level Indicator)**: 실제 측정된 서비스 품질 수치 (예: API p99 응답시간 = 180ms, 성공률 = 99.95%).
* **SLO (Service Level Objective)**: 내부 엔지니어링 팀이 지향하는 목표치 (예: 월간 가용성 ≥ 99.9%).
* **SLA (Service Level Agreement)**: 외부 고객과 맺은 공식 법적 계약 기준 + 미달 시 위약금 조항 (보통 SLO보다 느슨하게 설정).
* **Error Budget (오류 예산)**: `100% - SLO` 만큼 허용되는 계획적 실패 여유분 (예: 99.9% SLO → 월 약 43분 다운타임 허용). 오류 예산이 남아 있으면 빠른 신기능 배포를 장려하고, 소진되면 배포를 멈추고 안정화 작업만 수행합니다.

---

<a id="kcna-ch5"></a>

## Chapter 5. 애플리케이션 전달 · GitOps · 공급망 보안 (8%)

현대 클라우드 네이티브 배포는 개발자가 수동으로 `kubectl apply`를 입력하는 대신, **Git을 단일 진실 공급원(Single Source of Truth)으로 삼아 클러스터 상태를 자동 동기화하는 GitOps** 와 **컨테이너 이미지 취약점 사전 검증(DevSecOps)** 을 표준으로 채택합니다.

<figure class="textbook-figure">
  <img src="./assets/images/10-gitops-cicd-supply-chain.svg" alt="GitOps 지속적 전달(Helm/Kustomize -> CI + Trivy 취약점 스캔 -> Harbor OCI 레지스트리 -> Git Repo -> Argo CD/Flux Pull Reconcile Loop -> Cluster) 다이어그램" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 6] GitOps 지속적 전달(CD)과 컨테이너 공급망 보안 파이프라인</strong> — 외부 CI 서버가 클러스터 자격증명을 쥐고 Push하는 대신, 클러스터 내부의 <code>Argo CD / Flux</code>가 Git 저장소를 Pull 감시하여 드리프트(Drift)까지 자동 치유합니다.</figcaption>
</figure>

### 5.1 OpenGitOps 4대 공식 원칙 (KCNA 필수 암기!)

1. **선언적 (Declarative)**: GitOps로 관리되는 전체 시스템은 반드시 선언적 명세(YAML/JSON)로 기술되어야 합니다.
2. **버전 관리 및 불변성 (Versioned and Immutable)**: 원하는 상태(Desired State)는 완전한 변경 이력과 감사 추적이 가능한 Git 저장소에 단일 진실 공급원으로 저장됩니다.
3. **자동 풀링 (Pulled Automatically)**: 외부 스크립트가 Push하지 않고, 클러스터 내부 에이전트가 Git에서 상태를 자동으로 끌어옵니다(Pull).
4. **지속적 조정 (Continuously Reconciled)**: 운영자가 수동으로 `kubectl edit`을 해 구성 드리프트(Drift)가 발생하면 에이전트가 이를 감지해 Git 상태대로 자동 원복(Self-Heal)합니다.

### 5.2 GitOps 대표 도구: Argo CD vs Flux & 패키지 도구: Helm vs Kustomize

* **Argo CD**: 직관적인 웹 UI, 애플리케이션 토폴로지 그래프, SSO/RBAC, Multi-cluster 동기화를 제공하는 CNCF Graduated GitOps CD 컨트롤러.
* **Flux**: 경량 모듈형 GitOps 컨트롤러 모음 (`source-controller`, `kustomize-controller`, `helm-controller`), CLI/Git 중심 자동 이미지 태그 업데이트 지원 (CNCF Graduated).
* **Helm (헬름 — 패키지 관리자)**: `Chart.yaml`(메타데이터), `values.yaml`(기본 설정값), `templates/`(Go 템플릿 매니페스트)로 구성된 **Chart** 단위로 앱을 패키징·설치·업그레이드·롤백(`helm rollback`).
* **Kustomize**: 별도 템플릿 문법(`{{ .Values... }}`) 없이 순수 기본(`base`) YAML 위에 `dev/staging/prod` 환경별 차이(`overlays`)만 패치해 조합합니다. **`kubectl apply -k`로 쿠버네티스 CLI에 기본 내장**되어 있습니다.

### 5.3 컨테이너 레지스트리 & 공급망 보안 (`Harbor`, `Trivy`, `Cosign`)

* **Harbor (하버)**: 엔터프라이즈 프라이빗 OCI 컨테이너 이미지 & Helm Chart 레지스트리 (CNCF Graduated). 세분화된 RBAC, 자동 취약점 스캔 연동, 이미지 복제, 서명 검증 정책 제공.
* **Trivy (트리비)**: 컨테이너 이미지, OS 패키지, 애플리케이션 의존성(npm/pip/Maven), IaC(Kubernetes YAML/Terraform)의 **CVE 보안 취약점 및 설정 오류**를 고속 스캔하는 오픈소스 스캐너.
* **Cosign / Sigstore & SBOM**: 컨테이너 이미지에 암호화 전자서명을 부여(`Cosign`)하고 내부 소프트웨어 구성 요소 목록(`SBOM`)을 첨부해 변조되지 않은 신뢰할 수 있는 이미지인지 어드미션 단계에서 검증합니다.

### 5.4 무중단 배포 전략 3대 비교 (`Rolling`, `Blue-Green`, `Canary`)

* **Rolling Update**: 구버전 파드를 몇 개씩 줄이며 신버전 파드로 순차 교체 (추가 자원 소모 최소, 점진적 롤백).
* **Blue-Green Deployment**: 기존 운영 환경(Blue)과 동일한 크기의 신버전 환경(Green)을 통째로 띄워 검증한 뒤 로드밸런서 라우팅을 **한 번에 전환** (즉각 전환/롤백 가능, 일시적 자원 2배 소모).
* **Canary Release**: 전체 트래픽 중 극소수(예: 1~5%)만 신버전에 먼저 흘려보내 에러율/지연시간을 검증한 후 점진적으로 100%까지 확대 (가장 안전한 실전 검증).

---

<a id="kcna-ch6"></a>

## Chapter 6. CNCF 프로젝트 성숙도 & KCNA 실전 함정 판별 사전

### 6.1 CNCF 프로젝트 3단계 성숙도 (Sandbox → Incubating → Graduated)

| 단계 | 의미 및 심사 기준 | 대표 프로젝트 (KCNA 필수 숙지) |
| :--- | :--- | :--- |
| **Graduated (졸업)** | 다수 프로덕션 채택, 독립적 거버넌스, 보안 감사 완료, 최고 성숙도 | **Kubernetes, containerd, CoreDNS, etcd, Envoy, Prometheus, Jaeger, Fluentd, Helm, Argo, Flux, Harbor, Istio, Cilium, OpenTelemetry(Incubating→Graduated 진화 확인)** |
| **Incubating (인큐베이팅)** | 활발한 기여자와 실제 프로덕션 사례 입증, 성장 단계 | Knative, Crossplane, Falco, Thanos, Backstage, Dapr |
| **Sandbox (샌드박스)** | 초기 실험적 혁신 프로젝트, 생태계 탐색 단계 | 초기 신규 CNCF 오픈소스 다수 |

### 6.2 KCNA 시험 3초 오답 감별 매트릭스 (Exam Trap Matrix)

| 시험 문제 키워드 | 🟢 정답 (Green Flag) | 🔴 매력적인 오답 함정 (Red Flag) |
| :--- | :--- | :--- |
| "etcd와 유일하게 직접 통신하는 컴포넌트" | **`kube-apiserver`** | `kube-scheduler`, `kubelet`, `kubectl` |
| "프로세스 격리 vs 자원(CPU/RAM) 제한" | **격리=`Namespaces`**, **제한=`cgroups`** | 반대로 뒤바뀐 보기 |
| "Kubernetes 1.24+에서 제거된 런타임 브리지" | **`dockershim`** (`containerd`/CRI-O 직결) | `containerd`, `runc`, `OCI` |
| "Prometheus의 기본 메트릭 수집 방식" | **Pull (HTTP GET `/metrics` 스크래핑)** | 모든 노드에서 Push 에이전트가 상시 전송 (단기 Job만 Pushgateway 예외) |
| "실패 시 파드를 죽이지 않고 트래픽만 차단" | **`ReadinessProbe`** | `LivenessProbe` (실패 시 컨테이너 강제 재시작!) |
| "클러스터 모든 노드에 로그 수집 파드 1개씩 배치" | **`DaemonSet`** | `Deployment` (특정 노드에 몰릴 수 있음), `StatefulSet` |
| "템플릿 없이 Base YAML + 환경별 Overlay 패치" | **`Kustomize` (`kubectl -k`)** | `Helm` (`Chart.yaml` + Go 템플릿 사용) |
| "Git 저장소를 단일 진실 공급원으로 Pull 자동 동기화" | **`GitOps` (`Argo CD` / `Flux`)** | CI에서 클러스터로 직접 `kubectl apply` Push |
| "운영 컨테이너에 SSH 접속 없이 새 이미지로 교체" | **`Immutable Infrastructure` (불변 인프라)** | In-place SSH 패치 및 수동 설정 편집 |
"""
