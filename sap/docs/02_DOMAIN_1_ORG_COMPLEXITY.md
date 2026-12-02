# 🌐 Domain 1: 조직 복잡성 해결 — 멀티 계정 & 글로벌 하이브리드 네트워크 (26%)

> **수백 개 AWS 계정과 글로벌 온프레미스 데이터센터를 단일 거버넌스·단일 백본으로 통제하는 엔터프라이즈 설계**  
> 공식 참조: [Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) · [AWS Cloud WAN](https://docs.aws.amazon.com/network-manager/latest/cloudwan/what-is-cloudwan.html) · [DX Routing & BGP](https://docs.aws.amazon.com/directconnect/latest/UserGuide/routing-and-bgp.html) · [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)

---

## 1. 멀티 계정 랜딩존 & 글로벌 하이브리드 네트워크

<figure class="textbook-figure">
  <img src="./assets/images/02_multi_account_hybrid_net.svg" alt="엔터프라이즈 멀티 계정 랜딩존, AWS Cloud WAN, DX BGP 및 하이브리드 DNS" />
  <figcaption><strong>[그림 2]</strong> Control Tower · AWS RAM · Cloud WAN · TGW Appliance Mode · Direct Connect BGP Communities · Route 53 Resolver 통합 아키텍처</figcaption>
</figure>

### 1.1 Direct Connect BGP 경로 제어 (SAP 최빈출 킬러 문항!)
온프레미스와 AWS 사이에 2개 이상의 Direct Connect 회선이 연결되어 있을 때, AWS가 온프레미스로 돌아가는 트래픽 경로를 선택하는 우선순위는 다음과 같습니다:
1. **Longest Prefix Match (가장 긴 프리픽스 일치)**: `/25`가 `/24`보다 무조건 우선.
2. **BGP Local Preference Communities (동일 프리픽스 시)**:
   - `7224:7300` (**High Preference** — Active 주 회선 지정)
   - `7224:7200` (Medium Preference)
   - `7224:7100` (**Low Preference** — Passive 백업 회선 지정)
3. **AS_PATH Prepending**: 커뮤니티가 같을 때 짧은 AS_PATH 우선.
- **Public VIF 광고 범위 제어**: `7224:9100`(로컬 리전만), `7224:9200`(대륙 전체), `7224:9300`(글로벌 전체).

### 1.2 중앙 보안 검사 VPC (Inspection VPC) & TGW Appliance Mode
- 수십 개 Spoke VPC의 East-West 및 North-South 트래픽을 중앙 **AWS Network Firewall** 또는 서드파티 GWLB 방화벽으로 검사할 때, **Inspection VPC의 TGW Attachment에 반드시 `Appliance Mode`를 활성화**해야 합니다.
- 비활성화 시 요청은 AZ-a 방화벽을 타고 응답은 AZ-b 방화벽으로 돌아가 상태 불일치로 패킷이 전부 드롭됩니다!
- 또한 Route 53 Resolver와 연동된 **Resolved IP 검증**을 켜면 도메인 스푸핑(DNS 우회) 공격까지 차단합니다.

### 1.3 AWS RAM 공유 보안 가드레일
- Network Account가 서브넷, TGW, Route 53 Resolver Forwarding Rules를 **AWS RAM**으로 전사 워크로드 계정에 공유할 때, 실수로 외부 AWS 계정에 공유되는 것을 막기 위해 Organizations SCP에서 `ram:AllowsExternalPrincipals = true`를 Explicit Deny합니다.
