# 취향 테스트 고정 캡슐 배경 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 취향 테스트 시작 화면을 사용자가 제공한 고정 캡슐 배경으로 바꾸고 별도 캡슐 애니메이션을 제거한다.

**Architecture:** 시작 화면은 하나의 버전 관리 이미지 자산을 CSS 배경으로 사용한다. `TasteTestStartView.vue`는 중앙 콘텐츠만 렌더링하며 장식 캡슐 레이어는 만들지 않는다.

**Tech Stack:** Vue 3, CSS, Node.js test runner, Vite

## Global Constraints

- 제목, 캡슐 기계, 시작 버튼의 동작과 위치는 유지한다.
- 질문 및 결과 화면은 변경하지 않는다.
- 배경에는 별도 애니메이션을 적용하지 않는다.

---

### Task 1: 고정 배경 계약 변경

**Files:**
- Create: `frontend/src/assets/images/taste-test-background-static.png`
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: 사용자 제공 PNG 이미지
- Produces: `--taste-bg-image`를 사용하는 단일 고정 시작 화면 배경

- [ ] **Step 1: Write the failing test**

  시작 화면 소스가 `taste-test-background-static.png`를 사용하고 캡슐 반복 렌더링을 포함하지 않는지 검사하도록 기존 테스트를 교체한다.

- [ ] **Step 2: Run test to verify it fails**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Expected: 기존 화면이 빈 배경과 캡슐 레이어를 사용하므로 FAIL.

- [ ] **Step 3: Write minimal implementation**

  제공 이미지를 프로젝트 자산으로 복사하고, 시작 화면의 캡슐 데이터·import·마크업과 관련 CSS를 제거한다.

- [ ] **Step 4: Run test to verify it passes**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Expected: PASS.

- [ ] **Step 5: Verify complete frontend**

  Run: `npm.cmd test`
  Run: `npm.cmd run build`
  Expected: 모든 테스트 통과 및 빌드 성공.

- [ ] **Step 6: Commit**

  ```bash
  git add frontend/src/assets/images/taste-test-background-static.png frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css frontend/tests/tasteTestStartView.test.js docs/superpowers/plans/2026-08-13-static-capsule-background.md
  git commit -m "fix: use static taste capsule background"
  ```
