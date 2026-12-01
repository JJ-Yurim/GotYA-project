# GotYA

## 프로젝트 소개

취향 테스트 결과를 바탕으로 영화, 도서, 문화생활 콘텐츠를 추천하는 서비스입니다.

## 담당 역할

정유림 · 백엔드 및 데이터 모델링

- 추천에 사용하는 콘텐츠 데이터 구조를 설계했습니다.
- AI가 추천한 콘텐츠 ID를 데이터베이스의 후보와 대조해 중복된 항목과 후보에 없는 항목을 제외했습니다.

[포트폴리오에서 프로젝트 보기](https://jj-yurim.github.io/Portfolio/#projects)

## 코드 구성과 로컬 실행

- [backend](backend)는 Django API, [frontend](frontend)는 Vue 앱, [api_extract](api_extract)는 콘텐츠 수집 스크립트입니다.
- Python 가상 환경에서 루트의 requirements.txt를 설치하고 backend에서 python manage.py migrate, python manage.py runserver를 실행합니다. frontend에서는 npm ci, npm run dev를 실행합니다.
- 프로젝트 루트와 frontend의 .env.example을 참고하여 로컬 .env를 작성합니다. 지도와 AI 추천에는 개별 서비스 값이 필요하며, 영화·도서·문화 콘텐츠 데이터는 직접 준비해야 합니다.
