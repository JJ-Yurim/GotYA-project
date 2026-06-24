# 데이터 갱신 구조

외부 API는 프론트엔드에서 직접 호출하지 않는다.

1. 각 수집 스크립트가 외부 API 응답을 `raw/`에 보관한다.
2. 제목, 이미지, 설명 등 서비스에 필요한 필수 정보가 없는 항목을 제외한다.
3. 검증된 JSON을 `output/` 또는 `output_kr/`에 저장한다.
4. Django 관리 명령이 JSON을 읽어 DB를 생성 또는 갱신한다.

장르와 카테고리 사이에서 겹치는 콘텐츠는 제거하지 않는다. 동기화할 때 영화는
`tmdb_id + source_genre`, 도서는 `item_id + source_category`를 출처 식별값으로 사용한다.

문화 원본 파일은 `raw/` 바로 아래에 영문 `snake_case` 이름으로 저장한다.

## 문화 데이터 정제

문화 데이터 정제는 DB를 변경하지 않고 `raw/`를 읽어 `output/`에 결과를 쓴다.

```bash
python api_extract/culture_data/clean_culture_data.py
```

특정 날짜를 기준으로 종료 행사를 판정하려면 다음처럼 실행한다.

```bash
python api_extract/culture_data/clean_culture_data.py --reference-date 20260623
```

정제 과정에서는 HTML 엔티티를 일반 문자로 변환하고, `정보 없음`을 `null`로
통일하며, 필수 필드·URL·날짜를 검증한다. 종료된 행사는 제외하고 좌표가 없는
행사는 유지하되 `isMapAvailable`을 `false`로 저장한다. 실행 결과는
`output/cleaning_summary.json`에서 확인할 수 있다.

## 도서 데이터 정제

도서 정제는 DB를 변경하지 않고 `book_data/raw/`를 읽어 `output_kr/`에 고유
도서, 카테고리, 도서-카테고리 관계와 요약 JSON을 생성한다.

```bash
python api_extract/book_data/clean_book_data.py
```

도서는 `itemId`로 병합하며, 필수값이 비어 있는 행은 제외한다. 선택값이 비어
있으면 `null`로 저장하고 Ebook은 별도 테이블 대신 `has_ebook`으로 표시한다.
카테고리는 각 도서의 `categoryName`에서 `국내도서` 다음 값을 사용하고,
`category_book_counts.json`의 같은 이름에서 ID를 가져온다. 기준에 없는 이름은
도서와 함께 제외한다. `만화/라이트노벨`은 예외적으로 `만화`의 카테고리 ID를
사용하며 이름은 `만화/라이트노벨`로 유지한다.
