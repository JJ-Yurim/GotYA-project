# Integrated Taste Start Video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the separate taste-test background and machine animation layers with the supplied integrated looping MP4 while keeping the title and Start button as web UI.

**Architecture:** `TasteTestStartView.vue` renders one full-hero video with the generated reference image as its poster. The old machine overlay state and delayed Start sequence are removed so Start routes directly to the questions. Existing CSS keeps the video behind UI and supplies a static fallback for reduced-motion users.

**Tech Stack:** Vue 3, Vue Router, CSS, Node test runner, Vite

## Global Constraints

- Use `taste-start-integrated-loop.mp4` as the single animated start-scene asset.
- Keep `GotYA World`, loading/error UI, and the Start button as HTML elements.
- Do not render the separate machine image, crank, glow, or discharged capsule on the start screen.
- Preserve a static poster/fallback and disable video motion for `prefers-reduced-motion: reduce`.

---

### Task 1: Replace the start scene with the integrated video

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`
- Add: `frontend/src/assets/videos/taste-start-integrated-loop.mp4`

**Interfaces:**
- Consumes: `taste-start-integrated-loop.mp4` and `taste-start-loop-reference.png`
- Produces: a start hero whose only animated visual layer is `.taste-background-video`

- [x] **Step 1: Write the failing test**

Update the start-view tests to require the integrated video import, require the integrated poster, reject machine overlay markup, reject the two-second start timer, and require direct routing from `beginTest()`.

- [x] **Step 2: Run test to verify it fails**

Run: `npm.cmd test -- tasteTestStartView.test.js`

Expected: FAIL because the component still imports the old background video, renders machine overlays, and delays routing.

- [x] **Step 3: Write minimal implementation**

Import the integrated video and poster, remove `isStarting`, `startTimer`, `START_ANIMATION_MS`, and machine overlay markup, and make `beginTest()` route immediately after resetting the store. Remove obsolete machine animation CSS. Add reduced-motion CSS that hides the video so the poster remains visible.

- [x] **Step 4: Run verification**

Run: `npm.cmd test`

Expected: all tests pass.

Run: `npm.cmd run build`

Expected: Vite production build exits with code 0 and emits the integrated MP4.

- [x] **Step 5: Commit**

```bash
git add docs/superpowers/plans/2026-08-14-integrated-taste-start-video.md frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css frontend/src/assets/videos/taste-start-integrated-loop.mp4
git commit -m "feat: use integrated taste start video"
```
