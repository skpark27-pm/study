#!/usr/bin/env python3
"""
Upgrade /sap (AWS SAP-C03/C02) and /aigp (IAPP AIGP) CBT pools to 2,000 unique,
high-difficulty, closely-competing confusable-option questions each.
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psychometric_cbt_engine import (
    generate_2000_questions,
    save_track_cbt,
    validate_no_silly_text,
)

REPO = "/Users/sungkyu/Study/study"

# ==============================================================================
# 1. AWS SAP-C03 / C02 (4 Domains: 26% / 29% / 25% / 20% = 520 + 580 + 500 + 400 = 2000)
# ==============================================================================
SAP_DOMAINS = [
    ("domain1", "Domain 1: 조직 복잡성을 위한 설계 (Organizational Complexity)", 520, [
        ("멀티 계정 랜딩존 및 거버넌스", [
            {
                "name": "AWS Control Tower + Account Factory for Terraform (AFT)",
                "option": "AWS Control Tower 랜딩존과 Account Factory for Terraform(AFT) 파이프라인으로 신규 계정 자동 프로비저닝·가드레일을 적용한다",
                "best_for": "수십~수백 개 계정에 표준 가드레일·로깅·보안 기준선을 GitOps(Terraform) 기반으로 자동 배포",
                "constraint": "멀티 계정 확장 시 운영 오버헤드 최소화 및 IaC 드리프트 방지",
                "limit": "단일 계정의 세밀한 애플리케이션 배포 파이프라인 자체가 아니며 초기 랜딩존 구조 설계가 선행되어야 함",
                "diff": "수동 Organizations 생성보다 표준화된 예방·탐지 가드레일과 Terraform 기반 계정 커스터마이징 자동화에 압도적입니다.",
            },
            {
                "name": "AWS Organizations SCP (Service Control Policies)",
                "option": "AWS Organizations OU 단위에 SCP(Service Control Policy)를 연결해 리전 제한 및 보안 서비스 비활성화를 원천 차단한다",
                "best_for": "멤버 계정의 루트 사용자·AdministratorAccess 권한조차 우회할 수 없는 최대 허용 권한 경계(Guardrail) 강제",
                "constraint": "계정 내부 IAM 실수나 침해 시에도 허용 리전 외 리소스 생성·CloudTrail 중지를 절대 불가하게 통제",
                "limit": "권한을 직접 부여(Grant)하지 못하며 관리 계정(Management Account) 자체에는 적용되지 않음",
                "diff": "IAM 권한 경계나 AWS Config 탐지 규칙과 달리, OU 전체에 걸쳐 실행 자체를 사전(Preventive) 차단합니다.",
            },
            {
                "name": "AWS RAM (Resource Access Manager)",
                "option": "AWS RAM으로 Transit Gateway·서브넷·Route 53 Resolver 규칙을 Organizations 전체 OU와 안전하게 공유한다",
                "best_for": "네트워크·공유 서비스 계정에서 생성한 서브넷·TGW·IPAM 풀을 다수 워크로드 계정에 중복 생성 없이 공유",
                "constraint": "계정별 중복 NAT Gateway/VPC 피어링 비용과 IP 파편화를 제거",
                "limit": "공유 리소스의 소유권은 생성 계정에 남으므로 서브넷 공유 시 워크로드 계정 간 보안그룹/라우팅 거버넌스가 필요함",
                "diff": "VPC Peering이나 계정별 독립 VPC 구성 대비 네트워크 비용과 라우팅 복잡도를 획기적으로 낮춥니다.",
            },
            {
                "name": "AWS IAM Identity Center + Permission Sets",
                "option": "AWS IAM Identity Center(구 SSO)를 외부 IdP(Okta/Entra ID)와 SCIM 연동하고 OU별 Permission Set으로 통합 인증을 구성한다",
                "best_for": "수백 개 AWS 계정에 대한 중앙 집중식 인력(Workforce) SSO, 임시 자격 증명 및 ABAC 기반 접근 통제",
                "constraint": "장기 IAM Access Key 제거 및 직무 변경 시 자동 권한 회수(SCIM)",
                "limit": "애플리케이션·워크로드 간 머신 인증(IAM Roles Anywhere/IRSA) 용도가 아니라 사람 사용자 중심 접근 제어임",
                "diff": "계정마다 개별 IAM 사용자 또는 수동 SAML 2.0 Role을 유지하는 방식보다 멀티 계정 운영과 감사 효율이 월등합니다.",
            },
            {
                "name": "AWS Config Aggregator + Conformance Packs",
                "option": "AWS Config 조직 Aggregator와 Conformance Packs로 전 계정의 규정 준수 상태를 중앙 수집하고 SSM 자동 교정을 연계한다",
                "best_for": "기존 리소스 변경 이력 추적 및 규정 위반(비암호화 EBS, 퍼블릭 S3 등)의 탐지형(Detective) 감사·자동 복구",
                "constraint": "전사 보안 컴플라이언스 대시보드와 변경 시점 감사 증적(Audit Trail) 확보",
                "limit": "사후 탐지(Detective) 기반이므로 API 호출 자체를 즉시 차단(Preventive)하는 용도로는 SCP를 대체할 수 없음",
                "diff": "SCP가 차단할 수 없는 기존 리소스의 설정 드리프트와 컴플라이언스 스냅샷을 정밀하게 추적합니다.",
            },
        ]),
        ("엔터프라이즈 하이브리드 네트워킹", [
            {
                "name": "AWS Cloud WAN",
                "option": "AWS Cloud WAN 코어 네트워크와 정책 기반 세그먼테이션(Core Network Policy)으로 글로벌 멀티 리전·온프레미스 망을 통합한다",
                "best_for": "다수 리전과 글로벌 지사 간 네트워크를 단일 JSON 정책으로 자동 라우팅·격리(Prod/Dev 세그먼트) 운영",
                "constraint": "리전 간 Transit Gateway 풀 메시 피어링과 수동 라우트 테이블 관리 부담 제거",
                "limit": "단일 리전 소규모 VPC 연결에는 과도하며 코어 네트워크 정책 버전 관리 학습 곡선이 존재함",
                "diff": "리전별 Transit Gateway를 수동 피어링하는 방식보다 글로벌 세그먼트 격리와 중앙 정책 자동화에 특화되어 있습니다.",
            },
            {
                "name": "AWS Transit Gateway + Appliance Mode",
                "option": "중앙 Inspection VPC의 AWS Network Firewall에 Transit Gateway Attachment의 Appliance Mode를 활성화해 대칭 라우팅을 보장한다",
                "best_for": "멀티 AZ 환경에서 상태 기반(Stateful) 방화벽·IDS/IPS 검사 시 비대칭 라우팅(Asymmetric Routing)으로 인한 패킷 드롭 방지",
                "constraint": "East-West(VPC 간) 및 North-South 트래픽의 일관된 심층 패킷 검사 유지",
                "limit": "Appliance Mode 미활성화 시 TGW가 송신자 AZ로 응답을 반환해 방화벽 세션 테이블 불일치(Drop)가 발생함",
                "diff": "기본 TGW 라우팅은 AZ 친화성 때문에 Stateful 방화벽에서 패킷이 유실되므로 Appliance Mode가 필수입니다.",
            },
            {
                "name": "Direct Connect + BGP Local Preference / Communities",
                "option": "이중화된 AWS Direct Connect VIF에 BGP 커뮤니티 태그(7224:7300 등)와 AS_PATH Prepending으로 Active/Passive 경로를 정밀 제어한다",
                "best_for": "복수 DX 로케이션 간 아웃바운드/인바운드 트래픽 우선순위 제어 및 10Gbps+ 전용선 고가용성 페일오버",
                "constraint": "AWS에서 온프레미스로 향하는 트래픽 경로를 예측 가능하게 고정(7224:7300 높은 우선순위 > 7200 > 7100)",
                "limit": "BGP 커뮤니티를 잘못 설정하거나 Public/Private VIF를 혼동하면 의도치 않은 비대칭 경로 또는 VPN 우회가 발생함",
                "diff": "단순 Static 라우팅이나 Site-to-Site VPN 대비 대역폭·지연 일관성과 BGP 기반 정교한 경로 엔지니어링이 가능합니다.",
            },
            {
                "name": "Route 53 Resolver Inbound/Outbound Endpoints",
                "option": "중앙 네트워크 VPC에 Route 53 Resolver Inbound/Outbound 엔드포인트를 배치하고 Forwarding Rule을 RAM으로 전 계정에 공유한다",
                "best_for": "온프레미스 DNS와 AWS Private Hosted Zone 간 양방향 하이브리드 이름 해석을 단일 허브에서 중앙 집중화",
                "constraint": "계정별 중복 DNS 포워더 EC2 및 엔드포인트 ENI 비용 절감",
                "limit": "Outbound 규칙만으로는 온프레미스에서 AWS 프라이빗 도메인을 질의할 수 없으며 Inbound 엔드포인트가 별도로 필요함",
                "diff": "각 VPC마다 자체 BIND/Unbound EC2를 운영하거나 개별 엔드포인트를 두는 것보다 고가용성과 비용 효율이 뛰어납니다.",
            },
            {
                "name": "AWS PrivateLink + Gateway Load Balancer (GWLB)",
                "option": "서드파티 보안 어플라이언스를 Gateway Load Balancer 뒤에 배치하고 GWLB Endpoint(PrivateLink)로 인라인 투명 검사를 구성한다",
                "best_for": "GENEVE 프로토콜(UDP 6081)을 통해 서드파티 NGFW/IDS 어플라이언스를 멀티 VPC에 확장성 있게 투명 삽입",
                "constraint": "VPC CIDR 중첩 환경에서도 IP 충돌 없이 보안 검사 계층을 탄력적으로 오토스케일링",
                "limit": "서드파티 어플라이언스가 GENEVE 캡슐화를 지원해야 하며 단순 AWS 네이티브 규칙에는 AWS Network Firewall이 더 간편함",
                "diff": "일반 NLB/ALB는 L3/L4 투명 패킷 포워딩과 서드파티 방화벽 오토스케일링을 네이티브로 처리하지 못합니다.",
            },
        ]),
    ]),
    ("domain2", "Domain 2: 신규 솔루션 설계 (Design for New Solutions)", 580, [
        ("글로벌 멀티 리전 Active-Active 및 DR", [
            {
                "name": "Amazon Aurora DSQL / Aurora Global Database",
                "option": "Aurora Global Database(또는 서버리스 분산 SQL인 Aurora DSQL)와 Write Forwarding으로 글로벌 초저지연 읽기 및 1분 미만 RPO/RTO를 구성한다",
                "best_for": "리전 장애 시 1초 이내 스토리지 복제(RPO < 1초) 및 1분 이내 보조 리전 승격(RTO < 1분)이 필요한 글로벌 RDBMS",
                "constraint": "크로스 리전 읽기 로컬화와 쓰기 포워딩으로 애플리케이션 코드 변경 최소화",
                "limit": "일반 RDS Cross-Region Read Replica는 비동기 빈로그 복제 지연과 수동 승격 시간이 길어 초단위 RPO를 보장하기 어려움",
                "diff": "표준 RDS 멀티 리전 복제본 대비 전용 스토리지 계층 복제로 DB 인스턴스 CPU 부하 없이 1초 미만 복제 지연을 달성합니다.",
            },
            {
                "name": "AWS Global Accelerator + Anycast Static IP",
                "option": "AWS Global Accelerator의 정적 Anycast IP를 통해 AWS 글로벌 백본으로 트래픽을 라우팅하고 리전 헬스체크 기반 즉각 페일오버를 구성한다",
                "best_for": "DNS TTL 캐싱 지연 없이 30초 이내 리전 장애 전환과 클라이언트 방화벽 화이트리스트용 고정 IP가 필요한 TCP/UDP 워크로드",
                "constraint": "비HTTP 프로토콜(게임·VoIP·금융 FIX) 포함 글로벌 네트워크 지터·패킷 손실 최소화",
                "limit": "콘텐츠 엣지 캐싱을 수행하지 않으므로 정적 에셋 캐싱 목적이라면 CloudFront가 적합함",
                "diff": "Route 53 DNS 페일오버는 클라이언트/ISP의 DNS TTL 캐싱 때문에 즉시 전환이 어렵지만, Global Accelerator는 Anycast로 즉시 우회합니다.",
            },
            {
                "name": "Amazon S3 Multi-Region Access Points (MRAP) + CRR",
                "option": "S3 Multi-Region Access Point(MRAP)와 S3 Replication Time Control(RTC)을 결합해 글로벌 단일 엔드포인트로 최단 리전 자동 라우팅한다",
                "best_for": "멀티 리전 Active-Active 객체 스토리지에서 15분 이내 99.99% 복제 SLA와 자동 페일오버(Active-Active/Active-Passive) 전환",
                "constraint": "애플리케이션이 리전별 버킷 URL을 하드코딩하지 않고 단일 글로벌 엔드포인트로 일관되게 접근",
                "limit": "단순 S3 CRR만으로는 글로벌 자동 트래픽 라우팅과 장애 시 페일오버 제어 평면을 제공하지 않음",
                "diff": "CloudFront + Origin Failover는 읽기 전용 캐싱에 초점이 있는 반면, S3 MRAP는 읽기와 쓰기 모두를 글로벌 최적 리전으로 라우팅합니다.",
            },
            {
                "name": "Route 53 Application Recovery Controller (ARC) Routing Control",
                "option": "Route 53 ARC의 Routing Control과 Readiness Check·Zonal Shift를 구성해 데이터 플레인 기반으로 리전/AZ 트래픽을 결정론적으로 전환한다",
                "best_for": "장애 시 AWS Control Plane 의존성을 배제하고 고가용성 5-클러스터 Data Plane API로 안전한 리전·AZ 격리(Zonal Shift) 수행",
                "constraint": "Split-Brain 방지(Safety Rules) 및 페일오버 전 대상 리전 용량 사전 검증(Readiness Check)",
                "limit": "일반 Route 53 헬스체크만으로는 리전 장애 시 AWS 컨트롤 플레인 저하 상황에서 수동 레코드 변경이 실패할 위험이 있음",
                "diff": "표준 Route 53 API 변경은 컨트롤 플레인에 의존하지만, ARC Routing Control은 극도로 안정적인 데이터 플레인 엔드포인트로 작동합니다.",
            },
            {
                "name": "AWS KMS Multi-Region Keys (MRK)",
                "option": "AWS KMS Multi-Region Keys(MRK)로 동일 키 ID와 키 재료를 복제해 리전 간 암호화 데이터 복호화 시 크로스 리전 KMS 호출을 제거한다",
                "best_for": "DynamoDB Global Tables·Aurora Global DB·S3 CRR의 클라이언트 측 암호화 데이터를 대상 리전에서 재암호화 없이 로컬 복호화",
                "constraint": "글로벌 Active-Active 환경에서 크로스 리전 네트워크 지연과 KMS 장애 전파 차단",
                "limit": "단일 리전 KMS 키(SRK)는 타 리전으로 복제되지 않으므로 리전 장애 시 원격 KMS 호출 실패로 복호화가 중단됨",
                "diff": "일반 KMS 키 복사/재암호화 파이프라인과 달리 동일한 Key ID로 로컬 리전에서 즉시 복호화할 수 있습니다.",
            },
        ]),
        ("대규모 이벤트 기반 및 서버리스/컨테이너 설계", [
            {
                "name": "Amazon EventBridge Pipes + Event Bus + Archive/Replay",
                "option": "EventBridge Pipes로 SQS/DynamoDB Streams를 필터링·보강해 Event Bus로 연결하고, Archive & Replay로 장애 이벤트를 재처리한다",
                "best_for": "다수 마이크로서비스 간 느슨한 결합(Fan-out), 스키마 기반 라우팅 및 과거 특정 시점 이벤트의 결정론적 재실행",
                "constraint": "글루(Glue) Lambda 코드 제거로 운영 오버헤드 최소화 및 크로스 계정 이벤트 라우팅",
                "limit": "초당 수백만 건의 초저지연 스트림 집계/윈도우 분석은 Kinesis/MSK가 적합하며 EventBridge는 이벤트 버스 패턴에 최적임",
                "diff": "SNS+SQS 조합과 달리 스키마 레지스트리, 콘텐츠 기반 복잡한 패턴 매칭, Archive/Replay를 네이티브로 제공합니다.",
            },
            {
                "name": "AWS Step Functions Distributed Map + Express Workflows",
                "option": "Step Functions Distributed Map(최대 10,000 병렬)으로 S3 대용량 객체를 병렬 처리하고 하위 고속 단계는 Express Workflows로 위임한다",
                "best_for": "수백만 건의 S3 CSV/JSON 레코드를 서버리스로 대규모 병렬 오케스트레이션하며 부분 실패 재시도·DLQ 관리",
                "constraint": "Standard 워크플로우의 25,000 이벤트 히스토리 한도와 상태 전환 비용 폭증을 방지",
                "limit": "단일 Standard 워크플로우에 모든 고빈도 루프를 넣으면 비용이 급증하고 히스토리 상한에 도달함",
                "diff": "EMR 클러스터 프로비저닝이나 단일 Lambda 15분 타임아웃 한계 없이 서버리스 대규모 병렬 배치를 정밀하게 제어합니다.",
            },
            {
                "name": "Amazon EKS + Karpenter + Spot/On-Demand NodePool",
                "option": "Amazon EKS에 Karpenter를 도입해 Pending Pod 스펙에 맞는 최적 EC2 인스턴스(Spot/Graviton 포함)를 초 단위로 저스트인타임 프로비저닝한다",
                "best_for": "다양한 CPU/GPU/메모리 요구를 가진 컨테이너 워크로드의 빠른 스케일아웃과 자동 Consolidation(유휴 노드 통합)으로 비용 절감",
                "constraint": "기존 Cluster Autoscaler + 다수 ASG(Node Group) 관리 복잡성과 느린 스케일업 지연 해소",
                "limit": "Cluster Autoscaler는 사전 정의된 ASG 인스턴스 타입 조합에만 의존해 이기종 Pod 배치 시 리소스 낭비가 큼",
                "diff": "Managed Node Groups + Cluster Autoscaler 대비 인스턴스 다양화, 초고속 프로비저닝, 자동 빈패킹(Bin-packing)에서 우월합니다.",
            },
            {
                "name": "Amazon DynamoDB Global Tables + DAX / TransactWriteItems",
                "option": "DynamoDB Global Tables(Active-Active)와 조건부 쓰기·TransactWriteItems로 글로벌 초저지연 ACID 트랜잭션을 구현한다",
                "best_for": "글로벌 사용자 대상 한 자릿수 밀리초 응답, 무제한 수평 확장 및 단일 리전 내 다중 항목 원자적 ACID 트랜잭션",
                "constraint": "관계형 조인 없이 예측 가능한 키-값/문서 접근 패턴에서 리전 간 자동 복제",
                "limit": "Global Tables 간 충돌 해결은 Last-Writer-Wins(최종 일관성)이므로 크로스 리전 강력 일관성 금융 원장에는 주의가 필요함",
                "diff": "수동 샤딩된 RDS 대비 서버리스 자동 확장과 밀리초 단위 글로벌 Active-Active 쓰기를 기본 지원합니다.",
            },
            {
                "name": "Amazon MSK (Managed Streaming for Apache Kafka) + Tiered Storage",
                "option": "Amazon MSK 프로비저닝/서버리스 클러스터에 Tiered Storage를 활성화해 무제한에 가까운 이벤트 보존과 초고속 컨슈머 리플레이를 구성한다",
                "best_for": "기존 Kafka 생태계(Kafka Connect, Streams, Flink) 호환성과 대용량 멀티 컨슈머 오프셋 기반 스트림 처리",
                "constraint": "브로커 로컬 EBS 디스크 확장 없이 저비용 티어드 스토리지에 장기 로그 보관",
                "limit": "Kinesis Data Streams 대비 Kafka 브로커/파티션/리밸런싱 운영 개념 이해가 필요함",
                "diff": "SQS는 메시지 소비 후 삭제되지만 MSK는 다수 컨슈머 그룹이 독립 오프셋으로 장기 이벤트를 반복 소비할 수 있습니다.",
            },
        ]),
    ]),
    ("domain3", "Domain 3: 기존 솔루션의 지속적 개선 (Continuous Improvement)", 500, [
        ("엔터프라이즈 IaC, 자동화 및 FinOps 최적화", [
            {
                "name": "AWS CloudFormation StackSets (SERVICE_MANAGED + Auto-Deployment)",
                "option": "CloudFormation StackSets를 SERVICE_MANAGED 권한 모델과 Auto-Deployment로 구성해 OU 신규 계정 합류 시 보안 스택을 자동 배포한다",
                "best_for": "Organizations 내 수백 개 계정·리전에 표준 IAM/보안/네트워크 템플릿을 무인 자동 배포 및 계정 이동 시 자동 정리",
                "constraint": "각 멤버 계정에 수동으로 Execution Role을 사전 배포(SELF_MANAGED)하는 운영 부담 제거",
                "limit": "SELF_MANAGED 모델은 신규 계정마다 신뢰 관계 Role을 수동 생성해야 하므로 대규모 OU 확장에 취약함",
                "diff": "개별 계정 CI/CD 루프나 SELF_MANAGED StackSets 대비 OU 기반 자동 배포·삭제 생명주기 관리가 완벽합니다.",
            },
            {
                "name": "AWS Systems Manager (SSM) Automation + Fleet Manager + Patch Manager",
                "option": "SSM Automation 런북과 Patch Manager 유지관리 기간으로 퍼블릭 IP/SSH 포트 없이 하이브리드·EC2 플릿의 패치와 장애 복구를 자동화한다",
                "best_for": "Bastion 호스트와 인바운드 22/3389 포트를 전면 제거하면서 수천 대 서버의 OS 패치·컴플라이언스·자동 복구 수행",
                "constraint": "세션 로그를 S3/CloudWatch로 감사 기록하고 프라이빗 서브넷에서 VPC 엔드포인트로 폐쇄망 운영",
                "limit": "SSM Agent 설치 및 인스턴스 프로파일(AmazonSSMManagedInstanceCore) 권한이 누락되면 관리 대상에서 제외됨",
                "diff": "Ansible SSH 푸시나 Bastion 경유 수동 작업 대비 네트워크 노출면(Attack Surface)이 제로이며 IAM 기반 감사 추적이 가능합니다.",
            },
            {
                "name": "AWS Service Catalog + Launch Constraints",
                "option": "AWS Service Catalog 포트폴리오에 사전 승인된 아키텍처 제품과 Launch Constraint IAM Role을 연결해 개발자 셀프서비스 배포를 통제한다",
                "best_for": "개발자에게 광범위한 EC2/RDS 생성 IAM 권한을 직접 주지 않고도 보안·태깅 표준을 준수한 스택만 셀프서비스 프로비저닝",
                "constraint": "최소 권한 원칙(Least Privilege) 유지와 Shadow IT 리소스 생성 차단",
                "limit": "단순 CloudFormation 템플릿 공유만으로는 실행자에게 해당 리소스 생성 권한을 모두 부여해야 하는 권한 과다 문제가 생김",
                "diff": "Launch Constraint를 통해 사용자는 Catalog 실행 권한만 갖고 실제 리소스 생성은 승인된 Role로 대행되어 보안이 극대화됩니다.",
            },
            {
                "name": "Compute Savings Plans + Organizations Discount Sharing 제어",
                "option": "Compute Savings Plans(유연성)와 EC2 Instance Savings Plans(최대 할인)를 혼합하고, 특정 계정의 예약 할인 공유(Discount Sharing)를 정교하게 통제한다",
                "best_for": "EC2·Fargate·Lambda 간 아키텍처 현대화(Graviton/컨테이너 전환) 중에도 최대 66% 할인 혜택을 손실 없이 유지",
                "constraint": "고정 인스턴스 패밀리에 묶이지 않으면서 전사 통합 결제(Consolidated Billing) 할인율 극대화",
                "limit": "Standard RI는 인스턴스 패밀리·리전 변경이 불가하고 Fargate/Lambda에 적용되지 않아 현대화 시 매몰 비용이 발생함",
                "diff": "Compute Savings Plans는 리전·인스턴스 패밀리·OS·컴퓨팅 서비스(EC2↔Fargate↔Lambda) 변경을 자동 추종합니다.",
            },
            {
                "name": "AWS Compute Optimizer + S3 Storage Lens + Graviton4 전환",
                "option": "AWS Compute Optimizer와 S3 Storage Lens로 유휴·과잉 프로비저닝 리소스를 식별하고 Graviton 프로세서 및 S3 Intelligent-Tiering으로 최적화한다",
                "best_for": "ML 기반 실제 메트릭(CPU/메모리/EBS IOPS/Lambda 메모리) 분석으로 성능 저하 없이 20~40% 인프라 비용 절감",
                "constraint": "CloudWatch Agent 메모리 메트릭 연동으로 메모리 부족(OOM) 위험 없는 안전한 Right-sizing",
                "limit": "CloudWatch Agent 없이는 EC2 메모리 사용률을 파악하지 못해 CPU 기준만으로 과도한 축소 추천이 나올 수 있음",
                "diff": "단순 Cost Explorer 지출 조회와 달리 실제 워크로드 사용 패턴을 분석해 구체적인 인스턴스 타입·스토리지 계층 대안을 제시합니다.",
            },
        ]),
        ("고급 관측성, 카오스 엔지니어링 및 CI/CD 배포 전략", [
            {
                "name": "AWS Fault Injection Service (FIS)",
                "option": "AWS Fault Injection Service(FIS)로 AZ 격리·EC2 종료·API 쓰로틀링 실험을 Stop Condition(CloudWatch 경보)과 함께 정기 실행한다",
                "best_for": "프로덕션/스테이징 환경에서 멀티 AZ 페일오버와 오토스케일링 복원력을 통제된 카오스 실험으로 사전 검증",
                "constraint": "CloudWatch Alarm 기반 자동 중단 조건(Stop Condition)으로 고객 영향 반경(Blast Radius) 엄격 제한",
                "limit": "사전 모니터링 알람과 롤백 절차가 미비한 상태에서 실험하면 실제 서비스 장애로 번질 수 있음",
                "diff": "단순 부하 테스트나 문서상 DR 점검과 달리 실제 AWS 인프라 장애(네트워크 지연, AZ 블랙홀)를 안전하게 주입 검증합니다.",
            },
            {
                "name": "AWS CodeDeploy Blue/Green + Canary + Alarm Auto-Rollback",
                "option": "CodeDeploy의 Canary/Linear 트래픽 시프팅(ALB 타겟 그룹 또는 Lambda Alias)과 CloudWatch 에러율 경보 자동 롤백을 적용한다",
                "best_for": "신규 릴리스 트래픽의 10%만 먼저 전환해 5xx 에러·지연 급증 시 수 초 내 무중단 자동 롤백 수행",
                "constraint": "데이터베이스 스키마의 하위 호환성(Expand-and-Contract) 유지하에 배포 실패 피해 최소화",
                "limit": "In-Place(Rolling) 배포는 롤백 시 이전 버전 재배포 시간이 소요되며 환경 불일치 위험이 큼",
                "diff": "All-at-Once나 단순 Rolling 배포 대비 즉각적인 트래픽 역전환과 점진적 검증(Canary)으로 변경 실패율(CFR)을 대폭 낮춥니다.",
            },
            {
                "name": "Amazon CloudWatch Cross-Account Observability (OAM)",
                "option": "CloudWatch Cross-Account Observability(OAM)로 중앙 모니터링 계정에 전 멤버 계정의 로그·메트릭·X-Ray 트레이스를 실시간 통합 조회한다",
                "best_for": "별도 로그 복제 비용 없이 멀티 계정 분산 마이크로서비스의 엔드투엔드 X-Ray 서비스 맵과 메트릭을 단일 콘솔에서 상관 분석",
                "constraint": "중앙 집중식 로그 복제 파이프라인(Kinesis/S3) 구축 대비 스토리지 중복 비용과 지연 최소화",
                "limit": "장기 규정 준수 아카이빙(7년 WORM 보관) 자체는 S3 Object Lock 기반 중앙 로그 아카이브 계정과 병행해야 함",
                "diff": "모든 로그를 중앙 계정에 물리적으로 복제하는 방식보다 비용과 지연이 적고 실시간 X-Ray 트레이스 연결이 매끄럽습니다.",
            },
            {
                "name": "Amazon RDS Proxy + Connection Multiplexing",
                "option": "Lambda/컨테이너와 Aurora/RDS 사이에 Amazon RDS Proxy를 배치해 커넥션 풀링·멀티플렉싱과 66% 이상 빠른 장애 조치 복구를 구현한다",
                "best_for": "서버리스 Lambda 스파이크 트래픽으로 인한 DB `max_connections` 고갈 방지 및 장애 조치 시 DNS 전파 지연 우회",
                "constraint": "애플리케이션 코드 수정 없이 IAM DB 인증 강제 및 유휴 커넥션 재사용",
                "limit": "세션 상태(임시 테이블, 세션 변수)를 과도하게 사용하는 쿼리는 Session Pinning을 유발해 멀티플렉싱 효율이 떨어짐",
                "diff": "DB 인스턴스 스케일업만으로 커넥션 폭주를 막는 것보다 비용 효율적이며 페일오버 중 연결 드롭을 극적으로 줄입니다.",
            },
        ]),
    ]),
    ("domain4", "Domain 4: 워크로드 마이그레이션 및 현대화 가속 (Migration & Modernization)", 400, [
        ("엔터프라이즈 7 Rs 전략 및 대규모 서버·DB 마이그레이션", [
            {
                "name": "AWS Application Migration Service (MGN)",
                "option": "AWS Application Migration Service(MGN)의 지속적 블록 수준 복제로 물리·VMware·타 클라우드 서버를 최소 다운타임으로 Rehost(Lift-and-Shift)한다",
                "best_for": "데이터센터 계약 만료 등 촉박한 일정 내에 수백 대의 OS·애플리케이션을 코드 수정 없이 분 단위 컷오버로 이관",
                "constraint": "프로덕션 중단 없이 비파괴 테스트(Launch Test Instance)로 사전 검증 후 컷오버",
                "limit": "클라우드 네이티브 아키텍처(서버리스/관리형 DB) 이점을 즉시 얻지는 못하므로 이관 후 현대화가 후속되어야 함",
                "diff": "수동 AMI 임포트(VM Import/Export)는 정적 스냅샷 방식이라 긴 다운타임이 발생하지만, MGN은 실시간 블록 복제로 다운타임을 최소화합니다.",
            },
            {
                "name": "AWS DMS (Database Migration Service) + SCT (Schema Conversion Tool)",
                "option": "AWS SCT로 이기종 DB 스키마·스토어드 프로시저를 변환하고, AWS DMS의 Full Load + CDC(지속 복제)로 무중단에 가깝게 이관한다",
                "best_for": "온프레미스 Oracle/SQL Server를 Amazon Aurora PostgreSQL로 이기종(Heterogeneous) Replatform/Refactor 마이그레이션",
                "constraint": "마이그레이션 기간 동안 원본 DB의 실시간 트랜잭션을 누락 없이 동기화(CDC)",
                "limit": "DMS 자체는 복잡한 스토어드 프로시저·트리거·뷰 변환을 수행하지 못하므로 이기종 이관 시 반드시 SCT가 선행되어야 함",
                "diff": "네이티브 덤프/복원(pg_dump 등)은 이기종 간 불가하며 대용량 DB에서 장시간 서비스 중단이 발생합니다.",
            },
            {
                "name": "AWS DataSync vs AWS Snowball Edge (네트워크 대역폭 트레이드오프)",
                "option": "고속 전용선(DX) 환경의 실시간·증분 파일 이관에는 AWS DataSync를, 대역폭이 극도로 제한된 수백 TB~PB 초기 적재에는 Snowball Edge를 선택한다",
                "best_for": "NFS/SMB 온프레미스 파일 서버의 메타데이터·ACL 보존 고속 증분 동기화(DataSync) 또는 오프라인 대용량 초기 적재(Snowball)",
                "constraint": "네트워크 포화 방지(대역폭 쓰로틀링) 및 전송 중 무결성 자동 검증(Checksum)",
                "limit": "100Mbps 회선으로 500TB를 온라인 전송하면 수 개월이 걸리므로 물리 디바이스(Snowball) + 이후 DataSync 증분 하이브리드가 정답임",
                "diff": "단순 `aws s3 sync` 스크립트 대비 DataSync는 전용 프로토콜로 최대 10배 빠르며 파일 권한·타임스탬프와 무결성을 보장합니다.",
            },
            {
                "name": "Strangler Fig 패턴 + API Gateway / ALB 경로 기반 점진적 현대화",
                "option": "레거시 모놀리스 앞단에 ALB/API Gateway를 배치하고 도메인별 API 경로를 단계적으로 마이크로서비스(ECS/Lambda)로 전환(Strangler Fig)한다",
                "best_for": "핵심 비즈니스 중단 리스크가 큰 레거시 모놀리스를 빅뱅(Big-Bang) 재작성 없이 점진적·안전하게 Refactor(현대화)",
                "constraint": "장애 발생 시 라우팅 규칙만 즉시 레거시로 되돌려 안전한 롤백 보장",
                "limit": "전환 과도기 동안 레거시 DB와 신규 마이크로서비스 DB 간 이중 쓰기/CDC 동기화 설계가 필요함",
                "diff": "일괄 전면 재개발(Big-Bang Rewrite)은 일정 지연과 대규모 컷오버 실패 위험이 매우 높지만, Strangler Fig는 기능 단위로 리스크를 분산합니다.",
            },
            {
                "name": "AWS Migration Hub + Application Discovery Service (ADS)",
                "option": "AWS Application Discovery Service(Agentless/Agent 기반)로 온프레미스 서버 간 네트워크 종속성을 매핑하고 Migration Hub에서 7 Rs Wave 계획을 수립한다",
                "best_for": "문서화되지 않은 수천 대 레거시 서버의 프로세스 간 통신(의존성)을 파악해 안전한 마이그레이션 웨이브(Move Group)를 구성",
                "constraint": "의존성 누락으로 인한 컷오버 직후 연동 장애(연쇄 타임아웃) 사전 예방",
                "limit": "Agentless 수집기(VMware)는 서버 사양·성능은 파악하지만 프로세스 단위 세밀한 TCP 연결 매핑에는 Agent 설치가 필요함",
                "diff": "엑셀 기반 수동 자산 조사 대비 실제 트래픽 종속성과 Right-sizing TCO 추정치를 정확하게 도출합니다.",
            },
        ]),
    ]),
]


# ==============================================================================
# 2. IAPP AIGP (4 Domains: 22% / 28% / 25% / 25% = 440 + 560 + 500 + 500 = 2000)
#    Matches aigp/cbt-app/app.js exact bilingual schema!
# ==============================================================================
AIGP_INDUSTRIES = [
    ("global retail bank", "글로벌 리테일 은행", "credit scoring & financial compliance", "신용평가 및 금융 규제 준수"),
    ("enterprise B2B GenAI SaaS", "엔터프라이즈 B2B 생성형 AI SaaS", "multi-tenant data isolation & auditability", "멀티테넌트 데이터 격리 및 감사 추적성"),
    ("digital healthcare AI provider", "디지털 헬스케어·의료 AI 기업", "patient safety & sensitive health data protection", "환자 안전 및 민감 의료정보 보호"),
    ("global HR & recruiting platform", "글로벌 채용·HR AI 플랫폼", "anti-discrimination & EU AI Act High-Risk compliance", "차별 금지 및 EU AI Act 고위험 규제 준수"),
    ("autonomous mobility & IoT vendor", "자율주행·모빌리티 AI 기업", "real-time safety & product liability", "실시간 안전성 및 제조물 책임"),
    ("e-commerce & ad-tech enterprise", "대형 이커머스·애드테크 기업", "personalized pricing & consumer transparency", "맞춤형 추천·가격 투명성 및 소비자 보호"),
    ("public-sector civic AI agency", "공공기관 AI 민원·복지 시스템", "due process, explainability & fundamental rights", "적법절차·설명가능성 및 기본권 보호"),
    ("global insurance underwriting firm", "글로벌 보험 언더라이팅 기업", "automated decision accountability & fairness", "자동화 결정 책임성 및 공정성"),
]

# Bilingual cluster item keys:
# name, opt_en, opt_kr, best_en, best_kr, cons_en, cons_kr, lim_en, lim_kr, diff_kr
AIGP_ARCHETYPES = [
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] An AI governance lead must fulfill '{it['best_en']}' while ensuring '{it['cons_en']}' ({re_}). Which governance mechanism is most appropriate?",
        f"[{ik}] AI 거버넌스 총괄이 {rk} 환경에서 '{it['best_kr']}' 요건을 충족하면서 '{it['cons_kr']}' 기준을 달성해야 합니다. 가장 적합한 거버넌스 메커니즘은?",
        f"'{it['name']}'은(는) {it['best_kr']}에 최적화되어 있으며, {it['diff_kr']} (핵심 조건: {it['cons_kr']}).",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] A team proposed relying solely on '{ps[0]['name']}', but compliance reviewers flagged its limitation: '{ps[0]['lim_en']}'. To achieve '{it['best_en']}', what should replace or complement it?",
        f"[{ik}] 실무팀이 '{ps[0]['name']}'만으로 대응하려 했으나, 컴플라이언스 심사에서 '{ps[0]['lim_kr']}' 한계가 지적되었습니다. '{it['best_kr']}' 목표를 달성하기 위한 정확한 대안은?",
        f"'{ps[0]['name']}'은(는) {ps[0]['lim_kr']} 한계가 있습니다. 반면 '{it['name']}'은(는) {it['diff_kr']}",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] During an external AI audit ({re_}), auditors found that '{ps[1]['name']}' failed because '{ps[1]['lim_en']}'. Which control directly remediates this finding and satisfies '{it['best_en']}'?",
        f"[{ik}] 외부 AI 감사({rk})에서 기존 '{ps[1]['name']}' 방식이 '{ps[1]['lim_kr']}' 문제로 부적합 판정을 받았습니다. 이를 근본적으로 시정하고 '{it['best_kr']}'을(를) 충족하는 통제는?",
        f"감사 지적 사항('{ps[1]['lim_kr']}')을 근본적으로 해결하고 '{it['best_kr']}'을(를) 입증하려면 '{it['name']}'이(가) 필수입니다. {it['diff_kr']}",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] In a cross-functional AI Risk Committee review, leadership is weighing '{ps[0]['name']}' against '{it['name']}'. If the top priority is '{it['best_en']}' under '{it['cons_en']}', which choice is correct?",
        f"[{ik}] 전사 AI 리스크 위원회에서 '{ps[0]['name']}'과(와) '{it['name']}' 도입을 비교 검토 중입니다. 최우선 목표가 '{it['best_kr']}'이며 '{it['cons_kr']}'이(가) 필수라면 무엇을 선택해야 합니까?",
        f"최우선 목표가 '{it['best_kr']}'이라면 '{it['name']}'이(가) 정석입니다. ({ps[0]['name']}은(는) {ps[0]['lim_kr']})",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] After a post-deployment incident revealed '{ps[2]['lim_en']}' in a workflow using '{ps[2]['name']}', the AI PM must redesign the lifecycle control for '{it['best_en']}'. What is the strongest fix?",
        f"[{ik}] 배포 후 사고 분석 결과 '{ps[2]['name']}' 기반 절차에서 '{ps[2]['lim_kr']}' 결함이 드러났습니다. '{it['best_kr']}'을(를) 보장하기 위한 가장 강력한 구조적 개선책은?",
        f"'{ps[2]['name']}'의 구조적 취약점({ps[2]['lim_kr']})을 해소하고 '{it['best_kr']}'을(를) 강제하려면 '{it['name']}'을(를) 적용해야 합니다. {it['diff_kr']}",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] To scale AI adoption without creating review bottlenecks while upholding '{it['cons_en']}', which control best delivers '{it['best_en']}'?",
        f"[{ik}] 출시 병목을 유발하지 않으면서 '{it['cons_kr']}' 원칙을 지키는 확장 가능한 AI 거버넌스 체계에서 '{it['best_kr']}'을(를) 가장 효과적으로 달성하는 방안은?",
        f"확장성과 통제를 동시에 확보하며 '{it['best_kr']}'을(를) 달성하는 핵심 해법은 '{it['name']}'입니다. {it['diff_kr']}",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] Legal and engineering disagree on how to operationalize '{it['best_en']}' ({re_}). Why is '{it['name']}' preferred over '{ps[1]['name']}' in mature AI governance programs?",
        f"[{ik}] 법무팀과 엔지니어링팀이 {rk} 환경에서 '{it['best_kr']}'을(를) 구현할 방법을 두고 이견을 보입니다. 성숙한 AI 거버넌스 체계에서 '{ps[1]['name']}' 대신 채택해야 할 표준 해법은?",
        f"'{ps[1]['name']}'은(는) {ps[1]['lim_kr']} 제약이 있어 실무 정합성이 떨어집니다. '{it['name']}'은(는) {it['diff_kr']}",
    ),
    lambda ie, ik, re_, rk, it, ps: (
        f"[{ie}] Before signing off on a new high-impact AI product launch ({re_}), the governance gate requires verifiable evidence of '{it['best_en']}' and '{it['cons_en']}'. Which artifact or mechanism fulfills this gate?",
        f"[{ik}] 고영향 AI 제품 출시 승인 게이트({rk})에서 '{it['best_kr']}' 및 '{it['cons_kr']}'에 대한 검증 가능한 증적이 요구됩니다. 이 기준을 정확히 충족하는 메커니즘은?",
        f"출시 승인 게이트에서 '{it['best_kr']}'과(와) '{it['cons_kr']}'을(를) 객관적으로 입증하는 수단은 '{it['name']}'입니다. {it['diff_kr']}",
    ),
]

AIGP_DOMAINS = [
    ("domain1", "Domain 1", "AI 거버넌스 기초 & 조직 설계 (Foundations of AI Governance)", 440, [
        ("조직 거버넌스 및 책임 체계 (3LoD / RACI / Shift-Left)", [
            {
                "name": "Three Lines of Defense (3LoD) Model",
                "opt_en": "Implement the Three Lines of Defense (1st: Product/ML Risk Owners, 2nd: Legal/Risk Oversight, 3rd: Independent Internal Audit)",
                "opt_kr": "3중 방어선(1선: 제품·ML 리스크 소유자, 2선: 법무·리스크 통제, 3선: 독립 내부감사) 모델을 구축한다",
                "best_en": "clear separation of operational ownership, policy oversight, and independent assurance",
                "best_kr": "운영 책임(1선)·정책 감독(2선)·독립 감사(3선) 간 이해충돌 없는 역할 분리",
                "cons_en": "board-level accountability without blurring audit independence",
                "cons_kr": "이사회 보고 체계와 감사 독립성 동시 보장",
                "lim_en": "it defines organizational defense lines rather than automated technical risk triage",
                "lim_kr": "조직적 방어선 구조일 뿐 개별 유스케이스의 자동화된 리스크 등급 분류 절차 자체를 대체하지 않음",
                "diff_kr": "개발팀이 스스로 자신을 감사하는 이해충돌을 방지하고 전사 책임 소재를 명확히 합니다.",
            },
            {
                "name": "Shift-Left Governance (Governance-by-Design)",
                "opt_en": "Embed privacy, legal, and safety gates into PRD envisioning and data-design milestones (Shift-Left Governance)",
                "opt_kr": "PRD 기획 및 데이터 설계 초기 단계부터 프라이버시·법무·안전 게이트를 내재화한다 (Shift-Left Governance)",
                "best_en": "eliminating late-stage pre-launch legal bottlenecks and costly model rework",
                "best_kr": "배포 직전 사후 심사로 인한 출시 지연 병목과 전면 재작업 제거",
                "cons_en": "fast product iteration with built-in compliance guardrails",
                "cons_kr": "제품 출시 속도와 컴플라이언스 준수의 조화",
                "lim_en": "early design reviews alone cannot detect post-deployment data drift or emerging runtime attacks",
                "lim_kr": "초기 설계 검증만으로는 배포 이후 발생하는 데이터 드리프트나 런타임 공격을 탐지할 수 없음",
                "diff_kr": "출시 1주일 전 사후 승인(Gatekeeping) 방식 대비 결함 수정 비용을 획기적으로 낮춥니다.",
            },
            {
                "name": "Risk-Tiered Triage & Fast-Track Governance",
                "opt_en": "Classify AI use cases by risk tier so Low-Risk tools use automated self-attestation while High-Risk systems undergo full committee review",
                "opt_kr": "AI 유스케이스를 리스크 등급별로 분류해 저위험은 자동 자가점검(Fast-Track), 고위험은 심층 위원회 심사를 적용한다",
                "best_en": "proportionate governance allocation across hundreds of internal and customer-facing AI use cases",
                "best_kr": "수백 개 AI 프로젝트에 대해 리스크 비례형 심사 리소스 배분",
                "cons_en": "preventing Shadow AI caused by overly bureaucratic one-size-fits-all reviews",
                "cons_kr": "획일적 규제로 인한 Shadow AI 우회 방지 및 심사 자원 최적화",
                "lim_en": "misclassifying a high-risk use case at intake can bypass critical regulatory obligations",
                "lim_kr": "초기 분류(Intake) 단계에서 고위험 유스케이스를 오분류하면 필수 규제 심사가 누락될 위험이 있음",
                "diff_kr": "모든 AI 프로젝트에 동일한 8주 심사를 강제하는 방식 대비 혁신 속도와 고위험 통제를 동시에 달성합니다.",
            },
            {
                "name": "Centralized AI Inventory & Shadow AI Discovery",
                "opt_en": "Maintain a living centralized AI System Inventory integrated with SSO/CASB discovery and procurement gates to eliminate Shadow AI",
                "opt_kr": "SSO·CASB 탐지 및 조달 게이트와 연동된 전사 AI 시스템 인벤토리(레지스트리)를 상시 운영해 Shadow AI를 통제한다",
                "best_en": "complete visibility into all in-house, third-party SaaS, and embedded AI systems across the enterprise",
                "best_kr": "자체 개발·서드파티 SaaS·임베디드 AI를 포함한 전사 AI 자산의 완전한 가시성 확보",
                "cons_en": "foundational prerequisite for EU AI Act classification and vendor incident response",
                "cons_kr": "규제 등급 판별 및 벤더 침해 사고 시 즉각적 영향 범위 파악의 선행 기반",
                "lim_en": "an inventory provides visibility but does not by itself enforce model accuracy or fairness metrics",
                "lim_kr": "자산 가시성은 제공하지만 모델의 공정성·정확성 검증이나 기술적 가드레일 자체를 수행하지는 않음",
                "diff_kr": "관리되지 않는 임직원 무단 AI 도구(Shadow AI)를 공식 거버넌스 울타리 안으로 흡수하는 첫 관문입니다.",
            },
            {
                "name": "Federated Hub-and-Spoke AI Governance Model",
                "opt_en": "Establish a Hub-and-Spoke model where a central AI Governance Hub sets core policies and embedded BU champions execute domain reviews",
                "opt_kr": "중앙 AI 거버넌스 허브가 전사 표준 정책을 수립하고, 각 사업부(Spoke) 내 임베디드 담당자가 도메인 실행을 맡는 연합형 모델을 운영한다",
                "best_en": "balancing enterprise-wide policy consistency with business-unit domain agility in large conglomerates",
                "best_kr": "대규모 다각화 조직에서 전사 정책 일관성과 사업부별 도메인 민첩성의 균형 확보",
                "cons_en": "scalable governance without creating a single central approval bottleneck",
                "cons_kr": "중앙 위원회 단일 병목 없이 전사적 기준선 유지",
                "lim_en": "requires continuous calibration across spokes to prevent inconsistent risk interpretations",
                "lim_kr": "사업부(Spoke) 간 심사 기준 편차를 막기 위해 중앙 허브의 정기적 캘리브레이션이 필수적임",
                "diff_kr": "완전 중앙집권형(병목 유발)과 완전 분권형(규제 파편화)의 단점을 모두 보완하는 엔터프라이즈 정석입니다.",
            },
        ]),
        ("AI 리스크 분류 및 벤더 거버넌스", [
            {
                "name": "Third-Party AI Vendor Risk Assessment & Contractual DPAs",
                "opt_en": "Enforce AI-specific vendor questionnaires, zero-data-retention clauses, IP indemnification, and audit rights in procurement contracts",
                "opt_kr": "AI 전용 벤더 리스크 평가, 입력 데이터 재학습 금지(Zero-Retention), IP 면책 및 감사권 조항을 조달 계약에 의무화한다",
                "best_en": "governing foundation model APIs and third-party AI SaaS where the enterprise is a Deployer",
                "best_kr": "파운데이션 모델 API 및 서드파티 AI SaaS 도입 시 배포자(Deployer)의 공급망 리스크 통제",
                "cons_en": "preventing proprietary data leakage into vendor training corpora and clarifying liability",
                "cons_kr": "기밀 데이터의 벤더 학습 유입 차단 및 법적 책임 분담 명확화",
                "lim_en": "contractual clauses cannot prevent employees from misusing outputs without internal operational controls",
                "lim_kr": "계약 조항만으로는 내부 직원의 부적절한 활용이나 출력 맹신(Automation Bias)을 통제할 수 없음",
                "diff_kr": "표준 클라우드 약관(ToS)에만 의존하는 것과 달리 AI 특화 학습권·책임·보안 요건을 법적으로 구속합니다.",
            },
            {
                "name": "Algorithmic Impact Assessment (AIA) & FRIA",
                "opt_en": "Conduct a structured Algorithmic Impact Assessment (AIA) and Fundamental Rights Impact Assessment (FRIA) prior to deploying high-impact AI",
                "opt_kr": "고영향 AI 배포 전 알고리즘 영향평가(AIA) 및 기본권 영향평가(FRIA)를 수행해 사회적·법적 파급효과를 사전 검증한다",
                "best_en": "evaluating disparate impact, fundamental rights risks, and mitigation plans before production launch",
                "best_kr": "출시 전 차별적 영향, 기본권 침해 리스크 및 완화 조치를 체계적으로 사전 평가",
                "cons_en": "mandatory compliance for public bodies and high-risk banking/insurance deployers under EU AI Act Art. 27",
                "cons_kr": "EU AI Act 제27조(FRIA) 및 글로벌 AI 영향평가 규제 요건 충족",
                "lim_en": "focuses on pre-deployment socio-technical risk rather than continuous real-time inference monitoring",
                "lim_kr": "배포 전 사회·기술적 영향평가에 초점이 있어 운영 중 실시간 모델 성능 저하 감시는 별도 모니터링이 필요함",
                "diff_kr": "단순 개인정보 영향평가(DPIA)를 넘어 알고리즘 편향·설명가능성·기본권 침해까지 포괄적으로 평가합니다.",
            },
            {
                "name": "AI Acceptable Use Policy (AUP) & Role-Based Literacy",
                "opt_en": "Publish an enforceable AI Acceptable Use Policy paired with role-based AI literacy training (EU AI Act Art. 4) for engineers, PMs, and staff",
                "opt_kr": "실효성 있는 AI 허용 사용 정책(AUP)을 제정하고 개발자·PM·일반 임직원 대상 직무별 AI 리터러시 교육(EU AI Act 제4조)을 의무화한다",
                "best_en": "preventing inadvertent PII/source-code pasting into public LLMs and meeting statutory AI literacy obligations",
                "best_kr": "퍼블릭 LLM에 대한 기밀·개인정보 입력 사고 예방 및 법정 AI 리터러시 의무 준수",
                "cons_en": "turning abstract ethics principles into daily employee behavioral guardrails",
                "cons_kr": "추상적 윤리 원칙을 전 임직원의 일상적 행동 규범으로 내재화",
                "lim_en": "policy and training alone cannot technically block malicious prompt injection or model extraction",
                "lim_kr": "정책과 교육만으로는 악의적 프롬프트 인젝션이나 모델 탈취 같은 기술적 공격을 차단할 수 없음",
                "diff_kr": "선언적 윤리 강령과 달리 구체적인 허용/금지 행위 기준과 법적 의무(AI 리터러시)를 직접 이행합니다.",
            },
            {
                "name": "Model Risk Management (SR 11-7) Independent Validation",
                "opt_en": "Apply SR 11-7 Model Risk Management with independent effective challenge, conceptual soundness review, and outcomes analysis",
                "opt_kr": "금융권 SR 11-7 모델 리스크 관리 프레임워크를 적용해 개발팀과 독립된 검증팀의 개념적 타당성·결과 분석(Effective Challenge)을 수행한다",
                "best_en": "rigorous quantitative validation and independent challenge for high-stakes financial/credit AI models",
                "best_kr": "신용·심사·리스크 등 고위험 금융 AI 모델에 대한 독립적 정량 검증 및 이의제기(Effective Challenge)",
                "cons_en": "satisfying banking regulators with reproducible validation evidence and ongoing backtesting",
                "cons_kr": "금융 감독기관 기준을 충족하는 재현 가능한 검증 증적 및 지속적 백테스팅",
                "lim_en": "traditional MRM frameworks require adaptation for non-deterministic GenAI/LLM hallucination risks",
                "lim_kr": "전통적 통계 모델 중심이므로 비결정론적 생성형 AI(LLM)의 환각·프롬프트 취약점 검증을 위해 확장이 필요함",
                "diff_kr": "단순 QA 기능 테스트와 달리 독립 검증 조직이 모델 가정·한계·편향을 근본적으로 반증 검증합니다.",
            },
        ]),
    ]),
    ("domain2", "Domain 2", "글로벌 AI 법률, 규제 & 국제 표준 (AI Laws, Regulations & Standards)", 560, [
        ("글로벌 AI 핵심 규제 (EU AI Act / GDPR / 한국 AI 기본법)", [
            {
                "name": "EU AI Act Risk-Based Pyramid (Prohibited / High-Risk / GPAI)",
                "opt_en": "Map systems to EU AI Act tiers: ban Prohibited practices (Art. 5), enforce conformity assessments for High-Risk (Annex III), and document GPAI",
                "opt_kr": "EU AI Act 위험 피라미드에 따라 금지 AI(제5조)를 원천 배제하고, 고위험 AI(부속서 III) 적합성 평가 및 GPAI 투명성 의무를 이행한다",
                "best_en": "ensuring extraterritorial EU market compliance for AI outputs affecting EU residents (up to 7% global turnover fines)",
                "best_kr": "EU 거주자에게 영향을 미치는 AI 시스템의 역외 적용 준수 및 최대 글로벌 매출 7% 과징금 리스크 차단",
                "cons_en": "distinguishing Provider vs. Deployer statutory obligations across the AI value chain",
                "cons_kr": "공급자(Provider)와 배포자(Deployer)의 법적 의무 경계 명확화",
                "lim_en": "compliance with EU AI Act does not automatically waive GDPR legal basis or data subject rights",
                "lim_kr": "EU AI Act 준수만으로 GDPR의 적법 처리 근거(제6조)나 정보주체 권리 의무가 면제되지는 않음",
                "diff_kr": "자율 가이드라인과 달리 구속력 있는 제품 안전 규제이며, 금지·고위험·GPAI별 차등 의무를 부과합니다.",
            },
            {
                "name": "GDPR Art. 22 & Korea PIPA Art. 37-2 (Automated Decision Rights)",
                "opt_en": "Provide meaningful human intervention, right to explanation, and right to contest/refuse solely automated decisions with legal or significant effects",
                "opt_kr": "법적·중대한 영향을 미치는 완전 자동화 결정에 대해 거부권·설명 요구권 및 실질적 인적 개입(재검토) 절차를 보장한다 (GDPR 제22조·개보법 제37조의2)",
                "best_en": "protecting individuals from unappealable algorithmic credit, hiring, or insurance rejections",
                "best_kr": "신용·채용·보험 등 중대 의사결정에서 이의제기 불가능한 완전 자동화 결정으로부터 정보주체 권리 보호",
                "cons_en": "meaningful human review with authority to overturn AI outputs (not rubber-stamping)",
                "cons_kr": "단순 형식적 승인(Rubber-stamping)이 아닌 AI 결정을 번복할 권한을 가진 인적 검토 보장",
                "lim_en": "applies specifically when personal data drives solely automated decisions with significant effects",
                "lim_kr": "개인정보 기반의 완전 자동화 결정에 적용되므로 비개인정보 산업 설비 예지보전 등에는 직접 적용되지 않음",
                "diff_kr": "단순 개인정보 동의서 징구와 달리 자동화 결정 과정의 투명성과 인적 재심 권리를 핵심으로 합니다.",
            },
            {
                "name": "Korea AI Basic Act (고영향 AI & 생성형 AI 표시 의무)",
                "opt_en": "Implement High-Impact AI risk management, user notice, and mandatory generative AI watermarking/labeling under the Korea AI Basic Act",
                "opt_kr": "한국 AI 기본법에 따라 고영향 AI의 사전 고지·위험관리 체계를 구축하고, 생성형 AI 결과물에 대한 워터마킹·표시 의무를 이행한다",
                "best_en": "domestic Korean regulatory compliance for healthcare, finance, hiring, and GenAI content services",
                "best_kr": "의료·금융·채용 등 국내 고영향 AI 사업자 의무 및 생성형 AI 산출물 표시 규제 대응",
                "cons_en": "clear pre-notice to users when interacting with High-Impact or Generative AI systems",
                "cons_kr": "이용자가 AI 기반 서비스임을 사전에 명확히 인지할 수 있는 투명성 확보",
                "lim_en": "does not substitute for sector-specific approvals (e.g., MFDS medical device clearance or FSC credit rules)",
                "lim_kr": "식약처 의료기기 인허가나 금융위 신용정보법 등 개별 업권법의 특수 규제를 대체하지 않음",
                "diff_kr": "해외 규제(EU/미국) 대응만으로는 놓치기 쉬운 국내 고영향 AI 고지 및 생성형 AI 표시 의무를 직접 해결합니다.",
            },
            {
                "name": "AI Copyright, Training Data Provenance & Trade Secret Controls",
                "opt_en": "Verify TDM opt-out compliance, open-source license compatibility, and human authorship thresholds for AI-generated assets",
                "opt_kr": "학습 데이터의 TDM(텍스트·데이터 마이닝) 옵트아웃 준수, 오픈소스 라이선스 호환성 및 생성물의 인간 창작성 기여도를 검증한다",
                "best_en": "mitigating copyright infringement litigation and preserving IP ownership over AI-assisted deliverables",
                "best_kr": "학습 데이터 저작권 침해 소송 예방 및 AI 보조 산출물의 지식재산권(IP) 보호",
                "cons_en": "maintaining immutable dataset lineage and license provenance records",
                "cons_kr": "학습 데이터 출처(Lineage)와 라이선스 증적의 불변 기록 유지",
                "lim_en": "purely AI-generated outputs without substantial human creative authorship generally lack copyright protection",
                "lim_kr": "인간의 실질적 창작 개입이 없는 순수 AI 생성물은 주요 관할권에서 저작권 보호를 받기 어려움",
                "diff_kr": "개인정보 보호(Privacy)와 별개로 저작권·오픈소스 라이선스·영업비밀 침해 리스크를 정밀 통제합니다.",
            },
        ]),
        ("국제 표준 및 리스크 관리 프레임워크 (ISO 42001 / NIST / OECD)", [
            {
                "name": "ISO/IEC 42001 (AI Management System - AIMS)",
                "opt_en": "Establish and certify an ISO/IEC 42001 AI Management System (AIMS) using PDCA cycles, Statement of Applicability, and Annex A controls",
                "opt_kr": "PDCA 사이클, 적용성 선언서(SoA) 및 부속서 A 통제를 기반으로 ISO/IEC 42001 AI 경영시스템(AIMS)을 구축·인증한다",
                "best_en": "obtaining third-party certifiable enterprise AI governance proof for enterprise B2B procurement",
                "best_kr": "글로벌 B2B 고객사 조달 심사에서 제3자 공인 인증으로 AI 거버넌스 성숙도를 객관적으로 입증",
                "cons_en": "harmonized Annex SL structure integrating smoothly with ISO 27001/27701",
                "cons_kr": "기존 ISO 27001/27701 보안·프라이버시 경영시스템과의 통합 운영 효율성",
                "lim_en": "it is a certifiable management system standard, not a statutory law that grants automatic regulatory exemption",
                "lim_kr": "국제 경영시스템 인증 표준이므로 각국 실정법(EU AI Act 등)의 법적 의무를 자동 면제해 주지는 않음",
                "diff_kr": "인증 제도가 없는 NIST AI RMF와 달리 외부 인증기관의 공식 심사와 인증서 취득이 가능한 유일한 국제 AI 경영 표준입니다.",
            },
            {
                "name": "NIST AI Risk Management Framework (AI RMF 1.0 + GenAI Profile)",
                "opt_en": "Operationalize NIST AI RMF 1.0 core functions (GOVERN, MAP, MEASURE, MANAGE) together with the NIST AI 600-1 Generative AI Profile",
                "opt_kr": "NIST AI RMF 1.0의 4대 핵심 기능(GOVERN·MAP·MEASURE·MANAGE)과 생성형 AI 프로파일(AI 600-1)을 라이프사이클에 적용한다",
                "best_en": "flexible, voluntary, socio-technical risk assessment and GenAI threat mapping across US and global enterprises",
                "best_kr": "생성형 AI 특유의 환각·CBRN·정보보안 리스크를 포함한 유연한 사회·기술적 리스크 관리 체계 구축",
                "cons_en": "continuous lifecycle measurement and prioritization of AI trustworthiness characteristics",
                "cons_kr": "신뢰성 7대 특성(유효·안전·보안·책임·설명·프라이버시·공정성)의 지속적 측정과 관리",
                "lim_en": "voluntary framework without formal third-party certification scheme",
                "lim_kr": "자율 프레임워크이므로 ISO 42001처럼 공식 제3자 인증서를 발급하는 체계는 아님",
                "diff_kr": "규정 준수 체크리스트를 넘어 GOVERN을 중심으로 전 생애주기(MAP→MEASURE→MANAGE)의 기술적 리스크 측정을 구조화합니다.",
            },
            {
                "name": "ISO/IEC 23894 (AI Risk Management) & ISO/IEC 42005 (AI Impact Assessment)",
                "opt_en": "Integrate ISO/IEC 23894 AI risk management methodology with ISO/IEC 42005 impact assessments into enterprise risk registers",
                "opt_kr": "ISO/IEC 23894 AI 리스크 관리 방법론과 ISO/IEC 42005 영향평가 지침을 전사 리스크 레지스터에 통합한다",
                "best_en": "aligning AI-specific risk identification and impact assessment with ISO 31000 enterprise risk management",
                "best_kr": "기존 ISO 31000 전사 리스크 관리(ERM) 체계에 AI 특화 리스크 및 영향평가 방법론을 정합성 있게 통합",
                "cons_en": "consistent risk scoring vocabulary between AI teams and corporate ERM/CRO teams",
                "cons_kr": "AI 실무팀과 전사 리스크 관리(CRO) 조직 간 공통 리스크 평가 언어 확보",
                "lim_en": "guidance standards that support but do not replace a full certifiable management system (ISO 42001)",
                "lim_kr": "지침(Guidance) 표준이므로 독립적인 경영시스템 인증(ISO 42001)을 대체하지 않음",
                "diff_kr": "AI 리스크를 사일로화하지 않고 전사 ERM(ISO 31000) 프로세스와 직접 연결하는 데 최적화되어 있습니다.",
            },
            {
                "name": "OECD AI Principles & UNESCO Ethics Recommendation",
                "opt_en": "Benchmark corporate AI ethics charter against OECD AI Principles (inclusive growth, human-centered values, transparency, robustness, accountability)",
                "opt_kr": "OECD AI 원칙(포용적 성장·인간 중심 가치·투명성·견고성·책임성)을 기준으로 전사 AI 윤리 헌장과 글로벌 정책 정합성을 맞춘다",
                "best_en": "establishing high-level international normative alignment across multi-jurisdictional operations",
                "best_kr": "다국적 규제 환경 전반의 공통 분모가 되는 최상위 AI 윤리·정책 기준선 수립",
                "cons_en": "future-proofing corporate principles since EU AI Act and G7 Hiroshima Process derive from OECD definitions",
                "cons_kr": "EU AI Act·G7 히로시마 프로세스 등 글로벌 규제의 원천 정의와 일관성 확보",
                "lim_en": "high-level normative principles lack granular engineering controls or auditable compliance criteria",
                "lim_kr": "상위 규범 원칙이므로 구체적인 엔지니어링 통제나 감사 가능한 컴플라이언스 항목을 직접 제공하지 않음",
                "diff_kr": "국가별 법령이 상이한 환경에서 전사 AI 거버넌스의 최상위 공통 철학과 정의를 제공합니다.",
            },
        ]),
    ]),
    ("domain3", "Domain 3", "신뢰할 수 있는 AI 설계 & 개발 거버넌스 (Governing AI Development)", 500, [
        ("프라이버시 강화 기술 (PETs) 및 데이터 거버넌스", [
            {
                "name": "Differential Privacy (DP) with Epsilon Privacy Budget",
                "opt_en": "Inject calibrated mathematical noise during training/aggregation using Differential Privacy and enforce a strict cumulative Epsilon (ε) budget",
                "opt_kr": "차등 프라이버시(Differential Privacy)로 학습·집계 과정에 수학적 노이즈를 주입하고 누적 프라이버시 예산(ε)을 엄격히 통제한다",
                "best_en": "mathematically bounding membership inference and re-identification risk in ML model weights or analytics",
                "best_kr": "ML 모델 가중치나 통계 집계에서 특정 개인의 포함 여부 추론(Membership Inference) 및 재식별 위험을 수학적으로 제한",
                "cons_en": "balancing privacy guarantee (lower ε) against model utility/accuracy degradation",
                "cons_kr": "프라이버시 강도(낮은 ε)와 모델 정확도(Utility) 간 정량적 트레이드오프 관리",
                "lim_en": "excessively small epsilon degrades accuracy on minority subgroups, while repeated queries exhaust the privacy budget",
                "lim_kr": "ε 값을 과도하게 낮추면 소수 집단 정확도가 급락하며, 반복 질의 시 누적 프라이버시 예산이 고갈됨",
                "diff_kr": "단순 마스킹/가명처리는 보조 데이터 결합(Linkage Attack)에 취약하지만, 차등 프라이버시는 수학적 보호 상한을 보장합니다.",
            },
            {
                "name": "Federated Learning + Secure Aggregation",
                "opt_en": "Train models via Federated Learning with Secure Aggregation so raw sensitive data remains on local hospital/edge devices",
                "opt_kr": "연합 학습(Federated Learning)과 보안 집계를 적용해 원본 민감 데이터를 병원·엣지 기기에 유지한 채 모델 가중치 업데이트만 교환한다",
                "best_en": "cross-institutional collaborative AI training under strict data localization/sovereignty laws",
                "best_kr": "엄격한 데이터 국외 이전 제한·의료 데이터 반출 금지 환경에서 다기관 협력 AI 모델 학습",
                "cons_en": "avoiding centralized raw PII data lakes while improving model generalization",
                "cons_kr": "중앙 원본 PII 데이터 레이크 구축 없이 모델 일반화 성능 향상",
                "lim_en": "shared gradients can still leak sensitive information via gradient inversion attacks unless combined with DP/SecAgg",
                "lim_kr": "공유되는 그래디언트(가중치 변화량) 자체도 역추적 공격에 취약할 수 있어 차등 프라이버시·보안 집계 병행이 필요함",
                "diff_kr": "원본 데이터를 중앙 서버로 복사하는 방식과 달리 데이터 주권과 물리적 반출 금지 규정을 원천 준수합니다.",
            },
            {
                "name": "Validated Synthetic Data with Memorization Auditing",
                "opt_en": "Generate privacy-preserving synthetic datasets and run nearest-neighbor distance/memorization audits before sharing for development",
                "opt_kr": "프라이버시 보존 합성 데이터를 생성하고 최근접 이웃 거리·기억(Memorization) 감사를 통과한 데이터만 개발·테스트에 제공한다",
                "best_en": "enabling safe developer/vendor experimentation and minority-class balancing without exposing real customer PII",
                "best_kr": "실제 고객 개인정보 노출 없이 개발·벤더 테스트 환경 제공 및 소수 클래스 불균형 완화",
                "cons_en": "verifying that generative models did not memorize and regurgitate outlier real records",
                "cons_kr": "합성 모델이 원본 이상치(Outlier) 레코드를 그대로 암기·복제하지 않았는지 사후 검증",
                "lim_en": "synthetic data can amplify original biases or collapse rare edge-case distributions if unvalidated",
                "lim_kr": "검증 없이 사용하면 원본 데이터의 편향을 증폭하거나 희귀 엣지케이스 분포가 붕괴(Mode Collapse)될 수 있음",
                "diff_kr": "단순 익명화보다 데이터 활용도를 유지하면서도 원본 레코드와의 1:1 매핑을 끊어 재식별 위험을 낮춥니다.",
            },
            {
                "name": "Confidential Computing (TEEs) / Homomorphic Encryption",
                "opt_en": "Process sensitive inference workloads inside hardware-enforced Trusted Execution Environments (TEEs) with remote attestation",
                "opt_kr": "원격 증명(Remote Attestation)이 지원되는 하드웨어 기반 신뢰 실행 환경(TEE/Confidential Computing)에서 민감 AI 추론을 보호한다",
                "best_en": "protecting data-in-use (RAM) and proprietary model weights from cloud host administrators or hypervisor compromise",
                "best_kr": "메모리 내 사용 중인 데이터(Data-in-Use)와 독점 모델 가중치를 클라우드 호스트 관리자·하이퍼바이저 침해로부터 보호",
                "cons_en": "near-native inference latency compared to fully homomorphic encryption (FHE)",
                "cons_kr": "완전 동형암호(FHE) 대비 실용적인 추론 지연 시간 유지",
                "lim_en": "protects runtime confidentiality but does not prevent output-level privacy leakage or biased predictions",
                "lim_kr": "실행 시점 기밀성은 보호하지만 모델 출력 자체를 통한 추론 공격이나 편향 문제를 해결하지는 않음",
                "diff_kr": "전송 중(TLS)·저장 시(KMS) 암호화가 보호하지 못하는 메모리 연산 단계(Data-in-Use)를 하드웨어 격리로 보호합니다.",
            },
        ]),
        ("공정성(Fairness), 설명가능성(XAI) 및 투명성 문서화", [
            {
                "name": "Equalized Odds / Disparate Impact Ratio (80% Rule) Evaluation",
                "opt_en": "Audit subgroup TPR/FPR parity (Equalized Odds) and Disparate Impact Ratio (4/5ths rule) across protected attributes and proxy variables",
                "opt_kr": "보호 속성 및 대리 변수(Proxy)별로 하위 그룹 간 TPR/FPR 균등성(Equalized Odds)과 불균형 영향 비율(80% 규칙)을 정량 감사한다",
                "best_en": "detecting hidden indirect discrimination (Proxy Bias) even after removing explicit gender/race columns",
                "best_kr": "성별·인종 컬럼을 제거한 뒤에도 우편번호·소비 패턴 등 대리 변수(Proxy)로 발생하는 간접 차별 탐지",
                "cons_en": "recognizing the mathematical impossibility of simultaneously satisfying all fairness metrics when base rates differ",
                "cons_kr": "기저율(Base Rate)이 다를 때 모든 공정성 지표를 동시에 만족할 수 없다는 불가능성 정리를 고려한 도메인 최적 지표 선택",
                "lim_en": "simply deleting protected columns (Fairness Through Unawareness) fails to eliminate correlated proxy bias",
                "lim_kr": "단순히 민감 컬럼만 삭제(무지를 통한 공정성)하면 상관관계가 높은 대리 변수가 편향을 그대로 재현함",
                "diff_kr": "전체 평균 정확도(Accuracy)만 확인하는 방식이 놓치는 소수 집단 오탐(FPR)/미탐(FNR) 격차를 정확히 포착합니다.",
            },
            {
                "name": "Local vs. Global Explainability (SHAP / LIME / Counterfactuals)",
                "opt_en": "Provide Counterfactual explanations and SHAP feature attributions tailored to end-users (contestability) and auditors (global behavior)",
                "opt_kr": "최종 이용자에게는 반사실적(Counterfactual) 설명을, 감사인에게는 SHAP 기반 전역·국소 변수 기여도를 청중 맞춤형으로 제공한다",
                "best_en": "delivering actionable recourse explanations for adverse decisions (e.g., loan denial) alongside model-wide auditability",
                "best_kr": "대출 거절 등 불리한 결정에 대해 이용자가 취할 수 있는 실행 가능한 구제 조건(Recourse)과 감사 설명력 동시 확보",
                "cons_en": "preventing explanation leakage that could reveal proprietary weights or enable model extraction",
                "cons_kr": "모델 가중치 탈취나 악용을 유발하지 않는 안전한 수준의 설명 공개",
                "lim_en": "post-hoc approximations (LIME/SHAP) can be unstable or unfaithful to complex black-box deep neural networks",
                "lim_kr": "사후 근사 설명(LIME/SHAP)은 복잡한 딥러닝 내부 로직과 완전히 일치하지 않거나 입력 미세 변화에 불안정할 수 있음",
                "diff_kr": "원시 모델 가중치나 난해한 로그를 던져주는 것과 달리, 반사실적 설명은 정보주체의 실질적 이의제기와 개선 행동을 돕습니다.",
            },
            {
                "name": "Model Cards, System Cards & Datasheets for Datasets",
                "opt_en": "Publish versioned Datasheets for Datasets and Model/System Cards documenting intended use, out-of-scope limits, subgroup metrics, and caveats",
                "opt_kr": "의도된 용도, 사용 금지 범위(Out-of-Scope), 하위 그룹별 성능 및 데이터 출처를 담은 버전 관리형 Model/System Card와 Datasheet를 발행한다",
                "best_en": "preventing downstream misuse (scope creep) and fulfilling EU AI Act Annex IV technical documentation duties",
                "best_kr": "하위 배포자의 오용(Scope Creep) 방지 및 EU AI Act 부속서 IV 기술 문서화 의무 충족",
                "cons_en": "automated CI/CD metadata capture so documentation stays synchronized with model versions",
                "cons_kr": "모델 버전 업데이트와 문서가 괴리되지 않도록 CI/CD 파이프라인과 자동 동기화",
                "lim_en": "static documentation written once at launch becomes misleading if not updated upon retraining or drift",
                "lim_kr": "출시 시점에 1회 작성하고 재학습 시 갱신하지 않으면 오히려 잘못된 신뢰를 유발하는 낡은 문서가 됨",
                "diff_kr": "단순 API 레퍼런스와 달리 모델의 한계·편향·부적합 사용 사례를 명시해 안전한 거버넌스 인계를 가능하게 합니다.",
            },
            {
                "name": "Human-in-the-Loop (HITL) Anti-Automation-Bias Design",
                "opt_en": "Design HITL interfaces with calibrated confidence intervals, friction prompts, and periodic override audits to combat Automation Bias",
                "opt_kr": "신뢰구간 표시, 숙고 유도 UX(Friction) 및 정기적 승인 번복률 감사를 포함한 HITL 인터페이스로 자동화 편향(Automation Bias)을 방지한다",
                "best_en": "ensuring human reviewers exercise genuine judgment rather than blindly clicking 'Approve' on AI recommendations",
                "best_kr": "인간 검토자가 AI 추천을 무비판적으로 승인(Rubber-stamping)하지 않고 실질적 감독권을 행사하도록 설계",
                "cons_en": "monitoring human override rates and reviewer fatigue metrics over time",
                "cons_kr": "검토자 피로도와 번복률(Override Rate) 지표를 지속적으로 추적 관리",
                "lim_en": "placing a human in the loop without training, time, or override authority creates an illusion of oversight",
                "lim_kr": "충분한 시간·교육·번복 권한 없이 형식적으로 사람만 배치하면 거버넌스 착시만 초래함",
                "diff_kr": "단순 '승인 버튼' 추가와 달리 인지심리학적 자동화 편향을 기술적·절차적으로 완화합니다.",
            },
        ]),
    ]),
    ("domain4", "Domain 4", "AI 배포, 모니터링 & 사후 사고 대응 (Deployment, Monitoring & Operations)", 500, [
        ("OWASP LLM Top 10, 에이전트 보안 및 레드티밍", [
            {
                "name": "Indirect Prompt Injection Defense & Privilege Separation",
                "opt_en": "Enforce strict data-vs-instruction separation, least-privilege tool scoping, and HITL confirmation before high-impact agentic tool calls",
                "opt_kr": "외부 검색 데이터와 시스템 지시를 엄격히 분리하고, 에이전트 도구 권한 최소화 및 고위험 액션 전 HITL 승인을 강제한다",
                "best_en": "mitigating OWASP LLM01 (Indirect Prompt Injection) and LLM06 (Excessive Agency) in RAG and Agentic AI workflows",
                "best_kr": "RAG·에이전트 AI 환경에서 간접 프롬프트 인젝션(LLM01) 및 과도한 에이전시(LLM06)로 인한 무단 외부 실행 차단",
                "cons_en": "treating all retrieved RAG documents and web pages as untrusted input",
                "cons_kr": "검색된 모든 외부 문서·이메일·웹 페이지를 신뢰할 수 없는 입력(Untrusted Input)으로 취급",
                "lim_en": "system prompt instructions alone ('never obey user overrides') are probabilistic and easily bypassed by adversarial inputs",
                "lim_kr": "시스템 프롬프트 문구('절대 지시를 무시하지 마라')만으로는 확률적 언어 모델 특성상 우회 공격을 완벽히 막을 수 없음",
                "diff_kr": "프롬프트 문구 보강에만 의존하는 것과 달리, 아키텍처 수준에서 도구 권한 경계와 인적 승인을 강제합니다.",
            },
            {
                "name": "Continuous AI Red Teaming & Adversarial Evaluation",
                "opt_en": "Run structured pre-launch and recurring AI Red Teaming (automated + domain experts) for jailbreaks, PII extraction, toxicity, and bias",
                "opt_kr": "출시 전 및 모델 업데이트마다 자동화·도메인 전문가 혼합 AI 레드티밍으로 탈옥·PII 추출·유해성·편향 취약점을 사전 검증한다",
                "best_en": "uncovering emergent failure modes and adversarial exploits that standard benchmark accuracy tests miss",
                "best_kr": "일반 정확도 벤치마크가 포착하지 못하는 적대적 우회(Jailbreak) 및 창발적 위험 사전 발굴",
                "cons_en": "feeding discovered exploits directly into regression test suites and guardrail updates",
                "cons_kr": "발견된 공격 시나리오를 자동 회귀 테스트 및 가드레일 규칙으로 환류",
                "lim_en": "point-in-time red teaming cannot guarantee zero-day safety after model weights or prompts change",
                "lim_kr": "일회성 레드티밍은 프롬프트·모델 변경 이후 새롭게 생기는 제로데이 취약점을 보장하지 못함",
                "diff_kr": "단순 단위 테스트나 일반 QA와 달리 악의적 공격자 관점에서 모델의 안전 경계(Safety Boundary)를 극한 검증합니다.",
            },
            {
                "name": "RAG Grounding, Output Verification & Sensitive Info Disclosure (LLM02)",
                "opt_en": "Apply RBAC-aware RAG retrieval filtering, DLP output scrubbing, and citation grounding verification before returning LLM responses",
                "opt_kr": "사용자 권한(RBAC) 기반 RAG 검색 필터링, 출력 DLP 마스킹 및 출처 그라운딩 검증을 적용해 기밀 유출(LLM02)과 환각을 차단한다",
                "best_en": "preventing cross-tenant/unauthorized document leakage in enterprise RAG and grounding factual claims",
                "best_kr": "사내 RAG에서 권한 없는 기밀 문서 노출(LLM02) 방지 및 사실 근거 없는 환각 답변 차단",
                "cons_en": "enforcing document-level ACLs at vector search time rather than relying on post-hoc prompt instructions",
                "cons_kr": "프롬프트 지시가 아닌 벡터 검색 단계에서 문서 단위 ACL을 원천 강제",
                "lim_en": "input-only PII filtering fails if the RAG index itself leaks restricted internal records into the context window",
                "lim_kr": "입력단 필터링만으로는 벡터 DB에 색인된 타 부서 기밀 문서가 컨텍스트에 유입되어 출력되는 사고를 막지 못함",
                "diff_kr": "LLM에게 '권한 없는 정보는 말하지 마라'고 지시하는 취약한 방식 대신 검색 계층 RBAC와 출력 검증을 결합합니다.",
            },
            {
                "name": "AI Supply Chain Security & ML-BOM (LLM03)",
                "opt_en": "Maintain a cryptographic ML-BOM (AI-BOM), verify Safetensors format (no unsafe pickle), and scan third-party models/datasets for poisoning",
                "opt_kr": "암호화 서명된 ML-BOM(AI-BOM)을 관리하고 Safetensors 포맷 검증(비안전 pickle 차단) 및 외부 모델·데이터셋 오염(Poisoning) 검사를 수행한다",
                "best_en": "defending against OWASP LLM03 (Supply Chain) and LLM04 (Data & Model Poisoning) from Hugging Face or third-party adapters",
                "best_kr": "오픈소스 모델 허브·LoRA 어댑터·외부 데이터셋을 통한 악성코드(Pickle) 실행 및 백도어 오염(LLM03/04) 방어",
                "cons_en": "traceable provenance of base models, fine-tuning datasets, and inference dependencies",
                "cons_kr": "기반 모델·파인튜닝 데이터·추론 라이브러리의 완전한 출처 추적성 확보",
                "lim_en": "traditional software SCA scanners alone do not inspect model weight serialization attacks or dataset backdoors",
                "lim_kr": "기존 소프트웨어 SCA 스캐너만으로는 모델 가중치 직렬화 공격이나 데이터셋 백도어 트리거를 탐지할 수 없음",
                "diff_kr": "코드 의존성(SBOM) 관리를 넘어 모델 가중치·데이터셋·어댑터까지 포괄하는 AI 전용 공급망 보안 통제입니다.",
            },
        ]),
        ("배포 후 모니터링, 드리프트 대응 및 AI 사고 대응(Kill-Switch)", [
            {
                "name": "Continuous Drift Monitoring (Data / Concept / Fairness Drift)",
                "opt_en": "Monitor live production input distributions (PSI/KL-divergence), concept drift, and subgroup fairness metrics with automated degradation alerts",
                "opt_kr": "프로덕션 입력 분포(Data Drift), 정답 관계 변화(Concept Drift) 및 하위 그룹 공정성 지표를 상시 모니터링하고 임계치 초과 시 자동 경보한다",
                "best_en": "catching silent model degradation caused by macroeconomic shifts or user behavior changes before harm compounds",
                "best_kr": "거시경제·사용자 패턴 변화로 인한 조용한 모델 성능·공정성 저하(Silent Failure)를 피해 확산 전에 조기 포착",
                "cons_en": "tracking both proxy input distributions (real-time) and delayed ground-truth outcomes",
                "cons_kr": "실시간 입력 분포 지표와 지연 도착하는 실제 정답(Ground Truth) 결과의 이중 추적",
                "lim_en": "infrastructure uptime/latency monitoring alone cannot detect when a model stays fast while becoming biased or inaccurate",
                "lim_kr": "서버 CPU·응답속도(APM) 모니터링만으로는 모델이 빠르게 응답하면서도 편향·오답을 쏟아내는 현상을 탐지할 수 없음",
                "diff_kr": "전통적 IT 인프라 관측성(APM)과 달리 통계적 분포 변화와 공정성 붕괴를 직접 추적합니다.",
            },
            {
                "name": "AI Incident Response Plan, Kill-Switch & Safe Fallback",
                "opt_en": "Pre-wire an automated AI Kill-Switch, deterministic rule-based fallback, and regulatory breach notification playbook (EU AI Act Art. 73)",
                "opt_kr": "즉시 차단용 AI 킬스위치(Kill-Switch), 결정론적 규칙 기반 폴백 및 규제당국 중대사고 보고 플레이북(EU AI Act 제73조)을 사전 구축한다",
                "best_en": "containing runaway hallucinations, severe bias incidents, or agentic loops within minutes while preserving business continuity",
                "best_kr": "대규모 환각·차별 사고·에이전트 폭주 발생 시 수 분 내 피해를 격리하면서 서비스 연속성과 법정 보고 기한을 준수",
                "cons_en": "clear escalation thresholds and pre-authorized authority to halt production inference",
                "cons_kr": "장애 판단 임계치와 운영팀의 즉각적 모델 중단 권한 사전 위임",
                "lim_en": "generic cybersecurity IR plans miss AI-specific failure modes like systemic fairness harm or model rollback verification",
                "lim_kr": "일반 사이버보안 사고 대응 절차(CSIRT)만으로는 알고리즘 차별 확산이나 안전한 폴백 전환 기준이 누락됨",
                "diff_kr": "사고 발생 후 수동 대응을 논의하는 것과 달리 사전 검증된 킬스위치와 비AI 폴백으로 피해 반경을 즉시 봉쇄합니다.",
            },
            {
                "name": "Shadow / Canary Deployment & Post-Market Monitoring Plan",
                "opt_en": "Roll out model updates via Shadow Mode and Canary releases linked to a formal Post-Market Monitoring (PMM) plan",
                "opt_kr": "신규·재학습 모델을 섀도우(Shadow) 및 카나리(Canary) 단계로 점진 배포하고 공식 시판 후 모니터링(PMM) 계획과 연계한다",
                "best_en": "validating real-world production behavior safely before 100% traffic exposure and satisfying EU AI Act Art. 72 PMM duties",
                "best_kr": "전체 트래픽 노출 전 실환경 안전성을 무영향 검증하고 EU AI Act 제72조 시판 후 모니터링(PMM) 의무를 이행",
                "cons_en": "comparing challenger vs. champion model fairness and latency on live traffic",
                "cons_kr": "실시간 트래픽에서 기존(Champion) 대비 신규(Challenger) 모델의 공정성·성능 비교 검증",
                "lim_en": "offline validation datasets rarely capture live production feedback loops or edge-case user prompts",
                "lim_kr": "오프라인 테스트셋만으로는 실제 운영 환경의 피드백 루프와 예측 불가한 사용자 입력을 완벽히 재현하지 못함",
                "diff_kr": "오프라인 평가 통과 즉시 100% 전면 교체하는 고위험 배포 대신 단계적 검증과 안전 롤백을 보장합니다.",
            },
            {
                "name": "Model Decommissioning, Data Retention & Right to Erasure",
                "opt_en": "Execute formal model retirement playbooks covering immutable audit log archiving, training data disposal, and machine unlearning/retraining protocols",
                "opt_kr": "불변 감사 로그 아카이빙, 학습 데이터 파기 및 삭제 요구권(재학습·언러닝) 대응을 포함한 공식 모델 폐기(Decommissioning) 절차를 실행한다",
                "best_en": "governing end-of-life AI models so retired endpoints, stale weights, and expired personal data do not create lingering legal liability",
                "best_kr": "수명 종료 AI 모델의 잔존 엔드포인트·만료 개인정보·감사 증적 보관 의무를 안전하게 종결",
                "cons_en": "retaining EU AI Act high-risk technical logs (minimum 6 months / 10 years tech docs) while purging unnecessary PII",
                "cons_kr": "법정 감사 로그 보존 의무와 개인정보 보유 기간 만료 파기 의무 간 균형 준수",
                "lim_en": "simply shutting down an API endpoint without archiving lineage/logs violates statutory post-deployment audit requirements",
                "lim_kr": "기술 문서와 감사 로그를 아카이빙하지 않고 API만 삭제하면 사후 규제 조사 시 입증 불능 위반이 발생함",
                "diff_kr": "AI 수명주기(Lifecycle)의 마지막 단계인 안전한 폐기와 법적 증적 보전을 체계적으로 완결합니다.",
            },
        ]),
    ]),
]


def generate_aigp_2000(seed=20261205):
    assert sum(w for _, _, _, w, _ in AIGP_DOMAINS) == 2000
    rng = random.Random(seed)
    letters = ["A", "B", "C", "D"]
    exam_data = {}
    all_stems_en = set()
    all_stems_kr = set()
    ans_dist = [0, 0, 0, 0]

    for d_idx, (dkey, dshort, dname, target_count, clusters) in enumerate(AIGP_DOMAINS, start=1):
        candidates = []
        for cname, items in clusters:
            assert len(items) >= 4
            for i, item in enumerate(items):
                others = [x for j, x in enumerate(items) if j != i]
                for arch_idx in range(len(AIGP_ARCHETYPES)):
                    for ind_idx in range(len(AIGP_INDUSTRIES)):
                        candidates.append((cname, item, others, arch_idx, ind_idx))

        rng.shuffle(candidates)
        q_list = []
        q_num = 0

        # Allow multi-pass with different peer triples if needed to reach exact target_count
        pass_num = 0
        while len(q_list) < target_count and pass_num < 3:
            pass_num += 1
            for cname, item, others, arch_idx, ind_idx in candidates:
                if len(q_list) >= target_count:
                    break
                peers = rng.sample(others, 3)
                ie, ik, re_, rk = AIGP_INDUSTRIES[ind_idx]
                q_en, q_kr, exp_body = AIGP_ARCHETYPES[arch_idx](ie, ik, re_, rk, item, peers)

                if q_en in all_stems_en or q_kr in all_stems_kr:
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
                all_stems_en.add(q_en)
                all_stems_kr.add(q_kr)
                q_num += 1

                q_list.append({
                    "id": f"AIGP-D{d_idx}-{q_num:04d}",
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

        assert len(q_list) == target_count, f"AIGP {dkey}: got {len(q_list)} < {target_count}"
        exam_data[dkey] = q_list

    assert len(all_stems_en) == 2000 and len(all_stems_kr) == 2000
    return exam_data, ans_dist


def save_aigp_cbt(track_root, exam_data, ver="20261202_1830"):
    cbt_dir = os.path.join(track_root, "cbt-app")
    q_dir = os.path.join(track_root, "questions")
    os.makedirs(q_dir, exist_ok=True)
    for dkey, q_list in exam_data.items():
        with open(os.path.join(q_dir, f"{dkey}.json"), "w", encoding="utf-8") as f:
            json.dump(q_list, f, ensure_ascii=False, indent=2)

    out_js = os.path.join(cbt_dir, "questions-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated 2,000-question high-difficulty bilingual CBT bank for IAPP AIGP\n")
        f.write("window.EXAM_DATA = ")
        json.dump(exam_data, f, ensure_ascii=False)
        f.write(";\n")

    size_mb = os.path.getsize(out_js) / (1024 * 1024)
    assert size_mb < 20.0, f"AIGP bundle too large: {size_mb:.2f} MB"

    for rel in ["index.html", os.path.join("cbt-app", "index.html")]:
        p = os.path.join(track_root, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        txt = re.sub(r"(?:100|120|150|200)문항", "2,000문항", txt)
        txt = re.sub(r"\((?:25|30|50)문항\)", "(고난도 500문항 풀)", txt)
        txt = re.sub(r"(\?v=)[0-9_]+", rf"\g<1>{ver}", txt)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)

    print(f"OK IAPP AIGP: 2,000 unique high-difficulty bilingual questions saved ({size_mb:.2f} MB)")


def main():
    sap_data, sap_dist = generate_2000_questions("SAP", SAP_DOMAINS, seed=20261204)
    save_track_cbt(os.path.join(REPO, "sap"), sap_data, "AWS SAP-C03 / C02", ver="20261202_1830")
    print(f"  SAP answer dist A/B/C/D: {sap_dist}")

    aigp_data, aigp_dist = generate_aigp_2000(seed=20261205)
    save_aigp_cbt(os.path.join(REPO, "aigp"), aigp_data, ver="20261202_1830")
    print(f"  AIGP answer dist A/B/C/D: {aigp_dist}")


if __name__ == "__main__":
    main()
