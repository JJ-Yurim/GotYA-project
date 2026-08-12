# 기존 테스트 오류 수정 설계

## 목표

보안 설정 작업 중 확인된 Django 테스트 오류 2개를 원인 수준에서 해결하고, 전체 테스트가 저장소 외부 파일이나 실제 미디어 디렉터리에 의존하지 않도록 한다.

## 프로필 이미지 업로드 테스트

운영 코드의 `default_storage` 사용 방식은 유지한다. 테스트는 프로젝트의 실제 `MEDIA_ROOT` 대신 테스트가 소유하고 종료 시 삭제하는 임시 디렉터리를 사용한다. 저장소를 모킹하지 않고 실제 Django 파일 저장소를 통과시켜 업로드 결과와 파일 저장 동작을 함께 검증한다.

## 취향 설정 동기화

`sync_taste_config`에서 저장소에 존재하지 않는 `api_extract/taste_data` 정제 스크립트와 분리 출력 파일 의존성을 제거한다. 저장소에 포함된 `backend/tastes/fixtures/taste_test_config.json`을 단일 원본으로 읽고 다음 항목을 직접 사용한다.

- `result_types`: 취향 유형 6개
- `questions`: 질문 13개
- `score_rules`: 점수 규칙 26개
- `result_keyword_map`: 유형별 결과 키워드
- `calculation_policy`: 계산 정책
- `recommendation_db_mapping`: 추천 DB 매핑

`TasteTestConfig.config_key`는 기존 동작과 동일하게 `default`를 사용한다. 동기화의 기존 `update_or_create`, 오래된 데이터 정리, 트랜잭션 동작은 유지한다.

## 오류 처리

fixture 파일이 없거나 JSON 형식이 잘못된 경우 `CommandError`로 원인과 파일 경로를 알린다. 필수 최상위 키가 누락됐거나 취향 유형 코드와 추천 매핑 코드가 일치하지 않을 때도 DB를 변경하기 전에 `CommandError`를 발생시킨다.

## 테스트

- 프로필 이미지 업로드 테스트가 임시 미디어 경로를 사용하며 실제 파일을 저장하는지 확인한다.
- 동기화 명령 테스트가 외부 `api_extract` 없이 fixture만으로 유형 6개, 질문 13개, 규칙 26개를 생성하는지 확인한다.
- 기존 실패 테스트를 개별 실행한다.
- Django 전체 테스트를 실행해 회귀가 없는지 확인한다.

## 범위 제외

- 프로필 이미지 저장 구조나 API 응답 형식 변경
- 취향 테스트 JSON 내용 변경
- 삭제된 `api_extract` 디렉터리 복원

