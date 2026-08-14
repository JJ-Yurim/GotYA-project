import assert from 'node:assert/strict'
import { access, readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)
const staticBackgroundPath = new URL(
  '../src/assets/images/taste-test-background-static.png',
  import.meta.url,
)
const backgroundVideoPath = new URL(
  '../src/assets/videos/taste-test-capsules-loop.mp4',
  import.meta.url,
)

test('start screen renders the supplied video as an accessible looping background', async () => {
  const source = await readFile(viewPath, 'utf8')

  await access(backgroundVideoPath)
  assert.match(source, /taste-test-capsules-loop\.mp4/)
  assert.match(
    source,
    /<video[\s\S]*class="taste-background-video"[\s\S]*autoplay[\s\S]*muted[\s\S]*loop[\s\S]*playsinline[\s\S]*aria-hidden="true"[\s\S]*>/,
  )
  assert.match(source, /:poster="tasteBackground"/)
  assert.match(source, /:src="tasteBackgroundVideo"/)
})

test('background video covers the hero without intercepting controls', async () => {
  const css = await readFile(stylePath, 'utf8')

  assert.match(
    css,
    /\.taste-main-page \.taste-background-video\s*\{[^}]*position:\s*absolute;[^}]*inset:\s*0;[^}]*width:\s*100%;[^}]*height:\s*100%;[^}]*object-fit:\s*cover;[^}]*pointer-events:\s*none;/s,
  )
})

test('start screen uses the supplied static capsule background', async () => {
  const source = await readFile(viewPath, 'utf8')

  await access(staticBackgroundPath)
  assert.match(source, /taste-test-background-static\.png/)
  assert.match(source, /--taste-bg-image/)
})

test('start screen does not render separate animated capsule layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  const css = await readFile(stylePath, 'utf8')

  assert.doesNotMatch(source, /capsuleLayers/)
  assert.doesNotMatch(source, /floatingCapsule/)
  assert.doesNotMatch(source, /taste-floating-capsules/)
  assert.doesNotMatch(css, /gotya-capsule-bounce/)
  assert.doesNotMatch(css, /taste-floating-capsule/)
})

test('static background fills the hero without an overlay wash or animation', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /\.taste-main-page \.taste-start-hero::before\s*\{[^}]*background:\s*var\(--taste-bg-image\) center \/ cover no-repeat;[^}]*opacity:\s*1;/s,
  )
  assert.match(
    source,
    /\.taste-main-page \.taste-start-hero::after\s*\{[^}]*display:\s*none;/s,
  )
  assert.doesNotMatch(source, /gotya-background-drift/)
})

test('start click runs one machine sequence before routing to questions', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /const START_ANIMATION_MS = 2000/)
  assert.match(source, /const isStarting = ref\(false\)/)
  assert.match(source, /if \(isStarting\.value\) return/)
  assert.match(source, /isStarting\.value = true/)
  assert.match(source, /startTimer = window\.setTimeout\(async \(\) =>/)
  assert.match(source, /name: 'taste-test-questions'/)
  assert.match(source, /}, START_ANIMATION_MS\)/)
  assert.match(source, /:disabled="tasteTestStore\.loading \|\| isStarting"/)
})

test('machine sequence timer is cleared when the page unmounts', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /onBeforeUnmount/)
  assert.match(source, /window\.clearTimeout\(startTimer\)/)
})

test('start screen layers the crank and discharged capsule over the machine', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="taste-machine-stage"/)
  assert.match(source, /'taste-machine-stage--running': isStarting/)
  assert.match(source, /class="taste-machine-crank"[\s\S]*:src="tasteMachine"/)
  assert.match(source, /class="taste-machine-glow"/)
  assert.match(source, /class="taste-dispensed-capsule"/)
})

test('machine animation shakes, rotates the crank, and dispenses a capsule', async () => {
  const css = await readFile(stylePath, 'utf8')

  assert.match(css, /@keyframes taste-machine-shake/)
  assert.match(css, /@keyframes taste-crank-turn/)
  assert.match(css, /rotate\(360deg\)/)
  assert.match(css, /@keyframes taste-capsule-dispense/)
  assert.match(css, /\.taste-machine-stage--running \.taste-dispensed-capsule/)
})

test('machine overlays use the source image coordinate system', async () => {
  const css = await readFile(stylePath, 'utf8')

  assert.match(
    css,
    /\.taste-main-page \.taste-machine-stage\s*\{[^}]*width:\s*min\([^;]*calc\(\(100vh - 190px\) \* 1122 \/ 1402\)\);[^}]*aspect-ratio:\s*1122\s*\/\s*1402;/s,
  )
  assert.match(
    css,
    /\.taste-machine-crank\s*\{[^}]*inset:\s*0;[^}]*width:\s*100%;[^}]*clip-path:\s*circle\(10\.8% at 50% 66\.4%\);[^}]*transform-origin:\s*50% 66\.4%;/s,
  )
})
