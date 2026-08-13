# Bright Bouncy Capsules Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 취향 테스트 시작 화면을 더 하얗고 선명하게 보정하고, 배경 캡슐을 경쾌한 바운스 움직임으로 변경한다.

**Architecture:** 기존 Vue 마크업과 이미지 자산은 유지하고 `taste-test.css`의 시각 보정과 애니메이션만 수정한다. 정적 소스 테스트에서 배경 보정, 다단계 바운스, 캡슐별 주기 차이와 접근성 규칙을 고정한다.

**Tech Stack:** Vue 3, CSS keyframes, Node.js built-in test runner, Vite

## Global Constraints

- 제목, 캡슐 기계, Start 버튼의 크기와 위치를 변경하지 않는다.
- 데스크톱 캡슐 8개와 모바일 캡슐 4개를 유지한다.
- 기존 배경 및 캡슐 이미지 파일과 Vue 구조를 변경하지 않는다.
- `prefers-reduced-motion` 환경에서는 캡슐 애니메이션을 중지한다.

---

### Task 1: 밝은 배경과 경쾌한 바운스 계약

**Files:**
- Modify: `frontend/tests/tasteTestStartView.test.js`
- Modify: `frontend/src/assets/taste-test.css`

**Interfaces:**
- Consumes: `.taste-main-page .taste-start-hero::before`, `.taste-main-page .taste-start-hero::after`, `.taste-floating-capsule`, `@keyframes gotya-capsule-bounce`
- Produces: 테스트로 고정된 흰색 보정 레이어와 다단계 캡슐 바운스 CSS 계약

- [ ] **Step 1: 실패하는 테스트 작성**

`frontend/tests/tasteTestStartView.test.js`에 다음 검증을 추가한다.

```js
test('start background uses a bright white correction layer', async () => {
  const source = await readFile(cssPath, 'utf8')
  assert.match(source, /\.taste-main-page \.taste-start-hero::after\s*\{[^}]*background:\s*rgba\(255,\s*255,\s*255,\s*\.18\);/s)
  assert.match(source, /\.taste-main-page \.taste-start-hero::after\s*\{[^}]*pointer-events:\s*none;/s)
})

test('capsules use a multi-stage gravity bounce', async () => {
  const source = await readFile(cssPath, 'utf8')
  assert.match(source, /animation:\s*gotya-capsule-bounce/)
  assert.match(source, /@keyframes gotya-capsule-bounce\s*\{[\s\S]*0%,\s*100%[\s\S]*38%[\s\S]*58%[\s\S]*72%/)
  assert.doesNotMatch(source, /animation:\s*gotya-capsule-float/)
})

test('bouncy capsules are sharper and retain varied timing', async () => {
  const source = await readFile(cssPath, 'utf8')
  assert.match(source, /saturate\(var\(--capsule-saturation,\s*1\.08\)\)/)
  assert.doesNotMatch(source, /blur\(0\.6px\)/)
  const durations = [...source.matchAll(/--capsule-duration:\s*([\d.]+)s/g)].map((match) => match[1])
  assert.ok(new Set(durations).size >= 4)
})
```

- [ ] **Step 2: 테스트가 실패하는지 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="bright white|gravity bounce|sharper"`

Expected: 새 배경 보정과 바운스 규칙이 없어서 FAIL.

- [ ] **Step 3: 최소 CSS 구현**

`frontend/src/assets/taste-test.css`에서 다음을 적용한다.

```css
.taste-main-page .taste-start-hero::after {
  position: absolute;
  z-index: 0;
  inset: 0;
  display: block;
  background: rgba(255, 255, 255, .18);
  pointer-events: none;
  content: '';
}

.taste-main-page .taste-floating-capsule {
  filter:
    drop-shadow(0 12px 16px rgba(72, 92, 145, .12))
    hue-rotate(var(--capsule-hue, 0deg))
    saturate(var(--capsule-saturation, 1.08));
  animation: gotya-capsule-bounce var(--capsule-duration) cubic-bezier(.22, .72, .28, 1) infinite;
  animation-delay: var(--capsule-delay);
}

@keyframes gotya-capsule-bounce {
  0%, 100% {
    transform: translate3d(0, 0, 0) rotate(var(--capsule-tilt)) scaleY(.97);
  }
  38% {
    transform: translate3d(var(--capsule-shift-x), var(--capsule-shift-y), 0) rotate(calc(var(--capsule-tilt) + var(--capsule-rotate))) scaleY(1.03);
  }
  58% {
    transform: translate3d(calc(var(--capsule-shift-x) * .72), 4px, 0) rotate(var(--capsule-tilt)) scaleX(1.035) scaleY(.94);
  }
  72% {
    transform: translate3d(calc(var(--capsule-shift-x) * .35), -14px, 0) rotate(calc(var(--capsule-tilt) + 1deg)) scale(1);
  }
}
```

각 `.taste-floating-capsule--1`부터 `--8`까지의 `--capsule-opacity`는 `0.64` 이상, `--capsule-saturation`은 `0.98` 이상으로 올리고, `--capsule-duration`은 `2.6s`부터 `4.1s` 사이의 서로 다른 값 네 종류 이상을 사용한다. 현재 위치와 모바일 숨김 규칙은 유지한다.

- [ ] **Step 4: 집중 테스트 통과 확인**

Run: `cd frontend && npm.cmd test -- --test-name-pattern="bright white|gravity bounce|sharper"`

Expected: 새 테스트 3개 PASS.

- [ ] **Step 5: 전체 검증**

Run: `cd frontend && npm.cmd test`

Expected: 모든 테스트 PASS.

Run: `cd frontend && npm.cmd run build`

Expected: Vite production build 성공.

- [ ] **Step 6: 커밋**

```bash
git add frontend/tests/tasteTestStartView.test.js frontend/src/assets/taste-test.css
git commit -m "feat: brighten and bounce taste capsules"
```
