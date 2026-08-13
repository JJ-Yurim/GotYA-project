import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)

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

test('decorative capsules move far enough to remain visible on large screens', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /--capsule-duration:\s*6\.5s;/)
  assert.match(source, /--capsule-duration:\s*7\.2s;/)
  assert.match(source, /--capsule-duration:\s*8s;/)
  assert.match(source, /--capsule-shift-x:\s*26px;/)
  assert.match(source, /--capsule-shift-y:\s*-34px;/)
  assert.match(
    source,
    /translate3d\(var\(--capsule-shift-x\),\s*var\(--capsule-shift-y\),\s*0\)/,
  )
})

test('animated background resets the generic hero decoration box', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /\.taste-main-page \.taste-start-hero::before\s*\{[^}]*width:\s*auto;[^}]*height:\s*auto;[^}]*border:\s*0;[^}]*border-radius:\s*0;[^}]*opacity:\s*1;[^}]*box-shadow:\s*none;/s,
  )
})

test('mobile layout hides the third animated capsule', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--3\s*\{[^}]*display:\s*none;/,
  )
})

test('reduced-motion mode stops background and capsule animation', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-main-page \.taste-start-hero::before,[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/,
  )
})
