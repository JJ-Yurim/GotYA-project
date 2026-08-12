# 운영 환경 보안 설정 구현 계획

> **에이전트 작업자 필수 하위 스킬:** 이 계획을 작업별로 구현할 때 `superpowers:subagent-driven-development`(권장) 또는 `superpowers:executing-plans`를 사용한다. 각 단계는 체크박스로 추적한다.

**목표:** Git에 포함된 비밀값을 제거하고, Django가 명시적이고 안전한 환경변수 없이는 운영 모드로 실행되지 않도록 만든다.

**구조:** `config/env.py`가 환경변수의 필수값·불리언·목록·숫자 해석만 담당하고, `settings.py`는 그 결과로 Django 설정을 구성한다. 저장소 루트의 `.env`만 로컬에서 읽으며 `.env.example`에는 안전한 예시만 둔다.

**기술 스택:** Python 3, Django 5.2, python-dotenv, unittest/Django test runner

## 전체 제약 조건

- 실제 인증정보를 코드, 문서, 테스트, 커밋 메시지에 기록하지 않는다.
- `DJANGO_SECRET_KEY`에는 안전하지 않은 기본값을 두지 않는다.
- `DJANGO_DEBUG`의 기본값은 `false`다.
- 디버그 모드가 꺼져 있으면 `DJANGO_ALLOWED_HOSTS`가 비어 있을 수 없다.
- Git 이력 재작성과 외부 GMS 키 폐기·재발급은 코드 변경 범위에서 제외한다.

---

### 작업 1: 환경변수 파서와 설정 테스트

**파일:**
- 생성: `backend/config/env.py`
- 생성: `backend/config/tests/__init__.py`
- 생성: `backend/config/tests/test_env.py`

**인터페이스:**
- `required_env(name: str) -> str`: 누락되거나 공백인 필수 환경변수에 `ImproperlyConfigured` 발생
- `env_bool(name: str, default: bool = False) -> bool`: `true/false`, `1/0`, `yes/no`, `on/off` 해석
- `env_list(name: str, default: str = "") -> list[str]`: 쉼표 목록의 공백과 빈 항목 제거
- `env_int(name: str, default: int, minimum: int | None = None) -> int`: 정수 및 최솟값 검증
- `env_float(name: str, default: float, minimum: float | None = None) -> float`: 실수 및 최솟값 검증
- `allowed_hosts(debug: bool) -> list[str]`: 운영 모드에서 빈 호스트 목록 거부

- [ ] **1단계: 실패하는 파서 테스트 작성**

`backend/config/tests/test_env.py`에 격리된 환경변수로 다음 동작을 검증한다.

```python
import os
from unittest import TestCase
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured

from config.env import allowed_hosts, env_bool, env_float, env_int, env_list, required_env


class EnvironmentParserTests(TestCase):
    def test_required_env_rejects_missing_or_blank_value(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                required_env("DJANGO_SECRET_KEY")
        with patch.dict(os.environ, {"DJANGO_SECRET_KEY": "   "}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                required_env("DJANGO_SECRET_KEY")

    def test_env_bool_accepts_explicit_values_and_rejects_unknown_value(self):
        for raw, expected in (("true", True), ("1", True), ("off", False), ("NO", False)):
            with self.subTest(raw=raw), patch.dict(os.environ, {"FLAG": raw}, clear=True):
                self.assertIs(env_bool("FLAG"), expected)
        with patch.dict(os.environ, {"FLAG": "maybe"}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                env_bool("FLAG")

    def test_env_list_trims_values_and_drops_empty_items(self):
        with patch.dict(os.environ, {"HOSTS": " example.com, api.example.com, ,"}, clear=True):
            self.assertEqual(env_list("HOSTS"), ["example.com", "api.example.com"])

    def test_numeric_parsers_reject_invalid_or_below_minimum_values(self):
        with patch.dict(os.environ, {"COUNT": "0", "TIMEOUT": "invalid"}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                env_int("COUNT", 30, minimum=1)
            with self.assertRaises(ImproperlyConfigured):
                env_float("TIMEOUT", 20.0, minimum=0.1)

    def test_allowed_hosts_requires_a_host_in_production(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(allowed_hosts(debug=True), [])
            with self.assertRaises(ImproperlyConfigured):
                allowed_hosts(debug=False)
```

- [ ] **2단계: 테스트가 예상대로 실패하는지 확인**

실행: `python -m unittest config.tests.test_env -v` (`backend` 디렉터리)

예상: `ModuleNotFoundError: No module named 'config.env'`

- [ ] **3단계: 최소 환경변수 파서 구현**

`backend/config/env.py`에 위 인터페이스를 구현한다. 오류 메시지에는 변수명과 허용 형식을 포함하되 입력된 비밀값은 포함하지 않는다.

- [ ] **4단계: 파서 테스트 통과 확인**

실행: `python -m unittest config.tests.test_env -v`

예상: 5개 테스트 모두 통과

- [ ] **5단계: 파서 변경 커밋**

```bash
git add backend/config/env.py backend/config/tests
git commit -m "test: define secure environment parsing"
```

---

### 작업 2: Django 운영 설정과 비밀 파일 정리

**파일:**
- 수정: `backend/config/settings.py`
- 수정: `.gitignore`
- 생성: `.env.example`
- 삭제: `backend/tastes/env`
- 테스트: `backend/config/tests/test_env.py`

**인터페이스:**
- 작업 1의 파서 함수들을 `settings.py`가 사용한다.
- `.env.example`은 `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `GMS_API_URL`, `GMS_API_KEY`, `GMS_MODEL`, `GMS_TIMEOUT_SECONDS`, `GMS_CANDIDATES_PER_TYPE`를 설명한다.

- [ ] **1단계: 운영 보안 기본값에 대한 실패 테스트 추가**

`test_env.py`에 `env_bool`의 누락 시 기본값과 운영 호스트 검증을 추가해 기본값을 명시한다.

```python
def test_env_bool_uses_false_default_when_missing(self):
    with patch.dict(os.environ, {}, clear=True):
        self.assertFalse(env_bool("DJANGO_DEBUG"))
```

- [ ] **2단계: 기존 설정이 엄격한 요구사항을 충족하지 않음을 확인**

실행: 환경변수를 비운 하위 프로세스에서 `python -c "import config.settings"`

예상: 현재 코드는 성공하므로 실패해야 한다는 요구사항을 충족하지 못함

- [ ] **3단계: `settings.py`를 엄격한 환경변수 기반으로 변경**

- 저장소 루트 `.env` 한 개만 `load_dotenv`로 읽는다.
- `SECRET_KEY = required_env("DJANGO_SECRET_KEY")`를 사용한다.
- `DEBUG = env_bool("DJANGO_DEBUG", False)`를 사용한다.
- `ALLOWED_HOSTS = allowed_hosts(DEBUG)`를 사용한다.
- `CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")`를 사용한다.
- 운영 모드에서는 SSL 리디렉션, 보안 쿠키, 1년 HSTS, 서브도메인 및 preload를 활성화한다.
- GMS timeout은 0.1 이상, 후보 수는 1 이상으로 검증한다.

- [ ] **4단계: 비밀 파일과 환경변수 예시 정리**

- `backend/tastes/env`를 삭제한다.
- `.gitignore`에 `env` 파일명이 아니라 `.env` 계열 파일을 무시한다는 설명을 명확히 남긴다.
- `.env.example`에는 실제 키가 아닌 `replace-with-a-long-random-secret` 등의 예시만 기록한다.

- [ ] **5단계: 설정 동작 검증**

실행 및 기대 결과:

```text
환경변수 없음 + import config.settings -> DJANGO_SECRET_KEY 누락 오류
DJANGO_SECRET_KEY만 있음 + DEBUG=false -> DJANGO_ALLOWED_HOSTS 누락 오류
운영용 필수 환경변수 있음 + python manage.py check --deploy -> 오류 없음
```

- [ ] **6단계: 운영 설정 변경 커밋**

```bash
git add .gitignore .env.example backend/config/settings.py backend/config/tests/test_env.py
git rm backend/tastes/env
git commit -m "fix: secure Django production settings"
```

---

### 작업 3: 실행 문서와 전체 검증

**파일:**
- 수정: `README.md`

**인터페이스:** 없음. 사용자가 `.env.example`을 `.env`로 복사한 뒤 실제 값을 채우는 절차를 제공한다.

- [ ] **1단계: README에 환경 설정 절차 추가**

다음 내용을 한글로 기록한다.

```text
1. 저장소 루트의 .env.example을 .env로 복사한다.
2. DJANGO_SECRET_KEY를 충분히 긴 무작위 값으로 교체한다.
3. 운영 도메인을 DJANGO_ALLOWED_HOSTS와 DJANGO_CSRF_TRUSTED_ORIGINS에 설정한다.
4. GMS 키는 필요한 경우에만 로컬 .env 또는 배포 플랫폼의 Secret에 넣는다.
5. 노출된 기존 GMS 키는 반드시 폐기하고 재발급한다.
```

- [ ] **2단계: 전체 검증 실행**

```text
python -m unittest config.tests.test_env -v
python manage.py test
python manage.py check --deploy
git diff --check
git check-ignore -v .env
Git 추적 파일 비밀값 패턴 검색
```

운영 점검 명령에는 실제 비밀값 대신 검증용 임시 환경변수를 프로세스 범위로만 제공한다.

- [ ] **3단계: 최종 문서 커밋**

```bash
git add README.md docs/superpowers/plans/2026-08-12-production-security-settings.md
git commit -m "docs: explain secure environment setup"
```

