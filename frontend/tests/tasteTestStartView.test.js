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
  assert.match(
    source,
    /@media \(prefers-reduced-motion:\s*reduce\)[\s\S]*\.taste-floating-capsule\s*\{[^}]*animation:\s*none;/,
  )
})

test('mobile layout reduces the number of animated capsules', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(
    source,
    /@media \(max-width:\s*520px\)[\s\S]*\.taste-floating-capsule--4,[\s\S]*\.taste-floating-capsule--5\s*\{[^}]*display:\s*none;/,
  )
})
