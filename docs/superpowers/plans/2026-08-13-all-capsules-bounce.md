# All Capsules Bounce Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 캡슐이 없는 고정 배경판 위에 20개의 독립 캡슐 레이어를 배치해 깊이별로 다른 바운스를 구현한다.

**Architecture:** ImageGen 정밀 편집으로 기존 이미지에서 캡슐만 제거한 배경판을 만든다. Vue에서는 20개 설정 객체를 `v-for`로 렌더링하고 각 객체가 CSS 변수와 깊이 그룹을 제공하며, CSS는 그룹별 바운스 높이와 모바일 표시 수를 제어한다.

**Tech Stack:** Vue 3, CSS custom properties/keyframes, ImageGen, Node.js built-in test runner, Vite

## Global Constraints

- 배경판에는 캡슐이 남지 않아야 한다.
- 데스크톱은 20개, 모바일은 8개 이하의 캡슐 레이어를 표시한다.
- 제목, 중앙 기계, Start 버튼의 위치와 크기는 변경하지 않는다.
- 애니메이션은 `transform`과 `opacity`만 사용한다.
- `prefers-reduced-motion` 환경에서는 모든 캡슐 애니메이션을 중지한다.

---

### Task 1: 캡슐 없는 배경판 제작

**Files:**
- Create: `frontend/src/assets/images/taste-test-background-empty.png`

**Interfaces:**
- Consumes: 사용자 제공 캡슐 배경 PNG
- Produces: 캡슐이 제거되고 안개·별·바닥·중앙 여백이 유지된 16:9 PNG

- [ ] **Step 1: ImageGen 정밀 편집 실행**

원본 이미지를 편집 대상으로 사용해 모든 캡슐과 캡슐 조각만 제거한다. 흰색·연분홍 안개, 바닥, 별 장식, 조명, 중앙 여백과 비율은 유지하도록 지시한다.

- [ ] **Step 2: 결과 육안 검증**

생성 결과를 원본 크기로 열어 캡슐 흔적, 얼룩, 새 오브젝트, 비율 변경이 없는지 확인한다. 문제가 있으면 한 번의 국소 수정 프롬프트로 보정한다.

- [ ] **Step 3: 프로젝트 자산으로 복사**

선택한 결과를 `frontend/src/assets/images/taste-test-background-empty.png`에 복사한다.

### Task 2: 데이터 기반 20개 캡슐 레이어

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: `taste-test-background-empty.png`, `taste-floating-capsule-orb.png`
- Produces: `capsuleLayers: Array<{ id, depth, mobile, style }>`와 `.taste-floating-capsule--floor|mid|air`

- [ ] **Step 1: 실패하는 테스트 작성**

```js
test('start screen renders twenty data-driven capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  assert.match(source, /const capsuleLayers = \[/)
  assert.equal((source.match(/id:\s*\d+,/g) || []).length, 20)
  assert.match(source, /v-for="capsule in capsuleLayers"/)
  assert.match(source, /taste-test-background-empty\.png/)
})

test('capsule layers expose floor mid and air depth groups', async () => {
  const source = await readFile(viewPath, 'utf8')
  assert.match(source, /depth:\s*'floor'/)
  assert.match(source, /depth:\s*'mid'/)
  assert.match(source, /depth:\s*'air'/)
  assert.match(source, /`taste-floating-capsule--\$\{capsule\.depth\}`/)
})

test('mobile keeps no more than eight capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  const mobileCount = (source.match(/mobile:\s*true/g) || []).length
  assert.ok(mobileCount <= 8)
  assert.match(source, /'taste-floating-capsule--mobile': capsule\.mobile/)
  const css = await readFile(stylePath, 'utf8')
  assert.match(css, /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule:not\(\.taste-floating-capsule--mobile\)\s*\{[^}]*display:\s*none;/)
})
```

- [ ] **Step 2: 실패 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="twenty data-driven|depth groups|no more than eight"`

Expected: 배열과 깊이 그룹이 없어 FAIL.

- [ ] **Step 3: Vue 배열과 반복 렌더링 구현**

20개 객체에 `id`, `depth`, `mobile`, `style`을 정의한다. `style`은 `--capsule-left/right/top/bottom`, `--capsule-size`, `--capsule-hue`, `--capsule-opacity`, `--capsule-duration`, `--capsule-delay`, `--capsule-shift-x`, `--capsule-shift-y`, `--capsule-tilt`, `--capsule-rotate`를 제공한다. 템플릿은 한 개의 `img`를 `v-for`로 렌더링한다.

- [ ] **Step 4: 깊이별 CSS 구현**

공통 캡슐은 객체의 위치 변수를 사용한다. `floor`는 작은 높이와 강한 눌림, `mid`는 중간 높이, `air`는 큰 높이를 사용하되 하나의 키프레임에서 객체별 `--capsule-shift-y`를 소비한다. 모바일에서는 `--mobile` 클래스가 없는 레이어를 숨긴다.

- [ ] **Step 5: 집중 테스트 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="twenty data-driven|depth groups|no more than eight"`

Expected: 관련 테스트 PASS.

### Task 3: 전체 검증과 커밋

**Files:**
- Test: `frontend/tests/*.test.js`

**Interfaces:**
- Consumes: Task 1과 Task 2 결과
- Produces: 배포 가능한 기능 브랜치 커밋

- [ ] **Step 1: 전체 테스트**

Run: `cd frontend && npm.cmd test`

Expected: 모든 테스트 PASS.

- [ ] **Step 2: 배포 빌드**

Run: `cd frontend && npm.cmd run build`

Expected: Vite production build 성공.

- [ ] **Step 3: 변경 범위 확인**

Run: `git diff --check && git status --short`

Expected: 공백 오류가 없고 배경 자산, Vue, CSS, 테스트만 변경됨.

- [ ] **Step 4: 커밋**

```bash
git add frontend/src/assets/images/taste-test-background-empty.png frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css frontend/tests/tasteTestStartView.test.js
git commit -m "feat: animate all taste background capsules"
```
