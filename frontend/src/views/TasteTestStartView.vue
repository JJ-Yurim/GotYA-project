<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import { useTasteTestStore } from '../stores/tasteTest'
import '../assets/taste-test.css'


const router = useRouter()
const tasteTestStore = useTasteTestStore()
const previousResult = computed(() => tasteTestStore.latestResult)
const previousAxisRows = computed(() => previousResult.value?.axis_percentages || [])

async function beginTest() {
  try {
    tasteTestStore.startNewTest()
    await router.push({ name: 'taste-test-questions' })
  } catch {
    // 라우터 이동 오류는 화면에서 별도 처리하지 않습니다.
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
        <div class="result-capsule-visual" aria-hidden="true">
          <span class="gotya-capsule movie"></span>
          <span class="gotya-capsule book"></span>
        </div>

        <div class="previous-taste-copy">
          <span class="taste-kicker">MY LAST GOTYA</span>
          <p>이전에 뽑은 나의 문화 취향</p>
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
          <h2>나의 취향 구성도</h2>
          <div v-for="row in previousAxisRows" :key="row.key" class="result-score-row">
            <div>
              <span>{{ row.left_label }}</span>
              <strong>{{ Number(row.left_percentage).toFixed(1) }}%</strong>
            </div>
            <div class="result-score-track" aria-hidden="true">
              <span :style="{ width: `${row.left_percentage}%` }"></span>
            </div>
            <div>
              <span>{{ row.right_label }}</span>
              <strong>{{ Number(row.right_percentage).toFixed(1) }}%</strong>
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
        <div class="claw-track" aria-hidden="true">
          <span></span>
        </div>

        <span class="taste-kicker">취향 GotYA</span>
        <h1>오늘의 취향을<br>가챠처럼 뽑아볼까요?</h1>
        <p>
          15개의 상황 질문에 답하면 지금 당신에게 어울리는 도서, 영화,
          문화생활 취향을 GotYA가 뽑아드려요.
        </p>

        <div class="taste-gacha-center" aria-hidden="true">
          <div class="gotya-gacha-visual">
            <div class="gotya-gacha-window">
              <span class="gotya-capsule movie"></span>
              <span class="gotya-capsule book"></span>
              <span class="gotya-capsule culture"></span>
              <span class="gotya-capsule music"></span>
            </div>
            <div class="gotya-gacha-button-panel">
              <strong>GotYA</strong>
              <i>PUSH</i>
            </div>
          </div>
        </div>

        <div v-if="tasteTestStore.loading" class="taste-loading-card">
          취향 캡슐을 준비하고 있어요.
        </div>
        <p v-else-if="tasteTestStore.error" class="taste-error">
          {{ tasteTestStore.error }}
        </p>

        <button
          type="button"
          class="taste-primary-button taste-gacha-start-button"
          :disabled="tasteTestStore.loading"
          @click="beginTest"
        >
          당신의 취향은?
        </button>
      </div>

      <div v-if="!previousResult" class="taste-intro-grid" aria-label="테스트 안내">
        <article>
          <strong>15</strong>
          <span>상황 질문</span>
          <p>짧지만 깊이 있는 장면 선택으로 취향을 읽어요.</p>
        </article>
        <article>
          <strong>A / B</strong>
          <span>둘 중 선택</span>
          <p>정답은 없어요. 더 끌리는 장면을 고르면 됩니다.</p>
        </article>
        <article>
          <strong>6</strong>
          <span>취향 유형</span>
          <p>캡슐을 열면 나의 문화 취향과 추천 콘텐츠가 나와요.</p>
        </article>
      </div>

      <p v-if="!previousResult" class="taste-start-note">
        정답은 없습니다. 오래 고민하기보다 오늘의 마음에 가까운 선택을 골라주세요.
      </p>
    </section>
  </main>
</template>
