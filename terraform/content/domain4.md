# Domain 4: HCP Terraform, 워크스페이스 격리 및 Policy-as-Code (20%)

![HCP Terraform Governance](images/02_tf_modules_hcp.svg)

Domain 4는 개인/소규모 팀을 넘어 엔터프라이즈 환경에서 **HCP Terraform(구 Terraform Cloud)** 을 활용해 멀티 환경 격리, 자동화된 거버넌스, Policy-as-Code를 구현하는 방법을 다룹니다.

---

## 1. CLI Workspace vs HCP Terraform Workspace 정밀 비교

"워크스페이스(Workspace)"라는 용어는 동일하지만, **Terraform CLI(OSS)** 와 **HCP Terraform** 에서의 아키텍처와 보안 격리 수준은 완전히 다릅니다.

| 비교 항목 | Terraform CLI Workspace (`terraform workspace new`) | HCP Terraform Workspace (Enhanced Backend) |
| :--- | :--- | :--- |
| **실질적 동작** | 동일한 백엔드 내에서 **State 파일 경로/이름만 분리** | **완전히 독립된 실행 환경** (State, 변수, 실행 큐, RBAC) |
| **코드 및 자격증명** | 동일 디렉터리 코드와 **동일한 클라우드 자격증명 공유** | 환경별 별도 브랜치/디렉터리 및 **독립 자격증명(OIDC)** |
| **접근 제어 (RBAC)** | 지원 안 됨 (백엔드 스토리지 권한에 전적으로 의존) | **팀(Team)·프로젝트(Project) 단위의 세밀한 RBAC** |
| **실행 주체** | 엔지니어 로컬 PC 또는 자체 CI 러너 | **HCP 원격 실행(Remote Execution)** 또는 Private Agent |
| **Prod / Dev 격리 적합성** | **부적합** (실수로 잘못된 환경에 Apply할 위험 높음) | **엔터프라이즈 표준 (권장)** |

> **🎯 실전/시험 함정: CLI Workspace로 Prod와 Dev를 분리하는 것이 모범 사례인가?**
> **아닙니다!** CLI Workspace(`terraform workspace select prod`)는 가벼운 실험이나 동일 계정 내 임시 복제 환경에는 유용하지만, 모든 워크스페이스가 동일한 백엔드 자격증명과 변수 구조를 공유하므로 **프로덕션과 개발 환경의 보안 격리(Blast Radius 제한) 용도로는 부적합**합니다. 실무와 시험에서는 디렉터리 분리 또는 **HCP Terraform Workspaces**가 정답입니다.

---

## 2. HCP Terraform 계층 구조, Variable Sets & Dynamic Credentials

### 2.1 조직(Organization) → 프로젝트(Project) → 워크스페이스(Workspace)
- **Organization**: 최상위 테넌트 단위. 팀(Teams), VCS 연결, Private Registry, Policy Sets를 관리합니다.
- **Project**: 여러 워크스페이스를 논리적으로 묶는 중간 폴더(예: `payments-team`, `core-infra`). 프로젝트 단위로 권한(RBAC)과 Variable Sets를 일괄 부여할 수 있습니다.
- **Variable Sets**: 여러 워크스페이스에 공통 변수(예: `AWS_REGION`, 공통 태그, 프록시 설정)를 한 번에 연결하고 중앙에서 업데이트하는 기능입니다.

### 2.2 OIDC 기반 동적 자격증명 (Dynamic Provider Credentials)
과거에는 HCP Terraform 변수에 수명이 긴 정적 `AWS_ACCESS_KEY_ID`와 `AWS_SECRET_ACCESS_KEY`를 저장했으나, 유출 위험과 키 회전(Rotation) 부담이 큽니다.
- **최신 표준**: `TFC_AWS_PROVIDER_AUTH = true` 및 `TFC_AWS_RUN_ROLE_ARN`을 설정하면, HCP Terraform이 매 Run(Plan/Apply)마다 **단기 OIDC 토큰을 발급받아 AWS STS / Azure AD / GCP Workload Identity에서 임시 자격증명을 동적으로 교환**합니다. 정적 시크릿 저장이 0개입니다.

---

## 3. Policy-as-Code: Sentinel & OPA (Open Policy Agent)

HCP Terraform은 **`terraform plan` 완료 후, `terraform apply` 직전 단계**에서 변경 예정인 인프라(Plan JSON)가 기업 보안·비용·컴플라이언스 정책을 위반하지 않는지 자동 검사합니다.

```
[Plan 생성] ──▶ [Cost Estimation] ──▶ [Policy Check (Sentinel / OPA)] ──▶ [Apply 승인/실행]
```

### 3.1 정책 강제 수준 (Enforcement Levels) 3단계

| 강제 수준 | 정책 위반 시 동작 | Override(예외 승인) 가능 여부 | 활용 예시 |
| :--- | :--- | :---: | :--- |
| **Advisory** | **경고 메시지만 출력**하고 Apply 진행 가능 | 예외 승인 불필요 | 신규 태깅 규칙 시범 도입, 권장 인스턴스 타입 안내 |
| **Soft Mandatory** | **Apply를 차단**하지만, 권한 있는 관리자가 **Override 가능** | **가능 (사유 기록 후 통과)** | 월 예상 비용 \$500 초과, 특정 리전 외 배포 |
| **Hard Mandatory** | **Apply를 무조건 차단**하며 누구도 우회 불가 | **불가능 (코드 수정 필수)** | 퍼블릭 S3 버킷 생성 금지, `0.0.0.0/0` SSH 개방 금지 |

- **Sentinel**: HashiCorp 전용 Policy-as-Code 언어. HCL/Python과 유사한 문법을 제공하며 HCP Terraform에서 네이티브로 실행됩니다.
- **OPA (Open Policy Agent)**: CNCF 오픈소스 정책 엔진으로 **Rego** 언어를 사용합니다. Kubernetes 등 타 플랫폼과 정책을 공유할 때 유리하며 HCP Terraform에서도 공식 지원됩니다.

> **🎯 실전/시험 함정: Sentinel/OPA는 어느 시점에 실행되는가?**
> **반드시 `Plan` 이후, `Apply` 이전**에 실행됩니다! `Apply` 이후에 사후 탐지하는 도구가 아니므로, 위반 리소스가 클라우드에 생성되기 전에 사전 차단(Preventive Control)할 수 있습니다. 또한 `Hard Mandatory` 정책은 조직 소유자(Organization Owner)라도 Override할 수 없다는 점이 단골 출제 포인트입니다.

---

## 4. VCS 워크플로우, Run Triggers, Health Assessments & Drift

- **VCS-Driven Workflow**: GitHub/GitLab 저장소와 워크스페이스를 연결하면 Pull Request(PR) 생성 시 자동으로 **Speculative Plan(가상 Plan, Apply 불가)** 이 실행되어 PR 코멘트로 변경 내역을 보고하고, `main` 브랜치 머지 시 자동 `Apply`(또는 수동 승인 후 `Apply`)가 진행됩니다.
- **Run Triggers**: `network` 워크스페이스의 Apply가 성공적으로 끝나면, 이를 의존하는 `app` 워크스페이스의 Plan/Apply를 **자동으로 연쇄 트리거**합니다.
- **Health Assessments (Continuous Validation & Drift Detection)**: HCP Terraform Plus 이상에서 제공되며, 엔지니어가 실행하지 않아도 주기적으로 백그라운드에서 **Drift Detection(실제 인프라와 State의 불일치 탐지)** 과 **`check` 블록 기반 Continuous Validation** 을 수행하여 대시보드와 Slack/Webhook으로 경보를 보냅니다.

> **🎯 실전/시험 함정: PR(Pull Request)에서 실행되는 Speculative Plan으로 인프라를 변경할 수 있는가?**
> **절대 불가능합니다.** VCS 연동 시 PR 브랜치에서 실행되는 Plan은 오직 코드 리뷰를 위한 **Speculative Plan(읽기 전용 시뮬레이션)** 이며, State를 잠그거나 변경하지 않고 `Apply` 버튼도 활성화되지 않습니다. 실제 Apply는 지정된 기본 브랜치(`main`)에 머지되었을 때만 트리거됩니다.


---

## 5. 실전 Policy-as-Code Lab: Sentinel & OPA + HCP Dynamic Credentials

```python
# [Sentinel Policy] 모든 EC2 인스턴스는 허용된 타입만 사용 & 필수 태그 강제
import "tfplan/v2" as tfplan

allowed_types = ["t3.micro", "t3.small", "m7g.large", "m7g.xlarge"]

ec2_instances = filter tfplan.resource_changes as _, rc {
    rc.type is "aws_instance" and
    (rc.change.actions contains "create" or rc.change.actions contains "update")
}

main = rule {
    all ec2_instances as _, inst {
        inst.change.after.instance_type in allowed_types and
        keys(inst.change.after.tags) contains "Owner"
    }
}
```

### HCP Terraform Dynamic Provider Credentials (OIDC)
- Workspace 환경변수에 `TFC_AWS_PROVIDER_AUTH = "true"` 및 `TFC_AWS_RUN_ROLE_ARN = "arn:aws:iam::123456789012:role/tfc-prod"` 를 설정하면 정적 `AWS_ACCESS_KEY_ID` 없이 매 Run(Plan/Apply)마다 단기 OIDC STS 토큰을 자동 발급받습니다.


---

## 6. HCP Terraform 거버넌스: Projects · Variable Sets · Policy Enforcement Levels

### 6.1 Sentinel / OPA Policy-as-Code 3단계 강제 수준 (Enforcement Levels)
| 강제 수준 | 정책 위반 시 동작 | 실무 적용 예시 |
| :--- | :--- | :--- |
| **Advisory** | 경고(Warning)만 출력하고 **Apply 자동 진행 허용** | 신규 권장 태그(`CostCenter`) 도입 초기 계도 기간 |
| **Soft-Mandatory** | 기본 차단되나 **권한 있는 관리자(Policy Override 권한)가 사유 입력 후 예외 승인 가능** | 비용 상한 초과 시 팀장 승인 하에 예외 배포 |
| **Hard-Mandatory** | **어떤 관리자도 우회 불가**, 무조건 Apply 차단 | 퍼블릭 S3 버킷 생성, `0.0.0.0/0` SSH 오픈, 미암호화 RDS 차단 |

### 6.2 HCP Terraform Variable Sets & VCS-Driven Workflow
- **Variable Sets**: 조직 내 수십 개 Workspace에 공통으로 쓰이는 `region`, `corp_proxy`, OIDC Role ARN을 한 번만 정의하고 Project/Workspace 그룹에 일괄 바인딩합니다.
- **우선순위**: Workspace 개별 변수 > Variable Set 변수 (동일 키 충돌 시 Workspace가 덮어씀).
- **Speculative Plan (PR 코멘트)**: GitHub PR이 열릴 때마다 HCP Terraform이 자동으로 읽기 전용 `plan`을 실행해 변경 내역과 비용 추정(Cost Estimation), 정책 검사 결과를 PR에 표시하며, `main` 머지 시에만 `apply`를 실행합니다.


---

## 7. HCP Terraform 엔터프라이즈 아키텍처: Projects · Teams · Run Tasks · Agent

### 7.1 HCP Terraform Run Tasks (서드파티 보안/비용 게이트 통합)
- **동작 원리**: `Plan` 완료 후 `Apply` 실행 전(Pre-apply) 또는 `Post-plan` 단계에서 외부 보안 스캐너(**Snyk, Checkov, Wiz, Bridgecrew**) 또는 비용 예측 도구(**Infracost**)로 Plan JSON을 Webhook 전송해 취약점(예: 암호화 없는 EBS, 퍼블릭 RDS)이 있으면 Apply를 자동 차단합니다.
- **강제 수준**: Mandatory(실패 시 차단) vs Advisory(경고만 표시).

### 7.2 HCP Terraform Agents (프라이빗 네트워크 / 온프레미스 배포)
- 사내 폐쇄망(Private VPC, 온프레미스 VMware/OpenShift/Vault) 리소스를 프로비저닝해야 할 때, HCP Terraform SaaS에서 직접 접속할 수 없으므로 사내망에 경량 **Terraform Cloud Agent** 컨테이너를 실행합니다.
- Agent가 HCP Terraform으로 아웃바운드 HTTPS(443) 폴링 연결을 맺어 Job을 가져와 실행하므로 사내 방화벽 인바운드 포트를 열 필요가 없습니다.

### 7.3 Terraform Associate (004) 시험 직전 최종 함정 체크리스트 6선
1. `.terraform/` 디렉토리는 **Git에 절대 커밋하지 않고(`.gitignore`)**, **`.terraform.lock.hcl`은 반드시 Git에 커밋**합니다.
2. `sensitive = true`는 CLI 출력만 가릴 뿐 **`terraform.tfstate`에는 평문 저장**됩니다. 진정한 State 보호는 **`ephemeral` + `*_wo`** 입니다.
3. `terraform destroy`는 `-target` 없이 실행 시 현재 Workspace의 **모든 리소스를 삭제**하며, `terraform apply -destroy`와 동일합니다.
4. `provisioner` (`local-exec`, `remote-exec`)는 HashiCorp가 공식적으로 **Last Resort(최후의 수단)** 로 분류하며, 실패 시 리소스가 `tainted` 상태가 되어 다음 Apply 시 교체됩니다 (`on_failure = continue` 옵션 가능).
5. `data` 블록은 읽기 전용 조회만 수행하며 State를 수정하지 않습니다.
6. HCP Terraform에서 `Apply` 직전 정책 검증 엔진은 **Sentinel** 및 **OPA (Open Policy Agent)** 입니다.


---

## 8. HCP Terraform 고급 거버넌스: Dynamic Credentials (Azure/GCP) · Ephemeral Stacks · OPA

### 8.1 HCP Terraform OPA (Open Policy Agent - Rego) 실전 정책 예제
HCP Terraform은 HashiCorp 전용 Sentinel 외에도 오픈소스 CNCF 표준인 **OPA (Rego 언어)** 를 네이티브 Policy-as-Code 엔진으로 지원합니다.

```rego
# policy/s3_encryption.rego: 모든 신규/수정 S3 버킷에 SSE-KMS 암호화 강제 (Hard-Mandatory)
package terraform.policies

import input.tfplan as tfplan

deny[msg] {
    rc := tfplan.resource_changes[_]
    rc.type == "aws_s3_bucket_server_side_encryption_configuration"
    rule := rc.change.after.rule[_]
    algo := rule.apply_server_side_encryption_by_default[_].sse_algorithm
    algo != "aws:kms"
    msg := sprintf("S3 bucket encryption '%s' must use aws:kms (found: %s)", [rc.address, algo])
}
```

### 8.2 HCP Terraform Stacks (Deferred Changes & Multi-Region Orchestration)
- **Terraform Stacks** 는 여러 개의 상호 의존적인 컴포넌트(예: VPC + EKS + Helm Addons)와 다중 리전/다중 환경 배포를 단일 선언적 `.tfcomponent.hcl` / `.tfdeploy.hcl` 로 묶어 **한 번의 실행으로 계층 간 의존성과 지연된 변경(Deferred Changes)을 자동 조율**하는 차세대 HCP Terraform 오케스트레이션 기능입니다.
