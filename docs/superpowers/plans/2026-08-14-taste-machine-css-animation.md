# 취향 테스트 기계 CSS 애니메이션 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Start 버튼 클릭 시 기계 작동과 캡슐 배출을 웹 애니메이션으로 보여준 뒤 질문 화면으로 이동한다.

**Architecture:** `TasteTestStartView.vue`가 `isStarting` 상태와 단일 타이머를 관리한다. 기존 기계 PNG를 감싼 stage에 CSS 손잡이·유리통 효과·배출 캡슐 레이어를 겹치고 상태 클래스가 붙을 때만 애니메이션을 실행한다.

**Tech Stack:** Vue 3 Composition API, CSS keyframes, Node.js test runner, Vite

## Global Constraints

- 기존 배경 영상과 기계 PNG를 유지한다.
- 작동 시간은 2000ms로 고정한다.
- 동작 중 중복 입력을 차단한다.
- 페이지 이탈 시 타이머를 정리한다.

---

### Task 1: 기계 작동 및 지연 이동

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: Start 버튼 클릭
- Produces: `isStarting` 상태, 2000ms 후 `taste-test-questions` 이동, 기계 작동 레이어

- [ ] **Step 1: Write the failing tests**

  단일 시작 타이머, 중복 클릭 차단, 페이지 이탈 정리, stage 상태 클래스와 세 가지 시각 레이어, 핵심 프레임을 검사한다.

- [ ] **Step 2: Run tests and confirm expected failure**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Expected: 시작 상태와 레이어가 아직 없으므로 FAIL.

- [ ] **Step 3: Implement minimal behavior**

  `isStarting`, `startTimer`, `onBeforeUnmount`, 2000ms 예약 이동과 stage/손잡이/캡슐 레이어를 추가한다.

- [ ] **Step 4: Run focused and full verification**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Run: `npm.cmd test`
  Run: `npm.cmd run build`
  Expected: 모든 테스트 통과 및 빌드 성공.

- [ ] **Step 5: Commit**

  ```bash
  git add docs/superpowers/plans/2026-08-14-taste-machine-css-animation.md frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css
  git commit -m "feat: animate taste machine before questions"
  ```
