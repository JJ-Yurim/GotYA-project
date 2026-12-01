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

---

## 담당 역할

**정유림 · 백엔드 · 데이터 모델링**

추천에 쓰이는 영화·도서·문화생활 데이터 구조를 설계했습니다. AI 추천 결과는 DB에서 고른 후보와 대조해 중복 ID와 후보에 없는 ID를 제외하도록 처리했습니다.

| 구분 | 내용 |
| --- | --- |
| 문제 | AI가 반환한 ID가 실제 후보와 다르면 화면에서 열 수 없는 항목이 추천 목록에 섞일 수 있었습니다. |
| 처리 | 콘텐츠 유형별 DB 후보를 기준으로 응답을 검증하고, 이미 포함된 ID는 건너뜁니다. |
| 확인할 코드 | [추천 서비스](backend/tastes/services/recommendation_service.py) · [추천 응답 매핑](backend/tastes/services/recommendation_mapping.py) |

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
