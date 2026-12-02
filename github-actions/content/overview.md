# GitHub Actions (GH-200) & Enterprise GitOps 종합 학습 가이드

> **Microsoft Learn 공식 `GH-200` 시험 출제 기준**과 엔터프라이즈 **DevSecOps · Pull 기반 GitOps(Argo CD / Flux)** 실무 아키텍처를 통합한 교재 및 **2,000문항 고난도 CBT**입니다.

![GitHub Actions CI Architecture](images/01_gha_workflow_architecture.svg)

## 1. 시험 개요 (`GH-200`)

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 코드 / 주관** | `GH-200` (GitHub Actions · Microsoft Learn / Pearson VUE) |
| **문항 / 시간 / 합격** | 약 60~65문항 · 100분 · 700/1000점 (70%) |
| **핵심 출제 포인트** | `pull_request` vs `pull_request_target`, Reusable vs Composite, OIDC `id-token: write`, 40자 SHA Pinning, Ephemeral ARC Runners, GitOps 분리 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 워크플로우 · 트리거 · 매트릭스 (25%)** — `pull_request_target` 방어, `concurrency`, `workflow_dispatch` vs `repository_dispatch`, `fail-fast`
2. **D2: 재사용 · 캐싱 · 커스텀 액션 (25%)** — Reusable Workflow vs Composite vs Starter, Cache vs Artifact, JS vs Docker Action, `services:` 네트워킹
3. **D3: OIDC · 최소권한 · 공급망 보안 (25%)** — OIDC `sub` 클레임, `GITHUB_TOKEN` `permissions:`, 40자 SHA Pinning, `env:` 인젝션 방어
4. **D4: 엔터프라이즈 러너 & GitOps CD (25%)** — Ephemeral ARC 러너, Environment Protection Rules, Pull 기반 Argo CD/Flux, CodeQL vs Dependabot
