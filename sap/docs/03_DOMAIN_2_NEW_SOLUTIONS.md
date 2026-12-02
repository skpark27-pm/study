# 🌍 Domain 2: 신규 솔루션 설계 — Multi-Region Active-Active & 복합 패턴 (29%)

> **SAP 최다 출제 영역 (29%) · 단일 리전 장애에도 고객이 전혀 체감하지 못하는 글로벌 Active-Active 아키텍처 공학**  
> 공식 참조: [Aurora DSQL](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html) · [S3 MRAP](https://docs.aws.amazon.com/AmazonS3/latest/userguide/MultiRegionAccessPoints.html) · [Global Accelerator](https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html)

---

## 1. Multi-Region Active-Active 엔드투엔드 아키텍처

<figure class="textbook-figure">
  <img src="./assets/images/03_multi_region_active_active.svg" alt="Multi-Region Active-Active 글로벌 아키텍처" />
  <figcaption><strong>[그림 3]</strong> AWS Global Accelerator · Aurora Global DB/DSQL · DynamoDB Global Tables · S3 MRAP · KMS Multi-Region Keys · Route 53 ARC 통합 구조</figcaption>
</figure>

### 1.1 글로벌 계층별 핵심 구성요소 선택 공식

| 계층 | 핵심 AWS 서비스 | SAP 설계 포인트 |
| :--- | :--- | :--- |
| **진입 & 페일오버** | **AWS Global Accelerator** | 고정 Anycast IP 2개. DNS TTL 캐싱 대기 없이 1분 미만 결정론적 페일오버 (TCP/UDP) |
| **복구 거버넌스** | **Route 53 ARC** | Readiness Check(리전 용량·쿼터 사전 검증) + Routing Control(데이터 플레인 안전 전환) |
| **글로벌 SQL** | **Aurora Global DB** vs **Aurora DSQL** | RPO <1s·Secondary 읽기+Write Forwarding = Aurora Global / **서버리스 Active-Active 강한 ACID** = **Aurora DSQL** |
| **글로벌 NoSQL** | **DynamoDB Global Tables** | 양방향 멀티 액티브, 로컬 한 자릿수 ms 읽기/쓰기, Last-Writer-Wins(또는 멀티리전 강한 일관성 옵션) |
| **글로벌 객체** | **S3 Multi-Region Access Points (MRAP)** | 단일 글로벌 S3 엔드포인트 + CRR + AWS 백본 최단 리전 자동 라우팅 |
| **글로벌 암호화** | **AWS KMS Multi-Region Keys** | 서울에서 암호화한 데이터를 도쿄에서 원격 KMS 호출 없이 동일 키 ID로 즉시 로컬 복호화 |

---

## 2. SAP 실전 5대 복합 아키텍처 패턴 치트시트

<figure class="textbook-figure">
  <img src="./assets/images/06_sap_master_patterns.svg" alt="AWS SA Professional 실전 복합 아키텍처 5대 핵심 패턴 치트시트" />
  <figcaption><strong>[그림 6]</strong> SAP-C03 시험과 엔터프라이즈 설계 리뷰에서 반복 출제되는 5대 복합 아키텍처 필승 패턴 요약</figcaption>
</figure>
