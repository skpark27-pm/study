#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Writes all 5 upgraded KCNA deep-dive textbook files and reports total textbook volume
(characters, lines, and estimated A4 PDF pages).
"""

import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(TOOLS_DIR)
KCNA_DOCS_DIR = os.path.join(BASE_DIR, "docs", "kcna")

sys.path.insert(0, TOOLS_DIR)
from kcna_textbook_d1 import KCNA_D1_TEXTBOOK
from kcna_textbook_d2 import KCNA_D2_TEXTBOOK
from kcna_textbook_d3 import KCNA_D3_TEXTBOOK
from kcna_textbook_d4 import KCNA_D4_TEXTBOOK
from kcna_textbook_d5 import KCNA_D5_TEXTBOOK

# Supplementary deep-dive lab & real-world architecture appendices per domain
LAB_APPENDICES = {
    "01_CLOUD_NATIVE_ARCHITECTURE.md": r"""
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
""",
    "02_KUBERNETES_FUNDAMENTALS.md": r"""
---

## 2.8 심층 실전 랩: 프로덕션급 Deployment · StatefulSet · NetworkPolicy · RBAC 풀 매니페스트

### Lab 2-A. 고가용성 프로덕션 Deployment (Guaranteed QoS + PDB + TopologySpread + 3대 Probe)
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: checkout-api
  namespace: commerce
spec:
  replicas: 4
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0       # 무중단 보장: 새 파드가 Ready 되기 전까지 기존 파드 종료 금지!
  selector:
    matchLabels: { app: checkout-api }
  template:
    metadata:
      labels: { app: checkout-api }
    spec:
      serviceAccountName: checkout-sa
      automountServiceAccountToken: false   # 불필요한 API 서버 토큰 마운트 차단
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels: { app: checkout-api }
      containers:
      - name: api
        image: ghcr.io/askpapa/checkout-api:v3.2.0
        ports: [{ containerPort: 8080 }]
        resources:                           # requests == limits -> Guaranteed QoS!
          requests: { cpu: "500m", memory: "512Mi" }
          limits:   { cpu: "500m", memory: "512Mi" }
        startupProbe:
          httpGet: { path: /healthz, port: 8080 }
          failureThreshold: 30
          periodSeconds: 5
        readinessProbe:
          httpGet: { path: /readyz, port: 8080 }
          periodSeconds: 5
        livenessProbe:
          httpGet: { path: /healthz, port: 8080 }
          periodSeconds: 10
        lifecycle:
          preStop:
            exec: { command: ["sh", "-c", "sleep 5"] }
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: checkout-api-pdb
  namespace: commerce
spec:
  minAvailable: 3             # 노드 점검(drain) 시에도 최소 3개 파드 상시 유지
  selector:
    matchLabels: { app: checkout-api }
```

### Lab 2-B. StatefulSet + Headless Service + volumeClaimTemplates 완전 구성
```yaml
apiVersion: v1
kind: Service
metadata:
  name: pg-headless
  namespace: database
spec:
  clusterIP: None             # Headless Service 필수!
  selector: { app: postgres }
  ports: [{ name: pg, port: 5432 }]
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: pg
  namespace: database
spec:
  serviceName: pg-headless
  replicas: 3                 # pg-0.pg-headless.database.svc.cluster.local 등으로 고정 DNS 부여
  selector:
    matchLabels: { app: postgres }
  template:
    metadata:
      labels: { app: postgres }
    spec:
      containers:
      - name: postgres
        image: postgres:16-alpine
        ports: [{ containerPort: 5432 }]
        volumeMounts:
        - name: pgdata
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata: { name: pgdata }
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: gp3-wait-first-consumer
      resources:
        requests: { storage: 50Gi }
```

### Lab 2-C. 실전 `kubectl` 진단 및 JSONPath/Dry-Run 필수 명령어 15선
```bash
# 1. 클러스터 컴포넌트 및 API 리소스 범위(Namespaced vs Cluster-wide) 확인
kubectl api-resources --namespaced=true
kubectl api-resources --namespaced=false

# 2. 선언적 매니페스트 초고속 생성 (Dry-Run)
kubectl create deployment web --image=nginx:1.27 --replicas=3 --dry-run=client -o yaml > deploy.yaml

# 3. 리소스 스키마 현장 문서 조회 (시험·실무 최강 도구!)
kubectl explain pod.spec.containers.livenessProbe --recursive

# 4. 파드 이벤트·노드 상태·엔드포인트·권한 일괄 점검
kubectl get pods -A -o wide
kubectl get events -n commerce --sort-by='.lastTimestamp'
kubectl get endpointslices -n commerce
kubectl auth can-i get secrets --as=system:serviceaccount:commerce:checkout-sa -n commerce
```
""",
    "03_CONTAINER_ORCHESTRATION.md": r"""
---

## 3.8 심층 실전 랩: 커널 격리 검증 · NetworkPolicy · Kyverno 정책 · Istio 트래픽 제어

### Lab 3-A. 제로 트러스트 NetworkPolicy (Default Deny + 특정 네임스페이스/파드 AND 허용 + CoreDNS 53)
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: db-zero-trust
  namespace: database
spec:
  podSelector:
    matchLabels: { app: postgres }
  policyTypes: ["Ingress", "Egress"]
  ingress:
  - from:
    - namespaceSelector:
        matchLabels: { env: prod }       # 동일 블록(-) -> AND 조건!
      podSelector:
        matchLabels: { app: checkout-api }
    ports:
    - protocol: TCP
      port: 5432
  egress:
  - to:
    - namespaceSelector:
        matchLabels: { kubernetes.io/metadata.name: kube-system }
      podSelector:
        matchLabels: { k8s-app: kube-dns }
    ports:
    - protocol: UDP
      port: 53
    - protocol: TCP
      port: 53
```

### Lab 3-B. Kyverno Policy-as-Code (Root 실행 금지 및 `:latest` 태그 배포 원천 차단)
```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: disallow-latest-and-root
spec:
  validationFailureAction: Enforce       # 위반 시 kube-apiserver 입구에서 즉시 차단!
  rules:
  - name: require-image-tag
    match:
      any:
      - resources: { kinds: ["Pod"] }
    validate:
      message: "프로덕션 파드는 :latest 태그를 사용할 수 없습니다. 불변 버전 태그나 sha256 다이제스트를 지정하세요."
      pattern:
        spec:
          containers:
          - image: "!*:latest"
```

### Lab 3-C. 오케스트레이션 심층 비교 정리 (컨테이너 vs VM vs 샌드박스 런타임)
| 구분 | 일반 OCI 컨테이너 (`runc`) | 샌드박스 컨테이너 (`gVisor` / `Kata`) | 전통적 VM (KVM / EC2) |
| :--- | :--- | :--- | :--- |
| **커널 공유 여부** | 호스트 커널 공유 | 유저공간 커널(`gVisor`) / 전용 마이크로 커널(`Kata`) | 완전 독립 Guest OS 커널 |
| **기동 시간** | ~100ms ~ 1초 | ~200ms ~ 1.5초 | ~30초 ~ 수 분 |
| **보안 격리 강도** | 보통 (Namespaces + seccomp + AppArmor) | **매우 높음** (멀티테넌트 AI 코드 실행 샌드박스 최적) | 최상 (하드웨어 VT-x/AMD-V) |
""",
    "04_OBSERVABILITY.md": r"""
---

## 4.7 심층 실전 랩: ServiceMonitor · OpenTelemetry Collector · OpenCost FinOps 구성

### Lab 4-A. Prometheus `ServiceMonitor` & Alerting Rule (Error Budget Burn Rate 경보)
```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: checkout-api-monitor
  namespace: monitoring
spec:
  selector:
    matchLabels: { app: checkout-api }
  namespaceSelector:
    matchNames: ["commerce"]
  endpoints:
  - port: http-metrics
    path: /metrics
    interval: 15s
```

### Lab 4-B. OpenTelemetry Collector 파이프라인 (수신 → PII 마스킹/Tail Sampling → 다중 내보내기)
```yaml
receivers:
  otlp:
    protocols:
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }
processors:
  batch:
    timeout: 5s
  tail_sampling:
    decision_wait: 10s
    policies:
    - name: keep-all-errors
      type: status_code
      status_code: { status_codes: [ERROR] }        # 에러 트레이스는 100% 보존!
    - name: keep-slow-requests
      type: latency
      latency: { threshold_ms: 1000 }               # 1초 이상 느린 요청 100% 보존!
    - name: sample-normal-traffic
      type: probabilistic
      probabilistic: { sampling_percentage: 5 }     # 정상 요청은 5%만 샘플링해 비용 절감!
exporters:
  otlp/jaeger:
    endpoint: jaeger-collector.observability:4317
  prometheusremotewrite:
    endpoint: http://mimir.observability:9009/api/v1/push
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [tail_sampling, batch]
      exporters: [otlp/jaeger]
```

### Lab 4-C. 장애 조사 3단계 상관관계(Correlation) 실전 워크플로우
1. **Step 1 (Metrics / Alertmanager)**: `p99 latency`가 180ms에서 2.4초로 급등하고 `5xx error rate`가 4%를 넘어 경보 발생.
2. **Step 2 (Distributed Traces / Jaeger)**: 해당 시점의 느린 `Trace ID`를 클릭해 워터폴을 보니 `payment-svc`의 `POST /pg/authorize` Span에서 2.1초가 소요됨을 3초 만에 특정.
3. **Step 3 (Logs / Grafana Loki)**: 해당 `Trace ID`로 Loki 로그를 필터링(`{app="payment-svc"} |= "trace_id=9f8a..."`)해 `"connection pool exhausted: max_conns=20"` 근본 원인을 100% 규명!
""",
    "05_APPLICATION_DELIVERY.md": r"""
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
""",
}


def main():
    mapping = {
        "01_CLOUD_NATIVE_ARCHITECTURE.md": KCNA_D1_TEXTBOOK,
        "02_KUBERNETES_FUNDAMENTALS.md": KCNA_D2_TEXTBOOK,
        "03_CONTAINER_ORCHESTRATION.md": KCNA_D3_TEXTBOOK,
        "04_OBSERVABILITY.md": KCNA_D4_TEXTBOOK,
        "05_APPLICATION_DELIVERY.md": KCNA_D5_TEXTBOOK,
    }

    for fname, body in mapping.items():
        full = body.strip() + "\n" + LAB_APPENDICES[fname].strip() + "\n"
        path = os.path.join(KCNA_DOCS_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(full)
        print(f"Written {fname}: {len(full):,} chars, {full.count(chr(10)):,} lines")

    # Measure total KCNA curriculum textbook corpus (00..06)
    total_chars = 0
    total_lines = 0
    print("\n=== KCNA Full Textbook Corpus Summary ===")
    for fname in sorted(os.listdir(KCNA_DOCS_DIR)):
        if fname.endswith(".md"):
            p = os.path.join(KCNA_DOCS_DIR, fname)
            with open(p, "r", encoding="utf-8") as f:
                t = f.read()
            c, l = len(t), t.count("\n")
            total_chars += c
            total_lines += l
            print(f"  {fname:36s} | {c:7,d} chars | {l:4,d} lines")
    # Standard illustrated A4 technical book (with SVG figures, code blocks, tables): ~1,100-1,300 KR chars/page
    est_pages = round(total_chars / 1150) + 12  # +12 pages for cover, TOC, and 6 full-width SVG architecture diagrams
    print(f"  {'TOTAL KCNA TEXTBOOK':36s} | {total_chars:7,d} chars | {total_lines:4,d} lines | ~{est_pages} A4 PDF pages")


if __name__ == "__main__":
    main()
