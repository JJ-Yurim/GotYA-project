# Animated Background Capsules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add five lightweight, non-interactive bouncing capsule decorations to the taste-test start screen without obscuring the title, machine, or start button.

**Architecture:** `TasteTestStartView.vue` owns the decorative capsule markup and reuses existing closed capsule artwork. `taste-test.css` owns placement, per-capsule timing, responsive reduction, and reduced-motion behavior. A source-level Node test protects the required markup and accessibility/animation rules.

**Tech Stack:** Vue 3 single-file components, CSS keyframe animations, Node.js built-in test runner, Vite 6.

## Global Constraints

- Apply only to the fresh taste-test start screen.
- Do not change the existing background image, machine image, title, or button layout.
- Do not include lever rotation or capsule-dispensing video in this work.
- Render five capsules on desktop and reduce visual activity on mobile.
- Decorative capsules must not receive pointer input and must be hidden from the accessibility tree.
- Stop animation under `prefers-reduced-motion: reduce`.

---

### Task 1: Animated start-screen capsule layer

**Files:**
- Create: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue:1-10,105-133`
- Modify: `frontend/src/assets/taste-test.css:27-117,1034-1075`

**Interfaces:**
- Consumes: existing file `frontend/src/assets/images/taste-progress-capsules/closed-13.png`, reused with per-layer color filters to avoid four additional image downloads
- Produces: `.taste-floating-capsules` decorative container and `.taste-floating-capsule--1` through `.taste-floating-capsule--5` elements
- Produces: `gotya-capsule-bounce` keyframes and responsive/reduced-motion rules

- [ ] **Step 1: Write the failing source regression tests**

```js
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)

test('fresh start screen renders five inaccessible decorative capsules', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="taste-floating-capsules"\s+aria-hidden="true"/)
  assert.equal((source.match(/taste-floating-capsule--\d/g) || []).length, 5)
})

test('floating capsules cannot block input and honor reduced motion', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /\.taste-floating-capsules\s*\{[^}]*pointer-events:\s*none;/s)
  assert.match(source, /@keyframes gotya-capsule-bounce/)
  assert.match(source, /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/)
})

test('mobile layout reduces the number of animated capsules', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--4,[\s\S]*\.taste-floating-capsule--5\s*\{[^}]*display:\s*none;/)
})
```

- [ ] **Step 2: Run the focused test and verify RED**

Run: `npm test -- tasteTestStartView.test.js`

Expected: FAIL because `.taste-floating-capsules` and its animation rules do not exist.

- [ ] **Step 3: Add the capsule artwork imports and decorative markup**

Import `closed-13.png` once as `floatingCapsule` in `TasteTestStartView.vue`. Reuse it for all five layers and vary their colors in CSS. Inside the `v-else` `.taste-start-hero`, before the heading, add:

```vue
<div class="taste-floating-capsules" aria-hidden="true">
  <img class="taste-floating-capsule taste-floating-capsule--1" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--2" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--3" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--4" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--5" :src="floatingCapsule" alt="">
</div>
```

- [ ] **Step 4: Add minimal placement and animation styles**

Add a full-size absolute decoration layer with `pointer-events: none`, position five capsules around the left/right/bottom edges, and give each a distinct `animation-duration`, `animation-delay`, and bounce distance custom property. Use transform-only animation:

```css
@keyframes gotya-capsule-bounce {
  0%, 100% { transform: translate3d(0, 0, 0) scale(1, .96); }
  45% { transform: translate3d(0, calc(var(--capsule-rise) * -1), 0) scale(1); }
  55% { transform: translate3d(0, calc(var(--capsule-rise) * -1), 0) scale(1); }
}
```

Hide capsule `4` and `5` below `520px`, reduce the remaining capsule sizes and `--capsule-rise`, and add:

```css
@media (prefers-reduced-motion: reduce) {
  .taste-floating-capsule {
    animation: none;
  }
}
```

- [ ] **Step 5: Run focused and full tests to verify GREEN**

Run: `npm test -- tasteTestStartView.test.js`

Expected: all new tests PASS.

Run: `npm test`

Expected: all frontend tests PASS without warnings or errors.

- [ ] **Step 6: Run the production build**

Run: `npm run build`

Expected: Vite build completes successfully.

- [ ] **Step 7: Verify the rendered screen**

Open `/taste-test?restart=1` at desktop width and confirm five capsules stay at the edges, do not cover `GotYA World`, the machine, or `Start!`, and the start button remains clickable. Repeat below `520px` and confirm only three capsules display with no horizontal scrolling. Emulate reduced motion and confirm capsules remain stationary.

- [ ] **Step 8: Commit the tested implementation**

```bash
git add frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css
git commit -m "feat: animate taste start capsules"
```
