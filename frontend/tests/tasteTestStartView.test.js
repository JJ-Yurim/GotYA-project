import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)

test('start screen keeps eight focused data-driven capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="taste-floating-capsules"\s+aria-hidden="true"/)
  assert.match(source, /const capsuleLayers = \[/)
  assert.equal((source.match(/id:\s*\d+,/g) || []).length, 8)
  assert.match(source, /v-for="capsule in capsuleLayers"/)
  assert.match(source, /taste-test-background-empty\.png/)
  assert.match(source, /taste-floating-capsule-orb\.png/)
})

test('capsule layers bounce independently while the clean background stays fixed', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.doesNotMatch(source, /gotya-background-drift/)
  assert.match(source, /@keyframes gotya-capsule-bounce/)
  assert.match(source, /var\(--capsule-shift-x\)/)
  assert.match(source, /var\(--capsule-shift-y\)/)
  assert.match(source, /\.taste-floating-capsules\s*\{[^}]*pointer-events:\s*none;/s)
})

test('capsule layers have varied visible motion on large screens', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /'2\.6s'/)
  assert.match(source, /'4\.1s'/)
  assert.match(source, /'-52px'/)
  assert.match(source, /'--capsule-rotate'/)
})

test('empty background keeps its original color without a white wash', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /\.taste-main-page \.taste-start-hero::after\s*\{[^}]*display:\s*none;/s,
  )
  assert.doesNotMatch(source, /background:\s*rgba\(255,\s*255,\s*255,\s*\.18\)/)
})

test('capsules use a multi-stage gravity bounce', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /animation:\s*gotya-capsule-bounce/)
  assert.match(
    source,
    /@keyframes gotya-capsule-bounce\s*\{[\s\S]*0%,\s*100%[\s\S]*38%[\s\S]*58%[\s\S]*72%/,
  )
  assert.doesNotMatch(source, /animation:\s*gotya-capsule-float/)
})

test('bouncy capsules are sharper and retain varied timing', async () => {
  const source = await readFile(stylePath, 'utf8')
  const viewSource = await readFile(viewPath, 'utf8')

  assert.match(source, /saturate\(var\(--capsule-saturation,\s*1\.08\)\)/)
  assert.doesNotMatch(source, /blur\(0\.6px\)/)

  const durations = [...viewSource.matchAll(/'([\d.]+)s'/g)]
    .map((match) => match[1])
  assert.ok(new Set(durations).size >= 4)
})

test('clean background resets the generic hero decoration box', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /\.taste-main-page \.taste-start-hero::before\s*\{[^}]*width:\s*auto;[^}]*height:\s*auto;[^}]*border:\s*0;[^}]*border-radius:\s*0;[^}]*opacity:\s*1;[^}]*box-shadow:\s*none;/s,
  )
})

test('focused capsule layers keep front floor and air depth groups only', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /depth:\s*'floor'/)
  assert.match(source, /depth:\s*'air'/)
  assert.doesNotMatch(source, /depth:\s*'mid'/)
  assert.match(source, /`taste-floating-capsule--\$\{capsule\.depth\}`/)
})

test('mobile keeps four focused capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  const css = await readFile(stylePath, 'utf8')
  const mobileCount = (source.match(/mobile:\s*true/g) || []).length

  assert.equal(mobileCount, 4)
  assert.match(source, /'taste-floating-capsule--mobile': capsule\.mobile/)
  assert.match(
    css,
    /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule:not\(\.taste-floating-capsule--mobile\)\s*\{[^}]*display:\s*none;/,
  )
})

test('reduced-motion mode stops capsule animation', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/,
  )
})
