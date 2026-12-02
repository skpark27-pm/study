# 🚚 Domain 4: 대규모 워크로드 마이그레이션 & 현대화 (20%)

> **수천 대의 온프레미스 서버와 상용 Oracle DB를 최소 다운타임으로 AWS로 옮기고 점진적으로 클라우드 네이티브화하는 실전 공학**  
> 공식 참조: [7 Rs Migration Strategies](https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html) · [AWS MGN](https://docs.aws.amazon.com/mgn/latest/ug/what-is-mgn.html) · [Strangler Fig Pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html)

---

## 1. 7 Rs 전략 · Strangler Fig & 대규모 이관 도구 선택

<figure class="textbook-figure">
  <img src="./assets/images/04_migration_7rs_strangler.svg" alt="대규모 마이그레이션 7 Rs 전략, MGN, DMS+SCT 및 Strangler Fig 현대화" />
  <figcaption><strong>[그림 4]</strong> 7 Rs 마이그레이션 의사결정 매트릭스, Strangler Fig 점진적 리팩토링, 그리고 서버(MGN)·DB(DMS+SCT)·스토리지(DataSync/Snowball) 도구 매핑</figcaption>
</figure>

### 1.1 대규모 마이그레이션 도구 선택 황금 공식 (SAP 단골!)

| 마이그레이션 대상 | 요구조건 | 정답 AWS 도구 |
| :--- | :--- | :---: |
| **포트폴리오 탐색 & 진행 중앙 추적** | 수백 개 앱 의존성 분석 + 이관 상태 대시보드 | **AWS Migration Hub** (+ Application Discovery Service) |
| **물리/VMware/타 클라우드 서버 Rehost** | 코드 변경 없이 최소 다운타임(분 단위) Lift & Shift | **AWS Application Migration Service (MGN)** (연속 블록 레벨 복제) |
| **동종 DB 이관** (PG→PG, MySQL→Aurora) | 운영 중 최소 다운타임(CDC 변경분 실시간 복제) | **AWS DMS (Database Migration Service)** |
| **이기종 DB 이관** (Oracle/MSSQL → Aurora PG) | 상용 DB 라이선스 탈피 + 스토어드 프로시저 변환 | **AWS SCT (Schema Conversion Tool) + AWS DMS** |
| **온프레미스 NFS/SMB/HDFS 고속 온라인 이관** | Direct Connect 활용, 권한·메타데이터 보존·증분 검증 | **AWS DataSync** |
| **대역폭 부족 환경의 수백 TB~PB 이관** | 네트워크 전송 시 수개월 소요 → 물리 배송 | **AWS Snowball Edge** (Storage Optimized) |
| **레거시 모놀리스 → 마이크로서비스 현대화** | 빅뱅 재작성 실패 위험 제거, 기능별 점진 전환 | **Strangler Fig 패턴** (API Gateway / ALB 파사드 + 신규 서비스 점진 라우팅) |
