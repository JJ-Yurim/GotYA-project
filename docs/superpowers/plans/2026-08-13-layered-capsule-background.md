# Layered Capsule Background Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the fixed capsule-filled start background with a clean pastel background plus independently animated capsule layers that are visibly moving.

**Architecture:** Create a non-destructive clean-background variant from the current art, then reuse the existing transparent capsule orb as eight absolutely positioned decorative layers. Vue owns the eight-layer markup and asset imports; CSS owns depth, color variation, animation, responsive reduction, and reduced-motion behavior.

**Tech Stack:** Vue 3, CSS keyframe animations, built-in ImageGen editing, Node.js test runner, Vite 6.

## Global Constraints

- Apply only to the fresh taste-test start screen.
- Keep the title, machine, and start button fixed and unobstructed.
- Show eight capsule layers on desktop and four on mobile.
- Keep the clean pastel fog, stars, lighting, and center negative space.
- Keep all decorative layers inaccessible and non-interactive.
- Stop capsule motion under `prefers-reduced-motion: reduce`.
- Preserve the original `taste-test-background.png` unchanged.

---

### Task 1: Clean background asset

**Files:**
- Reference: `frontend/src/assets/images/taste-test-background.png`
- Create: `frontend/src/assets/images/taste-test-background-clean.png`

**Interfaces:**
- Consumes: current 1672×941 pastel background composition
- Produces: same-aspect background with all gashapon capsules removed and the fog, stars, floor glow, and central empty area preserved

- [ ] **Step 1: Inspect the edit target**

Open `taste-test-background.png` at original resolution and confirm the invariant elements: white-pink fog, small four-point stars, soft floor glow, and empty center.

- [ ] **Step 2: Generate the edited background**

Use built-in ImageGen edit mode with this prompt:

```text
Use case: precise-object-edit
Asset type: full-width taste-test start-page background
Input image: the supplied image is the edit target
Primary request: remove every spherical gashapon capsule and every partial capsule from the image.
Invariants: preserve the exact 16:9 composition, white and blush-pink pastel fog, translucent cloud arcs, small four-point colored star decorations, soft floor glow, lighting direction, and large clean center area. Reconstruct the spaces behind removed capsules seamlessly.
Constraints: background only; no capsule machine, no text, no buttons, no new objects, no watermark.
```

- [ ] **Step 3: Save and inspect the project asset**

Copy the selected output to `frontend/src/assets/images/taste-test-background-clean.png`. Verify the aspect ratio remains approximately 16:9, all capsule silhouettes are absent, and no editing seams appear at the left, right, or bottom edges.

- [ ] **Step 4: Commit the asset**

```bash
git add frontend/src/assets/images/taste-test-background-clean.png
git commit -m "assets: add clean taste start background"
```

---

### Task 2: Eight independently moving capsule layers

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue`
- Modify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: `taste-test-background-clean.png` and `taste-floating-capsule-orb.png`
- Produces: `.taste-floating-capsule--1` through `--8`, desktop eight-capsule layout, mobile four-capsule layout, and `gotya-capsule-float`

- [ ] **Step 1: Write failing structure tests**

Add tests that assert the clean background import, exactly eight capsule layer elements, the absence of background drift, four mobile-hidden layers, and variable-driven motion:

```js
test('start screen uses a clean background with eight capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  assert.match(source, /taste-test-background-clean\.png/)
  assert.equal((source.match(/taste-floating-capsule--\d/g) || []).length, 8)
})

test('capsule layers float independently while the background stays fixed', async () => {
  const source = await readFile(stylePath, 'utf8')
  assert.doesNotMatch(source, /gotya-background-drift/)
  assert.match(source, /@keyframes gotya-capsule-float/)
  assert.match(source, /var\(--capsule-shift-x\)/)
  assert.match(source, /var\(--capsule-shift-y\)/)
})
```

- [ ] **Step 2: Run the focused test and verify RED**

Run: `node --test tests/tasteTestStartView.test.js`

Expected: FAIL because the current view imports the capsule-filled background, renders three capsules, and animates the background pseudo-layer.

- [ ] **Step 3: Update Vue assets and markup**

Import `taste-test-background-clean.png` as `tasteBackground`. Keep the existing decorative container with `aria-hidden="true"` and render eight image elements named `taste-floating-capsule--1` through `--8`, all with empty `alt` values.

- [ ] **Step 4: Make the background fixed**

Remove `gotya-background-drift` and its animation assignment. Render the clean background through the existing full-size pseudo-layer with `transform: none`, full opacity, no border, and no shadow.

- [ ] **Step 5: Define independent capsule motion**

Use one variable-driven keyframe:

```css
@keyframes gotya-capsule-float {
  from {
    transform: translate3d(0, 0, 0) rotate(var(--capsule-tilt));
  }
  to {
    transform: translate3d(var(--capsule-shift-x), var(--capsule-shift-y), 0)
      rotate(calc(var(--capsule-tilt) + var(--capsule-rotate)));
  }
}
```

Give all eight capsules explicit sizes, edge positions, hues, opacities, `5.5s` to `8s` durations, staggered negative delays, `20px` to `42px` vertical shifts, and smaller horizontal shifts. Place none inside the title, machine, or button zones.

- [ ] **Step 6: Add responsive and reduced-motion rules**

At `max-width: 520px`, hide capsules `--5` through `--8`, cap the remaining widths at `92px`, and keep them along the lower-left, lower-right, upper-left, and upper-right edges. Under reduced motion, set `.taste-floating-capsule { animation: none; }`.

- [ ] **Step 7: Run the focused test and verify GREEN**

Run: `node --test tests/tasteTestStartView.test.js`

Expected: all start-view tests PASS.

- [ ] **Step 8: Commit the implementation**

```bash
git add frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css
git commit -m "feat: animate layered taste background capsules"
```

---

### Task 3: Visual and production verification

**Files:**
- Verify: `frontend/src/views/TasteTestStartView.vue`
- Verify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: completed layered background
- Produces: verified desktop, mobile, test, and build evidence

- [ ] **Step 1: Verify desktop behavior**

At `2048×1152`, measure capsule positions twice with a two-second interval. Confirm eight capsules are visible, at least one moves by `10px` or more, title/machine/button overlap counts are zero, and `document.documentElement.scrollWidth === innerWidth`.

- [ ] **Step 2: Verify mobile behavior**

At `390×844`, confirm exactly four capsules are visible, no capsule covers the title/machine/button, and horizontal overflow is zero.

- [ ] **Step 3: Run the complete test suite**

Run: `npm.cmd test`

Expected: all tests PASS with zero failures.

- [ ] **Step 4: Run the production build**

Run: `npm.cmd run build`

Expected: Vite completes module transformation and exits with code 0.

- [ ] **Step 5: Commit any verification-driven adjustments**

```bash
git add frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css
git commit -m "fix: refine layered capsule layout"
```
