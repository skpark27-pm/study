#!/usr/bin/env python3
"""
Upgrade /kcna dual-track CBT pool to:
  - CKA:  2,000 unique high-difficulty bilingual questions (domain1..5: 400 x 5)
  - KCNA: 2,000 unique high-difficulty bilingual questions (kcna_domain1..5: 320/920/440/160/160)
Zero silly distractors, zero duplicate stems across all 4,000 questions, < 20 MB bundle.
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psychometric_cbt_engine import validate_no_silly_text

REPO = "/Users/sungkyu/Study/study"

K8S_ENVS = [
    ("multi-tenant fintech EKS/GKE cluster", "멀티테넌트 핀테크 프로덕션 클러스터", "strict RBAC & zero-downtime SLA", "엄격한 RBAC 및 무중단 SLA"),
    ("high-throughput e-commerce K8s platform", "대규모 이커머스 쿠버네티스 플랫폼", "10x flash-sale autoscaling", "프로모션 10배 트래픽 자동 확장"),
    ("regulated healthcare on-prem kubeadm cluster", "규제 산업 온프레미스 kubeadm 클러스터", "air-gapped security & auditability", "폐쇄망 보안 및 감사 추적성"),
    ("global SaaS microservices mesh", "글로벌 SaaS 마이크로서비스 메시", "mTLS & progressive canary delivery", "mTLS 및 점진적 카나리 배포"),
    ("GPU-accelerated AI inference cluster", "GPU 가속 AI 추론 클러스터", "bin-packing & node affinity scheduling", "GPU 빈패킹 및 노드 어피니티 스케줄링"),
    ("edge IoT & streaming K8s fleet", "엣지 IoT·스트리밍 쿠버네티스 플릿", "stateful persistence & network isolation", "상태 저장 영속성 및 네트워크 격리"),
    ("enterprise GitOps multi-cluster platform", "엔터프라이즈 GitOps 멀티 클러스터", "declarative drift reconciliation", "선언적 드리프트 자동 복구"),
    ("hybrid cloud-native developer platform", "하이브리드 클라우드 네이티브 플랫폼", "SLO observability & FinOps efficiency", "SLO 관측 가능성 및 비용 효율성"),
]

K8S_ARCHETYPES = [
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] An engineer needs '{it['best_en']}' while guaranteeing '{it['cons_en']}' ({re_}). Which Kubernetes/CNCF mechanism is optimal?",
        f"[{ek}] 엔지니어가 {rk} 환경에서 '{it['best_kr']}' 요구를 충족하면서 '{it['cons_kr']}' 조건을 보장해야 합니다. 가장 적합한 메커니즘은?",
        f"'{it['name']}'은(는) {it['best_kr']}에 최적화되어 있으며, {it['diff_kr']} (핵심 조건: {it['cons_kr']}).",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] A teammate suggested '{ps[0]['name']}', but review flagged its limitation: '{ps[0]['lim_en']}'. Which option accurately solves '{it['best_en']}'?",
        f"[{ek}] 팀원이 '{ps[0]['name']}' 적용을 제안했으나 '{ps[0]['lim_kr']}' 한계가 지적되었습니다. '{it['best_kr']}' 요건을 정확히 해결하는 대안은?",
        f"'{ps[0]['name']}'은(는) {ps[0]['lim_kr']} 한계가 있습니다. 반면 '{it['name']}'은(는) {it['diff_kr']}",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] During a production incident ({re_}), a configuration using '{ps[1]['name']}' failed due to '{ps[1]['lim_en']}'. What is the right architectural remediation for '{it['best_en']}'?",
        f"[{ek}] 프로덕션 장애 분석({rk})에서 '{ps[1]['name']}' 구성이 '{ps[1]['lim_kr']}' 원인으로 실패했습니다. '{it['best_kr']}'을(를) 달성하기 위한 근본적 해결책은?",
        f"'{ps[1]['name']}'의 제약({ps[1]['lim_kr']})을 해소하고 '{it['best_kr']}'을(를) 보장하려면 '{it['name']}'을(를) 사용해야 합니다. {it['diff_kr']}",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] Comparing '{ps[0]['name']}' vs '{it['name']}' in an architecture review: when the primary requirement is '{it['best_en']}' with '{it['cons_en']}', which must be selected?",
        f"[{ek}] 아키텍처 리뷰에서 '{ps[0]['name']}'과(와) '{it['name']}'을 비교 중입니다. 최우선 요건이 '{it['best_kr']}'이고 '{it['cons_kr']}'이(가) 필수라면 무엇을 선택해야 합니까?",
        f"최우선 목표가 '{it['best_kr']}'이라면 '{it['name']}'이(가) 정답입니다. ({ps[0]['name']}은(는) {ps[0]['lim_kr']})",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] To remediate recurring SLA violations caused by '{ps[2]['lim_en']}' under '{ps[2]['name']}', which native resource or pattern achieves '{it['best_en']}'?",
        f"[{ek}] '{ps[2]['name']}' 환경에서 '{ps[2]['lim_kr']}' 문제로 SLA 위반이 반복되고 있습니다. '{it['best_kr']}' 목표를 달성하기 위한 정석 구성은?",
        f"'{ps[2]['name']}'의 구조적 한계({ps[2]['lim_kr']})를 피하고 '{it['best_kr']}'을(를) 달성하는 정석은 '{it['name']}'입니다. {it['diff_kr']}",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] During a security & reliability audit ({re_}), reviewers require verifiable enforcement of '{it['best_en']}' and '{it['cons_en']}'. Which control satisfies this?",
        f"[{ek}] 보안·신뢰성 감사({rk})에서 '{it['best_kr']}' 및 '{it['cons_kr']}'의 기술적 강제가 요구됩니다. 유사 옵션 중 가장 정확한 해법은?",
        f"감사 및 실무 기준에서 '{it['name']}'은(는) {it['best_kr']} 및 {it['cons_kr']}을(를) 가장 신뢰성 있게 보장합니다. {it['diff_kr']}",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] While scaling workloads 5x ({re_}), engineers hit '{ps[1]['lim_en']}' with '{ps[1]['name']}'. Which Kubernetes/CNCF solution delivers '{it['best_en']}'?",
        f"[{ek}] 워크로드를 5배 확장하는 과정({rk})에서 '{ps[1]['name']}'의 '{ps[1]['lim_kr']}' 병목에 부딪혔습니다. '{it['best_kr']}'을(를) 해결하는 최적 기술은?",
        f"확장 환경에서 '{ps[1]['name']}'의 병목({ps[1]['lim_kr']})을 해소하는 해법은 '{it['name']}'입니다. {it['diff_kr']}",
    ),
    lambda ee, ek, re_, rk, it, ps: (
        f"[{ee}] Which statement accurately identifies the best tool for '{it['best_en']}' under '{it['cons_en']}' without suffering from '{ps[2]['lim_en']}'?",
        f"[{ek}] '{ps[2]['lim_kr']}' 문제를 피하면서 '{it['best_kr']}' 및 '{it['cons_kr']}' 요건을 동시에 충족하는 가장 정확한 선택은?",
        f"'{it['name']}'은(는) '{ps[2]['name']}'의 단점({ps[2]['lim_kr']}) 없이 {it['best_kr']}을(를) 달성합니다. {it['diff_kr']}",
    ),
]

# ==============================================================================
# CKA DOMAINS (5 x 400 = 2,000)
# ==============================================================================
CKA_DOMAINS = [
    ("domain1", "Domain 1", "클러스터 아키텍처, 설치 및 구성 (Cluster Architecture, Installation & Configuration)", 400, [
        ("RBAC 및 클러스터 제어 플레인 보안", [
            {
                "name": "Role + RoleBinding (Namespace-scoped RBAC)",
                "opt_en": "Create a namespaced Role with minimal verbs and bind it to the ServiceAccount via RoleBinding",
                "opt_kr": "최소 권한 verbs를 정의한 네임스페이스 단위 Role을 생성하고 RoleBinding으로 ServiceAccount에 연결한다",
                "best_en": "strictly confining Pod/Secret read permissions to a single target namespace",
                "best_kr": "Pod·Secret 조회 권한을 단일 대상 네임스페이스 내부로만 엄격히 격리",
                "cons_en": "least-privilege isolation without granting cluster-wide Node or PV access",
                "cons_kr": "클러스터 전역(Node·PV) 접근 없는 최소 권한 격리",
                "lim_en": "cannot grant permissions on cluster-scoped resources like Nodes or PersistentVolumes",
                "lim_kr": "Node나 PersistentVolume 같은 클러스터 범위 리소스에는 권한을 부여할 수 없음",
                "diff_kr": "ClusterRoleBinding과 달리 단일 네임스페이스 경계를 넘지 않아 멀티테넌트 최소 권한 원칙에 완벽히 부합합니다.",
            },
            {
                "name": "ClusterRole + RoleBinding (Reusable Namespaced Binding)",
                "opt_en": "Define a shared ClusterRole template and bind it per namespace using a RoleBinding",
                "opt_kr": "공통 권한 템플릿을 ClusterRole로 정의한 뒤 각 네임스페이스에서 RoleBinding으로 바인딩한다",
                "best_en": "reusing one standard permission definition across 50 namespaces while keeping access confined to each bound namespace",
                "best_kr": "50개 네임스페이스에 동일 권한 정책을 재사용하면서도 실제 권한은 바인딩된 네임스페이스 내부로만 제한",
                "cons_en": "avoiding duplicated Role YAML definitions across namespaces",
                "cons_kr": "네임스페이스마다 동일한 Role YAML을 중복 관리하는 운영 부담 제거",
                "lim_en": "binding the same ClusterRole via ClusterRoleBinding instead of RoleBinding accidentally grants cluster-wide access",
                "lim_kr": "RoleBinding 대신 ClusterRoleBinding을 쓰면 의도치 않게 모든 네임스페이스 전역 권한이 열림",
                "diff_kr": "RoleBinding이 ClusterRole을 참조하면 권한 범위가 해당 네임스페이스로 자동 축소되어 재사용성과 보안을 동시에 달성합니다.",
            },
            {
                "name": "etcdctl snapshot save/restore (API v3 + mTLS)",
                "opt_en": "Run ETCDCTL_API=3 etcdctl snapshot save with --cacert/--cert/--key and restore to a new --data-dir before updating etcd static Pod manifest",
                "opt_kr": "ETCDCTL_API=3 etcdctl snapshot save(--cacert/--cert/--key 포함)로 백업하고, 새 --data-dir로 복원 후 etcd Static Pod 매니페스트를 갱신한다",
                "best_en": "point-in-time disaster recovery of Kubernetes cluster state stored in etcd",
                "best_kr": "etcd에 저장된 쿠버네티스 클러스터 전체 상태의 특정 시점 재해 복구(DR)",
                "cons_en": "preserving TLS authentication and pointing hostPath/data-dir cleanly to the restored directory",
                "cons_kr": "mTLS 인증 준수 및 복원된 신규 데이터 디렉터리로 etcd Static Pod 안전 전환",
                "lim_en": "etcd backup captures Kubernetes API objects only, not application data inside PersistentVolumes",
                "lim_kr": "쿠버네티스 API 오브젝트 상태만 복원하며 PersistentVolume 내부 애플리케이션 데이터는 별도 백업이 필요함",
                "diff_kr": "kubectl get all -o yaml 덤프와 달리 클러스터의 전체 Secret·RBAC·CRD·상태 버전을 원자적으로 복원합니다.",
            },
            {
                "name": "kubeadm upgrade (Control Plane First -> Drain -> Worker)",
                "opt_en": "Upgrade kubeadm first, run kubeadm upgrade apply on the first control plane, upgrade kubelet/kubectl, then drain and upgrade workers one minor version at a time",
                "opt_kr": "kubeadm 먼저 업그레이드 후 컨트롤 플레인에서 kubeadm upgrade apply 실행, kubelet/kubectl 갱신 뒤 워커 노드를 drain하여 1개 마이너 버전씩 순차 업그레이드한다",
                "best_en": "zero-downtime minor version upgrade respecting Kubernetes version skew policy",
                "best_kr": "쿠버네티스 버전 스큐(Version Skew) 정책을 준수하는 무중단 마이너 버전 업그레이드",
                "cons_en": "preventing skipping minor versions (e.g., 1.30 -> 1.32 directly is unsupported)",
                "cons_kr": "마이너 버전 건너뛰기 방지 및 워크로드 안전 축출(drain)",
                "lim_en": "upgrading kubelet before kube-apiserver violates the version skew policy (kubelet must not be newer than apiserver)",
                "lim_kr": "kubelet을 kube-apiserver보다 먼저 업그레이드하면 버전 스큐 정책 위반으로 장애가 발생함",
                "diff_kr": "워커 노드를 무작정 재부팅하거나 버전을 건너뛰는 방식과 달리 컨트롤 플레인 우선·순차 드레인 절차를 보장합니다.",
            },
            {
                "name": "Admission Controllers (ValidatingAdmissionPolicy / OPA Gatekeeper)",
                "opt_en": "Enforce CEL-based ValidatingAdmissionPolicy or OPA Gatekeeper webhooks to reject non-compliant Pod specs before persistence in etcd",
                "opt_kr": "CEL 기반 ValidatingAdmissionPolicy 또는 OPA Gatekeeper로 보안 기준 미달 Pod 스펙이 etcd에 저장되기 전 API 요청을 사전 거부한다",
                "best_en": "preventing privileged containers, latest image tags, or missing resource limits at API admission time",
                "best_kr": "API 수락(Admission) 단계에서 privileged 컨테이너·latest 태그·리소스 제한 누락을 원천 차단",
                "cons_en": "native Kubernetes CEL performance without external webhook network latency",
                "cons_kr": "외부 웹훅 네트워크 지연 없이 쿠버네티스 네이티브 CEL로 고속 정책 검증",
                "lim_en": "admission controllers validate object specs during API creation/update, not runtime RBAC identity authentication",
                "lim_kr": "API 생성·수정 시 스펙 정책을 검증하며 사용자 인증(AuthN)이나 RBAC 인가 자체를 대체하지 않음",
                "diff_kr": "RBAC은 '누가 Pod를 만들 수 있는가'만 통제하지만, Admission Policy는 '어떤 스펙의 Pod만 허용하는가'를 강제합니다.",
            },
        ]),
    ]),
    ("domain2", "Domain 2", "워크로드 및 스케줄링 (Workloads & Scheduling)", 400, [
        ("고급 스케줄링, 오토스케일링 및 무중단 롤아웃", [
            {
                "name": "Taints & Tolerations + NodeAffinity (Dedicated Node Isolation)",
                "opt_en": "Combine Node Taints (NoSchedule) with Pod Tolerations AND requiredDuringSchedulingIgnoredDuringExecution NodeAffinity",
                "opt_kr": "노드 Taint(NoSchedule) + Pod Toleration에 더해 requiredDuringScheduling NodeAffinity를 함께 구성한다",
                "best_en": "guaranteeing GPU nodes run ONLY AI Pods AND AI Pods run ONLY on GPU nodes",
                "best_kr": "GPU 노드에 일반 Pod 진입을 차단하는 동시에 AI Pod가 반드시 GPU 노드에만 배치되도록 양방향 보장",
                "cons_en": "preventing AI Pods from drifting onto regular CPU nodes when GPU nodes are busy",
                "cons_kr": "Toleration 단독 사용 시 AI Pod가 일반 노드에 스케줄링되는 허점 원천 차단",
                "lim_en": "Taints & Tolerations alone repel other Pods but do NOT attract tolerated Pods exclusively to the tainted node",
                "lim_kr": "Taint/Toleration만으로는 다른 Pod를 밀어낼 뿐 해당 Pod가 반드시 Taint 노드로 가도록 강제하지 못함",
                "diff_kr": "NodeSelector나 Taint 단독 구성의 절반짜리 격리 한계를 Taint(배척)+NodeAffinity(유인) 조합으로 완벽히 해결합니다.",
            },
            {
                "name": "PodDisruptionBudget (PDB) + topologySpreadConstraints",
                "opt_en": "Configure PodDisruptionBudget (minAvailable/maxUnavailable) alongside topologySpreadConstraints across topology.kubernetes.io/zone",
                "opt_kr": "PodDisruptionBudget(PDB)과 zone 단위 topologySpreadConstraints를 함께 설정해 노드 드레인·AZ 장애 시 최소 가용 복제본을 보장한다",
                "best_en": "maintaining service quorum during voluntary node drains (upgrades) and involuntary AZ failures",
                "best_kr": "클러스터 업그레이드(자발적 중단)와 AZ 장애(비자발적 중단) 모두에서 최소 가용 Pod 수와 균등 분산 유지",
                "cons_en": "preventing kubectl drain from evicting all replicas simultaneously",
                "cons_kr": "kubectl drain 시 모든 복제본이 동시에 축출되어 서비스가 중단되는 사고 방지",
                "lim_en": "PDB protects only against voluntary disruptions (drain/eviction), not sudden hardware crashes or node power loss",
                "lim_kr": "PDB는 자발적 중단(drain)만 방어하므로 하드웨어 급사나 AZ 장애는 topologySpreadConstraints로 분산해야 함",
                "diff_kr": "단순 replicas 증가만으로는 한 노드에 몰리거나 드레인 시 동시 종료될 수 있어 PDB+TopologySpread 조합이 필수입니다.",
            },
            {
                "name": "Deployment RollingUpdate (maxUnavailable / maxSurge) + ReadinessProbe",
                "opt_en": "Configure Deployment RollingUpdate with ReadinessProbe and maxUnavailable=0 to shift traffic only after new Pods are ready",
                "opt_kr": "Deployment RollingUpdate에 ReadinessProbe와 maxUnavailable=0을 설정해 신규 Pod가 트래픽 수신 준비를 마친 뒤에만 구버전을 종료한다",
                "best_en": "zero-downtime stateless application rollout with instant `kubectl rollout undo` rollback capability",
                "best_kr": "트래픽 드롭 없는 무중단 롤링 배포 및 장애 시 `kubectl rollout undo` 즉각 롤백",
                "cons_en": "ensuring Service Endpoints only include warmed-up healthy Pods",
                "cons_kr": "애플리케이션 초기화 완료 전 트래픽 유입(502/503) 차단",
                "lim_en": "LivenessProbe restarts unhealthy containers rather than removing slow-starting Pods from Service Endpoints",
                "lim_kr": "LivenessProbe는 컨테이너를 재시작시킬 뿐 준비 전 트래픽 유입 차단은 ReadinessProbe(및 StartupProbe)의 역할임",
                "diff_kr": "Recreate 전략(중단 발생)이나 ReadinessProbe 누락 롤아웃 대비 무중단 배포 안정성이 압도적입니다.",
            },
            {
                "name": "StatefulSet + Headless Service + volumeClaimTemplates",
                "opt_en": "Deploy clustered databases using StatefulSet with a Headless Service (clusterIP: None) and volumeClaimTemplates",
                "opt_kr": "Headless Service(clusterIP: None)와 volumeClaimTemplates를 결합한 StatefulSet으로 상태 저장 분산 DB를 배포한다",
                "best_en": "stable ordinal network identities (pod-0, pod-1), ordered startup/scaling, and dedicated persistent storage per replica",
                "best_kr": "고정 네트워크 식별자(pod-0/1), 순차 기동·확장 및 복제본별 독립 영구 볼륨(PVC) 매핑",
                "cons_en": "retaining per-replica data identity across Pod rescheduling",
                "cons_kr": "Pod 재스케줄링 후에도 기존 동일 PVC와 DNS 이름 재연결 보장",
                "lim_en": "Deployment shares a single PVC template across replicas and assigns random Pod hashes unsuitable for quorum databases",
                "lim_kr": "Deployment는 랜덤 Pod 이름과 단일 PVC 공유 구조라 분산 합의 DB(Raft/Primary-Replica)에 부적합함",
                "diff_kr": "DaemonSet(노드당 1개)이나 Deployment(무상태)가 제공하지 못하는 안정적 순서·DNS·개별 스토리지를 보장합니다.",
            },
            {
                "name": "HPA (HorizontalPodAutoscaler) + Guaranteed/Burstable QoS",
                "opt_en": "Define accurate CPU/memory requests on all containers and attach an HPA v2 scaling on CPU/custom metrics with stabilizationWindowSeconds",
                "opt_kr": "모든 컨테이너에 정확한 requests를 선언하고 stabilizationWindowSeconds를 포함한 HPA v2로 CPU·커스텀 메트릭 기반 수평 자동 확장을 구성한다",
                "best_en": "preventing thrashing (flapping) during bursty traffic while scaling replicas smoothly",
                "best_kr": "트래픽 급변 시 스케일링 진동(Thrashing)을 억제하면서 안정적으로 Pod 수평 확장",
                "cons_en": "preventing OOMKilled evictions via proper requests/limits QoS classification",
                "cons_kr": "requests 미선언으로 인한 HPA 계산 실패(<unknown>) 및 노드 메모리 압박 시 우선 축출 방지",
                "lim_en": "HPA cannot compute CPU utilization percentage if container `resources.requests.cpu` is omitted",
                "lim_kr": "컨테이너에 `resources.requests`가 누락되면 HPA가 사용률을 계산하지 못해 `<unknown>` 상태로 멈춤",
                "diff_kr": "수동 `kubectl scale`이나 VPA(파드 재시작 유발) 대비 무중단 트래픽 탄력성에 최적화되어 있습니다.",
            },
        ]),
    ]),
    ("domain3", "Domain 3", "서비스 및 네트워킹 (Services & Networking)", 400, [
        ("Kubernetes 네트워킹, Gateway API 및 NetworkPolicy", [
            {
                "name": "Gateway API (GatewayClass / Gateway / HTTPRoute)",
                "opt_en": "Adopt Kubernetes Gateway API (Gateway + HTTPRoute) for role-oriented L7 traffic splitting, header matching, and cross-namespace routing",
                "opt_kr": "쿠버네티스 표준 Gateway API(GatewayClass·Gateway·HTTPRoute)로 역할 분리형 L7 가중치 카나리 라우팅과 헤더 매칭을 구성한다",
                "best_en": "standardized portable L7 routing, weighted canary splits, and RBAC separation between cluster operators and app teams",
                "best_kr": "벤더 종속 Annotation 없이 표준화된 가중치 카나리 분할 및 인프라팀(Gateway)-개발팀(HTTPRoute) 역할 분리",
                "cons_en": "avoiding fragile vendor-specific Ingress annotations and supporting TCP/gRPC natively",
                "cons_kr": "Ingress 컨트롤러별 비표준 Annotation 남발 제거 및 gRPC/TCP 확장 지원",
                "lim_en": "legacy Ingress API lacks native weighted traffic splitting and forces vendor-specific annotations",
                "lim_kr": "기존 Ingress API는 네이티브 가중치 분할·헤더 변조 기능이 없어 컨트롤러별 비표준 Annotation에 의존해야 함",
                "diff_kr": "Ingress의 구조적 한계를 극복한 차세대 CNCF 공식 L4/L7 라우팅 표준입니다.",
            },
            {
                "name": "NetworkPolicy (Default-Deny + Namespace/PodSelector Whitelist)",
                "opt_en": "Apply a default-deny-all Ingress/Egress NetworkPolicy in the namespace and explicitly whitelist allowed podSelector/namespaceSelector and DNS UDP/53",
                "opt_kr": "네임스페이스에 Default-Deny Ingress/Egress NetworkPolicy를 적용하고 허용 대상 podSelector·namespaceSelector 및 DNS(UDP 53) Egress만 명시 개방한다",
                "best_en": "zero-trust L3/L4 East-West micro-segmentation between frontend, backend, and database Pods",
                "best_kr": "프론트엔드·백엔드·DB Pod 간 제로 트러스트 L3/L4 내부 망분리(마이크로세그멘테이션)",
                "cons_en": "ensuring CoreDNS resolution continues working when Egress default-deny is enabled",
                "cons_kr": "Egress 차단 시 kube-dns(UDP/TCP 53) 누락으로 인한 서비스 장애 방지",
                "lim_en": "NetworkPolicy has zero effect unless the cluster CNI plugin (Calico, Cilium, etc.) actually enforces it (Flannel does not)",
                "lim_kr": "Flannel처럼 NetworkPolicy를 지원하지 않는 CNI에서는 정책을 배포해도 트래픽이 전혀 차단되지 않음",
                "diff_kr": "클러스터 기본값(모든 Pod 간 전체 허용)의 측면 이동(Lateral Movement) 위험을 네이티브 정책으로 봉쇄합니다.",
            },
            {
                "name": "CoreDNS & ClusterIP / Headless Service Discovery",
                "opt_en": "Resolve internal microservices via CoreDNS FQDN `<svc>.<ns>.svc.cluster.local` backed by ClusterIP/EndpointSlice",
                "opt_kr": "CoreDNS FQDN(`<svc>.<ns>.svc.cluster.local`)과 ClusterIP·EndpointSlice를 통해 크로스 네임스페이스 내부 서비스를 안정적으로 호출한다",
                "best_en": "stable internal service discovery decoupled from ephemeral Pod IP addresses",
                "best_kr": "수시로 변경되는 Pod IP에 의존하지 않는 안정적 내부 서비스 디스커버리 및 L4 로드밸런싱",
                "cons_en": "preventing cross-namespace DNS lookup failures caused by short-name search path limits",
                "cons_kr": "타 네임스페이스 서비스 호출 시 `<svc>.<ns>` 명시로 DNS 해석 실패 방지",
                "lim_en": "NodePort exposes high ports (30000-32767) on every node IP and is not meant for internal-only microservice communication",
                "lim_kr": "NodePort는 모든 노드의 30000-32767 포트를 노출하므로 내부 전용 통신에는 ClusterIP가 정석임",
                "diff_kr": "Pod IP 직접 하드코딩이나 불필요한 LoadBalancer 생성 대비 보안성과 탄력성이 뛰어납니다.",
            },
            {
                "name": "Service `externalTrafficPolicy: Local` vs `Cluster`",
                "opt_en": "Set `externalTrafficPolicy: Local` on the LoadBalancer/NodePort Service to preserve client source IP and eliminate extra cross-node SNAT hops",
                "opt_kr": "LoadBalancer/NodePort Service에 `externalTrafficPolicy: Local`을 설정해 원본 클라이언트 IP를 보존하고 불필요한 노드 간 SNAT 홉을 제거한다",
                "best_en": "preserving real client source IP for geo-filtering/audit logs and minimizing intra-cluster network hop latency",
                "best_kr": "보안 감사·IP 허용 목록을 위한 원본 클라이언트 IP 보존 및 불필요한 노드 간 홉 지연 제거",
                "cons_en": "understanding that nodes without a local matching Pod will fail health checks and receive no traffic",
                "cons_kr": "로컬 Pod가 없는 노드는 헬스체크에서 제외되어 트래픽 불균형이 생길 수 있음을 인지하고 DaemonSet/균등 분산 병행",
                "lim_en": "default `externalTrafficPolicy: Cluster` performs SNAT across nodes, obscuring the original client source IP",
                "lim_kr": "기본값 `Cluster`는 노드 간 포워딩 시 SNAT를 수행해 백엔드 Pod가 실제 클라이언트 IP를 알 수 없게 됨",
                "diff_kr": "SNAT로 원본 IP가 소실되는 기본 Cluster 모드 대비 클라이언트 IP 가시성과 홉 최소화에 결정적입니다.",
            },
        ]),
    ]),
    ("domain4", "Domain 4", "스토리지 (Storage)", 400, [
        ("CSI 동적 프로비저닝, 볼륨 수명주기 및 접근 모드", [
            {
                "name": "StorageClass Dynamic Provisioning + `volumeBindingMode: WaitForFirstConsumer`",
                "opt_en": "Use a CSI StorageClass with `volumeBindingMode: WaitForFirstConsumer` and `allowVolumeExpansion: true`",
                "opt_kr": "`volumeBindingMode: WaitForFirstConsumer` 및 `allowVolumeExpansion: true`가 설정된 CSI StorageClass로 동적 프로비저닝한다",
                "best_en": "preventing multi-AZ Pod scheduling deadlocks where a PV is provisioned in AZ-a while the Pod is scheduled in AZ-b",
                "best_kr": "PV가 다른 AZ에 선행 생성되어 Pod가 마운트하지 못하는 멀티 AZ 스케줄링 교착 상태 원천 방지",
                "cons_en": "enabling online PVC resizing without recreating StatefulSet Pods",
                "cons_kr": "볼륨 용량 부족 시 PVC 스펙 수정만으로 무중단 온라인 확장 지원",
                "lim_en": "`volumeBindingMode: Immediate` binds the PV before Pod scheduling constraints (NodeAffinity/AZ) are evaluated",
                "lim_kr": "`Immediate` 모드는 Pod의 노드/AZ 제약을 고려하기 전에 PV를 먼저 생성해 크로스 AZ 마운트 실패를 유발함",
                "diff_kr": "수동 PV 생성이나 Immediate 바인딩 대비 멀티 AZ 클라우드 환경에서 스케줄링 정합성이 완벽합니다.",
            },
            {
                "name": "AccessModes (RWO vs RWX vs ROX vs RWOP)",
                "opt_en": "Select ReadWriteMany (RWX) backed by NFS/EFS/Filestore when multiple Pods across different nodes must write concurrently to shared files",
                "opt_kr": "서로 다른 노드의 다수 Pod가 동일 파일에 동시 쓰기해야 할 때 NFS·EFS·Filestore 기반 ReadWriteMany(RWX) StorageClass를 선택한다",
                "best_en": "concurrent multi-node read/write shared storage for CMS uploads, ML datasets, or distributed batch jobs",
                "best_kr": "다중 노드 Pod 간 공유 파일 동시 읽기·쓰기가 필요한 워크로드의 스토리지 정합성 보장",
                "cons_en": "matching CSI driver capability to the requested AccessMode (block EBS/PD only supports RWO/RWOP)",
                "cons_kr": "블록 스토리지(EBS/PD)가 지원하지 않는 RWX를 파일 CSI 드라이버로 정확히 매칭",
                "lim_en": "requesting RWX on a standard block CSI driver (like AWS EBS gp3) leaves the PVC permanently Pending or fails Multi-Attach",
                "lim_kr": "블록 스토리지(EBS/PD)에서 RWX를 요청하거나 다중 노드에 RWO를 마운트하면 Multi-Attach 에러로 실패함",
                "diff_kr": "단일 노드 블록 볼륨(RWO)의 Multi-Attach 충돌 없이 다중 노드 동시 파일 접근을 지원합니다.",
            },
            {
                "name": "ReclaimPolicy (`Retain` vs `Delete`) & CSI VolumeSnapshot",
                "opt_en": "Set `reclaimPolicy: Retain` on production database StorageClasses and automate point-in-time backups via CSI VolumeSnapshot",
                "opt_kr": "프로덕션 DB StorageClass에 `reclaimPolicy: Retain`을 설정하고 CSI VolumeSnapshot으로 시점 스냅샷을 자동화한다",
                "best_en": "preventing accidental `kubectl delete pvc` commands from permanently destroying underlying cloud disks",
                "best_kr": "실수로 PVC를 삭제해도 하부 클라우드 디스크 데이터가 즉시 영구 삭제되지 않도록 보호",
                "cons_en": "preserving data recovery window while understanding Released PVs require manual claimRef cleanup to rebind",
                "cons_kr": "데이터 영구 유실 방지 및 Released 상태 PV의 안전한 재바인딩 절차 관리",
                "lim_en": "default `reclaimPolicy: Delete` on dynamic StorageClasses immediately destroys the cloud block volume when the PVC is deleted",
                "lim_kr": "동적 프로비저닝 기본값 `Delete`는 PVC 삭제 즉시 백엔드 클라우드 볼륨까지 삭제해 복구가 불가능함",
                "diff_kr": "임시 스토리지(`emptyDir`)나 `Delete` 정책 대비 프로덕션 DB의 인적 실수 삭제 방어에 필수적입니다.",
            },
            {
                "name": "ephemeral `emptyDir` vs `projected` Volume (ConfigMap/Secret/DownwardAPI)",
                "opt_en": "Use `emptyDir` (optionally `medium: Memory`) for intra-Pod sidecar scratch sharing and `projected` volumes for read-only configs/tokens",
                "opt_kr": "동일 Pod 내 사이드카 간 임시 파일 공유에는 `emptyDir`을, 읽기 전용 설정·단기 ServiceAccount 토큰 주입에는 `projected` 볼륨을 사용한다",
                "best_en": "fast container-to-container scratch data sharing within a Pod lifecycle without cloud disk provisioning overhead",
                "best_kr": "클라우드 디스크 프로비저닝 비용 없이 동일 Pod 내 메인-사이드카 컨테이너 간 고속 임시 데이터 공유",
                "cons_en": "enforcing `sizeLimit` on `emptyDir` so runaway logs do not exhaust node ephemeral storage or RAM",
                "cons_kr": "`sizeLimit` 지정으로 로그 폭주에 의한 노드 Ephemeral Storage/RAM 고갈 및 Pod 축출 방지",
                "lim_en": "`emptyDir` data is permanently erased when the Pod is deleted or rescheduled to another node (never use for databases)",
                "lim_kr": "`emptyDir`은 Pod가 삭제되거나 타 노드로 이동하면 데이터가 소멸되므로 영속 DB 저장소로 사용할 수 없음",
                "diff_kr": "PVC를 과잉 할당하거나 보안에 취약한 `hostPath`를 쓰는 대신 Pod 수명주기에 맞는 안전한 임시 공유를 제공합니다.",
            },
        ]),
    ]),
    ("domain5", "Domain 5", "문제 해결 및 트러블슈팅 (Troubleshooting)", 400, [
        ("클러스터·노드·워크로드·네트워크 장애 근본 원인 진단", [
            {
                "name": "Node `NotReady` RCA (`systemctl status kubelet` / `journalctl -u kubelet` / CRI)",
                "opt_en": "SSH into the NotReady worker node, inspect `systemctl status kubelet`, `journalctl -u kubelet -xe`, and verify containerd runtime and certificates",
                "opt_kr": "NotReady 워커 노드에 접속해 `systemctl status kubelet`·`journalctl -u kubelet` 로그, containerd 런타임 상태 및 kubelet 인증서 만료 여부를 진단한다",
                "best_en": "pinpointing why a worker node stopped sending heartbeats to the kube-apiserver",
                "best_kr": "워커 노드가 컨트롤 플레인에 하트비트를 보내지 못해 NotReady로 전환된 근본 원인 신속 규명",
                "cons_en": "checking disk pressure, expired client certs, or broken `/var/lib/kubelet/config.yaml`",
                "cons_kr": "디스크 압박, 인증서 만료, containerd 소켓 오류 등 노드 계층 장애 정밀 분리",
                "lim_en": "`kubectl logs` cannot reach pods on a node whose kubelet is dead; node-level systemd/journald inspection is required",
                "lim_kr": "kubelet이 중단된 노드에서는 `kubectl logs`가 작동하지 않으므로 노드 내부 systemd/journald 직접 점검이 필수임",
                "diff_kr": "노드를 무작정 삭제·재생성하기 전 kubelet/containerd 장애를 수 분 내 정확히 복구합니다.",
            },
            {
                "name": "`CrashLoopBackOff` & Exit Code 137 (OOMKilled) Diagnosis",
                "opt_en": "Inspect `kubectl describe pod` (Last State / Exit Code 137) and `kubectl logs <pod> --previous` to separate OOMKilled from app startup crashes",
                "opt_kr": "`kubectl describe pod`(Last State·Exit Code 137)와 `kubectl logs <pod> --previous`로 메모리 초과(OOMKilled)와 앱 기동 오류를 분리 진단한다",
                "best_en": "diagnosing containers that repeatedly crash within seconds before live logs can be attached",
                "best_kr": "수 초 만에 반복 재시작되는 컨테이너의 직전 종료 원인과 OOMKilled(137) 여부를 정확히 판별",
                "cons_en": "distinguishing Exit Code 137 (SIGKILL/OOM) from Exit Code 1 (app error) and fixing `resources.limits.memory`",
                "cons_kr": "Exit Code 137(메모리 제한 초과)과 앱 설정 오류(Exit Code 1)의 명확한 구분",
                "lim_en": "`kubectl logs` without `--previous` often shows an empty log stream right after a container restarts",
                "lim_kr": "`--previous` 플래그 없이 현재 로그만 보면 재시작 직후 비어 있는 출력만 보여 실제 크래시 원인을 놓침",
                "diff_kr": "단순 Pod 삭제 재시도(근본 원인 미해결) 대비 정확한 종료 코드와 직전 로그로 메모리/설정 결함을 즉각 해결합니다.",
            },
            {
                "name": "Service Unreachable RCA (`kubectl get endpoints` / Selector / targetPort)",
                "opt_en": "Check `kubectl get endpoints/endpointslices <svc>`, compare Service `selector` against Pod labels, and verify `targetPort` matches containerPort",
                "opt_kr": "`kubectl get endpoints <svc>`로 엔드포인트 비어 있음 여부를 확인하고 Service `selector`와 Pod 레이블, `targetPort` 일치 여부를 대조한다",
                "best_en": "resolving Connection Refused or timeout errors when calling a Kubernetes Service whose Pods appear Running",
                "best_kr": "Pod는 Running 상태인데 Service 호출 시 타임아웃·연결 거부가 발생할 때 라우팅 단절 원인 규명",
                "cons_en": "verifying ReadinessProbe status since unready Pods are excluded from Endpoints",
                "cons_kr": "ReadinessProbe 실패 Pod는 Running이어도 Endpoints에서 자동 제외되는 메커니즘 점검",
                "lim_en": "restarting CoreDNS will not fix a Service whose Endpoints list is empty due to a label selector mismatch",
                "lim_kr": "레이블 셀렉터 불일치나 Readiness 실패로 Endpoints가 비어 있는 문제는 CoreDNS 재시작으로 절대 해결되지 않음",
                "diff_kr": "네트워크 플러그인 전체를 의심하기 전 가장 빈번한 Service-Pod 바인딩 단절을 10초 안에 판별합니다.",
            },
            {
                "name": "Control Plane Static Pod Failure (`/etc/kubernetes/manifests` & `crictl`)",
                "opt_en": "Inspect `/etc/kubernetes/manifests/kube-apiserver.yaml` and run `crictl ps -a` / `crictl logs` when `kubectl` itself cannot connect to port 6443",
                "opt_kr": "`kubectl`이 6443 포트 연결을 거부할 때 `/etc/kubernetes/manifests/kube-apiserver.yaml` 오타와 `crictl ps -a`·`crictl logs`로 컨테이너 런타임 로그를 직접 점검한다",
                "best_en": "recovering a broken kube-apiserver or kube-scheduler static Pod when the Kubernetes API itself is unreachable",
                "best_kr": "kube-apiserver 다운으로 `kubectl` 명령 자체가 먹통일 때 Static Pod 설정 오류 및 etcd 연결 장애 복구",
                "cons_en": "understanding kubelet automatically reconciles edited files under `/etc/kubernetes/manifests/`",
                "cons_kr": "`/etc/kubernetes/manifests/` 수정 시 kubelet이 Static Pod를 자동 재기동하는 구조 활용",
                "lim_en": "any `kubectl` diagnostic command fails when kube-apiserver is down; `crictl` and `/var/log/pods/` are required",
                "lim_kr": "API 서버 자체가 다운된 상태에서는 `kubectl`이 작동하지 않으므로 `crictl` 및 호스트 로그 경로 직접 접근이 필수임",
                "diff_kr": "클러스터 재설치 없이 Static Pod 매니페스트 오타(예: 잘못된 etcd 포트/인증서 경로)를 즉시 수정 복구합니다.",
            },
        ]),
    ]),
]

# ==============================================================================
# KCNA DOMAINS (16% / 46% / 22% / 8% / 8% = 320 + 920 + 440 + 160 + 160 = 2,000)
# ==============================================================================
KCNA_DOMAINS = [
    ("kcna_domain1", "Domain 1", "클라우드 네이티브 아키텍처 (Cloud Native Architecture)", 320, [
        ("클라우드 네이티브 아키텍처 원칙 및 CNCF 생태계", [
            {
                "name": "CNCF Project Maturity Levels (Sandbox -> Incubating -> Graduated)",
                "opt_en": "Evaluate CNCF Graduated projects (e.g., Kubernetes, Prometheus, Envoy, Argo) for production-proven stability, governance, and security audits",
                "opt_kr": "프로덕션 검증·독립 보안 감사·다중 조직 거버넌스가 완료된 CNCF Graduated(졸업) 단계 프로젝트를 엔터프라이즈 표준으로 채택한다",
                "best_en": "assessing open-source production readiness and multi-vendor governance maturity in the CNCF landscape",
                "best_kr": "엔터프라이즈 프로덕션 도입 시 CNCF 오픈소스 프로젝트의 안정성·보안 감사·커뮤니티 성숙도 판단",
                "cons_en": "distinguishing Sandbox (experimental) from Incubating (growing adoption) and Graduated (production standard)",
                "cons_kr": "Sandbox(초기 실험)·Incubating(확산)·Graduated(프로덕션 표준) 단계별 리스크 차이 구분",
                "lim_en": "Sandbox projects are early-stage experimental tools not yet backed by full independent security audits or broad production adoption",
                "lim_kr": "Sandbox 프로젝트는 초기 실험 단계로 독립 보안 감사와 광범위한 프로덕션 검증이 완료되지 않았음",
                "diff_kr": "단순 GitHub 스타 수만 보고 도입하는 위험을 피하고 CNCF TOC 공식 성숙도 기준으로 기술 리스크를 통제합니다.",
            },
            {
                "name": "Immutable Infrastructure & Declarative Configuration",
                "opt_en": "Replace running workloads with freshly built container images from version-controlled declarative manifests instead of SSH in-place patching",
                "opt_kr": "실행 중인 서버에 SSH로 접속해 수동 패치하는 대신, 버전 관리된 선언적 매니페스트와 신규 빌드 이미지로 불변 교체(Immutable)한다",
                "best_en": "eliminating configuration drift ('snowflake servers') and guaranteeing reproducible rollbacks across environments",
                "best_kr": "환경 간 설정 드리프트(Snowflake Server) 제거 및 100% 재현 가능한 배포·롤백 보장",
                "cons_en": "enabling continuous reconciliation loops toward desired state",
                "cons_kr": "원하는 상태(Desired State)로의 자동 수렴(Reconciliation) 기반 마련",
                "lim_en": "imperative in-place mutations create undocumented drift that breaks disaster recovery and autoscaling parity",
                "lim_kr": "명령형(Imperative) 수동 변경은 문서화되지 않은 드리프트를 누적해 오토스케일링·DR 시 환경 불일치를 유발함",
                "diff_kr": "전통적 Mutable 서버 관리 대비 배포 신뢰성과 보안 패치 일관성이 압도적입니다.",
            },
            {
                "name": "Horizontal Scaling (Scale-Out) & Stateless Microservices",
                "opt_en": "Externalize session state to Redis/DB and scale stateless microservice replicas horizontally behind a load balancer",
                "opt_kr": "세션 상태를 외부 캐시·DB로 분리해 무상태(Stateless) 마이크로서비스로 설계하고 부하에 따라 복제본을 수평 확장(Scale-Out)한다",
                "best_en": "resilient cloud-native elasticity where any individual Pod can terminate or scale without losing user sessions",
                "best_kr": "개별 Pod 종료·재스케줄링에도 사용자 세션 손실 없이 탄력적으로 수평 확장하는 클라우드 네이티브 탄력성",
                "cons_en": "avoiding vertical scaling hardware ceilings and single-instance SPOFs",
                "cons_kr": "수직 확장(Scale-Up)의 물리적 상한 및 단일 장애점(SPOF) 해소",
                "lim_en": "storing session state in local container memory breaks load balancing and causes data loss upon Pod eviction",
                "lim_kr": "컨테이너 로컬 메모리에 세션을 저장하면 오토스케일링 축소·재시작 시 사용자 세션이 즉시 유실됨",
                "diff_kr": "단순 VM 사양 업그레이드(Scale-Up)와 달리 무중단 탄력성과 장애 격리를 동시에 달성합니다.",
            },
            {
                "name": "Autoscaling Trio (HPA vs VPA vs Cluster Autoscaler / Karpenter)",
                "opt_en": "Pair HPA (replica count) with Cluster Autoscaler/Karpenter (node capacity), avoiding simultaneous HPA+VPA scaling on the same CPU metric",
                "opt_kr": "Pod 복제본 확장은 HPA, 노드 풀 확장은 Cluster Autoscaler/Karpenter로 분담하며 동일 CPU 메트릭에 HPA와 VPA를 중복 적용하지 않는다",
                "best_en": "harmonizing Pod-level elasticity and underlying infrastructure node capacity without conflicting control loops",
                "best_kr": "Pod 수준 탄력성과 인프라 노드 용량 확장을 제어 루프 충돌 없이 조화롭게 운영",
                "cons_en": "preventing HPA and VPA from fighting over CPU targets simultaneously",
                "cons_kr": "HPA와 VPA가 동일 CPU 메트릭을 두고 서로 충돌(Thrashing)하는 안티패턴 방지",
                "lim_en": "HPA alone leaves newly created Pods in Pending state if cluster nodes have no remaining allocatable capacity",
                "lim_kr": "HPA만 설정하면 노드 여유 자원이 소진되었을 때 신규 Pod가 Pending 상태로 멈추므로 노드 오토스케일러가 함께 필요함",
                "diff_kr": "단일 계층 스케일링의 한계(Pending Pod 또는 HPA-VPA 충돌)를 3계층 역할 분담으로 정확히 해결합니다.",
            },
        ]),
    ]),
    ("kcna_domain2", "Domain 2", "쿠버네티스 기본 원리 (Kubernetes Fundamentals)", 920, [
        ("컨트롤 플레인 및 노드 핵심 컴포넌트 아키텍처", [
            {
                "name": "kube-apiserver (Single Gateway + AuthN/AuthZ/Admission)",
                "opt_en": "Route all cluster state reads/writes exclusively through kube-apiserver after Authentication, Authorization (RBAC), and Admission Control",
                "opt_kr": "모든 클러스터 상태 조회·변경을 인증(AuthN)·인가(RBAC)·수락 제어(Admission)를 거치는 유일한 관문인 kube-apiserver로 집중시킨다",
                "best_en": "serving as the only component that communicates directly with etcd and exposes the declarative REST API",
                "best_kr": "etcd와 직접 통신하는 유일한 컴포넌트로서 선언적 REST API와 보안 검증 관문 역할 수행",
                "cons_en": "stateless horizontal scaling behind a load balancer for HA control planes",
                "cons_kr": "무상태(Stateless) 구조로 로드밸런서 뒤에서 다중화 수평 확장 가능",
                "lim_en": "kube-apiserver does not schedule Pods onto nodes or execute container runtimes directly",
                "lim_kr": "직접 노드를 선택해 Pod를 배치(kube-scheduler 역할)하거나 컨테이너를 실행(kubelet/CRI 역할)하지 않음",
                "diff_kr": "모든 컴포넌트(kubelet, controller-manager, scheduler)가 etcd에 직접 붙지 않고 API 서버를 경유해 일관성을 유지합니다.",
            },
            {
                "name": "etcd (Distributed Raft Key-Value Store)",
                "opt_en": "Run an odd-numbered (3 or 5 node) etcd cluster using the Raft consensus algorithm to persist all Kubernetes cluster state",
                "opt_kr": "Raft 합의 알고리즘 기반의 홀수(3 또는 5대) 노드 etcd 클러스터로 모든 쿠버네티스 리소스 상태를 고가용성 저장한다",
                "best_en": "strongly consistent, fault-tolerant persistence of all cluster configuration, Secrets, and desired state",
                "best_kr": "클러스터 설정·시크릿·원하는 상태(Desired State)의 강력 일관성(Strong Consistency) 및 과반수(Quorum) 내결함성 보장",
                "cons_en": "maintaining quorum `(N/2)+1` (e.g., 3 nodes tolerate 1 failure; 5 nodes tolerate 2 failures)",
                "cons_kr": "정족수(Quorum) 유지(3대=1대 장애 허용, 5대=2대 장애 허용; 짝수 노드는 내결함성 이점 없음)",
                "lim_en": "even-numbered etcd clusters (e.g., 4 nodes) have the same fault tolerance as 3 nodes while increasing Raft consensus latency",
                "lim_kr": "짝수(4대) 구성은 3대와 장애 허용 수(1대)가 동일하면서 네트워크 분할 위험과 쓰기 지연만 늘어남",
                "diff_kr": "일반 관계형 DB나 무상태 캐시와 달리 분산 합의(Raft)와 Watch 메커니즘으로 쿠버네티스 제어 루프를 구동합니다.",
            },
            {
                "name": "kube-scheduler (Filtering & Scoring)",
                "opt_en": "Let kube-scheduler watch unscheduled Pods (`spec.nodeName == ''`), filter feasible nodes, score candidates, and bind the optimal node",
                "opt_kr": "kube-scheduler가 미배치 Pod를 감시해 자원·Taint·Affinity 조건으로 후보 노드를 필터링(Filtering)하고 점수를 매겨(Scoring) 최적 노드에 바인딩한다",
                "best_en": "intelligent Pod placement considering resource requests, taints/tolerations, affinity, and topology spread",
                "best_kr": "리소스 요청량·Taint·Affinity·토폴로지 분산을 종합 평가한 최적 워커 노드 자동 선택",
                "cons_en": "decoupling placement decision (scheduler) from actual container launch (kubelet)",
                "cons_kr": "배치 결정(Scheduler)과 실제 컨테이너 기동(Kubelet)의 명확한 책임 분리",
                "lim_en": "kube-scheduler never starts containers itself; it only writes `nodeName` to the Pod binding via kube-apiserver",
                "lim_kr": "직접 컨테이너를 실행하지 않고 API 서버에 Pod-Node 바인딩 정보만 기록하며 실제 실행은 kubelet이 담당함",
                "diff_kr": "kube-controller-manager(복제본 수 유지)와 달리 '어느 노드에 배치할 것인가'에만 특화된 컨트롤 플레인 컴포넌트입니다.",
            },
            {
                "name": "kube-controller-manager (Reconciliation Loops)",
                "opt_en": "Rely on kube-controller-manager control loops (Node, Replication, Endpoints, ServiceAccount controllers) to reconcile actual state to desired state",
                "opt_kr": "kube-controller-manager 내장 컨트롤러(Node·ReplicaSet·Deployment·Job 등)의 지속적 조정 루프로 현재 상태를 원하는 상태에 수렴시킨다",
                "best_en": "self-healing automation that recreates failed Pods and maintains declared replica counts continuously",
                "best_kr": "장애 Pod 자동 재생성 및 선언된 복제본 수 유지 등 쿠버네티스 자가 치유(Self-Healing) 핵심 동력",
                "cons_en": "declarative level-triggered reconciliation resilient to missed transient events",
                "cons_kr": "일시적 이벤트 유실에도 복원되는 레벨 트리거(Level-Triggered) 상태 수렴",
                "lim_en": "cloud-provider-specific resources (LoadBalancers, cloud routes) are handled by cloud-controller-manager, not kube-controller-manager",
                "lim_kr": "클라우드 벤더 전용 로드밸런서·노드 수명주기 연동은 별도의 cloud-controller-manager가 담당함",
                "diff_kr": "스케줄러(노드 선택)나 kubelet(단일 노드 에이전트)과 달리 클러스터 전역의 선언적 상태 수렴을 총괄합니다.",
            },
            {
                "name": "kubelet + CRI (containerd/CRI-O) + kube-proxy",
                "opt_en": "Run kubelet on every worker node to reconcile PodSpecs via CRI (containerd/CRI-O) while kube-proxy maintains Service iptables/IPVS rules",
                "opt_kr": "모든 워커 노드에서 kubelet이 CRI(containerd/CRI-O)로 컨테이너를 실행·감시하고, kube-proxy가 Service 가상 IP 라우팅(iptables/IPVS)을 유지한다",
                "best_en": "node-level Pod lifecycle execution, probe evaluation, and cluster-wide Service network forwarding",
                "best_kr": "워커 노드 단위의 컨테이너 기동·헬스체크(Probe) 실행 및 Service ClusterIP 트래픽 전달",
                "cons_en": "using OCI-compliant CRI runtimes (containerd/CRI-O) since Dockershim was removed in K8s 1.24",
                "cons_kr": "K8s 1.24 이후 Dockershim 제거에 따른 CRI 표준 런타임(containerd·CRI-O) 준수",
                "lim_en": "kube-proxy does NOT run containers and kubelet does NOT manage cross-node Service virtual IP load balancing",
                "lim_kr": "kubelet은 컨테이너 실행·프로브를, kube-proxy는 Service 네트워크 규칙을 담당하므로 역할이 명확히 분리됨",
                "diff_kr": "컨트롤 플레인 지시를 실제 워커 노드 커널·컨테이너·네트워크 계층에서 구현하는 핵심 노드 에이전트 쌍입니다.",
            },
        ]),
        ("쿠버네티스 핵심 리소스 및 워크로드 패턴", [
            {
                "name": "Pod (Atomic Scheduling Unit & Shared Network/IPC Namespace)",
                "opt_en": "Co-locate tightly coupled main and sidecar containers in one Pod so they share localhost network, IP address, and mounted volumes",
                "opt_kr": "강하게 결합된 메인 컨테이너와 사이드카(로그 수집·프록시)를 단일 Pod에 함께 배치해 동일 IP·localhost·볼륨을 공유한다",
                "best_en": "the smallest deployable Kubernetes unit enabling sidecar/init-container patterns over shared localhost",
                "best_kr": "쿠버네티스 최소 배포 단위로서 사이드카·Init 컨테이너 간 localhost 통신 및 볼륨 공유 구현",
                "cons_en": "avoiding packing unrelated microservices into one Pod so each scales independently",
                "cons_kr": "서로 다른 확장 주기를 가진 마이크로서비스는 별도 Pod/Deployment로 분리",
                "lim_en": "bare standalone Pods are NOT recreated if their host node fails; always manage them via Deployment/StatefulSet/DaemonSet",
                "lim_kr": "단독(Bare) Pod는 노드 장애 시 자동 재생성되지 않으므로 프로덕션에서는 반드시 컨트롤러(Deployment 등)로 관리해야 함",
                "diff_kr": "단일 컨테이너가 아니라 '공유 네임스페이스를 가진 1개 이상 컨테이너 그룹'이라는 점이 쿠버네티스 설계의 핵심입니다.",
            },
            {
                "name": "DaemonSet vs Deployment vs Job/CronJob",
                "opt_en": "Use DaemonSet for node-wide agents (log collectors, CNI, node-exporter), Deployment for stateless apps, and Job/CronJob for run-to-completion tasks",
                "opt_kr": "모든 노드에 1개씩 필요한 에이전트(로그·모니터링·CNI)는 DaemonSet, 무상태 앱은 Deployment, 일회성/주기적 배치는 Job/CronJob을 사용한다",
                "best_en": "matching Kubernetes workload controller semantics to node-agent, long-running service, or finite batch lifecycles",
                "best_kr": "노드 에이전트·상시 서비스·유한 배치 작업의 수명주기에 정확히 부합하는 컨트롤러 선택",
                "cons_en": "automatic deployment onto newly added cluster nodes without manual replica counting (DaemonSet)",
                "cons_kr": "신규 워커 노드 합류 시 복제본 수 수정 없이 자동으로 에이전트 Pod 배치(DaemonSet)",
                "lim_en": "running a finite batch script in a Deployment causes endless CrashLoopBackOff/restarts upon exit code 0",
                "lim_kr": "종료되는 배치 스크립트를 Deployment로 실행하면 정상 종료(Exit 0) 후에도 계속 재시작되는 오류가 발생함",
                "diff_kr": "모든 워크로드를 Deployment로 일괄 배포하는 실수를 막고 각 컨트롤러의 고유 보장(노드당 1개/완료 보장)을 활용합니다.",
            },
            {
                "name": "Namespace, ResourceQuota & LimitRange",
                "opt_en": "Isolate team environments with Namespaces and enforce aggregate ResourceQuotas plus default per-container LimitRanges",
                "opt_kr": "팀·환경을 Namespace로 논리 격리하고 전체 자원 총량은 ResourceQuota로, 컨테이너별 기본/상한은 LimitRange로 강제한다",
                "best_en": "preventing noisy-neighbor CPU/memory exhaustion in shared multi-team clusters",
                "best_kr": "공유 클러스터에서 특정 팀 워크로드가 전체 CPU·메모리를 독점하는 Noisy Neighbor 문제 차단",
                "cons_en": "providing automatic default requests/limits via LimitRange when a ResourceQuota is active",
                "cons_kr": "ResourceQuota 활성 네임스페이스에서 requests 누락 Pod 생성이 거부되지 않도록 LimitRange 기본값 병행",
                "lim_en": "Namespaces provide logical grouping and RBAC boundaries but do NOT isolate Pod network traffic without NetworkPolicy",
                "lim_kr": "Namespace 자체는 논리적 이름 공간일 뿐 네트워크 트래픽을 격리하지 않으므로 망분리에는 NetworkPolicy가 필수임",
                "diff_kr": "물리적 클러스터를 팀마다 중복 구축하는 비용 없이 멀티테넌트 자원 거버넌스를 안전하게 구현합니다.",
            },
            {
                "name": "ConfigMap & Secret Decoupling (12-Factor App)",
                "opt_en": "Externalize non-sensitive config into ConfigMaps and credentials into Secrets (with etcd Encryption-at-Rest / External Secrets Operator)",
                "opt_kr": "일반 설정은 ConfigMap으로, 민감 자격 증명은 etcd 암호화(또는 External Secrets Operator)가 적용된 Secret으로 이미지에서 분리 주입한다",
                "best_en": "promoting the exact same immutable container image across dev/staging/prod without rebuilding",
                "best_kr": "동일한 불변 컨테이너 이미지를 재빌드 없이 dev·staging·prod 환경에 안전하게 승격(Promote)",
                "cons_en": "remembering Kubernetes Secrets are only Base64-encoded by default, NOT encrypted until EncryptionConfiguration is enabled",
                "cons_kr": "기본 Secret은 단순 Base64 인코딩일 뿐 암호화가 아니므로 KMS/Encryption-at-Rest 적용 필수",
                "lim_en": "ConfigMap/Secret updates mounted as environment variables do NOT hot-reload in running containers (volume mounts sync eventually)",
                "lim_kr": "환경변수(`envFrom`)로 주입된 ConfigMap/Secret 변경은 실행 중인 Pod에 자동 반영되지 않아 재시작이 필요함",
                "diff_kr": "설정을 Dockerfile에 하드코딩하는 안티패턴을 제거하고 보안·환경 이식성을 동시에 확보합니다.",
            },
        ]),
    ]),
    ("kcna_domain3", "Domain 3", "컨테이너 오케스트레이션 (Container Orchestration)", 440, [
        ("OCI, CRI, CNI, CSI 표준 및 서비스 메시", [
            {
                "name": "OCI (Open Container Initiative) Image & Runtime Specs",
                "opt_en": "Build and run OCI-compliant container images using Linux namespaces (isolation) and cgroups (CPU/memory limits) across any compliant runtime",
                "opt_kr": "Linux namespaces(격리)와 cgroups(자원 제한) 기반의 OCI 표준 이미지·런타임 스펙을 준수해 런타임 벤더 종속성을 제거한다",
                "best_en": "portable container execution across containerd, CRI-O, and Podman without Docker daemon lock-in",
                "best_kr": "Docker 데몬 종속 없이 containerd·CRI-O·Podman 간 100% 호환되는 표준 컨테이너 패키징 및 실행",
                "cons_en": "distinguishing namespaces (what a process can see) from cgroups (how much CPU/RAM a process can consume)",
                "cons_kr": "Namespaces(가시성 격리)와 cgroups(자원 할당 제한)의 커널 역할 명확 구분",
                "lim_en": "containers share the host Linux kernel, providing weaker isolation than hardware-virtualized VMs unless paired with gVisor/Kata",
                "lim_kr": "컨테이너는 호스트 Linux 커널을 공유하므로 VM 대비 격리 강도가 낮아 초고보안 멀티테넌트에는 gVisor/Kata가 고려됨",
                "diff_kr": "특정 상용 엔진에 묶이지 않고 쿠버네티스 CRI 생태계 전체에서 일관되게 동작하는 개방형 표준입니다.",
            },
            {
                "name": "CRI / CNI / CSI Pluggable Interfaces",
                "opt_en": "Leverage Kubernetes pluggable interfaces: CRI for container runtimes, CNI for Pod networking/NetworkPolicy, and CSI for persistent storage",
                "opt_kr": "쿠버네티스 플러그형 표준 인터페이스인 CRI(런타임)·CNI(네트워킹)·CSI(스토리지)를 통해 벤더 기능을 코어 코드 수정 없이 교체·확장한다",
                "best_en": "decoupling Kubernetes core releases from vendor-specific networking (Cilium/Calico) and storage (EBS/Ceph) drivers",
                "best_kr": "쿠버네티스 코어와 독립적으로 네트워크(Cilium/Calico)·스토리지(EBS/Ceph)·런타임(containerd) 드라이버 교체 및 업그레이드",
                "cons_en": "avoiding deprecated in-tree cloud storage plugins in favor of out-of-tree CSI drivers",
                "cons_kr": "지원 종료된 In-Tree 스토리지 플러그인 대신 Out-of-Tree CSI 드라이버 표준 채택",
                "lim_en": "confusing CNI (Pod IP allocation & routing) with CSI (volume mount/snapshot) leads to misdiagnosing cluster bootstrap failures",
                "lim_kr": "CNI(Pod IP·네트워크 정책)와 CSI(볼륨 마운트·스냅샷)의 책임을 혼동하면 노드 NotReady·PVC Pending 원인을 오진함",
                "diff_kr": "벤더 코드를 쿠버네티스 바이너리에 내장하던 구식 방식 대비 생태계 확장성과 보안 패치 속도가 월등합니다.",
            },
            {
                "name": "Service Mesh (Istio / Linkerd / Cilium Service Mesh)",
                "opt_en": "Deploy a Service Mesh (Envoy sidecar or eBPF ambient mode) for automatic mutual TLS (mTLS), L7 retries, circuit breaking, and traffic splitting",
                "opt_kr": "Service Mesh(Istio·Linkerd·Cilium)를 도입해 애플리케이션 코드 수정 없이 자동 mTLS 암호화, L7 재시도·서킷 브레이커 및 가중치 트래픽 분할을 구현한다",
                "best_en": "zero-trust East-West mTLS encryption, L7 observability, and resilience policies across polyglot microservices",
                "best_kr": "다중 언어 마이크로서비스 전반에 코드 변경 없이 제로 트러스트 mTLS·L7 관측성·회복탄력성 일괄 적용",
                "cons_en": "evaluating sidecar CPU/memory overhead vs. sidecarless Ambient/eBPF mesh architectures",
                "cons_kr": "사이드카 프록시 리소스 오버헤드와 사이드카리스(Ambient/eBPF) 아키텍처 간 트레이드오프 고려",
                "lim_en": "a Service Mesh adds operational complexity and proxy overhead unnecessary for small monoliths or simple clusters",
                "lim_kr": "소규모 단일 앱 클러스터에 도입하면 운영 복잡도와 프록시 지연·메모리 오버헤드가 이점을 초과함",
                "diff_kr": "L3/L4 방화벽인 NetworkPolicy나 외부 진입용 Ingress가 제공하지 못하는 내부 서비스 간 mTLS·L7 제어를 제공합니다.",
            },
            {
                "name": "Container Security Supply Chain (Distroless / Cosign / SBOM / Trivy)",
                "opt_en": "Build minimal Distroless/non-root images, generate SBOMs, scan CVEs with Trivy, and verify cryptographic signatures via Sigstore Cosign",
                "opt_kr": "셸이 제거된 Distroless·non-root 최소 이미지를 빌드하고 SBOM 생성·Trivy 취약점 스캔·Sigstore Cosign 서명 검증을 파이프라인에 강제한다",
                "best_en": "shrinking container attack surface and blocking tampered or vulnerable images before cluster admission",
                "best_kr": "컨테이너 공격 표면 최소화 및 변조·취약 이미지의 프로덕션 클러스터 유입 원천 차단",
                "cons_en": "enforcing `runAsNonRoot: true` and `readOnlyRootFilesystem: true` in Pod SecurityContext",
                "cons_kr": "SecurityContext의 non-root 실행 및 읽기 전용 루트 파일시스템 강제",
                "lim_en": "image vulnerability scanning at build time alone cannot detect newly disclosed CVEs or runtime anomalies in already-running Pods",
                "lim_kr": "빌드 시점 스캔만으로는 배포 후 새로 공개된 제로데이 CVE나 런타임 이상 행위(Falco 영역)를 탐지할 수 없음",
                "diff_kr": "무거운 OS 베이스 이미지 + root 실행 대비 침해 시 피해 반경과 공급망 공격 위험을 극적으로 축소합니다.",
            },
        ]),
    ]),
    ("kcna_domain4", "Domain 4", "관측 가능성 및 모니터링 (Cloud Native Observability)", 160, [
        ("관측 가능성 3대 축, Prometheus, OpenTelemetry 및 FinOps", [
            {
                "name": "Prometheus (Pull-based Metrics & PromQL)",
                "opt_en": "Scrape `/metrics` endpoints with Prometheus time-series database, query SLIs via PromQL, and route alerts through Alertmanager",
                "opt_kr": "Prometheus의 Pull 기반 `/metrics` 스크래핑으로 시계열 메트릭을 수집하고 PromQL로 SLI를 계산하며 Alertmanager로 경보를 라우팅한다",
                "best_en": "cloud-native numeric time-series monitoring, Kubernetes service discovery scraping, and SLO burn-rate alerting",
                "best_kr": "쿠버네티스 동적 서비스 디스커버리 기반 시계열 메트릭 수집 및 SLO 소진율(Burn-Rate) 알림",
                "cons_en": "using Pushgateway only for short-lived batch jobs that cannot be scraped",
                "cons_kr": "수명이 짧은 배치 작업에 한해 Pushgateway를 예외적으로 활용",
                "lim_en": "Prometheus is a metrics TSDB, not a full-text log aggregator or distributed request trace store",
                "lim_kr": "수치 시계열 메트릭 전용 DB이므로 대용량 텍스트 로그 검색(Loki/ELK)이나 분산 트레이스 저장(Jaeger/Tempo)을 대체하지 않음",
                "diff_kr": "단순 호스트 CPU 체크와 달리 다차원 레이블과 PromQL 집계로 마이크로서비스 RED/USE 지표를 정밀 추적합니다.",
            },
            {
                "name": "OpenTelemetry (OTel) Unified Instrumentation & Collector",
                "opt_en": "Instrument services once with vendor-neutral OpenTelemetry SDKs and route Metrics, Logs, and Traces through the OTel Collector",
                "opt_kr": "벤더 중립적인 OpenTelemetry SDK로 메트릭·로그·트레이스를 단일 계측하고 OTel Collector 파이프라인으로 다수 백엔드에 전송한다",
                "best_en": "avoiding proprietary APM agent lock-in while correlating distributed traces with logs and metrics",
                "best_kr": "특정 상용 APM 에이전트 종속 탈피 및 메트릭·로그·트레이스 3대 축(Three Pillars)의 상관관계 통합 분석",
                "cons_en": "centralized PII scrubbing, tail-based sampling, and batching inside the OTel Collector",
                "cons_kr": "Collector 계층에서 중앙 집중식 샘플링·배칭·민감정보 마스킹 수행",
                "lim_en": "OpenTelemetry provides collection/instrumentation standards and Collector pipelines, NOT a storage database or visualization UI",
                "lim_kr": "계측 표준과 수집 파이프라인(Collector)을 제공할 뿐 자체 저장 DB나 대시보드 UI(Grafana/Jaeger 등)가 아님",
                "diff_kr": "메트릭·로그·트레이스마다 제각각 다른 벤더 에이전트를 설치하는 운영 중복을 단일 CNCF 표준으로 통합합니다.",
            },
            {
                "name": "Distributed Tracing (Jaeger / Tempo) vs Structured Logging (Fluentd / Loki)",
                "opt_en": "Use Distributed Tracing (trace-id/spans) to pinpoint latency bottlenecks across microservice hops, paired with centralized structured JSON logs",
                "opt_kr": "분산 트레이싱(Trace ID·Span)으로 마이크로서비스 호출 사슬의 지연 병목을 찾고, 중앙 집중식 구조화 로그(Fluentd·Loki)로 상세 오류 맥락을 분석한다",
                "best_en": "diagnosing tail latency (p99) across 15 cascading microservice calls where aggregate metrics look normal",
                "best_kr": "평균 메트릭은 정상인데 특정 사용자 요청이 15개 마이크로서비스를 거치며 p99 지연이 급증하는 병목 구간 특정",
                "cons_en": "propagating W3C TraceContext headers across HTTP/gRPC and async message queues",
                "cons_kr": "HTTP·gRPC·메시지 큐 전반에 W3C TraceContext 헤더 전파 유지",
                "lim_en": "aggregate metrics show THAT latency increased, while distributed traces reveal WHICH downstream span caused the slowdown",
                "lim_kr": "집계 메트릭은 '지연이 발생했다'는 사실만 알려주며, 어느 하위 호출이 원인인지는 분산 트레이싱이 밝혀냄",
                "diff_kr": "수십 개 Pod에 개별 `kubectl logs`를 뒤지는 수작업 없이 요청 단위 엔드투엔드 호출 경로를 시각화합니다.",
            },
            {
                "name": "Cloud Native FinOps & OpenCost / Kubecost Allocation",
                "opt_en": "Deploy OpenCost (CNCF) to attribute Kubernetes CPU/RAM/GPU/PV spend by namespace, label, and team for showback and right-sizing",
                "opt_kr": "CNCF OpenCost를 도입해 공유 쿠버네티스 클러스터의 CPU·메모리·GPU·PV 비용을 네임스페이스·레이블·팀별로 정밀 배분(Showback/Chargeback)한다",
                "best_en": "eliminating cloud bill blind spots in multi-tenant clusters and surfacing over-requested idle Pod resources",
                "best_kr": "멀티테넌트 클러스터의 팀별 실제 비용 가시화 및 과잉 요청(Over-requested) 유휴 리소스 절감",
                "cons_en": "aligning engineering efficiency with FinOps unit economics (cost per transaction/inference)",
                "cons_kr": "엔지니어링 성능과 단위 경제성(트랜잭션/추론당 비용)의 균형 최적화",
                "lim_en": "raw cloud provider billing exports show EC2/GCE node totals but cannot break down shared Kubernetes namespace/Pod utilization",
                "lim_kr": "클라우드 공급자 기본 청구서는 노드 총액만 보여줄 뿐 공유 클러스터 내 네임스페이스·Pod별 실사용 비용을 분해하지 못함",
                "diff_kr": "단순 총액 경보와 달리 쿠버네티스 레이블 단위로 낭비되는 요청량(Request)과 유휴 비용을 정확히 귀속시킵니다.",
            },
        ]),
    ]),
    ("kcna_domain5", "Domain 5", "클라우드 네이티브 애플리케이션 배포 (Cloud Native Application Delivery)", 160, [
        ("GitOps, Helm/Kustomize 및 점진적 배포(Progressive Delivery)", [
            {
                "name": "GitOps Pull-Based Reconciliation (Argo CD / Flux)",
                "opt_en": "Use a Pull-based GitOps controller (Argo CD or Flux) inside the cluster to continuously reconcile Git desired state and auto-heal manual drift",
                "opt_kr": "클러스터 내부의 Pull 기반 GitOps 컨트롤러(Argo CD·Flux)가 Git 선언 상태를 지속 감시해 자동 동기화하고 수동 변경 드리프트를 복구한다",
                "best_en": "auditable declarative delivery without exposing cluster-admin kubeconfig credentials to external CI runners",
                "best_kr": "외부 CI 서버에 클러스터 관리자 인증서를 노출하지 않으면서 Git 커밋 기반 감사 추적과 자동 드리프트 복구 달성",
                "cons_en": "satisfying OpenGitOps 4 principles: Declarative, Versioned & Immutable, Pulled Automatically, Continuously Reconciled",
                "cons_kr": "OpenGitOps 4대 원칙(선언적·버전/불변·자동 Pull·지속적 조정) 준수",
                "lim_en": "Push-based CI scripts (`kubectl apply` from CI) run once per pipeline and cannot detect or self-heal out-of-band manual `kubectl edit` drift",
                "lim_kr": "Push 방식 CI(`kubectl apply`)는 파이프라인 종료 후 발생하는 수동 변경 드리프트를 탐지하거나 자동 복구하지 못함",
                "diff_kr": "Push 기반 CI 배포 대비 보안(인증서 비노출)·감사 추적성·자가 치유(Self-Healing)에서 압도적입니다.",
            },
            {
                "name": "Helm Charts vs Kustomize Overlays",
                "opt_en": "Use Helm for packaged versioned third-party releases/templating and Kustomize for template-free declarative environment overlays (dev/staging/prod)",
                "opt_kr": "버전 패키징·서드파티 배포에는 Helm 차트를, 템플릿 문법 없이 선언적 환경별(dev/prod) 패치 오버레이에는 Kustomize를 선택한다",
                "best_en": "managing multi-environment Kubernetes YAML cleanly without copy-pasting duplicated manifests",
                "best_kr": "환경별 매니페스트 복붙(Copy-Paste) 없이 멀티 환경 쿠버네티스 YAML을 체계적으로 패키징·오버레이 관리",
                "cons_en": "knowing Kustomize is built directly into `kubectl apply -k` and preserves pure valid YAML",
                "cons_kr": "Kustomize는 `kubectl -k`에 내장되어 순수 YAML 유효성을 유지하며, Helm은 릴리스 버전·롤백 관리에 강점",
                "lim_en": "overly complex Go-templated Helm charts become hard to debug, whereas Kustomize alone lacks a package registry/release lifecycle",
                "lim_kr": "Helm은 복잡한 Go 템플릿 가독성이 떨어질 수 있고, Kustomize 단독으로는 차트 저장소·릴리스 히스토리 관리가 없음",
                "diff_kr": "환경마다 raw YAML을 수동 복사하는 안티패턴을 없애고 실무에서는 Helm(패키지)+Kustomize(패치)를 조합해 활용합니다.",
            },
            {
                "name": "Progressive Delivery (Canary & Blue/Green with Argo Rollouts / Flagger)",
                "opt_en": "Automate Canary traffic shifting (5% -> 25% -> 100%) with Argo Rollouts/Flagger backed by Prometheus SLO error-rate analysis and auto-rollback",
                "opt_kr": "Argo Rollouts/Flagger로 Prometheus 오류율·지연 지표를 실시간 분석하며 카나리 트래픽(5%→25%→100%)을 자동 승격하거나 이상 시 즉시 롤백한다",
                "best_en": "minimizing blast radius of new releases through metric-driven automated promotion and rollback",
                "best_kr": "메트릭 기반 자동 검증·롤백으로 신규 릴리스 결함의 고객 영향 반경(Blast Radius)을 최소화",
                "cons_en": "contrasting Blue/Green (2x temporary compute, instant cutover) with Canary (gradual traffic %, smaller overhead)",
                "cons_kr": "Blue/Green(즉각 전환·임시 2배 자원)과 Canary(점진적 비율 전환·낮은 자원 부담)의 전략적 선택",
                "lim_en": "native Kubernetes Deployment RollingUpdate lacks fine-grained L7 traffic percentage shifting and automated Prometheus metric rollback",
                "lim_kr": "기본 Deployment RollingUpdate는 세밀한 L7 트래픽 비율(예: 1%, 5%) 제어나 메트릭 기반 자동 롤백 기능이 없음",
                "diff_kr": "수동 모니터링 후 롤백하는 기존 RollingUpdate를 넘어 데이터 기반 자율 점진 배포를 실현합니다.",
            },
            {
                "name": "CI/CD Pipeline Separation (CI: Build/Scan/Sign vs CD: Reconcile)",
                "opt_en": "Keep CI focused on testing, OCI image building, vulnerability scanning, and immutable digest tagging, while CD reconciles manifests into clusters",
                "opt_kr": "CI는 테스트·OCI 이미지 빌드·취약점 스캔·불변 SHA256 다이제스트 태깅에 집중하고, CD(GitOps)는 선언적 배포·조정을 전담하도록 분리한다",
                "best_en": "clean separation of concerns, reproducible artifact provenance, and minimal blast radius in cloud-native delivery",
                "best_kr": "빌드(CI)와 배포(CD)의 보안 경계 분리 및 불변 이미지 다이제스트 기반 100% 재현 가능한 공급망 구축",
                "cons_en": "pinning immutable image digests or semantic tags instead of mutable `:latest` tags",
                "cons_kr": "가변 `:latest` 태그 금지 및 불변 버전 태그/SHA256 다이제스트 고정",
                "lim_en": "using `:latest` breaks GitOps reproducibility because the cluster cannot tell when an underlying image silently changed",
                "lim_kr": "`:latest` 태그를 사용하면 Git 매니페스트 변경 없이 이미지가 바뀌어 롤백과 감사 추적이 불가능해짐",
                "diff_kr": "CI 파이프라인에 클러스터 배포 권한까지 몰아주는 단일 결합 구조 대비 보안성과 롤백 정확도가 월등합니다.",
            },
        ]),
    ]),
]


def build_track_pool(prefix, domains_cfg, seed, global_stems_en, global_stems_kr):
    rng = random.Random(seed)
    letters = ["A", "B", "C", "D"]
    out = {}
    ans_dist = [0, 0, 0, 0]

    for d_idx, (dkey, dshort, dname, target_count, clusters) in enumerate(domains_cfg, start=1):
        candidates = []
        for cname, items in clusters:
            assert len(items) >= 4
            for i, item in enumerate(items):
                others = [x for j, x in enumerate(items) if j != i]
                for arch_idx in range(len(K8S_ARCHETYPES)):
                    for env_idx in range(len(K8S_ENVS)):
                        candidates.append((cname, item, others, arch_idx, env_idx))

        q_list = []
        q_num = 0
        pass_num = 0
        while len(q_list) < target_count and pass_num < 12:
            pass_num += 1
            rng.shuffle(candidates)
            for cname, item, others, arch_idx, env_idx in candidates:
                if len(q_list) >= target_count:
                    break
                peers = rng.sample(others, 3)
                ee, ek, re_, rk = K8S_ENVS[env_idx]
                q_en, q_kr, exp_body = K8S_ARCHETYPES[arch_idx](ee, ek, re_, rk, item, peers)

                if q_en in global_stems_en or q_kr in global_stems_kr:
                    continue

                raw_opts = [(True, item["opt_en"], item["opt_kr"])] + [
                    (False, p["opt_en"], p["opt_kr"]) for p in peers
                ]
                if len({o[1] for o in raw_opts}) < 4 or len({o[2] for o in raw_opts}) < 4:
                    continue
                for _, oen, okr in raw_opts:
                    validate_no_silly_text(oen)
                    validate_no_silly_text(okr)

                rng.shuffle(raw_opts)
                ans_idx = next(idx for idx, (is_ans, _, _) in enumerate(raw_opts) if is_ans)
                ans_letter = letters[ans_idx]
                ans_dist[ans_idx] += 1
                global_stems_en.add(q_en)
                global_stems_kr.add(q_kr)
                q_num += 1

                q_list.append({
                    "id": f"{prefix}-D{d_idx}-{q_num:04d}",
                    "domain": dshort,
                    "domain_name": dname,
                    "sub_topic": f"{cname} · {item['name']}",
                    "question_en": q_en,
                    "question_kr": q_kr,
                    "options": [
                        {"key": letters[i], "text_en": oen, "text_kr": okr}
                        for i, (_, oen, okr) in enumerate(raw_opts)
                    ],
                    "correct_answer": ans_letter,
                    "explanation_kr": f"정답은 {ans_letter}입니다.\n\n• [{item['name']}] {exp_body}",
                    "key_concept": item["name"],
                })

        assert len(q_list) == target_count, f"{prefix} {dkey}: got {len(q_list)} < {target_count}"
        out[dkey] = q_list

    return out, ans_dist


def main():
    global_en, global_kr = set(), set()
    cka_data, cka_dist = build_track_pool("CKA", CKA_DOMAINS, 20261206, global_en, global_kr)
    kcna_data, kcna_dist = build_track_pool("KCNA", KCNA_DOMAINS, 20261207, global_en, global_kr)

    assert len(global_en) == 4000 and len(global_kr) == 4000

    # Assemble full dual-track EXAM_DATA preserving mock1 (25) and kcna_mock1 (60) keys
    rng = random.Random(20261208)
    exam_data = {}
    for k, v in cka_data.items():
        exam_data[k] = v
    exam_data["mock1"] = [rng.choice(cka_data[f"domain{i}"]) for i in [1,1,1,1,1, 2,2,2,2,2, 3,3,3,3,3, 4,4,4,4,4, 5,5,5,5,5]]
    for k, v in kcna_data.items():
        exam_data[k] = v
    kcna_mock = (
        rng.sample(kcna_data["kcna_domain1"], 10)
        + rng.sample(kcna_data["kcna_domain2"], 27)
        + rng.sample(kcna_data["kcna_domain3"], 13)
        + rng.sample(kcna_data["kcna_domain4"], 5)
        + rng.sample(kcna_data["kcna_domain5"], 5)
    )
    rng.shuffle(kcna_mock)
    exam_data["kcna_mock1"] = kcna_mock

    kcna_root = os.path.join(REPO, "kcna")
    out_js = os.path.join(kcna_root, "cbt-app", "questions-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated 4,000-question (CKA 2,000 + KCNA 2,000) high-difficulty bilingual CBT bank\n")
        f.write("window.EXAM_DATA = ")
        json.dump(exam_data, f, ensure_ascii=False)
        f.write(";\n")

    size_mb = os.path.getsize(out_js) / (1024 * 1024)
    assert size_mb < 20.0, f"KCNA/CKA bundle too large: {size_mb:.2f} MB"

    ver = "20261202_1840"
    # Update UI text counts & cache-busters across kcna/index.html, cbt-app/index.html, cbt-app/app.js
    for rel in ["index.html", os.path.join("cbt-app", "index.html"), os.path.join("cbt-app", "app.js")]:
        p = os.path.join(kcna_root, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        txt = txt.replace("1,250문항 풀", "2,000문항 풀")
        txt = txt.replace("260문항 풀", "2,000문항 풀")
        txt = txt.replace("풀 250문항", "풀 400문항")
        txt = txt.replace("1,510문항", "4,000문항")
        txt = re.sub(r"(\?v=)[0-9_]+", rf"\g<1>{ver}", txt)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)

    print(f"OK CKA + KCNA: 4,000 unique high-difficulty bilingual questions (CKA 2,000 + KCNA 2,000) saved ({size_mb:.2f} MB)")
    print(f"  CKA  answer dist A/B/C/D: {cka_dist}")
    print(f"  KCNA answer dist A/B/C/D: {kcna_dist}")


if __name__ == "__main__":
    main()
