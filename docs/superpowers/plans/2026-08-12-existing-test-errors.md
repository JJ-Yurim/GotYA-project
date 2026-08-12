# 기존 Django 테스트 오류 수정 구현 계획

> **에이전트 작업자 필수 하위 스킬:** 이 계획을 작업별로 구현할 때 `superpowers:subagent-driven-development`(권장) 또는 `superpowers:executing-plans`를 사용한다. 각 단계는 체크박스로 추적한다.

**목표:** 프로필 이미지 테스트의 실제 미디어 경로 의존성과 취향 설정 명령의 삭제된 외부 스크립트 의존성을 제거해 Django 전체 테스트를 통과시킨다.

**구조:** 프로필 테스트는 임시 디렉터리와 실제 Django 저장소를 사용한다. 취향 설정 명령은 저장소의 단일 fixture를 검증한 뒤 기존 DB 동기화 로직에 필요한 행 목록으로 변환한다.

**기술 스택:** Python 3, Django 5.2, Django REST Framework, unittest

## 전체 제약 조건

- 프로필 이미지 API의 운영 코드와 응답 형식은 변경하지 않는다.
- 취향 fixture 데이터 내용과 DB 모델은 변경하지 않는다.
- 삭제된 `api_extract` 디렉터리를 복원하지 않는다.
- 각 오류는 기존 실패를 먼저 확인하고 하나씩 수정한다.

---

### 작업 1: 프로필 이미지 업로드 테스트 격리

**파일:**
- 수정: `backend/accounts/tests.py`

**인터페이스:** 테스트 내부에서 `tempfile.TemporaryDirectory()`와 `self.settings(MEDIA_ROOT=...)`를 사용한다.

- [ ] 기존 `test_authenticated_user_can_upload_profile_image`를 실행해 `PermissionError`를 확인한다.
- [ ] 테스트 요청을 임시 `MEDIA_ROOT` 설정 범위에서 실행하고 저장된 상대 경로의 파일 존재를 검증한다.
- [ ] 같은 테스트를 다시 실행해 통과를 확인한다.
- [ ] 변경을 커밋한다.

### 작업 2: fixture 기반 취향 설정 동기화

**파일:**
- 수정: `backend/tastes/tests.py`
- 수정: `backend/tastes/management/commands/sync_taste_config.py`

**인터페이스:**
- `CONFIG_PATH`: `backend/tastes/fixtures/taste_test_config.json`
- `load_config() -> dict`: 파일·JSON·필수 키·유형 매핑을 검증한 설정 반환
- `sync_taste_config`: `result_types`, `questions`, `score_rules`, `result_keyword_map`, `calculation_policy`, `recommendation_db_mapping`을 직접 사용

- [ ] 외부 스크립트 없이 동기화 명령이 유형 6개, 질문 13개, 규칙 26개를 생성하는 테스트를 추가한다.
- [ ] 해당 테스트가 누락된 정제 스크립트 오류로 실패하는지 확인한다.
- [ ] 외부 스크립트 및 분리 JSON 로더를 단일 fixture 로더로 교체한다.
- [ ] 필수 키와 추천 매핑 코드 검증을 DB 작업 전에 수행한다.
- [ ] 동기화 명령 테스트와 기존 취향 API 테스트를 실행한다.
- [ ] 변경을 커밋한다.

### 작업 3: 전체 회귀 검증

**파일:** 변경 없음

- [ ] 환경변수 파서 테스트를 실행한다.
- [ ] 운영 환경변수로 `python manage.py check --deploy`를 실행한다.
- [ ] 개발 환경변수로 Django 전체 테스트를 실행한다.
- [ ] `git diff --check`와 작업 트리 상태를 확인한다.

