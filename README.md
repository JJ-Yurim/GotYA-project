<div align="center">

<img src="frontend/src/assets/images/logo.png" alt="GotYA" width="180" />

# GotYA — 문화 취향 큐레이션 서비스

**“오늘 뭐 하지?”** — 13문항의 취향 테스트로 나의 문화 취향 유형을 찾고,<br/>
영화 · 도서 · 문화생활 콘텐츠를 AI가 큐레이션해 주는 웹 서비스

![Vue](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vuedotjs&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6.0-646CFF?logo=vite&logoColor=white)
![Pinia](https://img.shields.io/badge/Pinia-3.0-FFD859?logo=pinia&logoColor=black)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.16-A30000?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Local%20Development-orange)

</div>

---

## 왜 만들었나

주말이나 퇴근 후에 “오늘 뭐 하지?”를 검색하다 보면 정작 취향에 맞지 않는 콘텐츠만 잔뜩 보게 됩니다.
영화·도서·전시/공연 정보는 서로 다른 서비스에 흩어져 있고, 추천 로직은 대부분 **“인기순”에 머물러 있기 때문**입니다.

GotYA는 이 문제를 **‘취향’이라는 하나의 축**으로 묶어 해결합니다.

1. 13문항의 취향 테스트로 6가지 문화 취향 유형 중 하나를 진단한다.
2. 취향 유형과 좋아요/싫어요 반응 데이터를 근거로 AI가 콘텐츠 순위를 보정한다.
3. 영화·도서·문화생활을 한곳에서 탐색하고, 전국 문화지도에서 내 지역의 공연·전시·축제를 확인한다.

> 뽑기 기계(Gotcha)에서 캡슐이 나오듯 취향에 맞는 콘텐츠를 하나씩 건져 올린다는 뜻에서 **GotYA**라는 이름을 붙였습니다.

| 구분 | 내용 |
| --- | --- |
| 서비스 유형 | 문화 취향 진단 + 콘텐츠 추천 웹 서비스 |
| 아키텍처 | Vue 3 SPA + Django REST Framework API 서버 |
| 핵심 기능 | 취향 테스트, AI 추천, 콘텐츠 라운지, 전국 문화지도, 커뮤니티, 마이페이지 |
| 배포 | 미배포 (로컬 실행) |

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

[개인 포트폴리오](https://jj-yurim.github.io/Portfolio/#projects)

## 기술 스택

### Frontend

| 구분 | 기술 | 버전 |
| --- | --- | --- |
| 프레임워크 | Vue | 3.5 |
| 빌드 도구 | Vite | 6.0 |
| 라우팅 | Vue Router | 4.5 |
| 상태 관리 | Pinia | 3.0 |
| HTTP 클라이언트 | Axios | 1.7 |
| 스타일 | CSS (전처리기 없음) | — |
| 지도 | Kakao Map JavaScript SDK | — |
| 테스트 | Node.js 내장 test runner (`node --test`) | — |

### Backend

| 구분 | 기술 | 버전 |
| --- | --- | --- |
| 프레임워크 | Django | 5.2.4 |
| API | Django REST Framework | 3.16 |
| 인증 | DRF Token Authentication (`rest_framework.authtoken`) | — |
| CORS | django-cors-headers | 4.7 |
| 외부 HTTP 호출 | httpx | 0.28 |
| 환경변수 | python-dotenv | 1.2 |
| 데이터베이스 | SQLite | — |

Django 앱은 도메인 단위로 나뉩니다 — `accounts`, `movies`, `books`, `cultures`, `tastes`, `community`.

### 생성형 AI · 외부 API

| 구분 | 사용처 | 연동 위치 |
| --- | --- | --- |
| GMS (OpenAI Chat Completions 호환 LLM 게이트웨이, 기본 모델 `gpt-5-nano`) | 추천 순위 보정 | `tastes/services/gms_client.py` (httpx 직접 호출) |
| TMDB | 영화 데이터 수집 | `movies/management/commands/sync_movies.py` |
| 알라딘 API | 도서 데이터 수집 | `books/management/commands/sync_books.py` |
| 문화행사 · 관광공사 API | 문화생활 데이터 수집 | `cultures/management/commands/sync_cultures.py` |
| Kakao Map SDK | 전국 문화지도 | `frontend/src/utils/loadKakaoMap.js` |

---

## A. 문서 범위

이 공개본은 SSAFY GitLab 기준 코드에서 운영 설정과 원본 데이터 파일을 정리해 구성했습니다. 이후 별도 작업본에서 수정한 취향 테스트 영상과 손잡이 연출, 패키지 업데이트는 이 버전에 반영되어 있지 않습니다.

이 문서는 **프론트엔드 최종 통합 관점**에서 작성되었습니다.
백엔드 API와 데이터 수집 파이프라인은 서비스 동작을 이해하는 데 필요한 범위까지만 다룹니다.

---

## B. 목표 서비스 및 구현 정도

### 목표 사용자 흐름

1. 13문항의 취향 테스트를 진행한다.
2. 6가지 문화 취향 유형 중 하나를 결과로 받는다.
3. 취향 결과와 반응 데이터를 바탕으로 영화·도서·문화생활을 추천받는다.
4. 콘텐츠 라운지에서 영화/도서/문화생활을 탐색한다.
5. 문화지도에서 지역별 공연·전시·축제를 확인한다.
6. 커뮤니티에서 추천·후기·질문·자유글을 작성한다.
7. 마이페이지에서 찜 목록과 싫어요 목록을 관리한다.

### 구현 상태

| 영역 | 상태 |
| --- | --- |
| Vue 3 프론트엔드 앱 | 완료 |
| 라우팅 및 인증 가드 | 완료 |
| 회원가입 / 로그인 / 로그아웃 | 완료 |
| 마이페이지 / 프로필 수정 | 완료 |
| 취향 테스트 시작 → 질문 → 결과 흐름 | 완료 |
| AI 추천 페이지 | 완료 |
| 영화 / 도서 / 문화생활 라운지 | 완료 |
| 무한 스크롤 · 상단 이동 버튼 | 완료 |
| 콘텐츠 상세 모달 | 완료 |
| 좋아요 / 싫어요 / 찜 연동 | 완료 |
| 커뮤니티 CRUD 및 댓글 | 완료 |
| 전국 문화지도 | 완료 |
| 전체 UI 리디자인 | 완료 |
| 반응형 보정 | 완료 (실기기 추가 확인 권장) |
| 배포 | 미진행 |

---

## C. 데이터베이스 모델링 ERD

```mermaid
erDiagram
  User ||--o{ TasteResult : has
  User ||--o{ UserKeyword : has
  User ||--o{ Bookmark : has
  User ||--o{ ContentFeedback : has
  User ||--o{ Post : writes
  User ||--o{ Comment : writes

  TasteResult }o--o{ Keyword : result_keywords
  UserKeyword }o--|| Keyword : keyword

  ContentItem ||--o| MovieDetail : movie
  ContentItem ||--o| BookDetail : book
  ContentItem ||--o| CultureEvent : culture
  ContentItem ||--o{ ContentKeyword : has
  ContentKeyword }o--|| Keyword : keyword
  ContentItem ||--o{ Bookmark : bookmarked
  ContentItem ||--o{ ContentFeedback : feedback

  MovieDetail ||--o{ MovieGenre : has
  MovieGenre }o--|| GenreName : genre

  BookDetail ||--o{ BookCategoryMap : has
  BookCategoryMap }o--|| BookCategory : category

  Place ||--o{ CultureEvent : hosts

  Post ||--o{ Comment : has
```

### 모델링 특징

- `User`는 `login_id` 기반 커스텀 유저 모델이다.
- 영화·도서·문화생활은 공통 부모 성격의 `ContentItem`으로 묶고,
  상세 정보는 `MovieDetail`, `BookDetail`, `CultureEvent`로 분리했다.
- 추천·찜·좋아요·싫어요는 **콘텐츠 종류와 무관하게 `ContentItem` 기준**으로 동작한다.
  덕분에 세 종류의 콘텐츠에 같은 상호작용 로직을 재사용할 수 있다.
- `Keyword`, `ContentKeyword`, `UserKeyword`로 콘텐츠 키워드와 사용자 취향 키워드를 연결한다.
- 취향 테스트 설정은 `TasteTypeDefinition`, `TasteQuestion`, `TasteScoreRule`, `TasteTestConfig`로 관리한다.
- 커뮤니티는 `Post`, `Comment` 중심이며 작성자 권한에 따라 수정·삭제가 제한된다.

---

## D. 추천 알고리즘

### 전체 흐름

```text
취향 테스트 응답
  → 질문별 점수 규칙 적용
  → 6개 취향 유형 점수 계산
  → 대표 취향 유형 결정
  → 사용자 키워드 생성
  → DB 후보 콘텐츠 추출
  → GMS(OpenAI 호환 LLM) 기반 순위 보정
  → 영화·도서·문화생활 추천 결과 표시
  → 좋아요/싫어요/찜 피드백 반영
```

### 1. 취향 테스트 계산

- `TasteTestQuestionView.vue`가 질문을 순서대로 표시한다.
- 선택지는 A/B 구조이며, API는 `"A"`/`"B"` 문자열과 boolean(`true`=A, `false`=B)을 모두 허용한다.
- 응답은 Pinia `tasteTest` store와 `sessionStorage`에 임시 저장되어 새로고침에도 유지된다.
- 제출 시 `POST /api/tastes/test/results/`로 전체 답변을 전송한다.
- 백엔드는 `TasteScoreRule`을 기준으로 유형별 점수를 누적한다.
- 최고 점수 유형을 대표 유형으로 선택하고, 동점이면 정책상 우선순위와 대표 문항 기준을 적용한다.
- 결과에는 대표 유형, 키워드, 설명, 축별 점수, 추천 가이드가 포함된다.

### 2. 추천 후보 선정

추천 후보는 **서비스 DB에 존재하는 콘텐츠만** 사용합니다.

| 콘텐츠 | 활용 지표 |
| --- | --- |
| 영화 | TMDB 장르 · 인기도 · 평점 · 개봉일 |
| 도서 | 알라딘 카테고리 · 판매지수 · 리뷰점수 · 출간일 |
| 문화생활 | 문화행사 대분류 · 소분류 · 지역 · 기간 |

성인 콘텐츠, 중복 콘텐츠, 사용자가 싫어요 처리한 콘텐츠는 후보에서 제외합니다.

### 3. AI 추천 보정

```
①  GET  /api/tastes/recommendations/preview/    → DB 기반 추천 즉시 표시
②  POST /api/tastes/recommendations/generate/   → GMS(LLM) 순위 보정 후 갱신
```

- AI 호출이 실패해도 **①의 DB 추천 결과가 유지**되어 화면 흐름이 끊기지 않는다.
- AI는 **DB 후보 ID 범위 안에서만** 순위를 조정하므로, 실제 DB에 없는 콘텐츠가 화면에 나타나지 않는다.

---

## E. 핵심 기능

### 1. 인증과 공통 API

**관련 파일** `api/index.js` · `stores/auth.js` · `router/index.js` · `components/AppHeader.vue`

- Axios 인스턴스의 `baseURL`을 `/api`로 통일했다.
- 로그인 토큰은 `localStorage`에 저장하고, 요청 인터셉터가 `Authorization: Token ...` 헤더를 자동으로 붙인다.
- 401 응답 시 토큰을 제거하고 전역 `auth:unauthorized` 이벤트로 인증 상태를 초기화한다.
- 라우터에서 `requiresAuth`, `guestOnly` meta로 마이페이지·글쓰기·프로필 수정 접근을 제어한다.

**배운 점** — 인증 상태를 토큰 유무만으로 판단하면 안 되고 현재 사용자 정보와 함께 관리해야 안정적이다.
API 에러 처리는 각 화면에 흩어두기보다 store에서 공통 메시지로 정리하는 편이 유지보수에 좋다.

**어려웠던 점** — 로그아웃·토큰 만료·새로고침 상황에서 화면과 store 상태가 엇갈렸다.
`initializeAuth()`와 응답 인터셉터로 정리했다.

### 2. 메인 화면

**관련 파일** `views/HomeView.vue` · `assets/images/home-hero/*`

- 메인 배너를 가챠 감성의 파스텔 배경과 3D 머신 이미지로 리디자인했다.
- 로고를 교체하고 크기를 키웠으며, A2Z 폰트 기반의 큰 타이포그래피를 구성했다.
- 추천 콘텐츠 카드, 오늘의 PICK, 상세 모달, 좋아요/싫어요/찜 흐름과 연결했다.
- 확대/축소 시 배경이 따로 움직이지 않도록 데스크톱 구간의 배경 기준 크기를 조정했다.

**배운 점** — 큰 배너는 `100vw`, `cover`, `vw` 기반 폰트가 섞이면 브라우저 확대/축소에서 쉽게 흔들린다.
장식 이미지는 `max-width`, `background-size`, 미디어쿼리 기준을 분리해야 안정적이다.

### 3. 취향 테스트 시작 화면

**관련 파일** `views/TasteTestStartView.vue` · `assets/taste-test.css`

- 로그인 사용자에게 이전 결과가 있으면 “이전에 뽑은 나의 문화 취향” 카드를 먼저 보여준다.
- “다시 테스트하기”는 1번 질문으로 바로 가지 않고 시작 메인 화면으로 돌아가도록 수정했다.
- Start 버튼이 화면 높이에 따라 움직이지 않도록 데스크톱 기준 위치를 고정했다.

**배운 점** — “다시 테스트하기”는 데이터 초기화만으로 충분하지 않고 사용자가 기대하는 **라우팅 시작점**도 중요하다.
결과가 있는 시작 화면과 신규 시작 화면은 같은 route를 쓰더라도 UI 상태가 다르므로 query와 store 상태를 함께 고려해야 한다.

### 4. 취향 테스트 질문 화면

**관련 파일** `views/TasteTestQuestionView.vue` · `assets/images/taste-question-emojis/*` · `assets/images/taste-progress-capsules/*`

- 진행·선택·제출 로직은 유지하고 UI만 가챠 감성으로 리디자인했다.
- 답변 선택지를 A/B 텍스트 버튼에서 **이모지 이미지 + 답변 문장** 카드형 UI로 변경하고, A/B 라벨은 최종적으로 제거했다.
- 1-A부터 13-B까지 질문별 이모지 이미지를 매핑했다.
- 상단 진행 UI는 집게를 제거하고 **닫힌 캡슐 / 열린 캡슐** 이미지로 변경했다. 현재 질문은 열린 캡슐로 표시된다.
- 질문/답변 줄바꿈은 JSON의 줄바꿈과 UI 렌더링 방식을 맞춰 가독성을 개선했다.

**배운 점** — 데이터 원문에서 줄바꿈을 관리하려면 UI가 `\n`을 실제 줄로 렌더링해야 한다.
자동 줄바꿈은 문장마다 예측하기 어려워, 기획 의도가 있는 문장은 **데이터 기반 줄바꿈**이 더 명확했다.

**어려웠던 점** — 질문 길이에 따라 카드 크기가 바뀌어 화면이 들썩였다.
카드 높이와 답변 영역 기준을 고정해 질문 전환 시 레이아웃 변화를 줄였다.

### 5. 추천 결과 화면

**관련 파일** `views/RecommendationView.vue` · `assets/recommendations.css`

- 상단에 “오늘의 도파민, AI가 한 번 더 뽑아드려요.” 배너를 구성했다.
- 결과 카드에 취향 이름, 설명, 키워드, 취향 구성도를 표시한다.
- 취향 구성도는 퍼센트 대신 **10점 만점 점수**로 표시하도록 수정했다.
- 하단 설명 카드들을 제거하고 “다시 테스트하기” 버튼 하나로 정리했다.

**배운 점** — 결과 화면은 정보가 많아질수록 추천 화면과 경쟁한다.
핵심 결과와 CTA만 남기면 사용자 흐름이 더 명확해진다.

### 6. 영화 / 도서 / 문화생활 라운지

**관련 파일** `views/ContentListView.vue` · `stores/contents.js` · `assets/contents.css`

- `/movies`, `/books`, `/cultures`가 **하나의 `ContentListView.vue`를 공유**하고, contentType 기준으로 endpoint·필터·정렬·상세 조회를 분기한다.
- 영화/도서는 인기 순위 영역을 제공하고, 문화생활은 문화지도 미리보기와 지역별 행사 흐름을 연결한다.
- 무한 스크롤을 `IntersectionObserver` 기반으로 구현했다.
- 라운지 하단에 상단 이동 버튼을 추가했다. 라운지 페이지에만 노출되며, 누르면 무한 스크롤 시작 지점으로 이동한다.

**배운 점** — 같은 레이아웃을 세 콘텐츠가 공유하려면 store와 view 모두 contentType 기준 분기가 명확해야 한다.
무한 스크롤은 데이터 append, page 상태, loading 상태가 조금만 꼬여도 중복 요청이 발생한다.

### 7. 전국 문화지도

**관련 파일** `components/CultureMap.vue` · `views/CultureMapView.vue` · `utils/loadKakaoMap.js` · `assets/korea-provinces.geo.json`

- Kakao Map SDK를 로드하고 전국 시도 중심 오버레이를 표시한다.
- 지역을 선택하면 해당 지역의 문화행사를 불러온다.
- 공연 · 전시 · 축제/행사 카테고리 필터를 제공하며, 카테고리별 마커는 말풍선 PNG 이미지를 사용한다.
- 시·도 경계는 `korea-provinces.geo.json` 폴리곤을 Kakao Map 위에 올려 표시한다.
- 장소 좌표가 없으면 주소 검색 서비스로 임시 좌표를 얻는다.
- 마커와 우측 목록을 연결해 선택한 행사를 강조한다.

**배운 점** — 외부 지도 SDK는 script 로딩 타이밍과 `kakao.maps.load()` 순서가 중요하다.
좌표가 없는 데이터는 지도에서 바로 쓸 수 없으므로 **주소 검색 fallback**이 필요하다.

### 8. 커뮤니티

**관련 파일** `views/CommunityListView.vue` · `CommunityDetailView.vue` · `CommunityFormView.vue` · `stores/community.js`

- 게시글 목록·상세·작성·수정·삭제와 댓글 CRUD를 구현했다.
- 카테고리는 추천 / 후기 / 질문 / 자유로 구분하고, 제목·본문 검색과 카테고리 필터를 제공한다.
- 작성자 여부에 따라 수정·삭제 버튼을 조건부 표시한다.

**배운 점** — `is_owner` 같은 **서버 계산 값**을 받으면 권한 UI 처리가 훨씬 단순해진다.
목록 조회와 상세 조회의 응답 형태를 분리하면 불필요한 댓글 데이터를 줄일 수 있다.

### 9. 마이페이지

**관련 파일** `views/MyPageView.vue` · `ProfileEditView.vue` · `stores/mypage.js`

- 프로필·닉네임·프로필 이미지 수정을 제공한다.
- 찜 목록과 싫어요 목록을 탭으로 전환하고, 전체/영화/도서/문화생활 필터를 제공한다.
- 목록은 무한 스크롤로 추가 로드한다.

**배운 점** — 찜 목록과 싫어요 목록은 endpoint만 다르고 UI 구조가 같아 하나의 collection store로 묶는 편이 효율적이다.

### 10. 공통 UI · 디자인 시스템

**관련 파일** `assets/gotya-theme.css` 외 화면별 CSS 7종

- 전체 글씨체를 에이투지체로 통일하고, 공통 헤더 로고를 적용했다.
- 민트 · 핑크 · 보라 · 하늘색 계열의 파스텔 가챠 무드를 유지했다.
- 메인, 취향 테스트, 추천 결과, 라운지, 커뮤니티, 마이페이지 배경을 통일감 있게 조정했다.
- `100vw`로 인한 가로 스크롤을 줄이고 `width: 100%`, `max-width`, `clamp()`, `grid`, `auto-fit`을 활용했다.

**배운 점** — 디자인 무드를 유지하며 반응형을 잡는 일은 `max-width`만 넣어서 끝나지 않는다.
배경·장식 이미지·텍스트·버튼의 기준 좌표를 화면 크기별로 나눠야 한다.

---

## F. 생성형 AI 활용

### 서비스 기능에서의 AI

- GMS(OpenAI Chat Completions 호환 LLM 엔드포인트)로 추천 후보의 **순위를 보정**한다.
- AI가 임의 콘텐츠를 생성하지 않도록, 백엔드가 먼저 DB 후보를 만들고 AI는 **후보 ID 안에서만** 선택한다.
- AI 실패 시 DB 기반 추천을 fallback으로 유지한다.

### 개발 과정에서의 AI

인수인계 문서 기반 코드 구조 파악, Vue 컴포넌트·CSS 리팩터링 보조, 취향 테스트 UI 리디자인,
반응형 레이아웃 문제 분석, 문서화, 질문/답변 줄바꿈 정책 정리에 활용했습니다.

**느낀 점** — 생성형 AI는 디자인 방향을 빠르게 실험하고 반복 수정하는 데 큰 도움이 되었다.
다만 이미지 위치·줄바꿈·반응형처럼 **눈으로 확인해야 하는 작업은 사람이 기준을 명확히 잡아줘야** 품질이 올라간다.

---

## G. 실행 방법

### 서비스 URL

현재 배포된 URL은 없습니다. 아래 순서로 로컬에서 실행합니다.

### 사전 요구 사항

| 항목 | 권장 버전 | 개발 환경 |
| --- | --- | --- |
| Python | 3.10 이상 (Django 5.2 요구사항) | 3.12 |
| Node.js | 18 이상 | 24 |
| npm | 9 이상 | 11 |

> 문화지도를 사용하려면 **Kakao Developers JavaScript 키**가,
> AI 추천을 사용하려면 **OpenAI 호환 LLM 엔드포인트와 키(GMS)** 가 필요합니다.
> 두 값이 없어도 나머지 기능은 정상 동작합니다.

### 1. 백엔드 환경변수

저장소 루트에서 예시 파일을 복사합니다.

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

| 변수 | 설명 |
| --- | --- |
| `DJANGO_SECRET_KEY` | 충분히 긴 무작위 문자열. **저장소에 커밋하지 않습니다.** |
| `DJANGO_DEBUG` | 로컬 `true`, 운영 `false` |
| `GMS_API_URL`, `GMS_API_KEY` | GMS 추천 기능 사용 시에만 실제 값 입력 |
| `GMS_MODEL`, `GMS_TIMEOUT_SECONDS`, `GMS_CANDIDATES_PER_TYPE` | 추천 호출 동작 조정 |

> **보안 주의** — 운영 환경에서는 `.env` 파일을 서버에 배포하기보다 배포 플랫폼의 Secret 또는 환경변수 기능을 사용합니다.
> 공개본의 `.env.example`에는 변수 이름과 예시 설정이 들어 있습니다.

### 2. 프론트엔드 환경변수

`frontend/.env`에 Kakao Map 키를 넣습니다.
Vite에서는 변수명이 반드시 `VITE_`로 시작해야 브라우저 코드에서 접근할 수 있습니다.

```
VITE_KAKAO_MAP_JS_KEY=발급받은_키
```

### 3. 백엔드 실행

```bash
# 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

cd backend
python manage.py migrate

# 공개본에 포함된 취향 테스트 설정을 먼저 적재
python manage.py sync_taste_config

python manage.py runserver       # http://127.0.0.1:8000
```

> 영화·도서·문화 원본 데이터는 별도로 준비합니다. [수집 스크립트 안내](api_extract/README.md)에 따라 입력을 준비한 뒤 분야별 적재 명령을 실행합니다.

<details>
<summary>데이터 적재 명령어를 개별 실행하려면</summary>

```bash
python manage.py sync_taste_config   # 취향 유형 · 질문 · 점수 규칙
python manage.py sync_movies         # 영화 데이터
python manage.py sync_books          # 도서 데이터 (알라딘)
python manage.py sync_cultures       # 문화행사 데이터
```

</details>

### 4. 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

Vite 개발 서버가 `/api` 요청을 백엔드로 프록시하므로 **백엔드와 함께 실행**해야 합니다.

빌드:

```bash
npm run build                    # dist/ 생성
npm run preview                  # 빌드 결과 미리보기
```

### 화면 흐름

```text
홈 (/)
 └─ 취향 테스트 시작 (/taste-test)
     └─ 13문항 응답 (/taste-test/questions)
         └─ 유형 결과 + AI 추천 (/taste-test/recommendations)
             ├─ 콘텐츠 라운지 (/movies · /books · /cultures)
             ├─ 전국 문화지도 (/cultures/map)
             ├─ 커뮤니티 (/community)
             └─ 마이페이지 (/mypage)
```

로그인이 필요한 라우트는 `router/index.js`의 네비게이션 가드가 보호하며,
미인증 시 `redirect` 쿼리를 붙여 로그인 페이지로 이동합니다.

### 주요 API 엔드포인트

인증 방식은 **DRF Token Authentication**입니다 (`Authorization: Token <key>`).

| 도메인 | 엔드포인트 | 설명 |
| --- | --- | --- |
| 인증 | `POST /api/accounts/signup/` · `login/` · `logout/`<br/>`GET /api/accounts/me/` | 회원가입 · 로그인 · 로그아웃 · 내 정보 |
| 취향 테스트 | `GET /api/tastes/test/config/`<br/>`POST /api/tastes/test/results/`<br/>`GET /api/tastes/test/results/latest/` | 테스트 설정 조회 · 결과 제출 · 최근 결과 |
| 추천 | `GET /api/tastes/recommendations/preview/`<br/>`POST /api/tastes/recommendations/generate/` | DB 기반 미리보기 · AI 추천 생성 |
| 찜 · 반응 | `GET /api/tastes/bookmarks/` · `bookmarks/status/` · `bookmarks/toggle/`<br/>`POST /api/tastes/feedback/` · `feedback/status/` · `feedback/dislikes/` | 찜하기 · 좋아요/싫어요 |
| 콘텐츠 | `GET /api/movies/` · `/api/books/` · `/api/cultures/`<br/>`GET /api/cultures/regions/summary/` | 목록 · 상세 조회 · 지역별 문화행사 요약 |
| 커뮤니티 | `GET/POST /api/community/posts/`<br/>`GET/PUT/DELETE /api/community/posts/<id>/`<br/>`/api/community/comments/<id>/` | 게시글 · 댓글 CRUD |

관리자 페이지는 `http://127.0.0.1:8000/admin/`에서 확인할 수 있습니다.

<details>
<summary>curl 호출 예시</summary>

```bash
# 1. 로그인 — 토큰 발급
curl -X POST http://127.0.0.1:8000/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"login_id": "gotya", "password": "your-password"}'

# 2. 현재 문항과 선택지 조회
curl http://127.0.0.1:8000/api/tastes/test/config/

# 3. AI 추천 생성
curl -X POST http://127.0.0.1:8000/api/tastes/recommendations/generate/ \
  -H "Authorization: Token <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"per_type": 3}'

# 4. 영화 목록 조회
curl "http://127.0.0.1:8000/api/movies/?page=1"
```

</details>

---

## H. 기타 기록

### 프론트엔드 파일 구조

```text
frontend/src
├─ api/index.js
├─ assets/
│  ├─ gotya-theme.css · auth.css · contents.css · culture-map.css
│  ├─ community.css · mypage.css · recommendations.css · taste-test.css
│  ├─ fonts/ · images/ · map-markers/
├─ components/
│  ├─ AppHeader.vue
│  └─ CultureMap.vue
├─ router/index.js
├─ stores/
│  ├─ auth.js · community.js · contents.js
│  └─ mypage.js · recommendations.js · tasteTest.js
├─ utils/
│  └─ loadKakaoMap.js
└─ views/
   ├─ HomeView.vue · LoginView.vue · SignupView.vue
   ├─ ContentListView.vue · CultureMapView.vue
   ├─ TasteTestStartView.vue · TasteTestQuestionView.vue · RecommendationView.vue
   ├─ CommunityListView.vue · CommunityDetailView.vue · CommunityFormView.vue
   └─ MyPageView.vue · ProfileEditView.vue

```

프론트엔드는 `npm run build`로 빌드를 확인합니다. 백엔드 테스트는 `backend/`에서 `python manage.py test`로 실행합니다.

### 가장 크게 배운 것

1. **데이터 구조와 UI 구조는 같이 설계해야 한다.**
   취향 테스트 질문 줄바꿈처럼 단순한 화면 문제도 결국 JSON 데이터, Vue 렌더링, CSS가 함께 맞아야 해결된다.

2. **공통 컴포넌트는 초반에 어렵지만 후반에 강하다.**
   영화/도서/문화생활 라운지를 하나의 `ContentListView.vue`로 관리한 덕분에
   무한 스크롤, 상세 모달, 상단 이동 버튼을 한 번에 공통 적용할 수 있었다.

3. **반응형은 “줄어드는 것”만이 아니라 “덜 흔들리는 것”도 중요하다.**
   사용자는 화면 크기보다 시각적 안정성을 먼저 느낀다.
   배경·버튼·카드가 각자 다른 기준으로 움직이면 완성도가 낮아 보인다.

4. **AI 추천은 fallback 설계가 중요하다.**
   AI 응답을 기다리며 화면이 멈추는 것보다, DB 추천을 먼저 보여주고
   AI 보정이 오면 갱신하는 방식이 UX에 더 안정적이었다.

### 트러블슈팅

#### 지도 · 문화 데이터

| 문제 | 대응 |
| --- | --- |
| Kakao Map SDK 초기화 오류 | API 키와 스크립트 로딩 순서(`kakao.maps.load()`) 확인 |
| 지역별 확대 시 지역마다 크기·비율이 달라 보임 | 확대 크기 보정 로직 추가 |
| 울릉도/독도처럼 본토와 떨어진 지역 | 별도 위치 보정 |
| 마커 겹침 | 클러스터 숫자와 선택 가능한 툴팁 UI 구현 |
| 기존 문화 데이터와 관광공사 축제 데이터의 분류 기준 불일치 | 중복 판단 기준과 필수 컬럼 매핑 규칙 정리 |
| 문화생활 목록에 이미 종료된 행사가 계속 노출 | 종료일 기준 데이터 필터링 추가 |

#### UI · 반응형

| 문제 | 대응 |
| --- | --- |
| 가챠 감성 UI를 유지하며 반응형 맞추기 | 데스크톱/모바일 기준을 분리해 각각 고정 |
| 배경·머신·버튼이 확대/축소 시 따로 움직임 | 배경 기준 크기를 `max(100%, 1920px)` 형태로 조정 |
| 취향 테스트 시작 화면 배경이 화면 높이를 못 덮어 아래가 흰색 | 배경 높이 기준 수정 |
| 질문/답변 줄바꿈 정렬 | 데이터(JSON) 기반 줄바꿈으로 전환 |
| 진행 캡슐 크기·위치 불균일 | 이미지 크기와 여백을 강제로 통일 |

#### 환경변수 · 보안

| 문제 | 대응 |
| --- | --- |
| `.env.local`, `.env.example`, `.env` 파일명이 혼재 | `frontend/.env` 기준으로 문서 통일 |
| Kakao API 키를 Git에 올릴 수 없음 | 실제 키 공유 없이 `VITE_KAKAO_MAP_JS_KEY` 사용 방식을 문서화 |
| `.env.example` 삭제 시 신규 인원이 변수명을 모름 | README에 변수명과 용도를 명시 |
| Vite 환경변수 접근 불가 | 변수명을 반드시 `VITE_` 접두사로 통일 |

#### 개발 환경 · 툴링

| 문제 | 대응 |
| --- | --- |
| PowerShell 실행 정책으로 `npm run build` 실행 실패 | `npm.cmd run build`로 실행 |
| 터미널에서 한글이 깨져 보임 (README, `CultureMap.vue`) | 빌드는 정상 통과 — 파일 문제가 아니라 터미널 출력 인코딩 문제로 판단 |
| SVG → PNG 변환 시 Chrome headless가 실행되나 파일 미생성 | 변환 파이프라인 재확인 필요 |

**정리하며 느낀 것** — 프론트엔드 문제처럼 보여도 실제 원인은 백엔드 API 필터링, 데이터 상태,
라우팅 상태, `.env` 위치, Vite 로딩 방식이 함께 얽혀 있어 하나씩 좁혀 가며 확인해야 했다.
기능 구현 자체보다 **팀원이 같은 환경에서 오류 없이 실행하도록 규칙을 통일하고 문서화하는 과정**이 중요했다.

### 아쉬운 점과 개선 방향

- 모바일 실기기에서 전체 화면을 더 확인하면 좋다.
- 이미지 기반 UI가 많아 asset 용량 최적화가 필요하다.
- 커뮤니티와 콘텐츠 상세의 접근성 라벨을 보강할 수 있다.
- 추천 결과 카드와 라운지 카드에 skeleton loading을 추가하면 체감 품질이 좋아진다.
- 마이페이지 store의 `bookmarks` 변수명을 `items`처럼 일반적인 이름으로 정리하면 좋다.
- `openai`, `dj-rest-auth`, `django-allauth`, `PyJWT`가 `requirements.txt`에 있으나 실제로는 사용하지 않는다(LLM 호출은 `httpx`, 인증은 DRF Token). 미사용 의존성을 정리하면 좋다.
- 프로젝트 초기 이름(`today-what-frontend`, `todayWhatAuthToken`)이 남아 있어 `gotya` 기준으로 통일하면 좋다.
- 배포를 진행하고 운영 환경 설정(`DEBUG=false`, 도메인, HTTPS)을 검증하면 좋다.

### 프로젝트 소감

기능 구현뿐 아니라 UI의 완성도가 사용자 경험에 큰 영향을 준다는 것을 느꼈습니다.
특히 반응형 레이아웃과 이미지 배치처럼 작은 디테일을 맞추는 과정이 생각보다 중요했습니다.
백엔드 데이터와 프론트 화면이 자연스럽게 연결될 때 서비스가 훨씬 살아나는 느낌이었고,
팀 프로젝트를 통해 기획·디자인·구현을 함께 맞춰가는 협업의 어려움과 재미를 배웠습니다.
