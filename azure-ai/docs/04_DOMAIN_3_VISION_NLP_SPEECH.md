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


---

## 6. Azure AI Vision · Language(CLU/CQA) · Speech 실전 Python SDK Lab

특화 Azure AI 서비스는 거대 LLM 대비 **지연시간이 수십 분의 일이고 비용이 최대 90% 저렴하며 결정론적 SLA** 를 제공합니다. 아래는 실무 및 AI-103 시험에 등장하는 핵심 SDK 호출 패턴입니다.

### 6.1 Azure AI Vision (Image Analysis 4.0: OCR Read + Dense Captions + Smart Crops)

```python
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.ai.vision.imageanalysis.models import VisualFeatures
from azure.identity import DefaultAzureCredential

vision_client = ImageAnalysisClient(
    endpoint="https://corp-vision-prod.cognitiveservices.azure.com/",
    credential=DefaultAzureCredential(),
)

# 단일 REST 호출로 이미지 캡션 + 다중 객체 캡션 + OCR(인쇄/손글씨) + 썸네일 스마트 크롭 동시 수행
with open("store_shelf.jpg", "rb") as f:
    result = vision_client.analyze(
        image_data=f.read(),
        visual_features=[
            VisualFeatures.CAPTION,
            VisualFeatures.DENSE_CAPTIONS,
            VisualFeatures.OBJECTS,
            VisualFeatures.READ,
            VisualFeatures.SMART_CROPS,
        ],
        smart_crops_aspect_ratios=[1.0, 1.77],
        language="en",
    )

for block in result.read.blocks:
    for line in block.lines:
        print(f"OCR Line: {line.text} | BBox: {line.bounding_polygon}")
```

### 6.2 Azure AI Language — CLU(의도/엔티티) & PII 마스킹 패턴

```python
from azure.ai.language.conversations import ConversationAnalysisClient
from azure.ai.textanalytics import TextAnalyticsClient
from azure.identity import DefaultAzureCredential

cred = DefaultAzureCredential()

# 1. CLU: 사용자 발화에서 Intent(예약/취소)와 Entity(날짜/도시) 추출
clu_client = ConversationAnalysisClient(
    endpoint="https://corp-lang-prod.cognitiveservices.azure.com/",
    credential=cred,
)
clu_resp = clu_client.analyze_conversation(
    task={
        "kind": "Conversation",
        "analysisInput": {
            "conversationItem": {
                "id": "1",
                "participantId": "user1",
                "text": "내일 오전 10시 부산행 KTX 예매 취소해줘",
            }
        },
        "parameters": {
            "projectName": "TravelBotCLU",
            "deploymentName": "prod-v2",
        },
    }
)
top_intent = clu_resp["result"]["prediction"]["topIntent"]
entities = clu_resp["result"]["prediction"]["entities"]

# 2. Text Analytics PII Redaction: LLM 전달 전 주민번호·전화번호·카드번호 자동 마스킹
ta_client = TextAnalyticsClient(
    endpoint="https://corp-lang-prod.cognitiveservices.azure.com/",
    credential=cred,
)
pii_docs = ta_client.recognize_pii_entities(
    ["고객 홍길동(010-1234-5678)의 청구 문의입니다."], language="ko"
)
print("Redacted:", pii_docs[0].redacted_text)
```

### 6.3 Azure AI Speech — 화자 분리(Diarization) STT & SSML TTS

```python
import azure.cognitiveservices.speech as speechsdk

speech_config = speechsdk.SpeechConfig(
    subscription="<key-or-entra-token>", region="koreacentral"
)
speech_config.speech_recognition_language = "ko-KR"

# 1. 화자 분리(Guest-1, Guest-2 구분)를 위한 ConversationTranscriber
audio_config = speechsdk.audio.AudioConfig(filename="call_center.wav")
transcriber = speechsdk.transcription.ConversationTranscriber(
    speech_config=speech_config, audio_config=audio_config
)
transcriber.transcribed.connect(
    lambda evt: print(f"[{evt.result.speaker_id}] {evt.result.text}")
)

# 2. SSML 기반 신경망 음성 합성 (발화 속도, 휴지, 감정 스타일 세밀 제어)
ssml = """
<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis'
       xmlns:mstts='https://www.w3.org/2001/mstts' xml:lang='ko-KR'>
  <voice name='ko-KR-SunHiNeural'>
    <mstts:express-as style='cheerful'>
      안녕하세요, <break time='300ms'/> 고객님! 주문 번호 <say-as interpret-as='digits'>8821</say-as> 확인되었습니다.
    </mstts:express-as>
  </voice>
</speak>
"""
synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
synthesizer.speak_ssml_async(ssml).get()
```

---

## 7. 비전 · 언어 · 음성 · 번역 서비스 정밀 선택 매트릭스

| 요구사항 시나리오 | 정답 서비스 / 기능 | 오답 함정 서비스 |
| :--- | :--- | :--- |
| **간판·상품 사진에서 소량 글자 추출 및 캡션 생성** | **Azure AI Vision (Image Analysis 4.0 Read)** | Document Intelligence (과도한 비용, 다단 PDF 표 전용) |
| **공장 컨베이어 벨트 불량품 위치 좌표(Bounding Box) 엣지 탐지** | **Azure AI Custom Vision (Object Detection, Compact → ONNX)** | Image Analysis 4.0 기본 모델 (사내 특화 불량품 미인식) |
| **100페이지 스캔 PDF 계약서에서 표(Table)와 조항 계층 추출** | **Document Intelligence (`prebuilt-layout`, Markdown)** | Vision Read API (표 행/열 구조 손실) |
| **FAQ 문서 기반 단순 질의응답 + 의도 기반 예약 대화 분기** | **Language Orchestration Workflow (CLU + CQA 결합)** | 단순 Sentiment Analysis 또는 Translator |
| **긍정/부정 점수와 함께 "배송은 빠르지만 포장이 엉망" 속성별 분석** | **Language Opinion Mining (Aspect-Based Sentiment)** | 단순 Document Sentiment (전체 평균 점수만 나옴) |
| **Word/PDF/PPT 매뉴얼의 원본 표·이미지 서식을 유지한 채 다국어 번역** | **Azure AI Translator — Document Translation** | Text Translation API (서식이 다 깨지고 평문만 반환됨) |
| **수천 시간 콜센터 녹음 파일을 야간에 저비용 일괄 텍스트화** | **Azure AI Speech — Batch Transcription** | 실시간 `SpeechRecognizer` 스트리밍 루프 |
| **공장 기계 소음과 사내 부품 약어가 섞인 음성의 오인식률(WER) 개선** | **Custom Speech (Acoustic + Language Adaptation)** | Custom Neural Voice (CNV는 음성 합성 TTS 전용!) |

---

## 8. Limited Access 윤리 거버넌스 & Video Indexer 미디어 파이프라인

Microsoft는 프라이버시 침해, 딥페이크 악용, 생체정보 남용을 막기 위해 고위험 비전·음성 기능에 **Limited Access(사전 심사 승인)** 제도를 운영합니다.

### 8.1 Limited Access 필수 대상 & 준수 조건

1. **Azure AI Face API**:
   - *자유 사용*: 단순 얼굴 검출(Detection — 경계 상자 좌표, 블러/가림 여부, 머리 각도).
   - *Limited Access 승인 필수*: **얼굴 식별(Identification, 1:N 매칭), 얼굴 검증(Verification, 1:1 본인확인), Liveness Detection(스푸핑 방지)**. (미국 주·지방 경찰의 모바일 실시간 얼굴 인식 사용은 정책상 전면 금지).
   - *폐기된 기능 주의*: 타인의 표정으로 **감정(Emotion) 추정 및 성별/연령 추론 기능은 책임 있는 AI 원칙에 따라 Face API에서 이미 은퇴(Retired)** 되었습니다!
2. **Custom Neural Voice (CNV)**:
   - 특정 성우/실존 인물의 목소리를 복제하는 고품질 TTS 모델 학습 시, ① Microsoft 윤리 심사 승인, ② **성우 본인의 명시적 음성 동의 녹음(Verbal Consent Statement)**, ③ 합성 음성에 대한 워터마킹 및 사용처 공개가 필수입니다.

### 8.2 Azure AI Video Indexer 멀티모달 파이프라인

- 단일 업로드로 **STT 전사 + 화자 분리 + 화면 내 OCR(자막/슬라이드) + 객체/장면 전환 + 브랜드 탐지 + 감정 타임라인** 을 JSON 인사이트로 추출합니다.
- 추출된 타임스탬프 기반 JSON 인사이트를 **Azure AI Search** 에 색인하면 *"영상에서 클라우드 보안 아키텍처를 설명하는 정확한 구간(분:초) 찾아줘"* 같은 **비디오 시맨틱 RAG** 를 구축할 수 있습니다.

---

## 9. Domain 3 트러블슈팅 플레이북 & AI-103/AI-900 시험 함정

### 9.1 비전·언어·음성 트러블슈팅 플레이북

| 증상 | 근본 원인 | 점검 항목 | 해결 전략 |
| :--- | :--- | :--- | :--- |
| **Face API로 두 사진이 동일인인지 비교 호출 시 `403 UnsupportedFeature`** | **Limited Access 미승인** 상태에서 Verification/Identification 호출 | 리소스 승인 메일 및 SKU 확인 (`F0` 티어 불가) | Limited Access 신청서 제출 후 승인 완료 + Standard(`S0`) 티어 사용 |
| **음성 인식(STT)에서 사내 영문 약어와 제품명이 엉뚱한 단어로 변환됨** | 범용 어휘 모델에 사내 고유명사 미포함 | WER(단어 오류율) 테스트 세트 점검 | **Custom Speech Language Model Adaptation** (단어/문장 리스트 업로드) 또는 `PhraseListGrammar` 적용 |
| **긴 PDF 번역 후 표 레이아웃과 이미지 배치가 전부 깨짐** | Text Translation API로 텍스트만 뽑아 번역함 | 호출 엔드포인트 확인 (`translate` vs `batches`) | **Azure AI Translator — Document Translation** (Blob SAS 연동) 으로 서식 보존 번역 |
| **Custom Vision 모델이 모바일 앱 오프라인 환경에서 실행 불가** | Standard(클라우드 전용) 도메인으로 학습됨 | 프로젝트 도메인 설정 확인 | **Compact 도메인** 으로 전환 후 재학습 → **ONNX / CoreML / TFLite** 내보내기 |
| **CLU 모델이 유사한 두 의도(`주문조회` vs `배송조회`)를 자꾸 혼동함** | 학습 발화(Utterances) 불균형 및 모호한 경계 예시 | CLU Evaluation Confusion Matrix 확인 | 각 의도별 최소 15~30개 이상의 명확히 구분되는 발화 추가 및 엔티티 라벨링 정교화 |

### 9.2 AI-103 / AI-900 Domain 3 시험 최빈출 함정

1. **함정 1 — "Face API를 사용해 고객의 분노/행복 감정을 실시간 분석한다"**:
   - Microsoft는 Responsible AI 원칙에 따라 Face API의 **감정·성별·연령 추정 속성을 이미 폐기(Retired)** 했습니다. 감정/표정 유추는 정답이 될 수 없습니다!
2. **함정 2 — "Custom Speech와 Custom Neural Voice(CNV)의 역할을 거꾸로 고른다"**:
   - **Custom Speech = 음성 인식(STT)** 정확도 개선, **Custom Neural Voice = 음성 합성(TTS)** 브랜드 목소리 제작입니다.
3. **함정 3 — "사내 전문 용어가 많은 한국어-영어 매뉴얼 PDF를 원본 표 모양 그대로 번역할 때 Custom Speech 또는 Text Translation을 고른다"**:
   - 레이아웃 유지 문서 번역은 **Document Translation**, 사내 전문 용어집 반영은 **Custom Translator** 결합이 정답입니다.
4. **함정 4 — "하나의 이미지에서 여러 종류의 객체를 동시에 분류/위치 파악해야 할 때 Multiclass Image Classification을 고른다"**:
   - 이미지 1장에 단일 대표 태그만 붙이면 **Multiclass Classification**, 여러 태그를 동시에 붙이면 **Multilabel Classification**, **위치 좌표(Bounding Box)** 까지 찾아야 하면 **Object Detection** 입니다.
5. **함정 5 — "CQA(Custom Question Answering)로 사용자 발화의 복잡한 예약 의도(Intent)와 파라미터(Slot)를 추출한다"**:
   - FAQ 정적 지식 검색은 **CQA**, 대화 발화에서 의도와 개체를 파싱하는 것은 **CLU (Conversational Language Understanding)** 입니다.


---

## 10. 실전 엔드투엔드 케이스 스터디: 글로벌 콜센터·미디어 멀티모달 분석 파이프라인

### 10.1 시나리오 요구사항
- **업무 흐름**: 글로벌 고객센터로 매일 ① 10,000건의 다국어 통화 녹음(`.wav`), ② 고객이 촬영해 보낸 제품 파손 사진(`.jpg`), ③ 다국어 PDF 클레임 양식이 유입됨.
- **처리 목표**: ① 야간에 저비용으로 통화를 전사·화자 분리하고 고객 불만 속성(배송 vs 제품 품질)을 추출할 것, ② 제품 사진에서 파손 유형과 위치를 탐지해 엣지 모바일 앱에도 오프라인 모델을 배포할 것, ③ 상담사 응답을 고객 국가 언어 음성으로 안내할 때 브랜드 성우 목소리를 쓰되 윤리 규정을 100% 준수할 것.

### 10.2 Azure AI Services 최적 조합 설계

| 처리 단계 | 채택 Azure AI 서비스 | 설계 근거 및 거버넌스 요건 |
| :--- | :--- | :--- |
| **1. 대량 통화 전사 & 어휘 보정** | **Azure AI Speech — Batch Transcription** + **Custom Speech (Language Adaptation)** | 실시간 스트리밍이 불필요한 야간 10,000건 녹음을 일괄 저비용 전사하고, 사내 모델명·약어 발음을 Custom Speech로 보정해 WER 최소화 |
| **2. 개인정보 제거 & 속성 감성** | **Azure AI Language — PII Redaction** + **Opinion Mining** + **Conversational Summarization** | 전사본에서 전화번호·카드번호를 선제 마스킹한 뒤, 이슈/해결 요약 및 속성별("통화 대기는 길었지만 상담원은 친절함") 정밀 감성 분석 |
| **3. 파손 사진 탐지 & 엣지 배포** | **Azure AI Custom Vision — Object Detection (Compact)** → **ONNX / CoreML** | 파손 부위 Bounding Box 좌표 탐지 모델을 Compact 도메인으로 학습해 현장 검사원 태블릿에 오프라인 배포 |
| **4. 다국어 양식 번역** | **Azure AI Translator — Document Translation** + **Custom Translator** | 원본 PDF 양식의 표·서식을 깨뜨리지 않고 일괄 번역하며 사내 보험·보증 전문 용어집 일관성 유지 |
| **5. 브랜드 음성 안내 & 동영상 분석** | **Custom Neural Voice (CNV)** + **Video Indexer** | CNV는 **Limited Access 승인 + 성우 명시적 음성 동의서** 취득 후 적용; 고객이 올린 고장 증상 동영상은 **Video Indexer** 로 프레임 OCR·음성·장면 타임라인 추출 |

### 10.3 AI-103 / AI-900 Domain 3 실전 자가 점검 (Self-Check)

- [ ] **Image Analysis 4.0(범용 캡션/OCR)**, **Custom Vision(Classification vs Object Detection)**, **Face API(Limited Access & 감정 추정 은퇴)**, **Document Intelligence(다단 PDF 표)** 의 경계를 1초 만에 구분할 수 있는가?
- [ ] **CLU(의도/엔티티)**, **CQA(FAQ Q&A)**, **Orchestration Workflow(CLU+CQA 통합)**, **Opinion Mining(속성 감성)**, **PII Redaction** 을 정확히 매칭할 수 있는가?
- [ ] **Custom Speech(STT 개선)** 와 **Custom Neural Voice(TTS 복제 + Limited Access)**, **Batch Transcription** 의 차이를 설명할 수 있는가?
- [ ] **Text Translation** vs **Document Translation(서식 유지)** vs **Custom Translator** 를 구분할 수 있는가?


### 10.4 Azure AI Services REST / CLI 운영 검증 & 컨테이너 트러블슈팅 스니펫

```bash
# 1. Azure AI Language PII Redaction REST API 직접 테스트 (Entra ID 토큰 사용)
TOKEN=$(az account get-access-token --resource https://cognitiveservices.azure.com --query accessToken -o tsv)

curl -s -X POST "https://corp-lang-prod.cognitiveservices.azure.com/language/:analyze-text?api-version=2023-04-01" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "kind": "PiiEntityRecognition",
    "parameters": { "modelVersion": "latest", "piiCategories": ["PhoneNumber", "KRResidentRegistrationNumber", "CreditCardNumber"] },
    "analysisInput": { "documents": [{ "id": "1", "language": "ko", "text": "문의자 연락처 010-9876-5432, 카드 4111-2222-3333-4444" }] }
  }' | python3 -m json.tool

# 2. Custom Vision Compact 모델을 엣지용 ONNX로 내보내기 전 프로젝트 도메인 확인
#    (Compact 도메인만 Export API 지원 — General/Standard 도메인은 클라우드 호스팅 전용)
```

> **멀티 서비스 비용·쿼터 관리 팁**: 하나의 **Multi-Service (`Azure AI Services`)** 리소스 키를 여러 앱이 공유하면 한 앱의 대량 OCR 호출이 다른 앱의 CLU/Speech TPS 쿼터를 잠식할 수 있습니다. 프로덕션 핵심 워크로드는 **Single-Service 리소스 분리 + Entra ID RBAC** 로 Blast Radius와 장애 전파를 차단하세요.


### 10.5 Azure AI Vision · Speech · Language 요금제 & SLA 비교표

| 서비스 | 과금 단위 | 무료 티어 (`F0`) 지원 | 데이터 프라이버시 및 보존 |
| :--- | :--- | :---: | :--- |
| **Image Analysis 4.0** | 1,000 트랜잭션 단위 | ✅ (분당/월 한도 제한) | 처리 즉시 폐기 (Custom Vision 학습 이미지만 고객 선택 저장) |
| **Face API (Detection vs Verify)** | 1,000 트랜잭션 단위 | Detection만 F0 가능 (**Verify/ID는 `S0` + Limited Access 필수**) | Liveness 세션 및 얼굴 임베딩은 지정 리전 내 암호화 보관 |
| **Azure AI Language (CLU / PII)** | 1,000 텍스트 레코드(1,000자 단위) | ✅ | REST 호출 텍스트 미보존, 커스텀 프로젝트 학습 데이터는 Blob/프로젝트 격리 |
| **Azure AI Speech (STT / TTS)** | 오디오 시간(시간당) / 합성 문자 수(1M chars) | ✅ | Batch Transcription은 고객 Blob SAS 경로에만 결과 저장 |
| **Azure AI Translator (Text / Doc)** | 백만 문자(1M chars) 단위 | ✅ (Text만, Doc은 S1/D3) | **No-Trace 정책**: 표준 S1 이상 티어는 번역 원문·결과를 저장하지 않음 |
