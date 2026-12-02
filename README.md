# 🎓 Askpapa Certification Study Monorepo (`study.askpapa.net`)

자격증 학습 가이드, 아키텍처 도해 대백과 교재, 그리고 실전 CBT 시뮬레이터를 하나의 모노레포에서 통합 관리하고 **Cloudflare Pages (`study.askpapa.net`)** 로 정적 배포하는 저장소입니다.

## 📂 모노레포 구조

```text
study/
├── index.html          # https://study.askpapa.net/ 메인 허브 페이지
└── kcna/               # https://study.askpapa.net/kcna/ (KCNA & CKA 통합 포털)
    ├── index.html      # 듀얼트랙 학습 포털 (CKA & KCNA)
    ├── portal.js       # 마크다운 렌더러, 교재 카드화, 삽화 라이트박스, 검색
    ├── portal.css      # 교재 및 반응형 UI 스타일
    ├── portal-docs-data.js # 정적 번들 문서 데이터 (0ms 로드)
    ├── assets/images/  # 아키텍처 SVG 삽화 10종
    ├── cbt-app/        # 1,510문항 무중복 CBT 시뮬레이터
    ├── docs/           # 원본 마크다운 교재 & 가이드
    ├── questions/      # CKA 1,250문항 + KCNA 260문항 JSON 원본
    └── tools/          # 교재/삽화/문제은행 빌드 스크립트
```

## 🚀 Cloudflare Pages 배포 설정 (`study.askpapa.net`)

이 모노레포는 **별도 빌드 단계가 필요 없는 순수 정적 웹 구조**로 설계되었습니다.

1. Cloudflare Dashboard → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**
2. GitHub 저장소 선택: `skpark27-pm/study`
3. 빌드 설정:
   * **Production branch**: `main`
   * **Build command**: *(비워둠)*
   * **Build output directory**: `/`
4. **Custom domains** → `study.askpapa.net` 추가 (`askpapa.net` Cloudflare DNS에 CNAME 자동 구성)
5. 배포 완료 URL:
   * 메인 허브: `https://study.askpapa.net/`
   * KCNA & CKA 포털: `https://study.askpapa.net/kcna/`
   * KCNA 바로가기: `https://study.askpapa.net/kcna/#kcna`
   * CKA 바로가기: `https://study.askpapa.net/kcna/#cka`
