# 👁️ Domain 3: 컴퓨터 비전 · NLP · 음성 & 번역 서비스 (20–30%)

> **모든 비전·음성·문서 업무에 비싼 LLM을 쓸 필요는 없다 — 특화 Azure AI 서비스의 정밀 선택과 Limited Access 거버넌스**  
> 공식 참조: [Azure AI Vision](https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/overview-image-analysis) · [Azure AI Language](https://learn.microsoft.com/en-us/azure/ai-services/language-service/overview) · [Azure AI Speech](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/overview) · [Limited Access](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/computer-vision/limited-access-identity)

---

## 1. Azure AI 관리형 서비스 포트폴리오 한눈에 보기

<figure class="textbook-figure">
  <img src="./assets/images/04_azure_ai_services_portfolio.svg" alt="Azure AI 핵심 관리형 서비스 포트폴리오" />
  <figcaption><strong>[그림 4]</strong> Azure AI Vision · Language(CLU/CQA) · Speech(STT/TTS/CNV) · Document Intelligence · Translator 핵심 역량 및 Limited Access 정책 요약</figcaption>
</figure>

---

## 2. 컴퓨터 비전 (Azure AI Vision · Custom Vision · Face API)

| 서비스 / 기능 | 핵심 용도 | 실무·시험 핵심 주의사항 |
| :--- | :--- | :--- |
| **Image Analysis 4.0** | 단일 REST 호출로 캡션(Dense Caption), 태그, 객체/사람 탐지, 스마트 크롭, OCR(Read) 수행 | 가벼운 이미지(간판·스크린샷) 텍스트 추출에 최적. 다중 페이지 PDF 표·양식은 **Document Intelligence** 사용 |
| **Custom Vision** | 사내 제조 불량품·특수 상품 등 소량 레이블 이미지로 커스텀 **분류(Classification)** 또는 **객체 탐지(Object Detection)** 학습 | 경량 엣지/모바일 배포(ONNX/CoreML/TensorFlow 내보내기) 지원 |
| **Azure AI Face API** | 얼굴 검출(Detection: 경계 상자·랜드마크) vs **식별(Identification)·인증(Verification)·Liveness** | **⚠️ Limited Access 필수!** 기본 검출 외 식별/인증/Liveness는 Microsoft 사전 심사 승인 필요(무료 F0 불가, 미국 경찰 사용 금지) |

---

## 3. 자연어 처리 (Azure AI Language) · 음성 (Speech) · 번역 (Translator)

### 3.1 Azure AI Language 5대 핵심 기능
1. **NER (개체명 인식) & Custom NER**: 인물·조직·장소·날짜·금액 추출 (사내 전용 개체명은 Custom NER 학습).
2. **감성 분석 & 의견 마이닝 (Sentiment & Opinion Mining)**: 문서·문장별 긍정/부정 점수와 특정 속성(예: *"배터리는 좋지만 화면이 어둡다"*)별 의견 분리.
3. **CLU (Conversational Language Understanding)**: 구 LUIS 후속. 자연어 발화에서 **의도(Intent)**와 **엔티티(Entity)**를 추출하는 대화형 NLU.
4. **Custom Question Answering (CQA)**: 사내 FAQ 문서·URL을 구조화된 Q&A 지식 베이스로 구축(후속 질문 멀티턴 지원). *(CLU + CQA를 함께 라우팅할 때는 Orchestration Workflow 사용)*
5. **PII 탐지 & 마스킹**: 텍스트·대화에서 주민번호·전화번호·금융·의료 정보를 자동 탐지하고 마스킹.

### 3.2 Azure AI Speech & Azure AI Translator
- **Azure AI Speech**:
  - **STT & Custom Speech**: 실시간 스트리밍/배치 음성 인식 + 화자 분리(Diarization). 전문 용어·소음 환경은 Custom Speech로 음향/언어 모델 적응.
  - **TTS & Custom Neural Voice (CNV)**: 100+ 언어 신경망 음성 합성 + **SSML**로 억양·속도·감정 제어. 브랜드 전용 음성(CNV)은 **Limited Access 승인 + 성우 동의·워터마킹** 필수.
- **Azure AI Translator**:
  - **Text Translation** (실시간 텍스트) vs **Document Translation** (PDF/Word/Excel/PPT 파일의 **원본 레이아웃·서식을 그대로 유지**하며 일괄 번역) vs **Custom Translator** (도메인 용어집 반영).


---

## 5. 실전 Azure AI Services (Vision · Speech · Language) 컨테이너 & Limited Access 체크리스트

### 5.1 Limited Access (사전 승인 필수) 기능 목록
- **Azure AI Face**: 얼굴 식별(Identification), 1:N 검색, 얼굴 검증(Verification) — 단순 얼굴 좌표 검출(Detection)만 일반 허용.
- **Azure AI Speech — Custom Neural Voice**: 특정 인물의 목소리를 복제(Voice Cloning)하려면 화자의 명시적 음성 동의서(Verbal Consent) 및 Microsoft 윤리 심사 승인 필수.
- **Azure OpenAI Abuse Monitoring Opt-Out**: 프롬프트/응답의 남용 모니터링(30일 임시 저장) 면제는 승인된 엔터프라이즈 고객에게만 허용.

### 5.2 Connected vs Disconnected Container 비교
- **Connected Container**: 로컬 Docker/AKS에서 실행해 데이터가 외부로 나가지 않지만, **과금 계량(Billing Metering)** 정보만 Azure로 주기적 전송(최소 15분마다 인터넷 연결 필요).
- **Disconnected Container**: 군사·선박·완전 폐쇄망용으로 오프라인 라이선스 파일(`.lic`) 기반 완전 에어갭 실행(별도 승인 필요).
