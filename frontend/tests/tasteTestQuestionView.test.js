import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const viewPath = new URL('../src/views/TasteTestQuestionView.vue', import.meta.url)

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

  assert.match(source, /:disabled="transitioning"/)
  assert.match(source, /onBeforeUnmount\(\(\) => autoAdvance\.clear\(\)\)/)
})
