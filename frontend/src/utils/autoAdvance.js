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
