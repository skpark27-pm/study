# Domain 2: 워크플로우 재사용, 캐싱 및 커스텀 액션 (25%)

| 구분 | 호출 단위 | 러너/컨텍스트 | `secrets:` 직접 선언 | 최적 용도 |
| :--- | :---: | :---: | :---: | :--- |
| **Reusable Workflow** | Job (`jobs.<id>.uses`) | 독립 러너 VM | 가능 (`secrets: inherit`) | 전사 표준 배포 파이프라인 |
| **Composite Action** | Step (`steps[].uses`) | 호출 Job 러너 공유 | 불가 (`inputs` 전달) | 반복 셸·액션 스텝 묶음 |
| **Starter Workflow** | `.github` 템플릿 복사 | 복사 후 독립 파일 | 해당 없음 | 신규 리포 초기 스캐폴딩 |

- **`actions/cache`** 는 실행 간 의존성 속도 최적화용(7일 미사용 시 축출 가능), **`upload-artifact`** 는 동일 실행 Job 간 산출물 전달 및 다운로드 보관용입니다.
