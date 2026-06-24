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

정제된 영화·도서·문화 데이터를 한 번에 DB에 반영하려면 다음 명령을 사용합니다.

```bash
python sync_all_contents.py
```

동기화는 기존 데이터를 삭제하지 않습니다. 같은 외부 ID의 콘텐츠는 최신 정제
값으로 갱신하고 새로운 콘텐츠 및 중계 관계만 누적 추가합니다.
