# ☁️ 클라우드 네이티브 & 쿠버네티스 심층 학습 가이드 개요 (KCNA 커리큘럼 로드맵)

> **단순 자격증 암기를 넘어, AI/클라우드 프로덕트와 분산 인프라의 본질을 체계적으로 학습하기 위한 단행본 수준 커리큘럼 개요**  
> **5대 핵심 영역 심층 교재** · **아키텍처 SVG 삽화 10종** · **실전 YAML / PromQL / GitOps 랩** · **260문항 무중복 CBT** · **하단 KCNA 공식 자격증 연계**

---

## 1. 왜 클라우드 네이티브 & 쿠버네티스를 깊이 공부해야 하는가?

현대 SaaS와 생성형 AI/ML 서빙 플랫폼(vLLM, Ray, Kubeflow, Argo Workflows, Knative)은 사실상 **쿠버네티스와 CNCF 클라우드 네이티브 생태계** 위에서 동작합니다.

* **아키텍처의 공통 언어 확보**: 컨테이너 격리(`Namespaces`/`cgroups v2`), 선언적 API, 서비스 메시(`Envoy`/`Istio`), 관측 가능성(`OpenTelemetry`/`Prometheus`), GitOps(`Argo CD`/`Flux`), FinOps(`OpenCost`)를 원리부터 이해하면 **플랫폼 엔지니어 · SRE · ML 엔지니어와 동등한 깊이로 시스템 설계·장애 대응·비용 최적화를 논의**할 수 있습니다.
* **단행본 교재형 구성**: 상단 5개 영역 탭과 **대백과 용어사전**은 PDF로 출력 시 약 100페이지 분량의 체계적 교재로 구성되어 있습니다. 우측 상단 **`🖨️ 전체 교재 PDF`** 버튼으로 언제든 한 권의 PDF 교재로 저장할 수 있습니다.

---

## 2. 5대 학습 영역 커리큘럼 지도 (Master Curriculum Map)

```text
┌────────────────────────────────────────────────────────────────────────────┐
│            클라우드 네이티브 & 쿠버네티스 5대 심층 학습 커리큘럼            │
├────────────────────────────────────────────────────────────────────────────┤
│ 1. 클라우드 네이티브 아키텍처 (16%)  │ 12-Factor, 불변 인프라, Knative, CNCF 거버넌스 │
│ 2. 쿠버네티스 기본 원리 (46%)        │ Control Plane, etcd Raft, 6대 워크로드, Gateway API │
│ 3. 컨테이너 오케스트레이션 (22%)      │ Linux 커널 격리, OCI/CRI/CNI/CSI, Service Mesh, 보안 │
│ 4. 관측 가능성 & FinOps (8%)         │ Prometheus/PromQL, Loki, OpenTelemetry, OpenCost, SRE │
│ 5. 애플리케이션 전달 & GitOps (8%)    │ OpenGitOps, Argo CD/Flux, Helm/Kustomize, SLSA/Trivy │
└────────────────────────────────────────────────────────────────────────────┘
```

### 영역별 핵심 학습 목표
1. **영역 1 — 클라우드 네이티브 아키텍처**: Pets vs Cattle, 불변 인프라, 선언적 제어 루프, 12-Factor 12대 원칙과 K8s 매핑, 마이크로서비스 5대 패턴, Knative(2025 CNCF 졸업) 서버리스, 플랫폼 엔지니어링(IDP), CNCF 3단계 성숙도.
2. **영역 2 — 쿠버네티스 기본 원리 (최핵심)**: `kubectl apply` 8단계 내부 흐름, `kube-apiserver` 5단계 파이프라인, `etcd` MVCC & Raft 쿼럼, `kube-scheduler` Filtering/Scoring, API 객체 모델(GVK/Finalizers), Native Sidecar(K8s v1.33 GA), 6대 워크로드 풀 YAML, Gateway API, QoS/LimitRange/ResourceQuota.
3. **영역 3 — 컨테이너 오케스트레이션**: 리눅스 Namespaces 7종 & `cgroups v2` & OverlayFS, OCI 3대 사양, `containerd`/`CRI-O`/Kata/gVisor, CNI(`Cilium eBPF`/`Calico`/`Flannel`), CSI Controller/Node, Service Mesh(`Envoy`/`Istio Ambient`), Kyverno & Falco 런타임 보안.
4. **영역 4 — 관측 가능성 & FinOps**: Monitoring vs Observability, Prometheus Pull·4대 메트릭·PromQL, Fluent Bit & Grafana Loki, OpenTelemetry(2026 CNCF 졸업) Collector Tail Sampling, Jaeger, OpenCost FinOps, SRE Golden Signals & Error Budget.
5. **영역 5 — 애플리케이션 전달 & GitOps**: Push vs Pull GitOps 보안 비교, OpenGitOps 4대 원칙, Argo CD vs Flux, Helm v3 vs Kustomize, Progressive Delivery(Rolling/Blue-Green/Canary/Shadow, Argo Rollouts), SLSA · Harbor · Trivy · SBOM · Cosign 공급망 보안.

---

## 3. 권장 4주 심층 학습 로드맵

1. **1주차 (큰 그림 & 용어 체계화)**: **🔤 CNCF & KCNA 용어사전**의 아키텍처 삽화 6종(클릭 확대 🔍)과 핵심 용어 75+개를 먼저 훑으며 전체 생태계 지도를 머릿속에 그립니다.
2. **2주차 (쿠버네티스 코어 집중)**: 전체 비중의 절반에 가까운 **영역 1(클라우드 네이티브 아키텍처)** 과 **영역 2(쿠버네티스 기본 원리)** 를 YAML 실습 랩과 함께 정독합니다.
3. **3주차 (런타임 · 네트워크 · 관측성 · GitOps)**: **영역 3 · 4 · 5**를 통해 커널 격리부터 eBPF, Service Mesh, OpenTelemetry, FinOps, GitOps 공급망 보안까지 현대 프로덕션 아키텍처를 완성합니다.
4. **4주차 (실전 감각 점검)**: **💻 KCNA 실전 CBT (260문항 무중복 풀)** 를 학습 모드 ➔ 실전 모드 순으로 풀며 취약 개념을 교재로 되돌아가 보완합니다.

---

## 4. 🎓 이어서 도전하는 공식 자격증 안내 (CNCF KCNA Certification)

위 5대 영역의 심층 학습을 마치고 나면, 별도의 벼락치기 없이도 **CNCF & Linux Foundation 공인 KCNA 자격증** 취득으로 학습 성과를 공식 인증받을 수 있습니다.

| 구분 | KCNA (Associate) | CKA (Administrator — 심화 실기) |
| :--- | :--- | :--- |
| **시험 성격** | **객관식 필기 (60문항, 4지선다)** | **100% 핸즈온 실기 (Live 터미널, 15~17문항)** |
| **시험 시간 / 합격 기준** | **90분 / 75% 이상 (45문항+)** | **120분 / 66% 이상** |
| **응시 환경 / 유효 기간** | 온라인 원격 감독(PSI) / **2년 (CKA/CKAD 취득 시 자동 갱신 — CARE 프로그램)** | 온라인 원격 감독(PSI) / **2년** |
| **공식 접수 & 커리큘럼** | [CNCF KCNA 공식 페이지 ↗](https://www.cncf.io/certification/kcna/) · [CNCF Curriculum GitHub ↗](https://github.com/cncf/curriculum) | [CNCF CKA 공식 페이지 ↗](https://www.cncf.io/certification/cka/) · [Kubernetes 공식 문서 ↗](https://kubernetes.io/docs/) |
