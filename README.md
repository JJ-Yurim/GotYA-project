# 오늘뭐함?

도서·영화·문화생활 취향 추천 프로젝트입니다.

## 개발 실행

```bash
pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py runserver
```

```bash
cd frontend
npm install
npm run dev
```

외부 API 데이터는 프론트엔드에서 직접 호출하지 않습니다. `api_extract`에서
주기적으로 JSON을 생성하고, Django 관리 명령을 통해 DB에 반영합니다.
