<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import { useTasteTestStore } from '../stores/tasteTest'
import '../assets/taste-test.css'


const router = useRouter()
const tasteTestStore = useTasteTestStore()
const previousResult = computed(() => tasteTestStore.latestResult)
const previousScoreRows = computed(() => {
  if (!previousResult.value) return []
  const labels = Object.fromEntries(
    (tasteTestStore.config?.result_types || []).map((row) => [row.code, row.name]),
  )
  return Object.entries(previousResult.value.percentages).map(([code, percentage]) => ({
    code,
    label: labels[code] || code,
    percentage: Number(percentage),
  }))
})

async function beginTest() {
  try {
    await tasteTestStore.fetchConfig()
    tasteTestStore.startNewTest()
    await router.push({ name: 'taste-test-questions' })
  } catch {
    // 저장소의 오류 메시지를 화면에 표시한다.
  }
}

onMounted(() => {
  Promise.all([
    tasteTestStore.fetchConfig(),
    tasteTestStore.fetchLatestResult(),
  ]).catch(() => {})
})
</script>

<template>
  <main class="taste-test-page taste-start-page">
    <section class="taste-shell">
      <div v-if="previousResult" class="previous-taste-card">
        <div class="previous-taste-copy">
          <span class="taste-kicker">MY LAST TASTE</span>
          <p>이전에 확인한 나의 문화 취향</p>
          <h1>{{ previousResult.result.name }}</h1>
          <strong>{{ previousResult.result.subtitle }}</strong>
          <p>{{ previousResult.result.summary }}</p>
          <div class="result-keywords">
            <span
              v-for="keyword in previousResult.result.keywords.slice(0, 8)"
              :key="keyword"
            >
              #{{ keyword }}
            </span>
          </div>
        </div>

        <div class="previous-taste-scores">
          <h2>이전 취향 구성도</h2>
          <div v-for="row in previousScoreRows" :key="row.code" class="result-score-row">
            <div>
              <span>{{ row.label }}</span>
              <strong>{{ row.percentage.toFixed(1) }}%</strong>
            </div>
            <div class="result-score-track" aria-hidden="true">
              <span :style="{ width: `${row.percentage}%` }"></span>
            </div>
          </div>
        </div>

        <button
          type="button"
          class="taste-primary-button previous-retest-button"
          @click="beginTest"
        >
          다시 테스트하기
        </button>
      </div>

      <div v-else class="taste-start-hero">
        <span class="taste-kicker">CULTURE TASTE TEST</span>
        <h1>나는 어떤 문화 취향일까?</h1>
        <p>
          열 번의 간단한 선택으로 지금 나에게 잘 맞는 도서, 영화,
          문화생활의 방향을 발견해 보세요.
        </p>

        <div v-if="tasteTestStore.loading" class="taste-loading-card">
          테스트를 준비하고 있어요…
        </div>
        <p v-else-if="tasteTestStore.error" class="taste-error">
          {{ tasteTestStore.error }}
        </p>

        <button
          type="button"
          class="taste-primary-button"
          :disabled="tasteTestStore.loading"
          @click="beginTest"
        >
          취향 테스트 시작하기
        </button>
      </div>

      <div v-if="!previousResult" class="taste-intro-grid" aria-label="테스트 안내">
        <article>
          <strong>10</strong>
          <span>총 질문 수</span>
          <p>부담 없이 하나씩 답하면 돼요.</p>
        </article>
        <article>
          <strong>YES / NO</strong>
          <span>답변 방식</span>
          <p>가장 먼저 드는 느낌을 선택하세요.</p>
        </article>
        <article>
          <strong>6</strong>
          <span>문화 취향 유형</span>
          <p>여섯 취향의 구성도 함께 알려드려요.</p>
        </article>
      </div>

      <p v-if="!previousResult" class="taste-start-note">
        정답은 없습니다. 오래 고민하기보다 오늘의 마음에 가까운 답을 골라주세요.
      </p>
    </section>
  </main>
</template>
