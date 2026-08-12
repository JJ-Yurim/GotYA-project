import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestQuestionView.vue', import.meta.url)
const stylePath = new URL('../src/assets/taste-test.css', import.meta.url)

test('질문 화면은 상단 이전 버튼과 마지막 결과 버튼만 제공한다', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /class="question-back-button"/)
  assert.match(source, /aria-label="이전 질문"/)
  assert.match(source, /v-if="isLastQuestion"[\s\S]*결과 확인하기/)
  assert.doesNotMatch(source, />\s*다음 질문\s*</)
  assert.doesNotMatch(source, />\s*이전 질문\s*</)
})

test('응답 카드들은 자동 이동 중 추가 입력을 받지 않는다', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /:disabled="transitioning \|\| tasteTestStore\.submitting"/)
  assert.match(source, /onBeforeUnmount\(\(\) => autoAdvance\.clear\(\)\)/)
})

test('결과 제출 중에는 답변 변경과 이전 이동을 막는다', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /function chooseAnswer\(value\) \{\s+if \(transitioning\.value \|\| tasteTestStore\.submitting\) return/)
  assert.match(source, /async function goBack\(\) \{\s+if \(transitioning\.value \|\| tasteTestStore\.submitting\) return/)
  assert.match(source, /class="question-back-button"[\s\S]*:disabled="transitioning \|\| tasteTestStore\.submitting"/)
  assert.match(source, /class="answer-card"[\s\S]*:disabled="transitioning \|\| tasteTestStore\.submitting"/)
})

test('결과 액션은 단일 버튼 중앙 정렬 구조를 사용한다', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /\.taste-question-page \.question-actions \{\s+display: flex;\s+justify-content: center;/)
  assert.doesNotMatch(source, /\.taste-question-page \.question-actions \{[^}]*grid-template-columns/)
  assert.doesNotMatch(source, /\.taste-question-page \.question-actions \.taste-secondary-button/)
})

test('disabled answer cards do not receive hover feedback', async () => {
  const source = await readFile(stylePath, 'utf8')

  assert.match(source, /\.taste-question-page \.answer-card:hover:not\(:disabled\)\s*\{/)
  assert.match(source, /\.taste-question-page \.answer-card:disabled\s*\{\s*cursor:\s*default;/)
  assert.doesNotMatch(source, /\.taste-question-page \.answer-card:hover\s*\{/)
})
