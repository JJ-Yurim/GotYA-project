# TourAPI 문화 데이터 보강 인수인계서

이 문서는 `13-pjt` 프로젝트에서 2026년 6월 24일 수행한 한국관광공사
TourAPI 행사/공연/축제 데이터 수집 결과 검토, 정제, 중복 판단, 상세 보강 및 기존
문화 정제 파일 추가 작업을 정리한다.

전국 문화지도 UI와 API는
`@유림/0624_전국문화지도_구현_인수인계서.md`를 별도로 참고한다.

## 1. 작업 목적과 최종 방향

기존 문화 API 정제 데이터는 기준 데이터로 유지한다.

```text
기존 문화 API 데이터 = 기준 데이터
TourAPI 데이터         = 기존 중복 보완 + 신규 행사 추가 자료
```

TourAPI의 `contentid`와 기존 문화 API의 `seq`는 서로 다른 ID다.

```text
seq != contentid
```

신규 Tour 데이터의 seq는 다음 규칙을 사용한다.

```text
TOUR_{contentid}
```

기존 데이터의 seq를 Tour contentid로 덮어쓰면 안 된다.

## 2. 원본 데이터 상태

TourAPI 수집 파일:

```text
api_extract/culture_data/tour_api/raw/tour_festivals_list_raw.json
api_extract/culture_data/tour_api/raw/tour_festivals_raw_summary.json
```

수집 조건:

```text
기간         2026-01-01 ~ 2026-12-31
API          searchFestival2
contentType  15 (행사/공연/축제 통합 타입)
목록 건수    459건
```

`contentTypeId=15`는 축제만 의미하지 않는다. 공연, 전시회, 박람회, 스포츠경기,
기타행사가 함께 들어 있다.

## 3. 기존 문화 데이터의 필수 컬럼

`api_extract/culture_data/clean_culture_data.py`의 필수 컬럼:

```text
seq
name
cultureMainCategory
cultureSubCategory
startDate
endDate
thumbnail
url
```

하나라도 없으면 기존 정제 정책상 최종 추가 대상에서 제외한다.

선택 컬럼:

```text
realmCode
realmName
place
area
sigungu
address
longitude
latitude
gpsX
gpsY
phone
price
isMapAvailable
```

## 4. TourAPI 공식 장르 분류 확인

한국관광공사 활용매뉴얼의 `lclsSystmCode2` API를 실제 조회해 공식 분류명을
확인했다.

```text
EV01 축제
├─ EV010100 문화관광축제
├─ EV010200 문화예술축제
├─ EV010300 지역특산물축제
├─ EV010400 전통역사축제
├─ EV010500 생태자연축제
└─ EV010600 기타축제

EV02 공연
├─ EV020100 전통공연
├─ EV020200 연극
├─ EV020300 뮤지컬
├─ EV020400 오페라
├─ EV020500 무용
├─ EV020600 클래식음악회
├─ EV020700 대중콘서트
├─ EV020800 영화
├─ EV020900 기타공연
└─ EV021000 넌버벌

EV03 행사
├─ EV030100 전시회
├─ EV030200 박람회
├─ EV030300 스포츠경기
└─ EV030400 기타행사
```

프로젝트 장르 매핑:

| Tour 코드 | 프로젝트 대분류 | 저장 파일 |
|---|---|---|
| EV01 전체 | 축제·행사 | `festivals_events.json` |
| EV02 전체 | 공연 | `performances.json` |
| EV030100, EV030200 | 전시 | `exhibitions.json` |
| EV030300 | 스포츠·기타 | `sports_other.json` |
| EV030400 | 축제·행사 | `festivals_events.json` |

`progresstype=선택안함`은 장르가 아니라 진행상태 필드이며 분류에 사용하지 않는다.
`festivaltype`은 수집 원본 대부분이 비어 있어 분류 기준으로 쓰지 않는다.

## 5. 구현한 스크립트

### `tour_api/tour_api_extract.py`

TourAPI 목록과 선택적 상세 정보를 수집하는 기존 스크립트다.

현재 주요 설정:

```text
FETCH_DETAILS=False
START_DATE=20260101
END_DATE=20261231
```

전체 상세 보강은 이 플래그를 켜서 다시 수집하지 않고 아래 전용 보강 스크립트로
진행했다.

### `tour_api/clean_tour_api_data.py`

459건 목록 원본을 병합용 중간 구조로 정제한다.

출력:

```text
tour_api/output/tour_festivals_cleaned.json
tour_api/output/tour_cleaning_summary.json
```

중요 정책:

- `contentid`는 `tourContentId`로 보존
- 주소, 지역, 좌표, 이미지, 전화번호 정규화
- 원본 객체를 `raw`에 보존
- 공식 분류 코드값 보존
- 공식 코드명 확인 전에는 `projectMainCategory`를 임의 지정하지 않음
- 분류 코드 계층의 접두사 일치 여부 기록

### `tour_api/merge_with_culture_data.py`

기존 `festivals_events.json` 24건을 기준으로 제목, 날짜, 지역, 장소, 좌표를
점수화해 Tour 데이터와 비교한다.

출력:

```text
tour_api/merged/festivals_events_merged.json
tour_api/merged/merge_report.json
tour_api/merged/tour_festivals_new_candidates.json
tour_api/merged/festivals_events_conflicts.json
```

주의: 이 스크립트를 처음 실행했을 때 확실한 중복 2건만 자동 인식했다. 후속 전체
문화 819건 교차 검토에서 중복이 4건으로 확정됐다. 따라서 현재
`merge_report.json`의 `matchedCount=2`, `newCandidateCount=457`은 최종 판단보다
오래된 중간 결과다.

`tour_festivals_new_candidates.json`을 그대로 DB 적재 대상으로 사용하면 안 된다.

### `tour_api/enrich_tour_api_data.py`

확정 중복 4건을 제외한 신규 455건에 상세 API를 호출했다.

호출 API:

```text
detailCommon2  홈페이지, 개요, 공통 이미지
detailIntro2   행사 홈페이지, 행사 장소, 가격, 프로그램 등
detailImage2   기존 이미지가 없는 8건에만 호출
```

특징:

- 8 worker 제한 동시 요청
- 요청 실패 3회 재시도
- 25건마다 raw와 enriched 중간 저장
- 재실행 시 기존 raw 상세 결과 재사용
- 원본 cleaned 파일을 덮어쓰지 않음

출력:

```text
tour_api/raw/tour_festivals_enrichment_raw.json
tour_api/output/tour_festivals_enriched.json
tour_api/output/tour_enrichment_summary.json
```

실행 결과:

```text
입력                    459건
확정 중복 제외            4건
상세 보강 대상          455건
API 성공                455건
API 실패                  0건
홈페이지 확보           380건
홈페이지 누락            75건
이미지 확보             447건
이미지 누락               8건
장소명 확보             453건
장소명 누락               2건
주소·좌표 보유          455건
```

### `tour_api/append_tour_events.py`

보강된 455건을 기존 문화 스키마로 변환하고 필수값 검증 후 장르별 output 파일에
추가했다.

필수값 누락 항목은 기존 output에는 넣지 않고 다음 파일에 기록한다.

```text
tour_api/merged/tour_rejected_missing_required.json
```

요약:

```text
tour_api/merged/tour_addition_summary.json
```

이 스크립트는 `TOUR_` seq 중복을 확인하므로 같은 output 상태에서 재실행하면
기존 TOUR seq를 다시 추가하지 않는다.

## 6. 기존 데이터와 확정 중복

전체 기존 문화 819건과 Tour 459건을 제목, 날짜, 지역, 좌표로 다시 비교해 다음
4건을 기존 데이터와 동일 행사로 판단했다.

| 기존 행사 | Tour contentid | 처리 상태 |
|---|---:|---|
| 2026 공예주간 | 3113022 | 신규 대상에서 제외 |
| 2026 칠곡 꿀맥 페스티벌 | 3487396 | 신규 대상에서 제외 |
| 제51회 정선아리랑제 | 506895 | 신규 대상에서 제외 |
| 제24회 부여서동연꽃축제 | 574047 | 신규 대상에서 제외 |

중요: 위 4건은 `tour_festivals_enriched.json` 신규 대상에서는 제외됐지만, Tour의
주소·좌표 보완값이 **현재 최종 `culture_data/output/festivals_events.json`에는
아직 반영되지 않았다.**

초기 `festivals_events_merged.json`에는 공예주간과 칠곡 2건만 보완돼 있고,
정선아리랑제와 부여서동연꽃축제는 반영되지 않았다.

DB 동기화 전에 다음 중 하나를 결정해야 한다.

```text
1. 기존 4건의 빈 주소·좌표만 Tour 값으로 보완한 새 최종 파일 생성
2. 기존 4건은 그대로 두고 프론트 장소 검색 임시 좌표만 사용
```

추천은 1번이다. 제목, 날짜, 지역이 일치하는 확정 중복이므로 기존 값을 유지하면서
빈 주소·좌표만 채우는 것이 안전하다.

## 7. 별도 행사로 유지한 유사 항목

### 걷자잉

```text
Tour: 2026 금남로 차 없는 거리 걷자잉
기존: 속임수에 걸린 꾀보토끼 - 걷자잉 연계프로그램
```

같은 사업과 관련됐지만 본행사와 개별 아동공연이다. 시작일, 장소, 연락처, 가격이
다르므로 병합하지 않는다.

### 쏙쏙들이페스티벌

```text
Tour: 2026 국립극장 쏙쏙들이페스티벌
기존: 쏙쏙들이 페스티벌 <수묵·담채>
```

전체 페스티벌과 그 안의 개별 공연이므로 별도 데이터로 유지한다.

## 8. 최종 추가 결과

신규 455건 중 기존 필수 8개 컬럼을 모두 가진 373건만 기존 output 파일에
추가했다.

추가 건수:

```text
축제·행사     319건
공연            29건
전시            23건
스포츠·기타      2건
합계           373건
```

필수값 누락 제외:

```text
URL만 누락             74건
이미지만 누락           7건
URL·이미지 모두 누락    1건
합계                    82건
```

상세 API까지 조회했지만 원본 자체에 값이 없었던 데이터다.

현재 output 파일 건수:

| 파일 | 기존 | Tour 추가 | 현재 |
|---|---:|---:|---:|
| `performances.json` | 509 | 29 | 538 |
| `exhibitions.json` | 204 | 23 | 227 |
| `education_experience.json` | 65 | 0 | 65 |
| `festivals_events.json` | 24 | 319 | 343 |
| `family_children.json` | 6 | 0 | 6 |
| `sports_other.json` | 11 | 2 | 13 |
| 합계 | 819 | 373 | 1,192 |

최종 검증 결과:

```text
전체 seq        1,192개
고유 seq        1,192개
seq 중복        0건
필수값 누락     0건
잘못된 URL      0건
TOUR_ 데이터    373건
```

## 9. 현재 authoritative 파일

DB 동기화 기준 데이터:

```text
api_extract/culture_data/output/performances.json
api_extract/culture_data/output/exhibitions.json
api_extract/culture_data/output/education_experience.json
api_extract/culture_data/output/festivals_events.json
api_extract/culture_data/output/family_children.json
api_extract/culture_data/output/sports_other.json
```

Tour 작업 결과 참고 우선순위:

```text
1. tour_api/merged/tour_addition_summary.json
2. tour_api/output/tour_festivals_enriched.json
3. tour_api/merged/tour_rejected_missing_required.json
4. tour_api/output/tour_enrichment_summary.json
```

오래된 중간 판단 파일:

```text
tour_api/merged/merge_report.json
tour_api/merged/tour_festivals_new_candidates.json
tour_api/merged/festivals_events_merged.json
```

위 세 파일은 감사·비교용으로만 보고 최종 신규 적재 기준으로 사용하지 않는다.

## 10. 아직 실행하지 않은 작업

### DB 동기화

신규 373건은 JSON에만 추가됐고 Django DB에는 아직 넣지 않았다.

프로젝트 루트 실행 명령:

```powershell
.\.venv\Scripts\python.exe sync_all_contents.py
```

이 명령은 기존 외부 ID는 갱신하고 신규 ID는 추가한다. 삭제 동기화가 아니다.

권장 순서:

```text
1. 기존 중복 4건 좌표 보완 여부 결정
2. output 6개 파일 최종 검증
3. sync_all_contents.py 실행
4. DB 문화행사 수 확인
5. /api/cultures/ 목록과 지도 집계 확인
```

## 11. 필수값 누락 82건 정책

사용자 결정에 따라 현재는 기존 필수 정책을 유지해 82건을 제외했다.

```text
thumbnail 또는 url이 없으면 output에 추가하지 않음
```

원본 데이터는 삭제하지 않고 다음 파일에 보존했다.

```text
tour_api/merged/tour_rejected_missing_required.json
```

향후 필수 정책을 완화하려면 다음 변경을 함께 해야 한다.

- `clean_culture_data.py`에서 Tour source의 url/thumbnail 예외 정책
- `ContentItem.thumbnail_url` null/blank 정책
- 프론트 기본 이미지 fallback
- 원문 링크가 없을 때 상세 화면 버튼 숨김

한 부분만 바꾸면 데이터 정제와 화면 동작이 어긋난다.

## 12. 데이터 재생성 명령

목록 원본이 이미 있을 때:

```powershell
.\.venv\Scripts\python.exe api_extract\culture_data\tour_api\clean_tour_api_data.py
.\.venv\Scripts\python.exe api_extract\culture_data\tour_api\merge_with_culture_data.py
.\.venv\Scripts\python.exe api_extract\culture_data\tour_api\enrich_tour_api_data.py
.\.venv\Scripts\python.exe api_extract\culture_data\tour_api\append_tour_events.py
```

주의: `append_tour_events.py` 실행 전 중복 4건 제외 상수가 유지되는지 확인한다.

```python
EXCLUDED_DUPLICATE_IDS = {"3113022", "3487396", "506895", "574047"}
```

## 13. 보안 및 저작권 주의

- `api_extract/culture_data/.env`에는 API 키가 있으므로 커밋하거나 문서에 키를 적지 않는다.
- TourAPI `firstimage`는 원본 대표 이미지, `firstimage2`는 썸네일이다.
- `cpyrhtDivCd=Type3`은 출처 표시와 변경금지 조건이 있으므로 이미지를 가공하지 않는다.
- `raw` 필드를 유지해 출처와 원본 값을 추적할 수 있게 한다.
- Tour 상세 응답의 홈페이지 HTML에서 URL만 추출했으며 임의 URL은 만들지 않았다.

## 14. 다음 담당자 체크리스트

- [ ] 확정 중복 4건의 빈 주소·좌표 보완 적용
- [ ] output 6개 파일의 1,192건과 `TOUR_` 373건 재검증
- [ ] 누락 82건 제외 정책 유지 여부 확인
- [ ] DB 동기화 실행 여부 팀 합의
- [ ] DB 동기화 후 `CultureEvent`, `ContentItem`, `Place` 건수 확인
- [ ] 공연 29건, 전시 23건, 축제·행사 319건, 스포츠 2건 분류 확인
- [ ] 지도는 스포츠를 제외하도록 한 기존 사용자 결정 확인
- [ ] API 키 및 `.env`가 Git에 포함되지 않았는지 확인

