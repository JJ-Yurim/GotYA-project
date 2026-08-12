# 취향 테스트 자동 이동 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 1~12번 질문은 답변 선택 후 300ms 뒤 자동 이동하고, 상단 이전 버튼과 마지막 질문의 결과 확인 버튼만 유지한다.

**Architecture:** 타이머의 중복 예약과 해제를 담당하는 작은 자동 이동 컨트롤러를 별도 모듈로 분리한다. Vue 화면은 답변 저장과 질문 인덱스 변경만 담당하며, 마지막 질문에서는 자동 이동을 예약하지 않고 기존 제출 흐름을 유지한다.

**Tech Stack:** Vue 3 Composition API, Pinia, Vue Router, Node.js 내장 테스트 러너, Vite

## Global Constraints

- 1~12번 질문의 자동 이동 지연은 정확히 300ms이다.
- 자동 이동 대기 중 답변 카드와 이전 버튼의 추가 입력을 막는다.
- 마지막 질문은 자동 제출하지 않고 `결과 확인하기` 버튼을 유지한다.
- 첫 질문의 이전 버튼은 취향 테스트 시작 화면으로 이동한다.
- 새로운 npm 패키지를 추가하지 않는다.
- 사용자에게 보이는 문구와 접근성 이름은 한글로 작성한다.

---

### Task 1: 자동 이동 타이머 컨트롤러

**Files:**
- Create: `frontend/src/utils/autoAdvance.js`
- Create: `frontend/tests/autoAdvance.test.js`
- Modify: `frontend/package.json`

**Interfaces:**
- Consumes: 브라우저의 `setTimeout(callback, delay)` 및 `clearTimeout(timerId)`와 같은 예약·취소 함수
- Produces: `AUTO_ADVANCE_DELAY_MS`, `createAutoAdvanceController({ schedule, cancel, delay })`
- Produces controller methods: `queue(onAdvance): boolean`, `clear(): void`, `isPending(): boolean`

- [ ] **Step 1: Node 내장 테스트 스크립트 추가**

`frontend/package.json`의 `scripts`에 다음 항목을 추가한다.

```json
"test": "node --test tests"
```

- [ ] **Step 2: 중복 이동과 취소를 재현하는 실패 테스트 작성**

`frontend/tests/autoAdvance.test.js`를 다음 내용으로 만든다.

```js
import assert from 'node:assert/strict'
import test from 'node:test'

import {
  AUTO_ADVANCE_DELAY_MS,
  createAutoAdvanceController,
} from '../src/utils/autoAdvance.js'

function createFakeTimer() {
  let callback = null
  let delay = null
  let cancelled = false

  return {
    schedule(nextCallback, nextDelay) {
      callback = nextCallback
      delay = nextDelay
      return 1
    },
    cancel(timerId) {
      assert.equal(timerId, 1)
      cancelled = true
    },
    run() {
      if (!cancelled) callback?.()
    },
    get scheduledDelay() {
      return delay
    },
  }
}

test('300ms 뒤 한 번만 다음 질문으로 이동한다', () => {
  const timer = createFakeTimer()
  const controller = createAutoAdvanceController(timer)
  let advances = 0

  assert.equal(controller.queue(() => { advances += 1 }), true)
  assert.equal(controller.queue(() => { advances += 1 }), false)
  assert.equal(controller.isPending(), true)
  assert.equal(timer.scheduledDelay, AUTO_ADVANCE_DELAY_MS)

  timer.run()

  assert.equal(advances, 1)
  assert.equal(controller.isPending(), false)
})

test('화면을 떠나면 예약된 이동을 취소한다', () => {
  const timer = createFakeTimer()
  const controller = createAutoAdvanceController(timer)
  let advances = 0

  controller.queue(() => { advances += 1 })
  controller.clear()
  timer.run()

  assert.equal(advances, 0)
  assert.equal(controller.isPending(), false)
})
```

- [ ] **Step 3: 테스트가 모듈 부재로 실패하는지 확인**

Run: `npm.cmd test`

Working directory: `frontend`

Expected: FAIL with `ERR_MODULE_NOT_FOUND` for `src/utils/autoAdvance.js`.

- [ ] **Step 4: 최소 자동 이동 컨트롤러 구현**

`frontend/src/utils/autoAdvance.js`를 다음 내용으로 만든다.

```js
export const AUTO_ADVANCE_DELAY_MS = 300

export function createAutoAdvanceController({
  schedule = setTimeout,
  cancel = clearTimeout,
  delay = AUTO_ADVANCE_DELAY_MS,
} = {}) {
  let timerId = null

  function queue(onAdvance) {
    if (timerId !== null) return false

    timerId = schedule(() => {
      timerId = null
      onAdvance()
    }, delay)
    return true
  }

  function clear() {
    if (timerId === null) return
    cancel(timerId)
    timerId = null
  }

  return {
    queue,
    clear,
    isPending: () => timerId !== null,
  }
}
```

- [ ] **Step 5: 컨트롤러 테스트 통과 확인**

Run: `npm.cmd test`

Working directory: `frontend`

Expected: 2 tests PASS, 0 failures.

- [ ] **Step 6: 컨트롤러 단위 커밋**

```powershell
git add -- frontend/package.json frontend/src/utils/autoAdvance.js frontend/tests/autoAdvance.test.js
git commit -m "test: add taste auto advance controller"
```

---

### Task 2: 질문 화면 자동 이동과 내비게이션 단순화

**Files:**
- Modify: `frontend/src/views/TasteTestQuestionView.vue`
- Modify: `frontend/src/assets/taste-test.css`
- Create: `frontend/tests/tasteTestQuestionView.test.js`

**Interfaces:**
- Consumes: `createAutoAdvanceController()`의 `queue`, `clear`, `isPending`
- Consumes: 기존 `tasteTestStore.setAnswer`, `tasteTestStore.submitTest`, `router.push`
- Produces: `transitioning` 반응형 상태, `chooseAnswer(value)` 자동 이동 동작, `goBack()` 이전 이동 동작

- [ ] **Step 1: 화면 계약 실패 테스트 작성**

`frontend/tests/tasteTestQuestionView.test.js`를 다음 내용으로 만든다.

```js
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

test('답변 카드는 자동 이동 중 추가 입력을 받지 않는다', async () => {
  const source = await readFile(viewPath, 'utf8')

  assert.match(source, /:disabled="transitioning"/)
  assert.match(source, /onBeforeUnmount\(\(\) => autoAdvance\.clear\(\)\)/)
})
```

- [ ] **Step 2: 화면 계약 테스트 실패 확인**

Run: `npm.cmd test`

Working directory: `frontend`

Expected: FAIL because `question-back-button`, `transitioning`, and conditional result action are absent.

- [ ] **Step 3: Vue 스크립트에 자동 이동 상태 연결**

`TasteTestQuestionView.vue`에서 Vue import에 `onBeforeUnmount`를 추가하고 자동 이동 컨트롤러를 가져온다.

```js
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { createAutoAdvanceController } from '../utils/autoAdvance'
```

상태와 컨트롤러를 선언한다.

```js
const transitioning = ref(false)
const autoAdvance = createAutoAdvanceController()
```

`chooseAnswer`와 `goBack`을 다음 동작으로 변경한다.

```js
function chooseAnswer(value) {
  if (transitioning.value) return

  tasteTestStore.setAnswer(currentQuestion.value.question_id, value)
  if (isLastQuestion.value) return

  transitioning.value = true
  autoAdvance.queue(() => {
    currentIndex.value += 1
    transitioning.value = false
  })
}

async function goBack() {
  if (transitioning.value) return
  if (currentIndex.value === 0) {
    await router.push({ name: 'taste-test-start' })
    return
  }
  currentIndex.value -= 1
}

onBeforeUnmount(() => autoAdvance.clear())
```

기존 `goNext`는 마지막 질문 제출만 담당하는 다음 함수로 교체하고, 마지막 질문 여부 검사는 템플릿의 조건부 렌더링으로 보장한다.

```js
async function submitResult() {
  if (selectedAnswer.value === null || tasteTestStore.submitting) return

  try {
    await tasteTestStore.submitTest()
    await router.push({ name: 'taste-test-recommendations' })
  } catch {
    // 제출 오류는 스토어의 기존 오류 메시지로 표시한다.
  }
}
```

- [ ] **Step 4: 템플릿을 상단 이전 버튼과 마지막 결과 버튼으로 변경**

`article.question-card`의 첫 자식으로 다음 버튼을 추가한다.

```vue
<button
  type="button"
  class="question-back-button"
  aria-label="이전 질문"
  :disabled="transitioning"
  @click="goBack"
>
  <span aria-hidden="true">←</span>
</button>
```

답변 카드에 자동 이동 중 비활성화를 추가한다.

```vue
:disabled="transitioning"
```

기존 두 버튼 footer는 마지막 질문에서만 표시되는 단일 결과 버튼으로 교체한다.

```vue
<footer v-if="isLastQuestion" class="question-actions question-result-action">
  <button
    type="button"
    class="taste-primary-button"
    :disabled="selectedAnswer === null || tasteTestStore.submitting"
    @click="submitResult"
  >
    <template v-if="tasteTestStore.submitting">결과 캡슐 여는 중</template>
    <template v-else>결과 확인하기</template>
  </button>
</footer>
```

- [ ] **Step 5: 상단 이전 버튼과 단일 결과 버튼 스타일 작성**

`taste-test.css`에 다음 스타일을 추가하고 기존 2열 `.question-actions` 규칙은 단일 버튼 중앙 정렬로 정리한다.

```css
.taste-question-page .question-back-button {
  position: absolute;
  top: 1.5rem;
  left: 1.5rem;
  z-index: 2;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 1px solid #dce4ee;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.9);
  color: var(--gotya-navy);
  font-size: 1.5rem;
  box-shadow: 0 10px 22px rgba(26, 31, 46, 0.06);
}

.taste-question-page .question-back-button:disabled {
  cursor: default;
  opacity: 0.45;
}

.taste-question-page .question-result-action {
  display: flex;
  justify-content: center;
  margin-top: 1.8rem;
}

.taste-question-page .question-result-action .taste-primary-button {
  width: min(100%, 260px);
}
```

- [ ] **Step 6: 화면 계약 및 컨트롤러 테스트 통과 확인**

Run: `npm.cmd test`

Working directory: `frontend`

Expected: 4 tests PASS, 0 failures.

- [ ] **Step 7: 질문 화면 단위 커밋**

```powershell
git add -- frontend/src/views/TasteTestQuestionView.vue frontend/src/assets/taste-test.css frontend/tests/tasteTestQuestionView.test.js
git commit -m "feat: auto advance taste questions"
```

---

### Task 3: 브라우저 동작 및 배포 검증

**Files:**
- Modify only if verification reveals a defect in Task 1 or Task 2 files.

**Interfaces:**
- Consumes: 완성된 취향 테스트 질문 화면
- Produces: 자동 이동, 이전 수정, 마지막 수동 제출에 대한 검증 증거

- [ ] **Step 1: 전체 프론트엔드 테스트 실행**

Run: `npm.cmd test`

Working directory: `frontend`

Expected: 4 tests PASS, 0 failures.

- [ ] **Step 2: 배포 빌드 실행**

Run: `npm.cmd run build`

Working directory: `frontend`

Expected: Vite build exits with code 0.

- [ ] **Step 3: 로컬 브라우저에서 1~12번 자동 이동 확인**

1. `/taste-test/questions`를 연다.
2. 1번 답변 하나를 선택한다.
3. 선택 상태가 표시된 뒤 약 300ms 후 2번으로 한 번만 이동하는지 확인한다.
4. 답변 카드를 빠르게 두 번 눌러도 질문이 한 단계만 이동하는지 확인한다.
5. 상단 `←`로 이전 질문에 돌아가 기존 선택값과 재선택 동작을 확인한다.

- [ ] **Step 4: 마지막 질문의 수동 결과 제출 확인**

1. 13번 질문으로 진행한다.
2. 답변 선택만으로 결과 화면으로 이동하지 않는지 확인한다.
3. `결과 확인하기` 버튼이 활성화되는지 확인한다.
4. 버튼을 눌렀을 때만 제출 및 추천 화면 이동이 실행되는지 확인한다.
5. 제출 API가 실패하면 13번 화면과 오류 메시지가 유지되는지 확인한다.

- [ ] **Step 5: 최종 상태 확인**

Run: `git status --short`

Expected: 빈 출력. 검증 중 수정이 필요했다면 해당 수정의 테스트를 먼저 추가하고 별도 커밋한다.
