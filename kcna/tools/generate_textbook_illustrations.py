#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates 10 crisp, textbook-grade bilingual (Korean + English) architectural SVG illustrations
for the CKA & KCNA Master Glossary Textbooks in assets/images/.
"""

import os
from html import escape

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
os.makedirs(OUT_DIR, exist_ok=True)


def svg_header(title: str, subtitle: str, width: int = 1200, height: int = 720) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title)}">
  <defs>
    <style>
      .font-sans {{ font-family: 'Inter', 'Noto Sans KR', -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', sans-serif; }}
      .font-mono {{ font-family: 'JetBrains Mono', 'Fira Code', Menlo, monospace; }}
      .title {{ font-size: 23px; font-weight: 800; fill: #0f172a; }}
      .subtitle {{ font-size: 13.5px; font-weight: 500; fill: #475569; }}
      .sec-title {{ font-size: 14px; font-weight: 800; letter-spacing: 0.04em; }}
      .card-title {{ font-size: 14.5px; font-weight: 700; fill: #0f172a; }}
      .card-sub {{ font-size: 12px; font-weight: 500; fill: #475569; }}
      .mono-lbl {{ font-size: 11.5px; font-weight: 600; }}
      .badge-txt {{ font-size: 11px; font-weight: 700; }}
      .small-txt {{ font-size: 11.5px; font-weight: 500; fill: #334155; }}
    </style>
    <filter id="shadow-sm" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.07"/>
    </filter>
    <filter id="shadow-md" x="-5%" y="-5%" width="110%" height="114%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0f172a" flood-opacity="0.10"/>
    </filter>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="100%" stop-color="#f1f5f9"/>
    </linearGradient>
    <linearGradient id="k8s-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#326ce5"/>
      <stop offset="100%" stop-color="#1d4ed8"/>
    </linearGradient>
    <linearGradient id="teal-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d9488"/>
      <stop offset="100%" stop-color="#0f766e"/>
    </linearGradient>
    <linearGradient id="indigo-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4f46e5"/>
      <stop offset="100%" stop-color="#4338ca"/>
    </linearGradient>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#326ce5"/>
    </marker>
    <marker id="arrow-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#475569"/>
    </marker>
    <marker id="arrow-emerald" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#059669"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#dc2626"/>
    </marker>
    <marker id="arrow-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#d97706"/>
    </marker>
    <marker id="arrow-purple" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#7c3aed"/>
    </marker>
  </defs>

  <!-- Canvas Background -->
  <rect width="{width}" height="{height}" rx="16" fill="url(#bg-grad)"/>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="16" fill="none" stroke="#cbd5e1" stroke-width="1"/>

  <!-- Top Header Banner -->
  <rect x="24" y="20" width="{width - 48}" height="68" rx="12" fill="#ffffff" stroke="#e2e8f0" filter="url(#shadow-sm)"/>
  <rect x="24" y="20" width="8" height="68" rx="4" fill="url(#k8s-grad)"/>
  <text x="48" y="48" class="font-sans title">{escape(title)}</text>
  <text x="48" y="72" class="font-sans subtitle">{escape(subtitle)}</text>
'''


def badge(x: int, y: int, w: int, text: str, bg: str = "#dbeafe", fg: str = "#1e40af") -> str:
    return f'''  <rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{bg}"/>
  <text x="{x + w / 2}" y="{y + 15}" text-anchor="middle" class="font-sans badge-txt" fill="{fg}">{escape(text)}</text>'''


def card(x: int, y: int, w: int, h: int, title: str, line1: str = "", line2: str = "",
         accent: str = "#326ce5", fill: str = "#ffffff", stroke: str = "#cbd5e1",
         mono_badge: str = "") -> str:
    out = [f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5" filter="url(#shadow-sm)"/>']
    out.append(f'  <rect x="{x}" y="{y}" width="{w}" height="5" rx="3" fill="{accent}"/>')
    out.append(f'  <text x="{x + 14}" y="{y + 28}" class="font-sans card-title">{escape(title)}</text>')
    if line1:
        out.append(f'  <text x="{x + 14}" y="{y + 48}" class="font-sans card-sub">{escape(line1)}</text>')
    if line2:
        out.append(f'  <text x="{x + 14}" y="{y + 66}" class="font-sans small-txt">{escape(line2)}</text>')
    if mono_badge:
        out.append(f'  <rect x="{x + 14}" y="{y + h - 30}" width="{w - 28}" height="20" rx="5" fill="#f1f5f9"/>')
        out.append(f'  <text x="{x + 22}" y="{y + h - 16}" class="font-mono mono-lbl" fill="#0f172a">{escape(mono_badge)}</text>')
    return "\n".join(out)


def write_svg(filename: str, body: str):
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body + "\n</svg>\n")
    print(f"Generated {path} ({os.path.getsize(path)} bytes)")


# ---------------------------------------------------------------------------
# 1. Kubernetes Cluster Architecture (Control Plane & Worker Nodes)
# ---------------------------------------------------------------------------
def build_01():
    s = svg_header(
        "Fig 1. 쿠버네티스 클러스터 전체 아키텍처 (Control Plane & Worker Nodes)",
        "API 서버 단일 관문 통신 원칙 · etcd Raft 쿼럼 · kubelet / kube-proxy · Static Pods 동작 구조",
        1200, 720
    )
    # Left: kubectl / User
    s += f'''
  <!-- kubectl & Kubeconfig -->
  <rect x="28" y="250" width="165" height="200" rx="12" fill="#ffffff" stroke="#326ce5" stroke-width="2" filter="url(#shadow-md)"/>
  <rect x="28" y="250" width="165" height="32" rx="10" fill="url(#k8s-grad)"/>
  <text x="110" y="271" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">CLIENT / CLI</text>
  <text x="110" y="308" text-anchor="middle" class="font-sans card-title">kubectl / CI</text>
  <text x="110" y="328" text-anchor="middle" class="font-sans card-sub">~/.kube/config</text>
  <rect x="42" y="344" width="137" height="22" rx="5" fill="#eff6ff"/>
  <text x="110" y="359" text-anchor="middle" class="font-mono mono-lbl" fill="#1d4ed8">cluster / user / ctx</text>
  <text x="110" y="392" text-anchor="middle" class="font-sans small-txt">1. AuthN (x509/Token)</text>
  <text x="110" y="410" text-anchor="middle" class="font-sans small-txt">2. AuthZ (RBAC)</text>
  <text x="110" y="428" text-anchor="middle" class="font-sans small-txt">3. Admission Control</text>

  <!-- Arrow Client -> apiserver -->
  <line x1="193" y1="350" x2="255" y2="350" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>
  <text x="224" y="338" text-anchor="middle" class="font-mono badge-txt" fill="#1e40af">HTTPS :6443</text>

  <!-- CONTROL PLANE -->
  <rect x="260" y="108" width="440" height="585" rx="16" fill="#eff6ff" stroke="#3b82f6" stroke-width="2" stroke-dasharray="6,4"/>
  <rect x="278" y="122" width="240" height="28" rx="8" fill="#1e3a8a"/>
  <text x="398" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">CONTROL PLANE (마스터 노드)</text>
  {badge(530, 125, 152, "HA: 홀수 노드 권장", "#dbeafe", "#1e40af")}

  <!-- kube-apiserver -->
  {card(282, 168, 220, 360, "kube-apiserver", "유일한 클러스터 관문 (Stateless)", "모든 REST API 요청 처리 및 검증", "#326ce5", "#ffffff", "#326ce5", "port :6443 / HTTPS")}
  <text x="296" y="266" class="font-sans small-txt">• 인증 (x509, ServiceAccount)</text>
  <text x="296" y="286" class="font-sans small-txt">• 인가 (RBAC Role/ClusterRole)</text>
  <text x="296" y="306" class="font-sans small-txt">• 어드미션 (Mutating/Validating)</text>
  <text x="296" y="326" class="font-sans small-txt">• 유일하게 etcd와 직접 통신</text>
  <rect x="296" y="346" width="192" height="128" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
  <text x="392" y="366" text-anchor="middle" class="font-sans badge-txt" fill="#0f172a">Static Pod 관리 경로</text>
  <text x="392" y="386" text-anchor="middle" class="font-mono mono-lbl" fill="#b91c1c">/etc/kubernetes/manifests</text>
  <text x="392" y="408" text-anchor="middle" class="font-sans small-txt">kubelet이 inotify 감시하여</text>
  <text x="392" y="425" text-anchor="middle" class="font-sans small-txt">API 서버 없이도 제어 평면 구동</text>
  <text x="392" y="448" text-anchor="middle" class="font-mono mono-lbl" fill="#0369a1">apiserver / etcd / sched / cm</text>

  <!-- etcd -->
  {card(524, 168, 156, 122, "etcd (Key-Value)", "Raft 합의 분산 DB", "Quorum Q=⌊N/2⌋+1", "#7c3aed", "#faf5ff", "#8b5cf6", "etcdctl snapshot")}
  <line x1="502" y1="226" x2="522" y2="226" stroke="#7c3aed" stroke-width="2" marker-start="url(#arrow-purple)" marker-end="url(#arrow-purple)"/>

  <!-- kube-scheduler -->
  {card(524, 306, 156, 108, "kube-scheduler", "최적 노드 배치 결정", "Filtering ➔ Scoring", "#0d9488", "#f0fdfa", "#14b8a6", "Binding to Node")}
  <line x1="502" y1="358" x2="522" y2="358" stroke="#0d9488" stroke-width="2" marker-start="url(#arrow-emerald)" marker-end="url(#arrow-emerald)"/>

  <!-- kube-controller-manager -->
  {card(524, 430, 156, 112, "controller-manager", "Desired State 수렴", "Node / RS / Ep 루프", "#d97706", "#fffbeb", "#f59e0b", "Reconcile Loop")}
  <line x1="502" y1="482" x2="522" y2="482" stroke="#d97706" stroke-width="2" marker-start="url(#arrow-amber)" marker-end="url(#arrow-amber)"/>

  <!-- cloud-controller-manager -->
  {card(282, 550, 398, 124, "cloud-controller-manager & External Cloud API", "클라우드 인프라(AWS/GCP/Azure) 연동 제어 루프", "Node Lifecycle / LoadBalancer Service / Route Controller 분리", "#475569", "#ffffff", "#94a3b8", "Out-of-tree Cloud Provider")}

  <!-- WORKER NODE -->
  <rect x="742" y="108" width="430" height="585" rx="16" fill="#f0fdf4" stroke="#10b981" stroke-width="2"/>
  <rect x="760" y="122" width="225" height="28" rx="8" fill="#065f46"/>
  <text x="872" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">WORKER NODE (실행 노드)</text>
  {badge(996, 125, 156, "systemd cgroup 통합", "#dcfce7", "#065f46")}

  <!-- Arrows Control Plane -> Worker -->
  <line x1="502" y1="205" x2="762" y2="205" stroke="#326ce5" stroke-width="2.5" marker-start="url(#arrow-blue)" marker-end="url(#arrow-blue)"/>
  <text x="721" y="195" text-anchor="middle" class="font-mono badge-txt" fill="#1e40af">Watch</text>

  <!-- kubelet -->
  {card(764, 168, 190, 140, "kubelet (Node Agent)", "OS systemd 데몬 실행", "PodSpec 수신 및 헬스체크", "#059669", "#ffffff", "#10b981", "systemctl status kubelet")}

  <!-- kube-proxy -->
  {card(970, 168, 182, 140, "kube-proxy", "Service VIP ➔ Pod IP", "iptables / IPVS 규칙 관리", "#0284c7", "#ffffff", "#0ea5e9", "L4 Load Balancing")}
  <line x1="502" y1="245" x2="968" y2="245" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arrow-blue)"/>

  <!-- CRI / CNI / CSI Bar -->
  <rect x="764" y="328" width="388" height="90" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#shadow-sm)"/>
  <text x="780" y="350" class="font-sans card-title">노드 런타임 &amp; 표준 플러그인 인터페이스</text>
  <rect x="780" y="362" width="112" height="42" rx="6" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="836" y="380" text-anchor="middle" class="font-sans badge-txt" fill="#1e40af">CRI (containerd)</text>
  <text x="836" y="396" text-anchor="middle" class="font-mono badge-txt" fill="#475569">crictl ps -a</text>

  <rect x="902" y="362" width="114" height="42" rx="6" fill="#ecfeff" stroke="#67e8f9"/>
  <text x="959" y="380" text-anchor="middle" class="font-sans badge-txt" fill="#0e7490">CNI (네트워크)</text>
  <text x="959" y="396" text-anchor="middle" class="font-mono badge-txt" fill="#475569">Calico / Cilium</text>

  <rect x="1026" y="362" width="112" height="42" rx="6" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="1082" y="380" text-anchor="middle" class="font-sans badge-txt" fill="#5b21b6">CSI (스토리지)</text>
  <text x="1082" y="396" text-anchor="middle" class="font-mono badge-txt" fill="#475569">EBS / NFS</text>

  <line x1="855" y1="308" x2="855" y2="326" stroke="#059669" stroke-width="2" marker-end="url(#arrow-emerald)"/>

  <!-- Running Pods -->
  <rect x="764" y="438" width="388" height="236" rx="12" fill="#ffffff" stroke="#10b981" stroke-width="1.5" filter="url(#shadow-sm)"/>
  <text x="780" y="464" class="font-sans card-title">실행 중인 워크로드 (Pods) &amp; 디버깅</text>

  <rect x="782" y="480" width="168" height="106" rx="8" fill="#f8fafc" stroke="#3b82f6" stroke-width="1.5"/>
  <text x="866" y="502" text-anchor="middle" class="font-sans card-title">Pod A (IP: 10.244.1.5)</text>
  <rect x="796" y="514" width="64" height="32" rx="5" fill="#dbeafe"/>
  <text x="828" y="534" text-anchor="middle" class="font-sans badge-txt" fill="#1e40af">App</text>
  <rect x="872" y="514" width="64" height="32" rx="5" fill="#fef3c7"/>
  <text x="904" y="534" text-anchor="middle" class="font-sans badge-txt" fill="#b45309">Sidecar</text>
  <text x="866" y="570" text-anchor="middle" class="font-mono badge-txt" fill="#475569">Pause + shared netns</text>

  <rect x="966" y="480" width="168" height="106" rx="8" fill="#f8fafc" stroke="#10b981" stroke-width="1.5"/>
  <text x="1050" y="502" text-anchor="middle" class="font-sans card-title">Pod B (IP: 10.244.1.8)</text>
  <rect x="984" y="514" width="132" height="32" rx="5" fill="#dcfce7"/>
  <text x="1050" y="534" text-anchor="middle" class="font-sans badge-txt" fill="#065f46">DaemonSet / App</text>
  <text x="1050" y="570" text-anchor="middle" class="font-mono badge-txt" fill="#475569">CNI Pod IP (No NAT)</text>

  <rect x="782" y="600" width="352" height="58" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="958" y="622" text-anchor="middle" class="font-sans badge-txt" fill="#b91c1c">⚠️ CKA 핵심 규칙: API 서버 장애 시 kubectl 사용 불가</text>
  <text x="958" y="642" text-anchor="middle" class="font-mono mono-lbl" fill="#7f1d1d">crictl ps -a  |  crictl logs &lt;id&gt;  |  journalctl -u kubelet</text>
'''
    write_svg("01-k8s-cluster-architecture.svg", s)


# ---------------------------------------------------------------------------
# 2. Pod Internals & Workload Controllers
# ---------------------------------------------------------------------------
def build_02():
    s = svg_header(
        "Fig 2. 파드 내부 컨테이너 패턴과 5대 워크로드 컨트롤러",
        "Init Container 선행 완료 ➔ Main + Sidecar 공존(localhost · emptyDir) 및 Deployment / DaemonSet / StatefulSet / Job 비교",
        1200, 720
    )
    # Left Panel: Pod Internals
    s += f'''
  <rect x="28" y="108" width="540" height="584" rx="16" fill="#eff6ff" stroke="#3b82f6" stroke-width="2"/>
  <rect x="48" y="122" width="260" height="28" rx="8" fill="#1e3a8a"/>
  <text x="178" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">POD INTERNALS (파드 내부 구조)</text>
  {badge(322, 125, 224, "공유 Network NS · IP · IPC · Volumes", "#dbeafe", "#1e40af")}

  <!-- Init Container Stage -->
  <rect x="52" y="170" width="492" height="122" rx="12" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.5" filter="url(#shadow-sm)"/>
  <text x="72" y="196" class="font-sans card-title">1단계: Init Containers (초기화 컨테이너 — 순차 실행 후 종료)</text>
  <rect x="72" y="212" width="190" height="58" rx="8" fill="#ffffff" stroke="#f59e0b"/>
  <text x="167" y="236" text-anchor="middle" class="font-sans card-title">init-db-check</text>
  <text x="167" y="255" text-anchor="middle" class="font-mono mono-lbl" fill="#b45309">until nc -z db 3306</text>

  <line x1="262" y1="241" x2="296" y2="241" stroke="#d97706" stroke-width="2.5" marker-end="url(#arrow-amber)"/>

  <rect x="302" y="212" width="222" height="58" rx="8" fill="#ffffff" stroke="#f59e0b"/>
  <text x="413" y="236" text-anchor="middle" class="font-sans card-title">init-config-fetch</text>
  <text x="413" y="255" text-anchor="middle" class="font-sans small-txt">실패 시 Main 절대 미기동</text>

  <!-- Arrow down -->
  <line x1="298" y1="292" x2="298" y2="328" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>
  <text x="395" y="315" class="font-sans badge-txt" fill="#1e40af">모든 Init Exit 0 완료 후 기동</text>

  <!-- Main + Sidecar Containers -->
  <rect x="52" y="334" width="492" height="232" rx="12" fill="#ffffff" stroke="#326ce5" stroke-width="2" filter="url(#shadow-sm)"/>
  <text x="72" y="360" class="font-sans card-title">2단계: Main + Multi-Container (동시 실행 · localhost 통신)</text>

  <rect x="72" y="378" width="206" height="106" rx="10" fill="#dbeafe" stroke="#3b82f6"/>
  <text x="175" y="404" text-anchor="middle" class="font-sans card-title">Main App Container</text>
  <text x="175" y="424" text-anchor="middle" class="font-sans small-txt">웹 서버 / 비즈니스 로직</text>
  <text x="175" y="446" text-anchor="middle" class="font-mono mono-lbl" fill="#1e40af">mount: /var/log/app</text>
  <text x="175" y="466" text-anchor="middle" class="font-mono mono-lbl" fill="#1e40af">port: :8080 (Pause IP)</text>

  <line x1="278" y1="431" x2="316" y2="431" stroke="#326ce5" stroke-width="2" marker-start="url(#arrow-blue)" marker-end="url(#arrow-blue)"/>
  <text x="297" y="421" text-anchor="middle" class="font-mono badge-txt" fill="#1e40af">127.0.0.1</text>

  <rect x="320" y="378" width="206" height="106" rx="10" fill="#ecfeff" stroke="#06b6d4"/>
  <text x="423" y="404" text-anchor="middle" class="font-sans card-title">Sidecar / Adapter</text>
  <text x="423" y="424" text-anchor="middle" class="font-sans small-txt">로그 수집 · 프록시 · 포맷 변환</text>
  <text x="423" y="446" text-anchor="middle" class="font-mono mono-lbl" fill="#0e7490">mount: /var/log/app</text>
  <text x="423" y="466" text-anchor="middle" class="font-mono mono-lbl" fill="#0e7490">tail -n+1 -F app.log</text>

  <!-- emptyDir shared volume -->
  <rect x="115" y="502" width="366" height="46" rx="8" fill="#f1f5f9" stroke="#64748b" stroke-dasharray="4,3"/>
  <text x="298" y="523" text-anchor="middle" class="font-sans card-title">공유 emptyDir 볼륨 (파드 삭제 시 소멸)</text>
  <text x="298" y="540" text-anchor="middle" class="font-mono mono-lbl" fill="#475569">volumes: [{{ name: shared-logs, emptyDir: {{}} }}]</text>

  <!-- Lifecycle Hooks & Ephemeral Debug -->
  <rect x="52" y="582" width="492" height="90" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="72" y="606" class="font-sans card-title">컨테이너 수명주기 훅 &amp; 임시 디버그 컨테이너</text>
  <text x="72" y="628" class="font-sans small-txt">• <tspan class="font-mono" fill="#1e40af">postStart / preStop</tspan>: 기동 직후 초기화 및 SIGTERM 전 우아한 종료 대기</text>
  <text x="72" y="650" class="font-sans small-txt">• <tspan class="font-mono" fill="#0d9488">kubectl debug -it pod --image=busybox</tspan>: Distroless 파드에 Ephemeral 컨테이너 주입</text>

  <!-- Right Panel: Workload Controllers -->
  <rect x="592" y="108" width="580" height="584" rx="16" fill="#f8fafc" stroke="#94a3b8" stroke-width="2"/>
  <rect x="612" y="122" width="320" height="28" rx="8" fill="#0f172a"/>
  <text x="772" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">WORKLOAD CONTROLLERS (5대 컨트롤러)</text>

  <!-- 1. Deployment -->
  {card(612, 168, 540, 114, "1. Deployment ➔ ReplicaSet ➔ Stateless Pods", "선언적 무중단 롤링 업데이트 & 리비전 롤백 (가장 기본)", "", "#326ce5", "#ffffff", "#3b82f6", "maxSurge / maxUnavailable  |  kubectl rollout undo --to-revision=1")}
  <rect x="985" y="182" width="44" height="26" rx="5" fill="#dbeafe"/><text x="1007" y="199" text-anchor="middle" class="font-mono badge-txt" fill="#1e40af">v1</text>
  <text x="1038" y="199" class="font-sans card-title" fill="#326ce5">➔</text>
  <rect x="1056" y="182" width="76" height="26" rx="5" fill="#dcfce7"/><text x="1094" y="199" text-anchor="middle" class="font-mono badge-txt" fill="#065f46">v2 Live</text>

  <!-- 2. DaemonSet -->
  {card(612, 296, 540, 114, "2. DaemonSet (모든 노드당 정확히 1개 파드)", "로그 수집(Fluent Bit), 모니터링(Node Exporter), CNI 데몬 배포", "", "#0d9488", "#ffffff", "#14b8a6", "replicas 필드 없음!  |  마스터 배포 시 control-plane Toleration 필수")}
  <rect x="964" y="310" width="54" height="28" rx="5" fill="#ccfbf1"/><text x="991" y="328" text-anchor="middle" class="font-mono badge-txt" fill="#0f766e">N1:1</text>
  <rect x="1024" y="310" width="54" height="28" rx="5" fill="#ccfbf1"/><text x="1051" y="328" text-anchor="middle" class="font-mono badge-txt" fill="#0f766e">N2:1</text>
  <rect x="1084" y="310" width="54" height="28" rx="5" fill="#ccfbf1"/><text x="1111" y="328" text-anchor="middle" class="font-mono badge-txt" fill="#0f766e">N3:1</text>

  <!-- 3. StatefulSet -->
  {card(612, 424, 540, 122, "3. StatefulSet (서수 인덱스 & 영구 PVC)", "DB 클러스터(MySQL/Kafka) · 순차 생성/종료 · Headless 필수 결합", "", "#7c3aed", "#ffffff", "#8b5cf6", "serviceName (clusterIP: None)  |  volumeClaimTemplates -> web-0, web-1")}
  <rect x="954" y="438" width="58" height="28" rx="5" fill="#ede9fe"/><text x="983" y="456" text-anchor="middle" class="font-mono badge-txt" fill="#5b21b6">db-0</text>
  <rect x="1020" y="438" width="58" height="28" rx="5" fill="#ede9fe"/><text x="1049" y="456" text-anchor="middle" class="font-mono badge-txt" fill="#5b21b6">db-1</text>
  <rect x="1086" y="438" width="58" height="28" rx="5" fill="#ede9fe"/><text x="1115" y="456" text-anchor="middle" class="font-mono badge-txt" fill="#5b21b6">db-2</text>

  <!-- 4. Job & CronJob -->
  {card(612, 560, 540, 114, "4. Job & CronJob (일회성 및 주기적 배치 작업)", "지정 횟수 완료(completions)까지 실행 · parallel · backoffLimit", "", "#d97706", "#ffffff", "#f59e0b", "restartPolicy: OnFailure/Never (Always 불가)  |  concurrencyPolicy: Forbid")}
'''
    write_svg("02-pod-lifecycle-workloads.svg", s)


# ---------------------------------------------------------------------------
# 3. Scheduling, Taints/Tolerations, Affinity & QoS
# ---------------------------------------------------------------------------
def build_03():
    s = svg_header(
        "Fig 3. 파드 스케줄링 파이프라인 · Taints & Affinity · QoS 퇴거 우선순위",
        "kube-scheduler Filtering/Scoring · 노드 테인트와 파드 톨러레이션 · Hard/Soft Affinity · Cordon/Drain · QoS 3등급",
        1200, 720
    )
    s += f'''
  <!-- Top Scheduler Pipeline -->
  <rect x="28" y="106" width="1144" height="108" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5" filter="url(#shadow-sm)"/>
  <text x="48" y="132" class="font-sans sec-title" fill="#1e40af">KUBE-SCHEDULER 배치 파이프라인 (Pending Pod ➔ Bound Node)</text>

  <rect x="48" y="146" width="210" height="50" rx="8" fill="#fef3c7" stroke="#f59e0b"/>
  <text x="153" y="168" text-anchor="middle" class="font-sans card-title">Pending Pod</text>
  <text x="153" y="186" text-anchor="middle" class="font-mono mono-lbl" fill="#b45309">spec.nodeName == ""</text>

  <line x1="258" y1="171" x2="310" y2="171" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  <rect x="316" y="146" width="250" height="50" rx="8" fill="#eff6ff" stroke="#3b82f6"/>
  <text x="441" y="168" text-anchor="middle" class="font-sans card-title">1. Filtering (예선 통과)</text>
  <text x="441" y="186" text-anchor="middle" class="font-sans small-txt">Requests · Taints · NodeSelector 확인</text>

  <line x1="566" y1="171" x2="618" y2="171" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  <rect x="624" y="146" width="250" height="50" rx="8" fill="#f0fdfa" stroke="#14b8a6"/>
  <text x="749" y="168" text-anchor="middle" class="font-sans card-title">2. Scoring (본선 점수화)</text>
  <text x="749" y="186" text-anchor="middle" class="font-sans small-txt">Preferred Affinity · 리소스 균형 점수</text>

  <line x1="874" y1="171" x2="926" y2="171" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  <rect x="932" y="146" width="220" height="50" rx="8" fill="#dcfce7" stroke="#10b981"/>
  <text x="1042" y="168" text-anchor="middle" class="font-sans card-title">3. Binding (노드 확정)</text>
  <text x="1042" y="186" text-anchor="middle" class="font-mono mono-lbl" fill="#065f46">spec.nodeName 우회 시 즉시</text>

  <!-- Panel 1: Taints & Tolerations -->
  <rect x="28" y="232" width="370" height="460" rx="14" fill="#fff1f2" stroke="#fb7185" stroke-width="1.8"/>
  <rect x="46" y="246" width="240" height="28" rx="8" fill="#be123c"/>
  <text x="166" y="265" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">1. TAINTS &amp; TOLERATIONS</text>

  <rect x="48" y="290" width="330" height="104" rx="10" fill="#ffffff" stroke="#fda4af"/>
  <text x="64" y="314" class="font-sans card-title">Worker Node (Taint: 밀어내기)</text>
  <text x="64" y="335" class="font-mono mono-lbl" fill="#be123c">kubectl taint nodes n1 gpu=true:NoSchedule</text>
  <text x="64" y="357" class="font-sans small-txt">• NoSchedule: 신규 배정 금지</text>
  <text x="64" y="375" class="font-sans small-txt">• PreferNoSchedule: 가급적 회피 / • NoExecute: 축출</text>

  <!-- Normal Pod rejected -->
  <rect x="48" y="412" width="154" height="106" rx="10" fill="#ffffff" stroke="#ef4444" stroke-width="1.5"/>
  <text x="125" y="438" text-anchor="middle" class="font-sans card-title">일반 Pod</text>
  <text x="125" y="458" text-anchor="middle" class="font-sans small-txt">Toleration 없음</text>
  <rect x="64" y="474" width="122" height="28" rx="6" fill="#fee2e2"/>
  <text x="125" y="492" text-anchor="middle" class="font-sans badge-txt" fill="#dc2626">❌ 스케줄 거부</text>

  <!-- Tolerant Pod allowed -->
  <rect x="224" y="412" width="154" height="106" rx="10" fill="#ffffff" stroke="#10b981" stroke-width="1.5"/>
  <text x="301" y="438" text-anchor="middle" class="font-sans card-title">허용된 Pod</text>
  <text x="301" y="458" text-anchor="middle" class="font-mono mono-lbl" fill="#065f46">tolerations: gpu</text>
  <rect x="236" y="474" width="130" height="28" rx="6" fill="#dcfce7"/>
  <text x="301" y="492" text-anchor="middle" class="font-sans badge-txt" fill="#059669">✅ 배치 허용</text>

  <rect x="48" y="534" width="330" height="140" rx="10" fill="#ffffff" stroke="#e2e8f0"/>
  <text x="64" y="558" class="font-sans card-title">⚠️ CKA 핵심 함정: Toleration은 허가증!</text>
  <text x="64" y="580" class="font-sans small-txt">Toleration이 있다고 해당 노드에 100% 배치되는</text>
  <text x="64" y="598" class="font-sans small-txt">것이 아님(일반 노드에도 갈 수 있음).</text>
  <text x="64" y="622" class="font-sans small-txt">특정 노드에 끌어당기려면 <tspan class="font-mono" fill="#1e40af">nodeAffinity</tspan>와</text>
  <text x="64" y="640" class="font-sans small-txt">반드시 함께 조합해야 함.</text>

  <!-- Panel 2: NodeAffinity & PodAntiAffinity -->
  <rect x="415" y="232" width="370" height="460" rx="14" fill="#eff6ff" stroke="#60a5fa" stroke-width="1.8"/>
  <rect x="433" y="246" width="265" height="28" rx="8" fill="#1d4ed8"/>
  <text x="565" y="265" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">2. AFFINITY &amp; TOPOLOGY SPREAD</text>

  {card(435, 290, 330, 124, "NodeAffinity (파드가 노드를 선택)", "Hard: requiredDuringScheduling... (미충족 시 Pending)", "Soft: preferredDuringScheduling... (미충족 시 타노드 배치)", "#326ce5", "#ffffff", "#93c5fd", "operator: In / NotIn / Exists / Gt")}

  {card(435, 428, 330, 124, "PodAntiAffinity (고가용성 분산 배치)", "같은 앱 파드를 서로 다른 노드/AZ로 격리 배치", "topologyKey: kubernetes.io/hostname", "#7c3aed", "#ffffff", "#c4b5fd", "TopologySpreadConstraints: maxSkew")}

  {card(435, 566, 330, 108, "노드 유지보수: Cordon vs Drain", "cordon: 신규 파드 유입만 차단 (기존 유지)", "drain: 기존 파드 안전 퇴거 (--ignore-daemonsets)", "#0f766e", "#ffffff", "#5eead4", "kubectl uncordon <node> 로 복귀")}

  <!-- Panel 3: QoS Eviction Order & Priority -->
  <rect x="802" y="232" width="370" height="460" rx="14" fill="#f0fdf4" stroke="#34d399" stroke-width="1.8"/>
  <rect x="820" y="246" width="265" height="28" rx="8" fill="#047857"/>
  <text x="952" y="265" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">3. QOS CLASS &amp; EVICTION ORDER</text>

  <rect x="822" y="290" width="330" height="92" rx="10" fill="#fef2f2" stroke="#ef4444" stroke-width="1.8"/>
  <text x="838" y="315" class="font-sans card-title" fill="#b91c1c">1순위 퇴거: BestEffort (가장 먼저 축출)</text>
  <text x="838" y="336" class="font-sans small-txt">모든 컨테이너에 requests / limits 전혀 미지정</text>
  <text x="838" y="362" class="font-mono mono-lbl" fill="#991b1b">노드 메모리 고갈(OOM) 시 최우선 희생양</text>

  <rect x="822" y="398" width="330" height="92" rx="10" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.8"/>
  <text x="838" y="423" class="font-sans card-title" fill="#b45309">2순위 퇴거: Burstable (중간 등급)</text>
  <text x="838" y="444" class="font-sans small-txt">requests &lt; limits 이거나 일부 컨테이너만 설정</text>
  <text x="838" y="470" class="font-mono mono-lbl" fill="#92400e">requests 초과 사용량 비율 순으로 퇴거</text>

  <rect x="822" y="506" width="330" height="96" rx="10" fill="#dcfce7" stroke="#10b981" stroke-width="2"/>
  <text x="838" y="531" class="font-sans card-title" fill="#065f46">최후 보호: Guaranteed (최고 신뢰 등급)</text>
  <text x="838" y="552" class="font-sans small-txt">모든 컨테이너의 CPU/Memory requests == limits</text>
  <text x="838" y="578" class="font-mono mono-lbl" fill="#065f46">시스템 데몬 외 파드 중 마지막까지 보호</text>

  <rect x="822" y="616" width="330" height="58" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <text x="987" y="640" text-anchor="middle" class="font-sans card-title">PriorityClass &amp; Preemption (선점)</text>
  <text x="987" y="658" text-anchor="middle" class="font-sans small-txt">높은 Priority 파드 배치 시 낮은 파드 선점 축출</text>
'''
    write_svg("03-scheduling-taints-affinity.svg", s)


# ---------------------------------------------------------------------------
# 4. Services, Ingress, CoreDNS & NetworkPolicy
# ---------------------------------------------------------------------------
def build_04():
    s = svg_header(
        "Fig 4. 서비스 4대 타입 · Ingress L7 라우팅 · CoreDNS · NetworkPolicy",
        "외부 트래픽 인입 ➔ Ingress TLS/Path Rewrite ➔ kube-proxy(iptables/IPVS) ➔ Endpoints ➔ 방화벽 격리 구조",
        1200, 720
    )
    s += f'''
  <!-- External Traffic -->
  <rect x="28" y="250" width="135" height="175" rx="12" fill="#ffffff" stroke="#0f172a" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="95" y="286" text-anchor="middle" class="font-sans card-title">External Client</text>
  <text x="95" y="308" text-anchor="middle" class="font-sans small-txt">Browser / API</text>
  <rect x="42" y="324" width="107" height="24" rx="5" fill="#eff6ff"/>
  <text x="95" y="340" text-anchor="middle" class="font-mono mono-lbl" fill="#1e40af">HTTPS :443</text>
  <text x="95" y="372" text-anchor="middle" class="font-mono badge-txt" fill="#475569">api.company.com</text>
  <text x="95" y="392" text-anchor="middle" class="font-mono badge-txt" fill="#475569">/v1/orders</text>

  <line x1="163" y1="336" x2="210" y2="336" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  <!-- Ingress Controller -->
  <rect x="216" y="190" width="215" height="295" rx="14" fill="#eff6ff" stroke="#326ce5" stroke-width="2" filter="url(#shadow-md)"/>
  <rect x="216" y="190" width="215" height="32" rx="10" fill="url(#k8s-grad)"/>
  <text x="323" y="211" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">L7 INGRESS / GATEWAY</text>
  <text x="323" y="246" text-anchor="middle" class="font-sans card-title">Ingress Controller</text>
  <text x="323" y="266" text-anchor="middle" class="font-sans small-txt">(Nginx / Traefik / Envoy)</text>
  <rect x="232" y="282" width="183" height="58" rx="8" fill="#ffffff" stroke="#93c5fd"/>
  <text x="323" y="304" text-anchor="middle" class="font-sans badge-txt" fill="#1e40af">TLS 종료 (spec.tls)</text>
  <text x="323" y="324" text-anchor="middle" class="font-mono mono-lbl" fill="#475569">Secret: tls.crt + tls.key</text>

  <rect x="232" y="352" width="183" height="62" rx="8" fill="#ffffff" stroke="#93c5fd"/>
  <text x="323" y="374" text-anchor="middle" class="font-sans badge-txt" fill="#0f766e">Path &amp; Host Routing</text>
  <text x="323" y="394" text-anchor="middle" class="font-mono mono-lbl" fill="#475569">Prefix vs Exact | rewrite</text>

  <rect x="232" y="426" width="183" height="44" rx="8" fill="#fef3c7" stroke="#f59e0b"/>
  <text x="323" y="452" text-anchor="middle" class="font-sans badge-txt" fill="#92400e">차세대: Gateway + HTTPRoute</text>

  <!-- CoreDNS Top Bar -->
  <rect x="466" y="108" width="706" height="86" rx="12" fill="#ecfeff" stroke="#06b6d4" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="486" y="135" class="font-sans card-title" fill="#0e7490">CoreDNS 클러스터 내부 DNS (kube-system · Corefile · UDP/TCP :53)</text>
  <text x="486" y="158" class="font-mono mono-lbl" fill="#0f172a">Service FQDN: &lt;svc&gt;.&lt;ns&gt;.svc.cluster.local   |   Pod FQDN: &lt;10-244-1-5&gt;.&lt;ns&gt;.pod.cluster.local</text>
  <text x="486" y="178" class="font-sans small-txt">• Headless(clusterIP: None) 조회 시 VIP 대신 개별 파드 IP 목록 A-레코드 직접 반환 · ExternalName은 CNAME 반환</text>

  <!-- Services Column -->
  <line x1="431" y1="265" x2="464" y2="265" stroke="#326ce5" stroke-width="2" marker-end="url(#arrow-blue)"/>
  <line x1="431" y1="365" x2="464" y2="365" stroke="#0d9488" stroke-width="2" marker-end="url(#arrow-emerald)"/>

  {card(468, 212, 240, 102, "ClusterIP (기본 VIP)", "클러스터 내부 단일 가상 IP", "port (VIP) ➔ targetPort (Pod)", "#326ce5", "#ffffff", "#3b82f6", "kube-proxy: iptables / IPVS")}
  {card(468, 326, 240, 102, "NodePort / LoadBalancer", "모든 노드 물리 포트 외부 개방", "범위: 30000 ~ 32767", "#0d9488", "#ffffff", "#14b8a6", "externalTrafficPolicy: Local")}
  {card(468, 440, 240, 102, "Headless & Manual EP", "clusterIP: None (VIP 미할당)", "셀렉터 없음 ➔ 수동 Endpoints", "#7c3aed", "#ffffff", "#8b5cf6", "StatefulSet 필수 결합")}

  <!-- Endpoints / kube-proxy -->
  <line x1="708" y1="263" x2="758" y2="320" stroke="#326ce5" stroke-width="2" marker-end="url(#arrow-blue)"/>
  <line x1="708" y1="377" x2="758" y2="355" stroke="#0d9488" stroke-width="2" marker-end="url(#arrow-emerald)"/>
  <line x1="708" y1="491" x2="758" y2="491" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrow-purple)"/>

  <rect x="764" y="218" width="160" height="318" rx="12" fill="#ffffff" stroke="#475569" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="844" y="248" text-anchor="middle" class="font-sans card-title">Endpoints &amp;</text>
  <text x="844" y="266" text-anchor="middle" class="font-sans card-title">EndpointSlice</text>
  <text x="844" y="294" text-anchor="middle" class="font-sans small-txt">Ready=True 파드만</text>
  <text x="844" y="312" text-anchor="middle" class="font-sans small-txt">실시간 IP 매핑 유지</text>
  <rect x="778" y="330" width="132" height="58" rx="6" fill="#f1f5f9"/>
  <text x="844" y="352" text-anchor="middle" class="font-mono badge-txt" fill="#0f172a">kubectl get ep</text>
  <text x="844" y="372" text-anchor="middle" class="font-sans small-txt">비어있으면 라벨/프로브</text>
  <rect x="778" y="402" width="132" height="62" rx="6" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="844" y="424" text-anchor="middle" class="font-sans badge-txt" fill="#b91c1c">Readiness 실패 시</text>
  <text x="844" y="444" text-anchor="middle" class="font-sans small-txt">엔드포인트 즉시 제외</text>
  <text x="844" y="498" text-anchor="middle" class="font-sans small-txt">sessionAffinity:</text>
  <text x="844" y="516" text-anchor="middle" class="font-mono mono-lbl" fill="#1e40af">ClientIP</text>

  <!-- NetworkPolicy Firewall + Target Pods -->
  <line x1="924" y1="340" x2="964" y2="340" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  <rect x="968" y="218" width="204" height="318" rx="14" fill="#fef2f2" stroke="#dc2626" stroke-width="2" stroke-dasharray="6,3"/>
  <rect x="984" y="232" width="172" height="28" rx="6" fill="#dc2626"/>
  <text x="1070" y="251" text-anchor="middle" class="font-sans badge-txt" fill="#ffffff">🛡️ NetworkPolicy 방화벽</text>

  <rect x="984" y="274" width="172" height="72" rx="8" fill="#ffffff" stroke="#10b981" stroke-width="1.5"/>
  <text x="1070" y="298" text-anchor="middle" class="font-sans card-title">web-0 (10.244.1.5)</text>
  <text x="1070" y="318" text-anchor="middle" class="font-mono mono-lbl" fill="#065f46">targetPort: 8080</text>
  <text x="1070" y="335" text-anchor="middle" class="font-sans small-txt">Ingress 허용 규칙 일치</text>

  <rect x="984" y="360" width="172" height="72" rx="8" fill="#ffffff" stroke="#10b981" stroke-width="1.5"/>
  <text x="1070" y="384" text-anchor="middle" class="font-sans card-title">db-0 (10.244.2.9)</text>
  <text x="1070" y="404" text-anchor="middle" class="font-mono mono-lbl" fill="#065f46">Default Deny + 허용</text>
  <text x="1070" y="421" text-anchor="middle" class="font-sans small-txt">Egress Port 53 DNS 필수</text>

  <rect x="984" y="446" width="172" height="72" rx="8" fill="#ffffff" stroke="#fca5a5"/>
  <text x="1070" y="468" text-anchor="middle" class="font-sans badge-txt" fill="#b91c1c">AND vs OR 셀렉터 구분</text>
  <text x="1070" y="488" text-anchor="middle" class="font-sans small-txt">동일 블록(- 1개): AND</text>
  <text x="1070" y="505" class="font-sans small-txt" text-anchor="middle">별도 대시(- 2개): OR</text>

  <!-- Bottom Network Summary Bar -->
  <rect x="28" y="560" width="1144" height="132" rx="12" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="588" class="font-sans card-title">📌 CKA 네트워킹 핵심 판별 포인트</text>
  <text x="48" y="614" class="font-sans small-txt">1. <tspan class="font-mono" fill="#1e40af">CNI 필수</tspan>: NetworkPolicy는 Calico/Cilium 등 정책 지원 CNI가 있어야 동작 (Flannel 단독 사용 시 규칙이 무시됨).</text>
  <text x="48" y="638" class="font-sans small-txt">2. <tspan class="font-mono" fill="#b91c1c">Egress 차단 시 DNS 주의</tspan>: Default Deny Egress 적용 시 CoreDNS(UDP/TCP 53) 허용 규칙을 반드시 추가해야 서비스 이름 해석 가능.</text>
  <text x="48" y="662" class="font-sans small-txt">3. <tspan class="font-mono" fill="#0f766e">ipBlock except</tspan>: 특정 CIDR 대역(예: 10.0.0.0/8) 허용 시 내부 예외 대역(except: [10.0.1.0/24]) 제외 가능.</text>
'''
    write_svg("04-services-ingress-networking.svg", s)


# ---------------------------------------------------------------------------
# 5. Storage Architecture (PV, PVC, StorageClass & CSI)
# ---------------------------------------------------------------------------
def build_05():
    s = svg_header(
        "Fig 5. 스토리지 수명주기: StorageClass 동적 프로비저닝 · PV/PVC 바인딩 · CSI",
        "WaitForFirstConsumer 토폴로지 안전 바인딩 · AccessModes(RWO/ROX/RWX) · ReclaimPolicy(Retain/Delete) · subPath & Finalizer",
        1200, 720
    )
    s += f'''
  <!-- Top: Dynamic Provisioning Flow -->
  <rect x="28" y="108" width="1144" height="248" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.8"/>
  <rect x="48" y="122" width="350" height="28" rx="8" fill="#1e3a8a"/>
  <text x="223" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">동적 프로비저닝 &amp; WaitForFirstConsumer</text>

  {card(48, 168, 240, 164, "1. PVC (사용자 요청서)", "네임스페이스 단위 리소스", "용량(storage) & 접근모드 요청", "#326ce5", "#ffffff", "#3b82f6", "storageClassName: fast-ssd")}
  <line x1="288" y1="250" x2="334" y2="250" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  {card(340, 168, 255, 164, "2. StorageClass (템플릿)", "provisioner & 파라미터 정의", "WaitForFirstConsumer 권장:", "#4f46e5", "#ffffff", "#6366f1", "allowVolumeExpansion: true")}
  <text x="354" y="264" class="font-sans small-txt" fill="#4338ca">파드가 노드에 스케줄될 때까지</text>
  <text x="354" y="282" class="font-sans small-txt" fill="#4338ca">디스크 생성을 지연해 AZ 불일치 방지</text>

  <line x1="595" y1="250" x2="640" y2="250" stroke="#4f46e5" stroke-width="2.5" marker-end="url(#arrow-purple)"/>

  {card(646, 168, 235, 164, "3. CSI Driver / Provisioner", "Out-of-tree 스토리지 표준", "클라우드 볼륨 API 자동 호출", "#0d9488", "#ffffff", "#14b8a6", "Controller + Node DaemonSet")}
  <line x1="881" y1="250" x2="926" y2="250" stroke="#0d9488" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  {card(932, 168, 220, 164, "4. PersistentVolume (PV)", "클러스터 전역 실제 디스크", "1:1 Bound 상태로 연결 완료", "#059669", "#ffffff", "#10b981", "Available ➔ Bound ➔ Released")}

  <!-- Bottom Left: Binding Criteria & AccessModes -->
  <rect x="28" y="376" width="560" height="316" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="406" class="font-sans card-title">PV ↔ PVC 바인딩 3대 필수 조건 &amp; AccessModes</text>

  <rect x="48" y="422" width="520" height="72" rx="8" fill="#f8fafc" stroke="#94a3b8"/>
  <text x="64" y="446" class="font-sans badge-txt" fill="#1e40af">✅ 바인딩 매칭 3원칙 (1개라도 불일치 시 PVC Pending!)</text>
  <text x="64" y="470" class="font-sans small-txt">① <tspan class="font-mono">storageClassName</tspan> 완전 일치   ② <tspan class="font-mono">accessModes</tspan> 호환   ③ <tspan class="font-mono">PV 용량 ≥ PVC 요청량</tspan></text>

  <rect x="48" y="510" width="252" height="74" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="64" y="534" class="font-sans card-title">RWO (ReadWriteOnce)</text>
  <text x="64" y="554" class="font-sans small-txt">단일 노드에서만 읽기/쓰기 마운트</text>
  <text x="64" y="572" class="font-mono mono-lbl" fill="#1e40af">AWS EBS / GCE PD (블록)</text>

  <rect x="316" y="510" width="252" height="74" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="332" y="534" class="font-sans card-title">RWX (ReadWriteMany)</text>
  <text x="332" y="554" class="font-sans small-txt">여러 노드가 동시에 읽기/쓰기 공유</text>
  <text x="332" y="572" class="font-mono mono-lbl" fill="#0f766e">NFS / AWS EFS / CephFS</text>

  <rect x="48" y="596" width="252" height="74" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="64" y="620" class="font-sans card-title">ROX &amp; RWOP</text>
  <text x="64" y="640" class="font-sans small-txt">ROX: 다수 노드 읽기전용</text>
  <text x="64" y="658" class="font-sans small-txt">RWOP: 클러스터 내 단 1개 파드 전용</text>

  <rect x="316" y="596" width="252" height="74" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="332" y="620" class="font-sans card-title">온라인 용량 확장 &amp; 스냅샷</text>
  <text x="332" y="640" class="font-sans small-txt">PVC 용량 상향만 가능 (축소 불가!)</text>
  <text x="332" y="658" class="font-mono mono-lbl" fill="#b45309">VolumeSnapshot 복원 지원</text>

  <!-- Bottom Right: ReclaimPolicy, subPath, Finalizer -->
  <rect x="608" y="376" width="564" height="316" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="628" y="406" class="font-sans card-title">ReclaimPolicy · subPath 마운트 · PVC 보호(Finalizer)</text>

  <rect x="628" y="422" width="254" height="122" rx="10" fill="#f0fdf4" stroke="#10b981"/>
  <text x="644" y="446" class="font-sans card-title" fill="#065f46">Retain (데이터 보존)</text>
  <text x="644" y="468" class="font-sans small-txt">PVC 삭제 시 PV가 <tspan class="font-mono">Released</tspan></text>
  <text x="644" y="486" class="font-sans small-txt">상태로 전환되어 데이터 유지.</text>
  <text x="644" y="506" class="font-sans small-txt">재사용하려면 <tspan class="font-mono">claimRef</tspan> 삭제.</text>
  <text x="644" y="528" class="font-mono mono-lbl" fill="#065f46">정적 PV 기본 정책</text>

  <rect x="898" y="422" width="254" height="122" rx="10" fill="#fef2f2" stroke="#f87171"/>
  <text x="914" y="446" class="font-sans card-title" fill="#b91c1c">Delete (자동 영구 삭제)</text>
  <text x="914" y="468" class="font-sans small-txt">PVC 삭제 즉시 PV 객체와</text>
  <text x="914" y="486" class="font-sans small-txt">실제 클라우드 볼륨까지 삭제.</text>
  <text x="914" y="528" class="font-mono mono-lbl" fill="#b91c1c">StorageClass 동적 기본값</text>

  <rect x="628" y="558" width="524" height="114" rx="10" fill="#f8fafc" stroke="#94a3b8"/>
  <text x="644" y="582" class="font-sans card-title">실전 파드 마운트 &amp; 보호 메커니즘</text>
  <text x="644" y="606" class="font-sans small-txt">• <tspan class="font-mono" fill="#1e40af">subPath</tspan>: 기존 디렉토리 파일 가리지 않고 단일 파일만 마운트 (<tspan class="font-mono">mountPath: /etc/app/a.conf, subPath: a.conf</tspan>)</text>
  <text x="644" y="628" class="font-sans small-txt">• <tspan class="font-mono" fill="#7c3aed">defaultMode: 0400</tspan>: ConfigMap / Secret 마운트 파일 읽기 전용 권한 제한 (Projected Volume 지원)</text>
  <text x="644" y="650" class="font-sans small-txt">• <tspan class="font-mono" fill="#b91c1c">kubernetes.io/pvc-protection</tspan>: 파드가 사용 중인 PVC 삭제 시 파드 종료까지 <tspan class="font-mono">Terminating</tspan> 보류</text>
'''
    write_svg("05-storage-pv-pvc-csi.svg", s)


# ---------------------------------------------------------------------------
# 6. Security, RBAC & SecurityContext
# ---------------------------------------------------------------------------
def build_06():
    s = svg_header(
        "Fig 6. API 보안 3단계 파이프라인 · RBAC 범위 비교 · Pod SecurityContext",
        "Authentication(x509/CSR/SA) ➔ Authorization(Role vs ClusterRole) ➔ Admission Control ➔ Container 보안 컨텍스트",
        1200, 720
    )
    s += f'''
  <!-- Top 3-Stage API Security Pipeline -->
  <rect x="28" y="108" width="1144" height="156" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="136" class="font-sans sec-title" fill="#1e40af">KUBE-APISERVER 3단계 보안 처리 파이프라인</text>

  {card(48, 152, 240, 96, "Subject (주체 요청)", "User / Group / ServiceAccount", "x509 Cert · JWT Projected Token", "#475569", "#f8fafc", "#94a3b8", "CSR: certificate approve")}
  <line x1="288" y1="200" x2="328" y2="200" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  {card(334, 152, 245, 96, "1. Authentication (인증)", "누구인지 신원 확인 (401)", "CA 서명 검증 / SA TokenReview", "#326ce5", "#eff6ff", "#3b82f6", "kubeadm certs renew all")}
  <line x1="579" y1="200" x2="619" y2="200" stroke="#7c3aed" stroke-width="2.5" marker-end="url(#arrow-purple)"/>

  {card(625, 152, 245, 96, "2. Authorization (인가)", "무슨 권한이 있는지 검사 (403)", "RBAC 규칙 허용 여부 판단", "#7c3aed", "#faf5ff", "#8b5cf6", "kubectl auth can-i --as=...")}
  <line x1="870" y1="200" x2="910" y2="200" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  {card(916, 152, 236, 96, "3. Admission Control", "객체 변형 및 정책 검증", "Mutating ➔ Validating Webhook", "#059669", "#f0fdf4", "#10b981", "완료 후 etcd 저장")}

  <!-- Bottom 3 Columns -->
  <!-- Col 1: Namespace Scope -->
  <rect x="28" y="284" width="368" height="408" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.8"/>
  <rect x="46" y="300" width="230" height="28" rx="8" fill="#1d4ed8"/>
  <text x="161" y="319" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">NAMESPACE SCOPE (단일 네임스페이스)</text>

  {card(48, 344, 328, 128, "Role (권한 규칙 정의)", "특정 -n namespace 내부 리소스만 제어", "pods, deployments, services, secrets", "#326ce5", "#ffffff", "#93c5fd", "verbs: get, list, watch, create, delete")}

  <line x1="212" y1="472" x2="212" y2="508" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>
  <text x="290" y="494" class="font-sans badge-txt" fill="#1e40af">roleRef 연결</text>

  {card(48, 514, 328, 154, "RoleBinding (권한 부여)", "Role 또는 ClusterRole을 특정 NS에 바인딩", "subjects: User / Group / ServiceAccount", "#0284c7", "#ffffff", "#7dd3fc", "system:serviceaccount:<ns>:<name>")}

  <!-- Col 2: Cluster Scope -->
  <rect x="416" y="284" width="368" height="408" rx="14" fill="#faf5ff" stroke="#8b5cf6" stroke-width="1.8"/>
  <rect x="434" y="300" width="250" height="28" rx="8" fill="#6d28d9"/>
  <text x="559" y="319" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">CLUSTER SCOPE (클러스터 전역)</text>

  {card(436, 344, 328, 128, "ClusterRole (전역 권한)", "비네임스페이스 리소스 + 전체 NS 제어", "nodes, persistentvolumes, namespaces, csr", "#7c3aed", "#ffffff", "#c4b5fd", "ClusterRole -> RoleBinding 재사용 가능!")}

  <line x1="600" y1="472" x2="600" y2="508" stroke="#7c3aed" stroke-width="2.5" marker-end="url(#arrow-purple)"/>
  <text x="678" y="494" class="font-sans badge-txt" fill="#6d28d9">roleRef 연결</text>

  {card(436, 514, 328, 154, "ClusterRoleBinding", "클러스터 모든 네임스페이스에 권한 부여", "⚠️ nodes 접근은 Role로 불가, 반드시 이것 사용", "#6d28d9", "#ffffff", "#a78bfa", "k create clusterrolebinding ...")}

  <!-- Col 3: SecurityContext & SA -->
  <rect x="804" y="284" width="368" height="408" rx="14" fill="#f0fdf4" stroke="#10b981" stroke-width="1.8"/>
  <rect x="822" y="300" width="260" height="28" rx="8" fill="#047857"/>
  <text x="952" y="319" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">POD &amp; CONTAINER SECURITY</text>

  {card(824, 344, 328, 162, "SecurityContext (실행 권한 격리)", "Pod 레벨(fsGroup, runAsUser) vs Container 레벨", "최소 권한 원칙으로 Root 탈취 방어", "#059669", "#ffffff", "#6ee7b7", "runAsNonRoot: true | readOnlyRootFS")}
  <text x="840" y="432" class="font-mono mono-lbl" fill="#065f46">allowPrivilegeEscalation: false</text>
  <text x="840" y="452" class="font-mono mono-lbl" fill="#065f46">capabilities: add:[NET_ADMIN] drop:[ALL]</text>

  {card(824, 520, 328, 148, "ServiceAccount &amp; Pod Security", "Projected Token (만료시간/대상 제한)", "automountServiceAccountToken: false 권장", "#0d9488", "#ffffff", "#5eead4", "PSS: Privileged / Baseline / Restricted")}
'''
    write_svg("06-rbac-security-context.svg", s)


# ---------------------------------------------------------------------------
# 7. Troubleshooting & Diagnostics Flowchart
# ---------------------------------------------------------------------------
def build_07():
    s = svg_header(
        "Fig 7. CKA 실전 트러블슈팅 의사결정 트리 (30% 최다 배점 영역)",
        "파드 상태별(Pending / ImagePull / CrashLoop / OOMKilled) ➔ 노드 NotReady ➔ 제어 평면 장애(crictl) 진단 절차",
        1200, 720
    )
    s += f'''
  <!-- 4 Main Diagnostic Columns -->
  <!-- 1. Pending -->
  <rect x="28" y="108" width="272" height="410" rx="14" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.8"/>
  <rect x="44" y="122" width="240" height="32" rx="8" fill="#d97706"/>
  <text x="164" y="143" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">1. Pod: Pending</text>

  <rect x="44" y="170" width="240" height="68" rx="8" fill="#ffffff" stroke="#fcd34d"/>
  <text x="164" y="194" text-anchor="middle" class="font-sans card-title">1차 점검 명령</text>
  <text x="164" y="218" text-anchor="middle" class="font-mono mono-lbl" fill="#b45309">kubectl describe pod &lt;name&gt;</text>

  <line x1="164" y1="238" x2="164" y2="262" stroke="#d97706" stroke-width="2" marker-end="url(#arrow-amber)"/>

  <rect x="44" y="266" width="240" height="234" rx="8" fill="#ffffff" stroke="#fde68a"/>
  <text x="58" y="290" class="font-sans badge-txt" fill="#92400e">핵심 원인 4가지 (Events 확인):</text>
  <text x="58" y="316" class="font-sans small-txt">① Insufficient cpu / memory</text>
  <text x="68" y="334" class="font-sans small-txt" fill="#64748b">➔ Requests 하향 또는 노드 증설</text>
  <text x="58" y="362" class="font-sans small-txt">② node(s) had untolerated taint</text>
  <text x="68" y="380" class="font-sans small-txt" fill="#64748b">➔ Toleration 추가 / Taint 제거</text>
  <text x="58" y="408" class="font-sans small-txt">③ nodeSelector / PVC 미바인딩</text>
  <text x="68" y="426" class="font-sans small-txt" fill="#64748b">➔ 노드 라벨 / PVC Bound 확인</text>
  <text x="58" y="454" class="font-sans small-txt">④ kube-scheduler 다운</text>
  <text x="68" y="472" class="font-mono mono-lbl" fill="#b91c1c">k get pods -n kube-system</text>

  <!-- 2. ImagePullBackOff -->
  <rect x="318" y="108" width="272" height="410" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.8"/>
  <rect x="334" y="122" width="240" height="32" rx="8" fill="#2563eb"/>
  <text x="454" y="143" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">2. ImagePullBackOff</text>

  <rect x="334" y="170" width="240" height="68" rx="8" fill="#ffffff" stroke="#93c5fd"/>
  <text x="454" y="194" text-anchor="middle" class="font-sans card-title">1차 점검 명령</text>
  <text x="454" y="218" text-anchor="middle" class="font-mono mono-lbl" fill="#1e40af">describe pod ➔ Events</text>

  <line x1="454" y1="238" x2="454" y2="262" stroke="#326ce5" stroke-width="2" marker-end="url(#arrow-blue)"/>

  <rect x="334" y="266" width="240" height="234" rx="8" fill="#ffffff" stroke="#bfdbfe"/>
  <text x="348" y="290" class="font-sans badge-txt" fill="#1e40af">핵심 원인 3가지:</text>
  <text x="348" y="318" class="font-sans small-txt">① 이미지 이름 / 태그 오탈자</text>
  <text x="358" y="336" class="font-mono mono-lbl" fill="#64748b">nginx:1.999 ➔ 404 Not Found</text>
  <text x="348" y="368" class="font-sans small-txt">② 프라이빗 레지스트리 인증 누락</text>
  <text x="358" y="386" class="font-mono mono-lbl" fill="#065f46">spec.imagePullSecrets 추가</text>
  <text x="348" y="418" class="font-sans small-txt">③ 네트워크 / DNS 방화벽 차단</text>
  <text x="358" y="436" class="font-sans small-txt" fill="#64748b">노드에서 crictl pull 직접 테스트</text>
  <text x="348" y="472" class="font-mono mono-lbl" fill="#1e40af">k create secret docker-registry</text>

  <!-- 3. CrashLoopBackOff / OOMKilled -->
  <rect x="608" y="108" width="272" height="410" rx="14" fill="#fef2f2" stroke="#ef4444" stroke-width="1.8"/>
  <rect x="624" y="122" width="240" height="32" rx="8" fill="#dc2626"/>
  <text x="744" y="143" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">3. CrashLoop / OOM(137)</text>

  <rect x="624" y="170" width="240" height="68" rx="8" fill="#ffffff" stroke="#fca5a5"/>
  <text x="744" y="194" text-anchor="middle" class="font-sans card-title">필수 직전 로그 (-p!)</text>
  <text x="744" y="218" text-anchor="middle" class="font-mono mono-lbl" fill="#b91c1c">kubectl logs &lt;pod&gt; -p</text>

  <line x1="744" y1="238" x2="744" y2="262" stroke="#dc2626" stroke-width="2" marker-end="url(#arrow-red)"/>

  <rect x="624" y="266" width="240" height="234" rx="8" fill="#ffffff" stroke="#fecaca"/>
  <text x="638" y="290" class="font-sans badge-txt" fill="#b91c1c">Exit Code별 해독:</text>
  <text x="638" y="318" class="font-sans small-txt">• <tspan class="font-mono" fill="#b91c1c">Exit 137 (OOMKilled)</tspan>:</text>
  <text x="648" y="336" class="font-sans small-txt" fill="#64748b">메모리 Limit 초과 ➔ Limit 상향</text>
  <text x="638" y="366" class="font-sans small-txt">• <tspan class="font-mono" fill="#b45309">Exit 1 / 2</tspan>: 앱 설정/명령 오류</text>
  <text x="648" y="384" class="font-sans small-txt" fill="#64748b">command/args/환경변수 누락</text>
  <text x="638" y="414" class="font-sans small-txt">• <tspan class="font-mono" fill="#1e40af">LivenessProbe 실패</tspan>:</text>
  <text x="648" y="432" class="font-sans small-txt" fill="#64748b">기동 지연 시 StartupProbe 추가</text>
  <text x="638" y="468" class="font-sans small-txt" fill="#065f46">• Ephemeral Storage 초과 시 Evict</text>

  <!-- 4. Node NotReady & Control Plane Down -->
  <rect x="898" y="108" width="274" height="410" rx="14" fill="#faf5ff" stroke="#8b5cf6" stroke-width="1.8"/>
  <rect x="914" y="122" width="242" height="32" rx="8" fill="#6d28d9"/>
  <text x="1035" y="143" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">4. Node NotReady / API 다운</text>

  <rect x="914" y="170" width="242" height="68" rx="8" fill="#ffffff" stroke="#c4b5fd"/>
  <text x="1035" y="194" text-anchor="middle" class="font-sans card-title">노드 SSH 직접 진단</text>
  <text x="1035" y="218" text-anchor="middle" class="font-mono mono-lbl" fill="#6d28d9">systemctl status kubelet</text>

  <line x1="1035" y1="238" x2="1035" y2="262" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrow-purple)"/>

  <rect x="914" y="266" width="242" height="234" rx="8" fill="#ffffff" stroke="#ddd6fe"/>
  <text x="928" y="290" class="font-sans badge-txt" fill="#5b21b6">OS &amp; 런타임 복구 절차:</text>
  <text x="928" y="316" class="font-mono mono-lbl" fill="#0f172a">journalctl -u kubelet -n 100</text>
  <text x="928" y="338" class="font-sans small-txt">• /var/lib/kubelet/config.yaml 오타</text>
  <text x="928" y="358" class="font-sans small-txt">• x509 인증서 만료 / CNI 장애</text>
  <text x="928" y="384" class="font-sans small-txt">• API 서버 다운(kubectl 불가):</text>
  <text x="936" y="404" class="font-mono mono-lbl" fill="#b91c1c">crictl ps -a | crictl logs</text>
  <text x="936" y="424" class="font-sans small-txt">/etc/kubernetes/manifests 점검</text>
  <text x="928" y="454" class="font-sans small-txt">• DiskPressure / PIDPressure 확인</text>
  <text x="928" y="474" class="font-mono mono-lbl" fill="#065f46">kubectl describe node</text>

  <!-- Bottom Probe & Service Diagnostics Strip -->
  <rect x="28" y="536" width="560" height="156" rx="12" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="564" class="font-sans card-title">3대 컨테이너 프로브(Probes) 장애 영향 비교</text>
  <text x="48" y="590" class="font-sans small-txt">• <tspan class="font-mono" fill="#0284c7">StartupProbe</tspan>: 초기 기동 완료까지 Liveness/Readiness 보류 (느린 앱 보호)</text>
  <text x="48" y="616" class="font-sans small-txt">• <tspan class="font-mono" fill="#059669">ReadinessProbe</tspan>: 실패 시 파드를 죽이지 않고 <tspan font-weight="700">Service Endpoints에서만 트래픽 차단</tspan></text>
  <text x="48" y="642" class="font-sans small-txt">• <tspan class="font-mono" fill="#dc2626">LivenessProbe</tspan>: 실패 시 컨테이너가 멈춘 것으로 간주하고 <tspan font-weight="700">kubelet이 강제 재시작</tspan></text>
  <text x="48" y="668" class="font-sans small-txt" fill="#64748b">※ timeoutSeconds 너무 짧으면 정상 앱도 재시작 루프에 빠짐</text>

  <rect x="608" y="536" width="564" height="156" rx="12" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="628" y="564" class="font-sans card-title">서비스/DNS 타임아웃 &amp; 강제 삭제 치트키</text>
  <text x="628" y="590" class="font-sans small-txt">• <tspan class="font-mono" fill="#1e40af">kubectl get ep &lt;svc&gt;</tspan>: 비어있으면 selector 라벨 불일치 or Readiness 실패</text>
  <text x="628" y="616" class="font-sans small-txt">• <tspan class="font-mono" fill="#1e40af">targetPort 불일치</tspan>: 서비스 targetPort와 컨테이너 실제 리스닝 포트 대조</text>
  <text x="628" y="642" class="font-sans small-txt">• <tspan class="font-mono" fill="#0d9488">임시 DNS/네트워크 테스트</tspan>: <tspan class="font-mono">k run tmp --rm -it --image=busybox:1.28 -- nslookup</tspan></text>
  <text x="628" y="668" class="font-sans small-txt">• <tspan class="font-mono" fill="#dc2626">파드 즉시 강제 삭제</tspan>: <tspan class="font-mono">k delete pod &lt;name&gt; --force --grace-period=0</tspan></text>
'''
    write_svg("07-troubleshooting-diagnostics.svg", s)


# ---------------------------------------------------------------------------
# 8. Cloud Native Standards (Linux Kernel, OCI, CRI/CNI/CSI, 12-Factor)
# ---------------------------------------------------------------------------
def build_08():
    s = svg_header(
        "Fig 8. 클라우드 네이티브 아키텍처 · 리눅스 커널 격리 · OCI / CRI / CNI / CSI 표준",
        "Namespaces(격리) & cgroups(자원 제한) ➔ OCI 개방 표준 ➔ 쿠버네티스 3대 플러그인 ➔ 12-Factor & 불변 인프라",
        1200, 720
    )
    s += f'''
  <!-- Left: Linux Container Anatomy -->
  <rect x="28" y="108" width="366" height="420" rx="14" fill="#ecfeff" stroke="#06b6d4" stroke-width="1.8"/>
  <rect x="46" y="122" width="250" height="28" rx="8" fill="#0e7490"/>
  <text x="171" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">1. LINUX KERNEL CONTAINER</text>

  {card(48, 168, 326, 160, "Linux Namespaces (프로세스 격리)", "각 컨테이너가 독립 머신처럼 보이게 뷰 격리", "", "#0284c7", "#ffffff", "#38bdf8", "PID / NET / MNT / IPC / UTS / User")}
  <text x="64" y="246" class="font-sans small-txt">• PID: 독립 프로세스 번호 · NET: 독립 IP/포트</text>
  <text x="64" y="266" class="font-sans small-txt">• MNT: 독립 파일시스템 · UTS: 독립 호스트명</text>

  {card(48, 344, 326, 164, "Linux cgroups (자원 한도 제어)", "이웃 시끄러움(Noisy Neighbor) 방지 & 계측", "", "#0d9488", "#ffffff", "#2dd4bf", "CPU Quota / Memory Limit / Block I/O")}
  <text x="64" y="422" class="font-sans small-txt">• CPU 초과는 Throttling, Memory 초과는 OOM</text>
  <text x="64" y="442" class="font-sans small-txt">• kubelet과 containerd 모두 systemd 드라이버 일치</text>

  <!-- Center: OCI Standards -->
  <rect x="414" y="108" width="372" height="420" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.8"/>
  <rect x="432" y="122" width="235" height="28" rx="8" fill="#1d4ed8"/>
  <text x="549" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">2. OCI 개방형 표준 사양</text>

  {card(434, 168, 332, 134, "OCI Image Spec & Distribution", "벤더 중립적 레이어드 이미지 표준", "Docker/Buildah/Podman 어디서나 빌드·호환", "#326ce5", "#ffffff", "#93c5fd", "Manifest + Config JSON + Tar Layers")}
  {card(434, 318, 332, 190, "OCI Runtime Spec (runc / crun)", "컨테이너 생성·실행 저수준 표준 명세", "config.json + rootfs ➔ 컨테이너 프로세스 구동", "#4f46e5", "#ffffff", "#a5b4fc", "containerd ➔ containerd-shim ➔ runc")}
  <text x="450" y="438" class="font-sans small-txt">• K8s 1.24에서 dockershim 완전 제거</text>
  <text x="450" y="458" class="font-sans small-txt">• 고수준 런타임(containerd, CRI-O)이 표준화</text>

  <!-- Right: K8s CRI / CNI / CSI -->
  <rect x="806" y="108" width="366" height="420" rx="14" fill="#f0fdf4" stroke="#10b981" stroke-width="1.8"/>
  <rect x="824" y="122" width="270" height="28" rx="8" fill="#047857"/>
  <text x="959" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">3. K8S 3대 PLUG-IN INTERFACE</text>

  {card(826, 168, 326, 104, "CRI (Container Runtime Interface)", "kubelet ⇄ 런타임 gRPC 통신 표준", "", "#059669", "#ffffff", "#6ee7b7", "containerd / CRI-O / Kata Containers")}
  {card(826, 286, 326, 104, "CNI (Container Network Interface)", "Pod IP 할당(IPAM) 및 오버레이 통신", "", "#0284c7", "#ffffff", "#7dd3fc", "Calico / Flannel / Cilium (eBPF)")}
  {card(826, 404, 326, 104, "CSI (Container Storage Interface)", "외부 벤더 스토리지 볼륨 표준 드라이버", "", "#7c3aed", "#ffffff", "#c4b5fd", "AWS EBS / GCE PD / Ceph / NFS")}

  <!-- Bottom: 12-Factor & Cloud Native Principles -->
  <rect x="28" y="546" width="1144" height="146" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="576" class="font-sans card-title">4. CNCF 클라우드 네이티브 핵심 철학 &amp; 12-Factor App 요약</text>
  <text x="48" y="604" class="font-sans small-txt">• <tspan font-weight="700" fill="#1e40af">불변 인프라 (Immutable Infra)</tspan>: 운영 컨테이너 SSH 패치 금지 ➔ 새 이미지 빌드 후 전체 교체 (선언적 API · 회복성 · 관측성)</text>
  <text x="48" y="628" class="font-sans small-txt">• <tspan font-weight="700" fill="#0f766e">12-Factor 핵심</tspan>: III. Config(환경변수/ConfigMap 분리) · IV. Backing Services(URL 교체) · VI. Stateless Processes · IX. Disposability(빠른 시작/SIGTERM 종료)</text>
  <text x="48" y="652" class="font-sans small-txt">• <tspan font-weight="700" fill="#7c3aed">서버리스 &amp; Knative</tspan>: 이벤트 기반 실행(CloudEvents) 및 유휴 시 <tspan class="font-mono">Scale-to-Zero</tspan> (Knative Serving + Eventing)</text>
  <text x="48" y="676" class="font-sans small-txt">• <tspan font-weight="700" fill="#d97706">서비스 메시 (Service Mesh)</tspan>: 비즈니스 코드 수정 없이 Envoy 사이드카로 mTLS 상호 인증 · 트래픽 분할 · 텔레메트리 제공 (Istio / Linkerd)</text>
'''
    write_svg("08-cloud-native-container-standards.svg", s)


# ---------------------------------------------------------------------------
# 9. Observability Three Pillars (Metrics, Logs, Traces)
# ---------------------------------------------------------------------------
def build_09():
    s = svg_header(
        "Fig 9. 클라우드 네이티브 관측 가능성(Observability) 3대 기둥 파이프라인",
        "Metrics(Prometheus Pull & PromQL) · Logs(Fluentd/Bit & Loki) · Distributed Tracing(OpenTelemetry & Jaeger) + Grafana",
        1200, 720
    )
    s += f'''
  <!-- Left Source: Workloads -->
  <rect x="28" y="130" width="195" height="430" rx="14" fill="#ffffff" stroke="#326ce5" stroke-width="2" filter="url(#shadow-md)"/>
  <rect x="28" y="130" width="195" height="34" rx="10" fill="url(#k8s-grad)"/>
  <text x="125" y="152" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">TELEMETRY SOURCE</text>
  <text x="125" y="192" text-anchor="middle" class="font-sans card-title">Kubernetes Cluster</text>
  <text x="125" y="212" text-anchor="middle" class="font-sans small-txt">Microservices &amp; Nodes</text>

  <rect x="46" y="236" width="159" height="72" rx="8" fill="#fff7ed" stroke="#fb923c"/>
  <text x="125" y="262" text-anchor="middle" class="font-sans badge-txt" fill="#c2410c">/metrics Endpoint</text>
  <text x="125" y="282" text-anchor="middle" class="font-mono mono-lbl" fill="#7c2d12">http_requests_total</text>

  <rect x="46" y="328" width="159" height="72" rx="8" fill="#f0fdfa" stroke="#2dd4bf"/>
  <text x="125" y="354" text-anchor="middle" class="font-sans badge-txt" fill="#0f766e">stdout / stderr Logs</text>
  <text x="125" y="374" text-anchor="middle" class="font-mono mono-lbl" fill="#134e4a">/var/log/containers</text>

  <rect x="46" y="420" width="159" height="72" rx="8" fill="#faf5ff" stroke="#c084fc"/>
  <text x="125" y="446" text-anchor="middle" class="font-sans badge-txt" fill="#7e22ce">OTel Trace Context</text>
  <text x="125" y="466" text-anchor="middle" class="font-mono mono-lbl" fill="#581c87">traceparent header</text>

  <text x="125" y="532" text-anchor="middle" class="font-sans small-txt" fill="#475569">모니터링(이상 감지) vs</text>
  <text x="125" y="548" text-anchor="middle" class="font-sans small-txt" fill="#475569">관측 가능성(근본 원인 추론)</text>

  <!-- Stream 1: METRICS -->
  <line x1="223" y1="272" x2="266" y2="205" stroke="#d97706" stroke-width="2.5" marker-end="url(#arrow-amber)"/>
  <rect x="272" y="114" width="900" height="142" rx="14" fill="#fff7ed" stroke="#f97316" stroke-width="1.8"/>
  <rect x="288" y="126" width="190" height="26" rx="6" fill="#ea580c"/>
  <text x="383" y="144" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">1. METRICS (수치 시계열)</text>

  {card(288, 162, 270, 82, "Prometheus (Pull 모델)", "scrape_interval 주기별 HTTP GET 수집", "배치 작업 예외 시 Pushgateway", "#ea580c", "#ffffff", "#fdba74")}
  <line x1="558" y1="203" x2="594" y2="203" stroke="#d97706" stroke-width="2" marker-end="url(#arrow-amber)"/>
  {card(600, 162, 260, 82, "TSDB &amp; PromQL 쿼리", "다차원 레이블 필터링 및 집계 함수", "rate(http_requests_total[5m])", "#f59e0b", "#ffffff", "#fcd34d")}
  <line x1="860" y1="203" x2="896" y2="203" stroke="#d97706" stroke-width="2" marker-end="url(#arrow-amber)"/>
  {card(902, 162, 250, 82, "Grafana &amp; Alertmanager", "실시간 대시보드 시각화 및 경보", "Slack / PagerDuty 알림 라우팅", "#0f766e", "#ffffff", "#5eead4")}

  <!-- Stream 2: LOGS -->
  <line x1="223" y1="364" x2="266" y2="352" stroke="#0d9488" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>
  <rect x="272" y="274" width="900" height="142" rx="14" fill="#f0fdfa" stroke="#14b8a6" stroke-width="1.8"/>
  <rect x="288" y="286" width="190" height="26" rx="6" fill="#0d9488"/>
  <text x="383" y="304" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">2. LOGS (이벤트 기록)</text>

  {card(288, 322, 270, 82, "Fluentd / Fluent Bit", "DaemonSet으로 노드 로그 수집·파싱", "Fluent Bit: 경량 C기반 엣지 포워더", "#0d9488", "#ffffff", "#5eead4")}
  <line x1="558" y1="363" x2="594" y2="363" stroke="#0d9488" stroke-width="2" marker-end="url(#arrow-emerald)"/>
  {card(600, 322, 260, 82, "중앙 로그 저장소", "Grafana Loki (라벨 인덱싱) / OpenSearch", "파드 삭제 후에도 로그 영구 보관", "#0284c7", "#ffffff", "#7dd3fc")}
  <line x1="860" y1="363" x2="896" y2="363" stroke="#0d9488" stroke-width="2" marker-end="url(#arrow-emerald)"/>
  {card(902, 322, 250, 82, "LogQL / 통합 대시보드", "메트릭 급등 시점의 에러 로그 연계", "Trace ID 기반 상호 상관관계 분석", "#0f766e", "#ffffff", "#5eead4")}

  <!-- Stream 3: TRACES -->
  <line x1="223" y1="456" x2="266" y2="500" stroke="#7c3aed" stroke-width="2.5" marker-end="url(#arrow-purple)"/>
  <rect x="272" y="434" width="900" height="142" rx="14" fill="#faf5ff" stroke="#8b5cf6" stroke-width="1.8"/>
  <rect x="288" y="446" width="225" height="26" rx="6" fill="#7c3aed"/>
  <text x="400" y="464" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">3. TRACES (분산 요청 추적)</text>

  {card(288, 482, 270, 82, "OpenTelemetry (OTel)", "메트릭·로그·트레이스 통합 벤더중립 표준", "SDK + OTel Collector 파이프라인", "#7c3aed", "#ffffff", "#c4b5fd")}
  <line x1="558" y1="523" x2="594" y2="523" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrow-purple)"/>
  {card(600, 482, 260, 82, "Trace &amp; Span 모델", "Trace: 전체 여정 / Span: 개별 작업 단위", "마이크로서비스 간 호출 지연(Latency) 분석", "#6d28d9", "#ffffff", "#ddd6fe")}
  <line x1="860" y1="523" x2="896" y2="523" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrow-purple)"/>
  {card(902, 482, 250, 82, "Jaeger 분산 추적 UI", "CNCF Graduated 워터폴 타임라인", "병목 구간 및 실패 서비스 즉시 식별", "#4f46e5", "#ffffff", "#a5b4fc")}

  <!-- Bottom SRE SLI/SLO/SLA -->
  <rect x="28" y="594" width="1144" height="98" rx="12" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="622" class="font-sans card-title">📊 SRE 신뢰성 지표 체계 (SLI ➔ SLO ➔ SLA) &amp; Error Budget</text>
  <text x="48" y="648" class="font-sans small-txt">• <tspan font-weight="700" fill="#1e40af">SLI (지표)</tspan>: 실제 측정된 수치 (예: p99 응답시간 210ms)  ➔  <tspan font-weight="700" fill="#0f766e">SLO (목표)</tspan>: 내부 목표치 (예: 가용성 99.9%)  ➔  <tspan font-weight="700" fill="#b91c1c">SLA (협약)</tspan>: 고객 법적 계약</text>
  <text x="48" y="672" class="font-sans small-txt">• <tspan font-weight="700" fill="#7c3aed">Error Budget (오류 예산)</tspan>: (100% - SLO) 만큼 허용되는 실패 여유분 (예: 99.9% SLO ➔ 월 약 43분). 소진 시 신규 배포 동결 및 안정화 집중.</text>
'''
    write_svg("09-observability-pillars.svg", s)


# ---------------------------------------------------------------------------
# 10. GitOps Continuous Delivery & Supply Chain Security
# ---------------------------------------------------------------------------
def build_10():
    s = svg_header(
        "Fig 10. GitOps 지속적 전달(CD)과 컨테이너 공급망 보안 파이프라인",
        "Helm/Kustomize 매니페스트 · Trivy CVE 스캔 · Harbor OCI 레지스트리 · Argo CD / Flux Pull 기반 자동 동기화(Drift 치유)",
        1200, 720
    )
    s += f'''
  <!-- Stage 1: Developer & Packaging -->
  <rect x="28" y="114" width="265" height="390" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.8"/>
  <rect x="46" y="130" width="229" height="28" rx="8" fill="#1d4ed8"/>
  <text x="160" y="149" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">1. CODE &amp; PACKAGING</text>

  {card(46, 176, 229, 98, "Developer / PR Review", "모든 변경은 Git PR로만 수행", "직접 kubectl apply 금지!", "#326ce5", "#ffffff", "#93c5fd")}
  {card(46, 288, 229, 98, "Helm (패키지 관리자)", "Chart.yaml + values.yaml", "templates/ 로 릴리스·롤백 관리", "#4f46e5", "#ffffff", "#a5b4fc")}
  {card(46, 400, 229, 90, "Kustomize (Overlay)", "템플릿 없이 Base + Patch 조합", "kubectl apply -k ./overlays/prod", "#0284c7", "#ffffff", "#7dd3fc")}

  <!-- Arrow 1 -> 2 -->
  <line x1="293" y1="305" x2="332" y2="305" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-blue)"/>

  <!-- Stage 2: CI + Supply Chain Security -->
  <rect x="338" y="114" width="285" height="390" rx="14" fill="#fff7ed" stroke="#f97316" stroke-width="1.8"/>
  <rect x="356" y="130" width="249" height="28" rx="8" fill="#ea580c"/>
  <text x="480" y="149" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">2. CI &amp; SUPPLY CHAIN SEC</text>

  {card(356, 176, 249, 98, "CI Build &amp; Test", "OCI 컨테이너 이미지 빌드", "GitHub Actions / Tekton", "#ea580c", "#ffffff", "#fdba74")}
  {card(356, 288, 249, 98, "Trivy 취약점 스캐닝", "OS 패키지 &amp; 라이브러리 CVE 탐지", "Critical 취약점 시 배포 게이트 차단", "#dc2626", "#ffffff", "#fca5a5")}
  {card(356, 400, 249, 90, "Harbor OCI 레지스트리", "RBAC · 취약점 스캔 · 이미지 서명", "Cosign / SBOM 무결성 검증", "#0f766e", "#ffffff", "#5eead4")}

  <!-- Arrow 2 -> 3 -->
  <line x1="623" y1="225" x2="664" y2="225" stroke="#d97706" stroke-width="2.5" marker-end="url(#arrow-amber)"/>
  <text x="643" y="213" text-anchor="middle" class="font-mono badge-txt" fill="#92400e">Tag</text>

  <!-- Stage 3: GitOps Single Source of Truth + Pull Reconcile -->
  <rect x="670" y="114" width="502" height="390" rx="14" fill="#f0fdf4" stroke="#10b981" stroke-width="2"/>
  <rect x="688" y="130" width="320" height="28" rx="8" fill="#047857"/>
  <text x="848" y="149" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">3. GITOPS PULL RECONCILE LOOP</text>

  <rect x="690" y="176" width="210" height="145" rx="12" fill="#ffffff" stroke="#059669" stroke-width="2" filter="url(#shadow-sm)"/>
  <text x="795" y="206" text-anchor="middle" class="font-sans card-title">GitOps Config Repo</text>
  <text x="795" y="226" text-anchor="middle" class="font-sans badge-txt" fill="#065f46">(Single Source of Truth)</text>
  <text x="795" y="252" text-anchor="middle" class="font-sans small-txt">• 선언적 Desired State</text>
  <text x="795" y="272" text-anchor="middle" class="font-sans small-txt">• 버전 관리 &amp; 불변 이력</text>
  <text x="795" y="292" text-anchor="middle" class="font-sans small-txt">• Git Revert = 즉시 롤백</text>

  <!-- Pull Arrow -->
  <line x1="900" y1="248" x2="950" y2="248" stroke="#059669" stroke-width="2.5" marker-start="url(#arrow-emerald)"/>
  <text x="925" y="236" text-anchor="middle" class="font-sans badge-txt" fill="#065f46">Pull</text>

  <rect x="954" y="176" width="198" height="145" rx="12" fill="#dcfce7" stroke="#10b981" stroke-width="2" filter="url(#shadow-sm)"/>
  <text x="1053" y="206" text-anchor="middle" class="font-sans card-title">Argo CD / Flux</text>
  <text x="1053" y="226" text-anchor="middle" class="font-sans badge-txt" fill="#047857">클러스터 내부 에이전트</text>
  <text x="1053" y="252" text-anchor="middle" class="font-sans small-txt">• 지속적 상태 관찰</text>
  <text x="1053" y="272" text-anchor="middle" class="font-sans small-txt">• Drift 감지 &amp; 자동 치유</text>
  <text x="1053" y="292" text-anchor="middle" class="font-sans small-txt">• 클러스터 자격증명 외부 미노출</text>

  <!-- Reconcile down to Cluster -->
  <line x1="1053" y1="321" x2="1053" y2="362" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>
  <text x="965" y="348" class="font-sans badge-txt" fill="#065f46">Sync &amp; Self-Heal</text>

  <rect x="690" y="366" width="462" height="122" rx="12" fill="#ffffff" stroke="#326ce5" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="921" y="394" text-anchor="middle" class="font-sans card-title">Kubernetes Production Cluster (Live State == Git State)</text>
  <rect x="712" y="410" width="130" height="58" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="777" y="434" text-anchor="middle" class="font-sans badge-txt" fill="#1e40af">Rolling Update</text>
  <text x="777" y="454" text-anchor="middle" class="font-sans small-txt">무중단 순차 교체</text>

  <rect x="856" y="410" width="130" height="58" rx="8" fill="#fef3c7" stroke="#fcd34d"/>
  <text x="921" y="434" text-anchor="middle" class="font-sans badge-txt" fill="#b45309">Canary (카나리)</text>
  <text x="921" y="454" text-anchor="middle" class="font-sans small-txt">소수 트래픽 점진 검증</text>

  <rect x="1000" y="410" width="134" height="58" rx="8" fill="#ecfeff" stroke="#67e8f9"/>
  <text x="1067" y="434" text-anchor="middle" class="font-sans badge-txt" fill="#0e7490">Blue-Green</text>
  <text x="1067" y="454" text-anchor="middle" class="font-sans small-txt">신규 환경 일괄 전환</text>

  <!-- Bottom 4 GitOps Principles -->
  <rect x="28" y="524" width="1144" height="168" rx="14" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="554" class="font-sans card-title">🎯 OpenGitOps 4대 공식 원칙 &amp; KCNA 시험 함정 판별</text>
  <text x="48" y="582" class="font-sans small-txt">1. <tspan font-weight="700" fill="#1e40af">선언적 명세 (Declarative)</tspan>: GitOps로 관리되는 전체 시스템의 원하는 상태는 반드시 선언적 YAML/JSON으로 기술되어야 함.</text>
  <text x="48" y="606" class="font-sans small-txt">2. <tspan font-weight="700" fill="#0f766e">버전 관리 &amp; 불변성 (Versioned &amp; Immutable)</tspan>: 원하는 상태는 완전한 버전 이력과 불변성이 보장되는 Git에 단일 진실 공급원으로 저장.</text>
  <text x="48" y="630" class="font-sans small-txt">3. <tspan font-weight="700" fill="#7c3aed">자동 풀링 (Pulled Automatically)</tspan>: 외부 CI가 푸시하는 것이 아니라, 클러스터 내부 소프트웨어 에이전트(Argo CD/Flux)가 Git에서 자동 풀링.</text>
  <text x="48" y="654" class="font-sans small-txt">4. <tspan font-weight="700" fill="#dc2626">지속적 조정 (Continuously Reconciled)</tspan>: 누가 수동으로 <tspan class="font-mono">kubectl edit</tspan> 하여 드리프트(Drift)가 발생해도 에이전트가 즉시 감지·원복(Self-Heal).</text>
'''
    write_svg("10-gitops-cicd-supply-chain.svg", s)


if __name__ == "__main__":
    build_01()
    build_02()
    build_03()
    build_04()
    build_05()
    build_06()
    build_07()
    build_08()
    build_09()
    build_10()
    print("All 10 architectural SVG illustrations generated successfully!")
