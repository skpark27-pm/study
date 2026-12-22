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
---

## 9. HCP Terraform 아키텍처 심층: Execution Modes · Run Pipeline · Run Triggers

HCP Terraform(구 Terraform Cloud)은 단순한 원격 State 저장소를 넘어 조직의 모든 인프라 변경을 **승인 · 정책 검사 · 비용 추산 · 감사 추적**하는 중앙 제어 평면입니다.

### 9.1 3대 Execution Modes 정밀 비교

| Execution Mode | Plan / Apply 실행 위치 | State 저장 위치 | 적합한 아키텍처 및 시험 키워드 |
| :--- | :--- | :--- | :--- |
| **Remote (기본값)** | HCP Terraform 클라우드 관리형 컨테이너 | HCP Terraform (암호화 관리) | 퍼블릭 클라우드(AWS/GCP/Azure) 표준 배포, VCS 연동, OIDC Dynamic Credentials |
| **Local** | 개발자 노트북 또는 자사 기존 CI 러너(Jenkins/GitLab) | HCP Terraform (Backend만 활용) | 사내 기존 CI 파이프라인을 유지하면서 State 잠금·UI 감사만 HCP로 통합할 때 |
| **Agent** | 사내 프라이빗 VPC / 온프레미스 망에 배포된 `tfc-agent` | HCP Terraform | **방화벽 내부 프라이빗 DB/온프렘 vSphere/폐쇄망 EKS**에 인바운드 포트 개방 없이 안전 배포 |

### 9.2 Run Pipeline 6단계 생명주기와 Run Tasks 개입 지점

```text
[1. VCS Push / API / Run Trigger]
        │
        ▼
[2. Pre-Plan Run Task] ──(예: Checkov / TFLint 정적 코드 보안 스캔)
        │
        ▼
[3. Terraform Plan] + [Cost Estimation (월간 예상 비용 delta 산출)]
        │
        ▼
[4. Post-Plan Run Task] + [Policy-as-Code (Sentinel / OPA)] ──(위반 시 Soft Override or Hard Fail)
        │
        ▼  (사람 승인 Confirm 또는 Auto-Apply)
[5. Pre-Apply Run Task] ──(예: ServiceNow 변경 티켓 승인 상태 실시간 조회)
        │
        ▼
[6. Terraform Apply] ──► [Post-Apply Run Task] ──► [하위 Workspace로 Run Trigger 자동 실행!]
```

* **Speculative Plan (추측성 계획)**: GitHub Pull Request를 열거나 커밋을 추가할 때 HCP Terraform이 자동으로 실행하는 읽기 전용 Plan입니다. State Lock을 걸지 않으며 절대 Apply로 이어질 수 없고, 오직 PR 머지 전 변경 영향도 리뷰 용도로만 사용됩니다.
* **`tfe_outputs` vs `terraform_remote_state`**: HCP Terraform 워크스페이스 간 데이터 공유 시 `terraform_remote_state`는 대상 워크스페이스의 **전체 State 파일 읽기 권한**을 요구해 과도한 권한(시크릿 노출 위험)이 생기므로, 비민감 Output만 최소 권한으로 읽는 **`tfe_outputs` 데이터 소스** 사용이 권장됩니다.

---

## 10. Policy-as-Code 심층 비교: Sentinel (v2) vs OPA (Rego) 실전 라이브러리

`004` 시험에서는 HCP Terraform의 두 가지 공식 정책 엔진인 **Sentinel**과 **OPA(Open Policy Agent)** 의 구조와 강제 수준(Enforcement Level)을 모두 출제합니다.

### 10.1 Sentinel vs OPA 아키텍처 비교표

| 비교 항목 | HashiCorp Sentinel | Open Policy Agent (OPA / Rego) |
| :--- | :--- | :--- |
| **언어 & 생태계** | HashiCorp 전용 DSL (`.sentinel`) | CNCF 오픈소스 **Rego** (Kubernetes Gatekeeper, Envoy 등과 표준 통일) |
| **주요 입력 객체** | `tfplan/v2`, `tfconfig/v2`, `tfstate/v2`, `tfrun` | `input` (Terraform Plan JSON 스키마: `input.resource_changes`) |
| **강제 수준 (Enforcement)** | `advisory`, `soft-mandatory`, `hard-mandatory` | `advisory`, `mandatory` (HCP UI/API에서 설정; `soft-mandatory` 명칭은 Sentinel 고유) |
| **로컬 CLI 테스트** | `sentinel test`, `sentinel apply` | `opa eval`, `conftest test tfplan.json` |

### 10.2 실전 Sentinel (`tfplan/v2`) & OPA (`Rego`) 정책 코드 비교 Lab

```sentinel
# [Sentinel] prod-security-guard.sentinel
# 1) tfplan/v2 임포트: Plan 결과 내 모든 생성/수정 리소스 검사
import "tfplan/v2" as tfplan

# 모든 S3 버킷 퍼블릭 액세스 차단 강제
s3_public_blocks = filter tfplan.resource_changes as _, rc {
    rc.type is "aws_s3_bucket_public_access_block" and
    (rc.change.actions contains "create" or rc.change.actions contains "update")
}

block_all_public_s3 = rule {
    all s3_public_blocks as _, pb {
        pb.change.after.block_public_acls is true and
        pb.change.after.block_public_policy is true and
        pb.change.after.ignore_public_acls is true and
        pb.change.after.restrict_public_buckets is true
    }
}

# 프로덕션 워크스페이스에서만 비용 상한($5,000/월) 검사 시 tfrun 임포트 활용 가능
main = rule {
    block_all_public_s3
}
```

```rego
# [OPA Rego] policy/ebs_encryption.rego
package terraform.policies

import rego.v1

# 모든 신규/수정 EBS 볼륨은 반드시 encrypted = true 여야 함 (미설정 시 Deny 메시지 반환)
deny contains msg if {
    some rc in input.resource_changes
    rc.type == "aws_ebs_volume"
    "create" in rc.change.actions
    not rc.change.after.encrypted
    msg := sprintf("보안 정책 위반: EBS 볼륨 '%s'에 encrypted = true가 누락되었습니다.", [rc.address])
}
```

---

## 11. 엔터프라이즈 거버넌스: Private Registry · No-Code · Dynamic Credentials & Stacks

### 11.1 Private Registry & No-Code Provisioning (플랫폼 엔지니어링 표준)

* **Private Registry**: 조직 내부 검증을 거친 Terraform 모듈과 사내 커스텀 프로바이더를 중앙 호스팅합니다. 네이밍 규약은 `<HOSTNAME>/<ORG>/<MODULE_NAME>/<PROVIDER>` (예: `app.terraform.io/acme-corp/secure-rds/aws`)입니다.
* **No-Code Ready Modules**: 개발자가 HCL 코드를 한 줄도 작성하지 않고, 플랫폼 팀이 Private Registry에 게시한 모듈을 HCP Terraform UI에서 변수 몇 개(예: `db_size`, `environment`)만 클릭 입력해 즉시 안전한 워크스페이스와 인프라를 프로비저닝하는 셀프서비스 기능입니다.

### 11.2 GCP & Azure OIDC Dynamic Credentials 구성 예시

```hcl
# HCP Terraform Workspace 환경변수(Environment Variables)에 정적 키 대신 OIDC 설정만 주입!
# [GCP 예시]
# TFC_GCP_PROVIDER_AUTH = true
# TFC_GCP_RUN_SERVICE_ACCOUNT_EMAIL = "tf-deployer@prod-proj.iam.gserviceaccount.com"
# TFC_GCP_WORKLOAD_PROVIDER_NAME = "projects/123456789/locations/global/workloadIdentityPools/hcp-pool/providers/hcp-tf"

# [Azure 예시]
# TFC_AZURE_PROVIDER_AUTH = true
# TFC_AZURE_RUN_CLIENT_ID = "00000000-1111-2222-3333-444444444444"
```

* **시험 포인트**: Plan 단계와 Apply 단계에 서로 다른 권한(Plan은 `ReadOnly`, Apply는 `Admin`)의 Role을 분리할 수 있도록 **`TFC_AWS_PLAN_ROLE_ARN` / `TFC_AWS_APPLY_ROLE_ARN`** 처럼 단계별 분리 변수를 지원합니다!

### 11.3 Terraform Stacks (`.tfcomponent.hcl` & `.tfdeploy.hcl`) 핵심 구조

* 기존 Workspace + Run Triggers 방식은 "VPC → EKS → Helm" 계층이 늘어날수록 수십 개의 워크스페이스를 수동 연결해야 했습니다.
* **Terraform Stacks**는 ① `components.tfcomponent.hcl`에서 컴포넌트 의존성과 프로바이더를 선언하고, ② `deployments.tfdeploy.hcl`에서 `dev`, `staging`, `prod-us`, `prod-kr` 등 다중 환경/리전 배포 및 `orchestrate` 자동 승인 규칙(`auto_approve`)을 한 곳에서 선언적으로 오케스트레이션합니다.

### 11.4 Domain 4 시험 최다 출제 함정 체크리스트 6선

1. **CLI Workspace (`terraform workspace new prod`)는 보안 격리를 제공하는가?** → **아니다.** 동일한 Backend 버킷과 동일한 자격증명 안에서 State 파일 경로(`env:/prod/terraform.tfstate`)만 나눌 뿐입니다. 진정한 IAM/변수/Policy 격리는 **HCP Terraform Workspace + Project**가 제공합니다.
2. **Variable Set의 우선순위는?** → Workspace에 직접 설정된 변수가 상위 Project/Organization **Variable Set보다 우선**합니다.
3. **`soft-mandatory` 정책 실패 시 누가 Override 할 수 있는가?** → Organization Owner 또는 **해당 Policy Set에 대해 Policy Override 권한이 부여된 Team**만 사유를 남기고 덮어쓸 수 있습니다 (`hard-mandatory`는 누구도 Override 불가).
4. **Health Assessments (Drift Detection & Continuous Validation)는 무료 티어에서도 무제한인가?** → 유료 플랜(Plus/Enterprise) 기능으로, 주기적으로 백그라운드에서 `-refresh-only` 성격의 검사와 HCL `check` 블록을 자동 실행해 슬랙/웹훅으로 경보를 보냅니다.
5. **VCS 워크플로우에서 PR을 열었는데 왜 Apply 버튼이 안 보이는가?** → PR 이벤트는 기본적으로 **Speculative Plan**만 트리거합니다. 실제 Apply는 설정된 기본 브랜치(예: `main`)에 머지될 때 실행됩니다.
6. **프라이빗 온프레미스 네트워크에 있는 vSphere/DB를 HCP Terraform으로 배포하려면?** → **HCP Terraform Agents**를 사내망에 아웃바운드 HTTPS(443) 폴링 방식으로 띄워 `Agent Execution Mode`로 실행합니다.
---

## 12. HCP Terraform 엔터프라이즈 운영 아키텍처: Projects · Teams · RBAC · Audit Trails

대규모 조직이 수백 개의 Terraform 워크스페이스를 안전하게 운영하려면 **Project 계층 기반 RBAC**, **Variable Sets 스코핑**, 그리고 **Audit Trail** 아키텍처를 결합해야 합니다.

### 12.1 HCP Terraform 조직 권한 모델 (Organization vs Project vs Workspace)

| 계층 | 역할 및 주요 설정 | 최소 권한 RBAC 모범 사례 |
| :--- | :--- | :--- |
| **Organization** | 최상위 테넌트, SSO(SAML/OIDC) 연동, Policy Sets, Private Registry, Audit Trail | `owners` 팀은 극소수 플랫폼 관리자만 포함 (일상 배포에는 미사용) |
| **Project** | 워크스페이스 논리적 그룹(예: `payments-prod`, `data-platform-dev`), Project-scoped Variable Sets | 앱 팀에게 자신의 `Project` 내 `Admin` 또는 `Maintain` 권한만 위임해 타 팀 워크스페이스 열람/수정 원천 차단 |
| **Workspace** | 단일 인프라 단위 + State + Run History + Health Assessments | `read`(Plan만 보기), `plan`(Speculative Plan), `write`(Apply 실행), `admin`(설정/삭제) 세분화 |

### 12.2 Variable Sets 스코핑 & 우선순위 충돌 해결 규칙

```text
[우선순위 낮음] Organization Global Variable Set (예: 공통 AWS_DEFAULT_REGION = ap-northeast-2)
       │
       ▼ (덮어씀)
[우선순위 중간] Project-Scoped Variable Set (예: payments-prod 프로젝트 전용 OIDC Role ARN)
       │
       ▼ (덮어씀)
[우선순위 높음] Workspace-Specific Variables (특정 워크스페이스에 직접 선언된 변수/환경변수)
```

* **Sensitive Variable 보호 규칙**: HCP Terraform에서 변수를 `Sensitive` 체크박스로 마킹하면 **Write-Only**로 전환되어, 조직 Admin이라도 UI/API에서 저장된 값을 다시 읽을 수 없으며 오직 런타임 컨테이너 메모리로만 주입됩니다. (단, 일반 리소스 인자에 넣으면 State 내부에는 여전히 저장될 수 있으므로 HCL 단의 `ephemeral` + `*_wo`와 함께 쓸 때 완전한 종단간 무흔적 보안이 완성됩니다!)

---

## 13. 실전 GitOps + HCP Terraform + OIDC + Policy-as-Code 통합 아키텍처 Lab

### 13.1 엔터프라이즈 VCS-Driven GitOps 배포 흐름

```bash
# 1. 개발자가 피처 브랜치에서 HCL 수정 후 GitHub PR 생성
git checkout -b feat/add-redis-cluster
# ... main.tf 수정 ...
git commit -am "feat: add ElastiCache Valkey cluster with KMS encryption"
git push origin feat/add-redis-cluster

# 2. HCP Terraform이 Webhook 수신 → 자동으로 Speculative Plan 실행 (State Lock 없음)
# 3. PR 코멘트에 Plan 요약 + Cost Estimation(+월 $142.50) + Sentinel/OPA 결과 표시
# 4. 동료 리뷰어 Approve & main 브랜치 Merge
# 5. HCP Terraform이 Run Queue에 정식 Run 등록:
#    - OIDC로 AWS STS에서 단기 자격증명 발급 (장기 AWS Access Key 0개!)
#    - Pre-plan / Post-plan Run Tasks (Wiz/Checkov) 통과
#    - Sentinel/OPA Policy Check 통과
#    - Auto-apply(Non-Prod) 또는 Tech Lead 1-Click Confirm(Prod) 후 Apply 완료
#    - Apply 성공 시 연결된 하위 Workspace(app-service)로 Run Trigger 자동 발화!
```

### 13.2 Sentinel vs OPA 정책 테스트 및 CI 통합 스크립트 예시

```bash
# 로컬/CI에서 OPA Rego 정책 사전 검증 (conftest 또는 opa eval 사용)
terraform plan -out=tfplan.bin
terraform show -json tfplan.bin > tfplan.json

# OPA CLI로 정책 평가 — 위반 메시지 배열이 비어있지 않으면 Exit Code 비정상으로 차단
opa eval \
  --fail-defined \
  --input tfplan.json \
  --data ./policy/ebs_encryption.rego \
  "data.terraform.policies.deny[_]"
```

### 13.3 CLI Workspace vs HCP Terraform Workspace 최종 비교표

| 비교 기준 | OSS CLI Workspace (`terraform workspace`) | HCP Terraform Workspace |
| :--- | :--- | :--- |
| **State 저장 구조** | 동일 Backend 버킷 내 접두사 경로(`env:/prod/terraform.tfstate`) | 독립된 암호화 State 저장소 + 전체 버전 히스토리 |
| **자격증명/변수 격리** | **격리 불가** (동일한 로컬 환경변수/프로필 공유) | **완전 격리** (워크스페이스별 별도 OIDC Role 및 Sensitive 변수) |
| **접근 제어 (RBAC)** | 백엔드 스토리지(S3) 전체 버킷 권한과 사실상 동일 | Team / Project 단위 세밀한 `read`/`plan`/`write`/`admin` 제어 |
| **정책 및 감시** | 없음 (외부 CI 스크립트로 직접 구축) | 내장 **Sentinel / OPA**, **Cost Estimation**, **Health Assessments** |
| **적합한 용도** | 개인 실험, 1인 개발자 임시 브랜치 테스트 | 프로덕션 팀 협업, `dev`/`stage`/`prod` 환경 격리 표준 |
---

## 14. HCP Terraform API 자동화 · Terraform Enterprise(TFE) 아키텍처 · Drift 복구 전략

### 14.1 HCP Terraform vs Terraform Enterprise (TFE) 선택 기준

| 비교 항목 | HCP Terraform (SaaS) | Terraform Enterprise (Self-Hosted) |
| :--- | :--- | :--- |
| **호스팅 주체** | HashiCorp 관리형 클라우드 (AWS 기반 SaaS) | 고객 자체 클라우드(AWS/GCP/Azure) 또는 온프레미스 Kubernetes/VM |
| **데이터 주권 & 규정 준수** | State와 로그가 HashiCorp SaaS에 저장 (프라이빗 망 실행은 **Agent**로 가능) | 금융/국방/공공 등 **State·VCS·네트워크 전체가 사내 물리 망 외부로 절대 나갈 수 없을 때** |
| **TFE 핵심 구성 요소** | 완전 관리형 (무운영) | Active/Active 다중 노드 컨테이너 + **PostgreSQL** + **Object Storage(S3/GCS)** + **Redis** |
| **워크스페이스 자동화** | `hashicorp/tfe` 프로바이더로 워크스페이스·변수·팀을 코드로 관리 (**Workspace-as-Code**) | 동일한 `tfe` 프로바이더에 `hostname = "tfe.internal.acme.com"` 지정해 사용 |

### 14.2 Workspace-as-Code (`tfe` Provider) 실전 자동화 Lab

```hcl
# admin_workspaces.tf — 수백 개 팀의 HCP Terraform 워크스페이스와 OIDC 변수를 코드로 일괄 생성!
terraform {
  required_providers {
    tfe = {
      source  = "hashicorp/tfe"
      version = "~> 0.62"
    }
  }
}

resource "tfe_project" "payments" {
  organization = "acme-corp"
  name         = "payments-platform"
}

resource "tfe_workspace" "payments_prod" {
  name                  = "payments-core-prod"
  organization          = "acme-corp"
  project_id            = tfe_project.payments.id
  execution_mode        = "remote"
  auto_apply            = false # 운영 환경은 반드시 사람 승인(Confirm) 강제
  assessments_enabled   = true  # Health Assessments (Drift + Continuous Validation) 활성화
  terraform_version     = "1.12.0"

  vcs_repo {
    identifier     = "acme-corp/payments-infra"
    branch         = "main"
    oauth_token_id = var.github_oauth_token_id
  }
}

resource "tfe_variable" "oidc_role" {
  key          = "TFC_AWS_RUN_ROLE_ARN"
  value        = "arn:aws:iam::222233334444:role/HCPTerraformPaymentsProdRole"
  category     = "env"
  workspace_id = tfe_workspace.payments_prod.id
}
```

---

## 15. 엔터프라이즈 Policy-as-Code 심화 Lab: Sentinel 비용 상한 통제 & 모듈 거버넌스

HCP Terraform Plus/Enterprise의 **Cost Estimation** 기능은 `terraform plan` 직후 리소스별 월간 예상 비용을 계산해 `tfrun.cost_estimate` 객체로 Sentinel 정책에 넘겨줍니다. 이를 통해 *"한 번의 PR로 월 비용이 \$1,000 이상 증가하면 즉시 차단"*하는 FinOps 가드레일을 자동화할 수 있습니다.

### 15.1 Sentinel `tfrun.cost_estimate` + `tfconfig/v2` 실전 정책 Lab

```sentinel
# [Sentinel] finops_and_registry_guard.sentinel
import "tfrun"
import "tfconfig/v2" as tfconfig
import "decimal"

# 1. 월간 비용 증가분(delta_monthly_cost)이 $1,000을 초과하면 차단 (soft-mandatory 권장)
max_monthly_delta = decimal.new(1000)

cost_within_budget = rule {
    tfrun.cost_estimate is undefined or
    decimal.new(tfrun.cost_estimate.delta_monthly_cost).less_than(max_monthly_delta)
}

# 2. 모든 자식 모듈은 반드시 조직의 사내 Private Registry(app.terraform.io/acme-corp/)에서만 가져와야 함!
#    (외부 검증 안 된 GitHub 개인 저장소 모듈 사용 원천 차단 — 공급망 보안)
all_module_calls = values(tfconfig.module_calls)

only_approved_registry_modules = rule {
    all all_module_calls as mc {
        mc.source matches "^app\\.terraform\\.io/acme-corp/.*" or
        mc.source matches "^\\./.*"
    }
}

main = rule {
    cost_within_budget and only_approved_registry_modules
}
```

### 15.2 HCP Terraform Health Assessments 장애 대응 흐름

1. **Drift Detection (백그라운드 주기 검사)**: HCP Terraform이 주기적으로 워크스페이스 리소스의 실제 클라우드 상태와 마지막 State를 비교합니다. 콘솔 수동 변경이 발견되면 UI/Webhook/Slack으로 알림을 보냅니다.
2. **Continuous Validation (`check` 블록 재평가)**: 코드가 바뀌지 않더라도 배포된 SSL 인증서 만료 임박, 백엔드 API 503 장애 등을 HCL `check` 블록으로 계속 재검사해 조기 경보합니다.
3. **복구 선택지**:
   - 의도된 긴급 콘솔 변경이었다면 → `.tf` 코드에 반영 후 새 PR 머지 (또는 Refresh-Only Run으로 State만 동기화).
   - 승인되지 않은 수동 변경이었다면 → HCP Terraform에서 정식 Plan & Apply를 실행해 **코드(Single Source of Truth) 기준으로 원복(Reconcile)**!
---

## 16. HCP Terraform 마이그레이션 플레이북 & `004` 엔터프라이즈 시나리오 종합 정리

기존 로컬 State 또는 S3 Remote Backend에서 HCP Terraform(`cloud {}` 블록)으로 팀을 이관할 때는 **무중단 State 마이그레이션**과 **실행 모드 전환** 순서를 정확히 지켜야 합니다.

### 16.1 S3 Backend → HCP Terraform (`cloud {}`) 무중단 마이그레이션 5단계 Lab

```hcl
# 1. 기존 backend "s3" {} 블록을 제거하고 cloud {} 블록으로 교체 (동시 선언 시 에러!)
terraform {
  cloud {
    organization = "acme-corp"

    workspaces {
      name = "payments-core-prod"
      # 또는 여러 환경을 태그로 매핑할 때: tags = ["payments", "prod"]
    }
  }
}
```

```bash
# 2. HCP Terraform API 토큰 로컬 로그인 (~/.terraform.d/credentials.tfrc.json 생성)
terraform login

# 3. 초기화 시 기존 S3 State를 HCP Terraform으로 자동 복사할지 묻는 프롬프트에 'yes' 응답
terraform init -migrate-state

# 4. 마이그레이션 검증: HCP UI에서 State 버전 확인 후 Plan에 변경(Diff)이 0건인지 확인!
terraform plan

# 5. 기존 S3 버킷의 구 State 파일은 혼선 방지를 위해 백업 후 아카이브/접근 차단
```

### 16.2 HCP Terraform 엔터프라이즈 아키텍처 패턴별 최적 선택표

| 엔터프라이즈 요구사항 | 최적 HCP Terraform 구성 조합 | 비고 / 시험 함정 |
| :--- | :--- | :--- |
| **개발팀마다 클라우드 계정은 다르지만 공통 프록시/리전 설정 공유** | **Project-Scoped Variable Sets** + Workspace별 OIDC Role | Workspace 변수가 Variable Set을 덮어씀 |
| **PR 머지 전 예상 비용 증가분과 보안 정책 위반 여부 자동 리뷰** | **VCS Workflow** + **Speculative Plan** + **Cost Estimation** + **Sentinel/OPA** | PR의 Speculative Plan은 State 잠금을 걸지 않음 |
| **비전문가(앱 개발자)가 승인된 표준 DB/캐시 인프라를 직접 생성** | **Private Registry** + **No-Code Ready Modules** | HCL 작성 없이 UI 폼 입력만으로 거버넌스 준수 워크스페이스 생성 |
| **인바운드 포트가 완전히 닫힌 사내망/온프레미스 vSphere 배포** | **HCP Terraform Agents** (`execution_mode = "agent"`) | 에이전트가 HCP로 아웃바운드 443 폴링 (인바운드 방화벽 개방 불필요) |
| **네트워크 변경 완료 시 연결된 5개 앱 워크스페이스 자동 재배포** | **Run Triggers** (또는 다중 컴포넌트 조율 시 **Terraform Stacks**) | Run Trigger는 상위 Apply 성공 시 하위 Workspace Run을 자동 큐잉 |
| **Terraform 코드 변경 없이도 백그라운드 설정 드리프트 & 인증서 만료 감시** | **Health Assessments** (Drift Detection + Continuous Validation `check`) | 유료 플랜 기능. `check` 블록은 배포를 막지 않고 지속 경고 |
| **외부 보안 스캐너(Snyk/Wiz) 결과를 Apply 전 필수 승인 게이트로 통합** | **Run Tasks** (`post_plan` 단계 + `Mandatory` 강제 수준) | `post_plan` 시점에 Plan JSON을 외부 Webhook으로 전달해 취약점 평가 |
---

## 17. HCP Terraform 팀 RBAC 권한 매트릭스 & Cost Estimation / Audit Trail 실무

### 17.1 Workspace 수준 Team Permissions 4단계 상세 비교

| 팀 권한 수준 | State 읽기 / Variable 보기 | Speculative Plan | Apply / Destroy 실행 | State 강제 잠금 해제 & 변수 수정 |
| :--- | :---: | :---: | :---: | :---: |
| **`read`** | 읽기 전용 (State & Output 조회) | 불가 | 불가 | 불가 |
| **`plan`** | 가능 | **가능** (PR Plan 확인) | 불가 | 불가 |
| **`write`** | 가능 | 가능 | **가능** (일반 배포 담당자) | 잠금 해제 가능 / 워크스페이스 설정 변경 불가 |
| **`admin`** | 가능 | 가능 | 가능 | **모든 설정·VCS·삭제·팀 권한 관리 가능** |

> **Custom Permissions 활용**: 보안팀에게는 `Run Tasks`/`Policy Override` 권한만 주거나, 릴리스 매니저에게는 변수 수정 권한 없이 `Apply` 승인(`Approve Plans`) 권한만 부여하는 세밀한 커스텀 권한을 할당할 수 있습니다.

### 17.2 Cost Estimation & Audit Trail 엔터프라이즈 활용 팁

* **Cost Estimation 한계 숙지**: HCP Terraform의 비용 추산은 AWS/GCP/Azure의 주요 정액 리소스(EC2, RDS, EBS, NAT Gateway 등) 시간당/월간 예상 금액을 산출하지만, **S3 데이터 전송량(Egress)이나 DynamoDB 요청 수처럼 트래픽에 비례하는 종량제(Usage-based) 변동비는 추산에서 제외**되거나 $0으로 표시됩니다.
* **Audit Trails API**: 조직의 모든 로그인, 토큰 발급, Policy Override, State 다운로드, 변수 변경 이력은 JSON Audit Log 스트림으로 Splunk/Datadog SIEM에 실시간 전송해 SOC2/ISO 27001 감사 증적으로 즉시 활용할 수 있습니다.
