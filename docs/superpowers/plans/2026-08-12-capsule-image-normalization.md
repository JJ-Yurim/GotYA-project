# 진행 캡슐 이미지 정규화 구현 계획

> **에이전트 작업자 필수 하위 스킬:** 이 계획을 작업별로 구현할 때 `superpowers:subagent-driven-development`(권장) 또는 `superpowers:executing-plans`를 사용한다. 각 단계는 체크박스로 추적한다.

**목표:** 닫힌 진행 캡슐 13개의 실제 표시 높이와 바닥선을 동일하게 맞추고 손상된 13번 투명 배경을 복구한다.

**구조:** Pillow 기반 도구가 알파 경계를 잘라 비율을 유지한 채 높이 `1080px`로 리사이즈하고, `1254×1254` 투명 캔버스에서 바닥선 `y=1170`에 배치한다. 검증 테스트가 크기·알파·경계·바닥선을 확인한다.

**기술 스택:** Python 3, Pillow, unittest, Vite

## 전체 제약 조건

- `open-*.png`는 수정하지 않는다.
- 닫힌 캡슐의 색상·광택·비율을 바꾸지 않는다.
- `closed-13.png`는 정상 파란색 `closed-6.png`를 기준 이미지로 사용한다.
- CSS와 Vue 컴포넌트는 수정하지 않는다.

---

### 작업 1: 정규화 도구와 테스트

**파일:**
- 생성: `tools/normalize_progress_capsules.py`
- 생성: `tools/tests/test_normalize_progress_capsules.py`

**인터페이스:**
- `alpha_bbox(image, threshold=16) -> tuple[int, int, int, int]`
- `normalize_image(image, target_height=1080, canvas_size=1254, bottom=1170) -> Image`
- `normalize_directory(folder: Path) -> None`

- [ ] 함수가 알파 경계를 자르고 높이 `1080px`, 바닥 `1170px`로 배치하는 실패 테스트를 작성한다.
- [ ] `python -m unittest tools.tests.test_normalize_progress_capsules -v`가 모듈 누락으로 실패하는지 확인한다.
- [ ] Lanczos 리사이즈와 투명 캔버스 합성을 구현한다.
- [ ] 13번 입력은 6번 파일로 대체하도록 구현한다.
- [ ] 단위 테스트 통과를 확인한다.

### 작업 2: 이미지 생성 및 검증

**파일:**
- 수정: `frontend/src/assets/images/taste-progress-capsules/closed-1.png`부터 `closed-13.png`

- [ ] 정규화 도구를 실행한다.
- [ ] 모든 결과가 RGBA `1254×1254`, 불투명 높이 `1080±2px`, 바닥 `1170±2px`, 투명 모서리인지 검사한다.
- [ ] 열린 이미지 13개의 Git 상태가 변경되지 않았는지 확인한다.
- [ ] 전후 경계 수치를 비교한다.

### 작업 3: 프론트엔드 검증

**파일:** 변경 없음

- [ ] `npm.cmd run build`를 실행한다.
- [ ] 진행 화면에서 닫힌 캡슐 크기와 바닥선이 균일한지 확인한다.
- [ ] `git diff --check` 및 작업 트리를 검토하고 커밋한다.

