<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { useTasteTestStore } from '../stores/tasteTest'
import '../assets/taste-test.css'


const router = useRouter()
const tasteTestStore = useTasteTestStore()
const currentIndex = ref(0)

const questions = computed(() => tasteTestStore.config?.questions || [])
const currentQuestion = computed(() => questions.value[currentIndex.value] || null)
const selectedAnswer = computed(() => {
  if (!currentQuestion.value || !tasteTestStore.hasAnswer(currentQuestion.value.question_id)) {
    return null
  }
  return tasteTestStore.answers[currentQuestion.value.question_id]
})
const progress = computed(() => {
  if (!questions.value.length) return 0
  return ((currentIndex.value + 1) / questions.value.length) * 100
})
const isLastQuestion = computed(() => currentIndex.value === questions.value.length - 1)

function chooseAnswer(value) {
  tasteTestStore.setAnswer(currentQuestion.value.question_id, value)
}

async function goBack() {
  if (currentIndex.value === 0) {
    await router.push({ name: 'taste-test-start' })
    return
  }
  currentIndex.value -= 1
}

async function goNext() {
  if (selectedAnswer.value === null) return
  if (!isLastQuestion.value) {
    currentIndex.value += 1
    return
  }

  try {
    await tasteTestStore.submitTest()
    await router.push({ name: 'recommendations' })
  } catch {
    // 저장소의 오류 메시지를 화면에 표시한다.
  }
}

onMounted(async () => {
  try {
    await tasteTestStore.fetchConfig()
    const unansweredIndex = questions.value.findIndex(
      (question) => !tasteTestStore.hasAnswer(question.question_id),
    )
    currentIndex.value = unansweredIndex === -1
      ? Math.max(questions.value.length - 1, 0)
      : unansweredIndex
  } catch {
    // 저장소의 오류 메시지를 화면에 표시한다.
  }
})
</script>

<template>
  <main class="taste-test-page taste-question-page">
    <section class="taste-shell taste-question-shell">
      <div v-if="tasteTestStore.loading" class="question-skeleton">
        <div></div>
        <div></div>
        <div></div>
        <p>질문을 불러오고 있어요…</p>
      </div>

      <p v-else-if="tasteTestStore.error && !currentQuestion" class="taste-error">
        {{ tasteTestStore.error }}
      </p>

      <template v-else-if="currentQuestion">
        <header class="question-header">
          <div>
            <span>문화 취향 테스트</span>
            <strong>{{ currentIndex + 1 }} / {{ questions.length }}</strong>
          </div>
          <div class="question-progress" aria-hidden="true">
            <span :style="{ width: `${progress}%` }"></span>
          </div>
        </header>

        <article class="question-card">
          <span class="question-number">QUESTION {{ currentIndex + 1 }}</span>
          <h1>{{ currentQuestion.question_text }}</h1>
          <p>오늘의 나와 더 가까운 답을 선택해 주세요.</p>

          <div class="answer-options">
            <button
              type="button"
              :class="{ selected: selectedAnswer === true }"
              @click="chooseAnswer(true)"
            >
              <strong>예</strong>
              <span>그런 편이에요</span>
            </button>
            <button
              type="button"
              :class="{ selected: selectedAnswer === false }"
              @click="chooseAnswer(false)"
            >
              <strong>아니오</strong>
              <span>그렇지 않아요</span>
            </button>
          </div>
        </article>

        <footer class="question-actions">
          <button type="button" class="taste-secondary-button" @click="goBack">
            이전
          </button>
          <button
            type="button"
            class="taste-primary-button"
            :disabled="selectedAnswer === null || tasteTestStore.submitting"
            @click="goNext"
          >
            <template v-if="tasteTestStore.submitting">결과를 분석하는 중…</template>
            <template v-else-if="isLastQuestion">결과 확인하기</template>
            <template v-else>다음 질문</template>
          </button>
        </footer>

        <p v-if="tasteTestStore.error" class="taste-error">
          {{ tasteTestStore.error }}
        </p>
      </template>
    </section>
  </main>
</template>
