# 취향 테스트 배경 영상 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 취향 테스트 시작 화면에서 사용자가 만든 MP4를 안전한 반복 배경 영상으로 재생한다.

**Architecture:** Vue 화면이 번들 자산으로 MP4와 poster 이미지를 가져와 `<video>`로 렌더링한다. 기존 가상 요소 배경은 영상 로딩 전과 재생 실패 시 그대로 남아 대체 화면 역할을 한다.

**Tech Stack:** Vue 3, CSS, HTML5 video, Node.js test runner, Vite

## Global Constraints

- 영상은 자동재생, 음소거, 무한 반복, 인라인 재생한다.
- 제목, 기계, 안내 문구, 시작 버튼은 변경하지 않는다.
- 질문 및 결과 화면은 변경하지 않는다.
- 현재 고정 이미지를 대체 화면으로 유지한다.

---

### Task 1: 시작 화면 배경 영상

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`
- Include: `frontend/src/assets/videos/taste-test-capsules-loop.mp4`

**Interfaces:**
- Consumes: 번들 MP4 URL과 poster 이미지 URL
- Produces: `.taste-background-video` HTML5 video 요소

- [ ] **Step 1: Write the failing test**

  MP4 import, `<video autoplay muted loop playsinline>`, poster 연결, 장식용 접근성 처리와 `object-fit: cover` 배치 규칙을 검사한다.

- [ ] **Step 2: Run test to verify it fails**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Expected: 비디오 import와 요소가 아직 없으므로 FAIL.

- [ ] **Step 3: Write minimal implementation**

  시작 화면에 장식용 비디오를 추가하고, 화면 전체를 채우되 기존 중앙 콘텐츠보다 아래에 표시하는 CSS를 추가한다.

- [ ] **Step 4: Run test to verify it passes**

  Run: `npm.cmd test -- tasteTestStartView.test.js`
  Expected: PASS.

- [ ] **Step 5: Verify complete frontend**

  Run: `npm.cmd test`
  Run: `npm.cmd run build`
  Expected: 전체 테스트 통과 및 배포 빌드 성공.

- [ ] **Step 6: Commit**

  ```bash
  git add docs/superpowers/plans/2026-08-13-taste-background-video.md frontend/src/assets/videos/taste-test-capsules-loop.mp4 frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css frontend/tests/tasteTestStartView.test.js
  git commit -m "feat: add looping taste background video"
  ```
