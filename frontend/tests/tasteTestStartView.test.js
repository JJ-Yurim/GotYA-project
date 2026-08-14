import assert from 'node:assert/strict'
import { access, readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)
const integratedPosterPath = new URL(
  '../src/assets/images/taste-start-loop-reference.png',
  import.meta.url,
)
const integratedVideoPath = new URL(
  '../src/assets/videos/taste-start-integrated-loop.mp4',
  import.meta.url,
)

test('start screen renders the integrated scene as one accessible looping video', async () => {
  const source = await readFile(viewPath, 'utf8')

  await access(integratedVideoPath)
  await access(integratedPosterPath)
  assert.match(source, /taste-start-integrated-loop\.mp4/)
  assert.match(source, /taste-start-loop-reference\.png/)
  assert.match(
    source,
    /<video[\s\S]*class="taste-background-video"[\s\S]*autoplay[\s\S]*muted[\s\S]*loop[\s\S]*playsinline[\s\S]*aria-hidden="true"[\s\S]*>/,
  )
  assert.match(source, /:poster="tasteStartPoster"/)
  assert.match(source, /:src="tasteStartVideo"/)
})

test('background video covers the hero without intercepting controls', async () => {
  const css = await readFile(stylePath, 'utf8')

  assert.match(
    css,
    /\.taste-main-page \.taste-background-video\s*\{[^}]*position:\s*absolute;[^}]*inset:\s*0;[^}]*width:\s*100%;[^}]*height:\s*100%;[^}]*object-fit:\s*cover;[^}]*pointer-events:\s*none;/s,
  )
})

test('start screen uses the integrated scene as its static fallback', async () => {
  const source = await readFile(viewPath, 'utf8')

  await access(integratedPosterPath)
  assert.match(source, /taste-start-loop-reference\.png/)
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

test('start click routes directly to questions without a second machine sequence', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /async function beginTest\(\)/)
  assert.match(source, /tasteTestStore\.startNewTest\(\)[\s\S]*await router\.push\(\{ name: 'taste-test-questions' \}\)/)
  assert.match(source, /name: 'taste-test-questions'/)
  assert.match(source, /:disabled="tasteTestStore\.loading"/)
  assert.doesNotMatch(source, /START_ANIMATION_MS|isStarting|startTimer|setTimeout/)
})

test('start screen does not render separate machine animation layers', async () => {
  const source = await readFile(viewPath, 'utf8')
  const css = await readFile(stylePath, 'utf8')

  assert.doesNotMatch(source, /tasteMachine|taste-machine-stage|taste-machine-crank|taste-machine-glow|taste-dispensed-capsule/)
  assert.doesNotMatch(css, /taste-machine-stage|taste-machine-crank|taste-machine-glow|taste-dispensed-capsule/)
})

test('reduced motion shows the integrated poster instead of playing the video', async () => {
  const css = await readFile(stylePath, 'utf8')

  assert.match(
    css,
    /@media \(prefers-reduced-motion: reduce\)[\s\S]*\.taste-main-page \.taste-background-video\s*\{[^}]*display:\s*none;/s,
  )
})
