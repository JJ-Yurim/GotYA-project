import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)

test('start screen uses the full capsule background with six airborne layers', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="taste-floating-capsules"\s+aria-hidden="true"/)
  assert.equal((source.match(/taste-floating-capsule--\d/g) || []).length, 6)
  assert.match(source, /taste-test-background-full\.png/)
  assert.doesNotMatch(source, /taste-test-background-clean\.png/)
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
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /--capsule-duration:\s*2\.6s;/)
  assert.match(source, /--capsule-duration:\s*4\.1s;/)
  assert.match(source, /--capsule-shift-y:\s*-42px;/)
  assert.match(source, /--capsule-rotate:/)
})

test('full background keeps its original color without a white wash', async () => {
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

  assert.match(source, /saturate\(var\(--capsule-saturation,\s*1\.08\)\)/)
  assert.doesNotMatch(source, /blur\(0\.6px\)/)

  const durations = [...source.matchAll(/--capsule-duration:\s*([\d.]+)s/g)]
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

test('mobile layout keeps four capsule layers', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--5,[\s\S]*\.taste-floating-capsule--6\s*\{[^}]*display:\s*none;/,
  )
  assert.match(source, /\.taste-floating-capsule--1\s*\{[^}]*left:\s*-16%;/s)
  assert.match(source, /\.taste-floating-capsule--2\s*\{[^}]*right:\s*-16%;/s)
})

test('desktop keeps six airborne capsules and mobile keeps four', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /\.taste-floating-capsule--6\s*\{/)
  assert.doesNotMatch(source, /\.taste-floating-capsule--7\s*\{/)
  assert.match(
    source,
    /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--5,[\s\S]*\.taste-floating-capsule--6\s*\{[^}]*display:\s*none;/,
  )
})

test('reduced-motion mode stops capsule animation', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/,
  )
})
