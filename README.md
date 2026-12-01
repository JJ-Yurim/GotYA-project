<div align="center">

<img src="frontend/src/assets/images/logo.png" alt="GotYA 로고" width="180" />

# GotYA — 문화 취향 큐레이션 서비스

<strong>오늘 뭐 하지?</strong><br/>13개 질문으로 문화 취향을 알아보고 영화, 도서, 공연·전시·축제를 추천받는 웹 서비스

![Vue](https://img.shields.io/static/v1?label=Vue&message=3&color=42B883&style=flat-square&logo=vuedotjs&logoColor=white)
![Vite](https://img.shields.io/static/v1?label=Vite&message=6&color=646CFF&style=flat-square&logo=vite&logoColor=white)
![Pinia](https://img.shields.io/static/v1?label=Pinia&message=3&color=DB9B00&style=flat-square)
![Django](https://img.shields.io/static/v1?label=Django&message=5.2&color=0C4B33&style=flat-square&logo=django&logoColor=white)
![DRF](https://img.shields.io/static/v1?label=DRF&message=3.16&color=A30000&style=flat-square)
![SQLite](https://img.shields.io/static/v1?label=SQLite&message=DB&color=003B57&style=flat-square&logo=sqlite&logoColor=white)

[개인 포트폴리오에서 프로젝트 보기](https://jj-yurim.github.io/Portfolio/#projects)

</div>

---

## 왜 만들었나

영화, 책, 공연 정보를 찾아볼 수 있는 곳은 많지만, 세 가지를 한 번에 둘러보고 내 취향에 맞는 것을 고르기는 어렵습니다. GotYA는 취향 테스트 결과와 콘텐츠 반응을 바탕으로 후보를 골라 주고, 지역별 문화행사까지 이어서 탐색할 수 있도록 만들었습니다.

| 구분 | 내용 |
| --- | --- |
| 서비스 유형 | 문화 취향 진단 및 콘텐츠 추천 |
| 사용자 흐름 | 취향 테스트 → 결과 확인 → 추천 콘텐츠 탐색 → 찜·반응 |
| 구성 | Vue SPA · Django REST API · SQLite |

---

## 기술 스택

| 영역 | 기술 |
| --- | --- |
| Frontend | Vue 3.5, Vite 6, Vue Router, Pinia, Axios |
| Backend | Django 5.2.4, Django REST Framework 3.16 |
| 데이터베이스 | SQLite |
| 외부 연동 | OpenAI 호환 추천 API, Kakao Map SDK, TMDB, 알라딘 및 문화행사 API |

---

## 핵심 기능

- **취향 테스트** · 13개 질문의 응답을 집계해 여섯 가지 문화 취향 유형 중 하나를 계산합니다.
- **콘텐츠 추천** · 영화·도서·문화생활 후보를 고른 뒤 AI를 활용해 순서를 보정합니다.
- **콘텐츠 라운지와 전국 문화지도** · 분야별 목록을 둘러보고 공연·전시·축제를 지역별로 확인합니다.
- **반응과 커뮤니티** · 콘텐츠를 찜하거나 좋아요·싫어요를 표시하고, 게시글과 댓글로 경험을 공유합니다.

### 이용 흐름

1. 홈에서 취향 테스트를 시작합니다. 로그인 없이 시험할 수 있고, 로그인한 사용자의 결과는 계정에 저장됩니다.
2. 13개 질문에 답하면 유형 점수와 취향 축을 보여줍니다. 가장 높은 유형 점수가 같을 때는 대표 문항 점수와 고정된 유형 순서로 결과를 정합니다.
3. 추천 결과에서 영화·도서·문화생활을 둘러봅니다. 찜과 좋아요·싫어요를 남겨 내 콘텐츠 목록과 이후 추천에 활용합니다.
4. 전국 문화지도에서 지역별 공연·전시·축제를 살펴보고, 커뮤니티에서 콘텐츠 경험을 공유합니다.

| 화면 | 확인할 내용 |
| --- | --- |
| [취향 테스트](frontend/src/views/TasteTestQuestionView.vue) | 문항과 선택지를 표시하고 응답을 제출하는 흐름 |
| [추천 결과](frontend/src/views/RecommendationView.vue) | 분야별 추천 목록과 추천 이유 표시 |
| [문화지도](frontend/src/views/CultureMapView.vue) | 지역별 문화행사 탐색 |
| [마이페이지](frontend/src/views/MyPageView.vue) | 프로필, 취향 결과와 콘텐츠 반응 조회 |

### 주요 API

| 요청 | 동작 |
| --- | --- |
| `GET /api/tastes/test/config/` | 문항·선택지·유형 정보 조회 |
| `POST /api/tastes/test/results/` | 응답 채점과 취향 유형 산출 |
| `GET /api/tastes/recommendations/preview/` | DB에서 고른 추천 후보 미리보기 |
| `POST /api/tastes/recommendations/generate/` | AI 추천 요청과 응답 검증 |
| `GET /api/tastes/bookmarks/` | 로그인한 사용자의 찜 목록 조회 |

---

## 담당 역할

**정유림 · 백엔드 · 데이터 모델링**

추천에 쓰이는 영화·도서·문화생활 데이터 구조를 설계했습니다. AI 추천 결과는 DB에서 고른 후보와 대조해 중복 ID와 후보에 없는 ID를 제외하도록 처리했습니다.

| 구분 | 내용 |
| --- | --- |
| 문제 | AI가 반환한 ID가 실제 후보와 다르면 화면에서 열 수 없는 항목이 추천 목록에 섞일 수 있었습니다. |
| 처리 | 콘텐츠 유형별 DB 후보를 기준으로 응답을 검증하고, 이미 포함된 ID는 건너뜁니다. |
| 확인할 코드 | [추천 서비스](backend/tastes/services/recommendation_service.py) · [DB 후보 선택](backend/tastes/services/candidate_selector.py) |

### 대표 구현 · AI 추천을 실제 콘텐츠와 검증

1. [후보 선택기](backend/tastes/services/candidate_selector.py)가 취향에 맞는 영화·도서·문화행사 후보를 분야별로 고릅니다. 싫어요를 남긴 콘텐츠는 제외하고, 문화행사 후보에는 종료일 조건을 적용합니다.
2. [추천 서비스](backend/tastes/services/recommendation_service.py)가 후보를 AI에 전달합니다. 응답을 받은 뒤 분야별 `content_item_id` 목록과 대조해 후보 밖의 ID와 중복을 걸러냅니다.
3. 사용할 수 있는 AI 응답이 부족하면 DB 후보 순서대로 남은 자리를 채웁니다. AI 호출이 실패해도 DB 기반 추천을 제공하므로 목록을 계속 볼 수 있습니다.
4. [추천 테스트](backend/tastes/tests.py)는 존재하지 않는 ID가 DB 후보로 교체되는 경우, DB 미리보기에서 AI를 호출하지 않는 경우, 후보 ID가 실제 콘텐츠로 변환되는 경우를 확인합니다.

### 데이터 모델

[모델 정의](backend/tastes/models.py)의 `ContentItem`이 콘텐츠에 공통 ID를 부여합니다. `ContentKeyword`는 콘텐츠와 키워드를 연결하고, `TasteResult`와 `Bookmark`는 사용자별 취향 결과와 찜을 저장합니다. 추천 응답 검증에는 영화·도서의 외부 서비스 ID 대신 공통 콘텐츠 ID를 사용합니다.

---

## 시스템 흐름

```mermaid
flowchart LR
  A["취향 테스트"] --> B["DB에서 추천 후보 추출"]
  B --> C["AI 순위 보정"]
  C --> D["후보 ID 대조 및 중복 제거"]
  D --> E["추천 결과"]
```

### 폴더 구조

```
backend/       Django API와 추천 로직
frontend/      취향 테스트·콘텐츠 탐색 UI
api_extract/   콘텐츠 수집·정제 스크립트
```

---

## 실행 방법

Python 3.12와 Node.js 24 기준입니다. 저장소 루트의 [.env.example](.env.example)과 프런트엔드의 [.env.example](frontend/.env.example)을 참고해 각 위치에 `.env`를 준비합니다.

**백엔드** `backend/`로 이동하기 전에 저장소 루트에서 Python 가상 환경을 만들고 활성화합니다.

```bash
python -m venv .venv
# 활성화한 가상 환경에서 실행
python -m pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py runserver
```

**프런트엔드** 별도 터미널에서 저장소 루트를 기준으로 실행합니다.

```bash
cd frontend
npm ci
npm run dev
```

기본 주소는 프런트엔드 `http://localhost:5173`, 백엔드 `http://localhost:8000`입니다. 영화·도서·문화 콘텐츠는 [수집 스크립트 안내](api_extract/README.md)에 따라 준비합니다. AI 추천에는 `GMS_API_URL`과 `GMS_API_KEY`, 지도에는 `VITE_KAKAO_MAP_JS_KEY`를 설정합니다.

### 로컬에서 확인할 순서

- 마이그레이션 후 저장소 루트에서 `python backend/manage.py sync_taste_config`를 실행해 기본 테스트 설정을 확인합니다. 메인 화면에서 취향 테스트를 끝까지 진행해 결과 유형이 표시되는지 살펴봅니다.
- 콘텐츠를 수집한 환경에서는 DB 미리보기부터 확인한 뒤 AI 제공자 설정을 넣고 추천을 생성합니다.
- 추천 검증만 확인하려면 `backend/`에서 `python manage.py test tastes.tests.RecommendationApiTests`를 실행합니다. 테스트가 AI 응답을 모의하므로 해당 코드를 이해하는 데 운영 키가 필요하지 않습니다.
