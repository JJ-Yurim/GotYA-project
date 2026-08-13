import assert from 'node:assert/strict'
import { access, readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestStartView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)
const staticBackgroundPath = new URL(
  '../src/assets/images/taste-test-background-static.png',
  import.meta.url,
)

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
