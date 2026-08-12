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

test('300ms 후 한 번만 다음 질문으로 이동한다', () => {
  const timer = createFakeTimer()
  const controller = createAutoAdvanceController(timer)
  let advances = 0

  assert.equal(controller.queue(() => { advances += 1 }), true)
  assert.equal(controller.queue(() => { advances += 1 }), false)
  assert.equal(controller.isPending(), true)
  assert.equal(AUTO_ADVANCE_DELAY_MS, 300)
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
