# Full Capsule Background Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 사용자가 제공한 풍성한 캡슐 이미지를 고정 배경으로 적용하고 공중 캡슐 6개만 경쾌하게 움직이게 한다.

**Architecture:** 제공 이미지는 프로젝트 전용 배경 자산으로 복사해 Vue에서 가져온다. 현재 투명 캡슐 레이어와 바운스 키프레임은 재사용하되 마크업을 6개로 줄이고, CSS에서 상단과 좌우 가장자리에만 배치한다.

**Tech Stack:** Vue 3, CSS keyframes, Node.js built-in test runner, Vite

## Global Constraints

- 바닥과 좌우에 쌓인 캡슐, 별 장식, 흰색 안개는 고정한다.
- 데스크톱에서는 움직이는 캡슐 6개, 모바일에서는 4개만 표시한다.
- `GotYA World`, 중앙 기계, Start 버튼의 위치와 크기는 변경하지 않는다.
- `prefers-reduced-motion` 환경에서는 공중 캡슐 애니메이션을 중지한다.
- 가로 스크롤이 생기지 않게 한다.

---

### Task 1: 풍성한 배경과 공중 캡슐 구성

**Files:**
- Create: `frontend/src/assets/images/taste-test-background-full.png`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`
- Test: `frontend/tests/tasteTestStartView.test.js`

**Interfaces:**
- Consumes: 사용자 제공 PNG, `floatingCapsule`, `gotya-capsule-bounce`
- Produces: `taste-test-background-full.png` 배경과 `.taste-floating-capsule--1`부터 `--6`까지의 공중 레이어

- [ ] **Step 1: 실패하는 테스트 작성**

기존 시작 화면 테스트를 다음 계약으로 변경한다.

```js
test('start screen uses the full capsule background with six airborne layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  assert.equal((source.match(/taste-floating-capsule--\d/g) || []).length, 6)
  assert.match(source, /taste-test-background-full\.png/)
  assert.doesNotMatch(source, /taste-test-background-clean\.png/)
})

test('full background keeps its original color without a white wash', async () => {
  const source = await readFile(stylePath, 'utf8')
  assert.match(source, /\.taste-main-page \.taste-start-hero::after\s*\{[^}]*display:\s*none;/s)
  assert.doesNotMatch(source, /background:\s*rgba\(255,\s*255,\s*255,\s*\.18\)/)
})

test('desktop keeps six airborne capsules and mobile keeps four', async () => {
  const source = await readFile(stylePath, 'utf8')
  assert.match(source, /\.taste-floating-capsule--6\s*\{/)
  assert.doesNotMatch(source, /\.taste-floating-capsule--7\s*\{/)
  assert.match(source, /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--5,[\s\S]*\.taste-floating-capsule--6\s*\{[^}]*display:\s*none;/)
})
```

- [ ] **Step 2: 실패 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="full capsule|original color|six airborne"`

Expected: 기존 배경 이름, 8개 마크업, 흰색 보정 레이어 때문에 FAIL.

- [ ] **Step 3: 배경 자산 복사와 Vue 마크업 변경**

첨부 파일을 `frontend/src/assets/images/taste-test-background-full.png`로 복사한다. `TasteTestStartView.vue`의 import를 다음처럼 바꾼다.

```js
import tasteBackground from '../assets/images/taste-test-background-full.png'
```

캡슐 마크업은 `taste-floating-capsule--1`부터 `--6`까지만 유지한다.

- [ ] **Step 4: CSS 배치 변경**

`.taste-main-page .taste-start-hero::after`는 `display: none`으로 돌려 원본 색감을 유지한다. `--1`과 `--2`는 상단 좌우, `--3`과 `--4`는 중단 가장자리, `--5`와 `--6`은 상단 안쪽에 배치하고 기존 바운스 키프레임은 유지한다. `--7`, `--8` 정의를 제거한다. 모바일에서는 `--5`, `--6`만 숨긴다.

- [ ] **Step 5: 집중 테스트 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="full capsule|original color|six airborne"`

Expected: 관련 테스트 PASS.

- [ ] **Step 6: 전체 검증**

Run: `cd frontend && npm.cmd test`

Expected: 모든 테스트 PASS.

Run: `cd frontend && npm.cmd run build`

Expected: Vite production build 성공.

- [ ] **Step 7: 커밋**

```bash
git add frontend/src/assets/images/taste-test-background-full.png frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css frontend/tests/tasteTestStartView.test.js
git commit -m "feat: use full capsule taste background"
```
