# Integrated Background Capsules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the sharp bouncing foreground capsules with three softly drifting closed capsule orbs that visually move with the existing background.

**Architecture:** Generate one transparent closed spherical capsule asset from the existing background style and reuse it with restrained color filters. Move the background through a transform-only pseudo-layer while three decorative capsule elements drift in the same general direction. `TasteTestStartView.vue` owns decorative markup and `taste-test.css` owns compositing, timing, responsive reduction, and reduced-motion behavior.

**Tech Stack:** Vue 3 single-file components, CSS transform animations, ImageGen raster asset generation, Node.js built-in test runner, Vite 6.

## Global Constraints

- Apply only to the fresh taste-test start screen.
- Keep the existing background colors and the machine, title, and button layout.
- Do not include lever rotation or capsule-dispensing video.
- Remove the current small, sharp, open-capsule animation.
- Show three closed spherical capsules on desktop and two on mobile.
- Limit background scale movement to 1.5%.
- Decorative layers must not receive pointer input and must be hidden from the accessibility tree.
- Stop both background and capsule animation under `prefers-reduced-motion: reduce`.

---

### Task 1: Background-matched capsule orb asset

**Files:**
- Reference: `frontend/src/assets/images/taste-test-background.png`
- Create: `frontend/src/assets/images/taste-floating-capsule-orb.png`

**Interfaces:**
- Consumes: the pastel glass capsule material, lighting direction, diagonal band, and translucency visible in `taste-test-background.png`
- Produces: one centered transparent PNG containing a fully closed spherical capsule orb with no floor, text, sparkles, or surrounding scenery

- [ ] **Step 1: Generate the transparent orb asset**

Use the `imagegen` skill with `taste-test-background.png` as the reference image and this prompt:

```text
Create one isolated fully closed spherical gashapon capsule orb that exactly matches the reference background's soft pastel 3D style. Use a translucent glass upper shell, a pale blue lower shell, the same diagonal capsule band, broad soft white highlights from the upper left, low contrast, gentle bloom, and slightly hazy atmospheric rendering. Center the entire orb with generous transparent padding. Transparent background only. No open lid, no machine, no floor, no cast shadow, no sparkles, no text, no additional objects. Square PNG.
```

- [ ] **Step 2: Inspect the generated asset**

Open `taste-floating-capsule-orb.png` and verify all of these visual conditions:

- The silhouette is a complete sphere rather than an open half capsule.
- The diagonal band matches the existing large background capsules.
- The background is transparent through the corners.
- Highlights are broad and soft rather than sharp.
- No floor shadow, text, sparkles, or extra objects are present.

- [ ] **Step 3: Commit the approved visual asset**

```bash
git add frontend/src/assets/images/taste-floating-capsule-orb.png
git commit -m "assets: add background-matched capsule orb"
```

---

### Task 2: Synchronized background and capsule motion

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/views/TasteTestStartView.vue:5-10,105-126`
- Modify: `frontend/src/assets/taste-test.css:27-180,1034-1085`

**Interfaces:**
- Consumes: `taste-floating-capsule-orb.png` from Task 1
- Produces: three `.taste-floating-capsule` elements, `gotya-background-drift`, `gotya-capsule-drift`, mobile two-capsule layout, and combined reduced-motion behavior

- [ ] **Step 1: Replace the existing tests with failing revised behavior tests**

Update `frontend/tests/tasteTestStartView.test.js` to assert the revised contract:

```js
test('fresh start screen renders three inaccessible background-matched capsules', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="taste-floating-capsules"\s+aria-hidden="true"/)
  assert.equal((source.match(/taste-floating-capsule--\d/g) || []).length, 3)
  assert.match(source, /taste-floating-capsule-orb\.png/)
  assert.doesNotMatch(source, /taste-progress-capsules\/closed-13\.png/)
})

test('background and decorative capsules use synchronized low-motion animation', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /@keyframes gotya-background-drift/)
  assert.match(source, /@keyframes gotya-capsule-drift/)
  assert.match(source, /scale\(1\.015\)/)
  assert.match(source, /\.taste-floating-capsules\s*\{[^}]*pointer-events:\s*none;/s)
})

test('mobile and reduced-motion rules reduce visual activity', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--3\s*\{[^}]*display:\s*none;/)
  assert.match(source, /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-main-page \.taste-start-hero::before,[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/)
})
```

- [ ] **Step 2: Run the focused test and verify RED**

Run: `node --test tests/tasteTestStartView.test.js`

Expected: FAIL because the current view renders five capsules from `closed-13.png`, has no background drift keyframes, and hides capsules four and five on mobile.

- [ ] **Step 3: Replace the capsule import and markup**

In `TasteTestStartView.vue`, import `taste-floating-capsule-orb.png` as `floatingCapsule`. Keep the decorative container but render only elements `--1`, `--2`, and `--3` using the new asset.

```vue
<div class="taste-floating-capsules" aria-hidden="true">
  <img class="taste-floating-capsule taste-floating-capsule--1" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--2" :src="floatingCapsule" alt="">
  <img class="taste-floating-capsule taste-floating-capsule--3" :src="floatingCapsule" alt="">
</div>
```

- [ ] **Step 4: Move the background into a transform-only pseudo-layer**

Keep `--taste-bg-image` on `.taste-start-hero`, remove its direct `background-image`, and render it through `.taste-main-page .taste-start-hero::before`:

```css
.taste-main-page .taste-start-hero::before {
  position: absolute;
  z-index: 0;
  inset: -1.5%;
  display: block;
  background: var(--taste-bg-image) center / cover no-repeat;
  content: '';
  animation: gotya-background-drift 22s ease-in-out infinite alternate;
  transform-origin: center;
  will-change: transform;
}

@keyframes gotya-background-drift {
  from { transform: translate3d(-0.35%, 0, 0) scale(1); }
  to { transform: translate3d(0.35%, -0.3%, 0) scale(1.015); }
}
```

- [ ] **Step 5: Replace bounce styles with integrated drift styles**

Give the three capsules desktop sizes between `130px` and `190px`, opacity between `0.28` and `0.42`, `blur(0.6px)`, restrained hue filters, no strong drop shadow, and durations between 9 and 12 seconds. Place them at the far left, far right, and lower-right background zones. Use:

```css
@keyframes gotya-capsule-drift {
  from { transform: translate3d(0, 0, 0) rotate(var(--capsule-tilt)); }
  to { transform: translate3d(10px, -14px, 0) rotate(calc(var(--capsule-tilt) + 2deg)); }
}
```

Set the capsule container above the background pseudo-layer but below the machine, title, and button. Keep `pointer-events: none`.

- [ ] **Step 6: Add mobile and reduced-motion rules**

Below `520px`, hide `.taste-floating-capsule--3`, keep the remaining two below the machine, cap their width at `92px`, and reduce opacity. Replace the current reduced-motion rule with:

```css
@media (prefers-reduced-motion: reduce) {
  .taste-main-page .taste-start-hero::before,
  .taste-floating-capsule {
    animation: none;
  }
}
```

- [ ] **Step 7: Run focused and full tests**

Run: `node --test tests/tasteTestStartView.test.js`

Expected: 3 tests PASS.

Run: `npm.cmd test`

Expected: 10 tests PASS with 0 failures.

- [ ] **Step 8: Run the production build**

Run: `npm.cmd run build`

Expected: Vite transforms all modules and exits with code 0.

- [ ] **Step 9: Verify the rendered desktop and mobile screens**

At `1440x900`, verify three closed spherical capsules blend into the scene, the background and capsules move slowly in the same general direction, overlap counts against the title, machine, and button are all zero, and horizontal overflow is zero. At `390x844`, verify two capsules display below the machine with the same zero-overlap and zero-overflow conditions. Confirm `Start!` remains enabled.

- [ ] **Step 10: Commit the tested implementation**

```bash
git add frontend/tests/tasteTestStartView.test.js frontend/src/views/TasteTestStartView.vue frontend/src/assets/taste-test.css
git commit -m "feat: blend animated capsules with start background"
```
