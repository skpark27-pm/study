# Domain 4: Unity Catalog, ABAC 및 보안 거버넌스 (25%)

![Unity Catalog Governance](images/02_dbx_unity_catalog.svg)

- **Managed vs External Table**: `DROP TABLE` 시 Managed는 메타+스토리지 파일 **모두 삭제**, External(`LOCATION`)은 메타데이터만 삭제(파일 보존).
- **Unity Catalog ABAC**: Governed Tags(`pii=true`) 기반으로 행 필터·컬럼 마스킹을 계정 전역에 자동 확장 적용.
