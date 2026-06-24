<script setup>
import { computed, ref } from 'vue'

import { useRecommendationStore } from '../stores/recommendations'
import '../assets/recommendations.css'


const recommendationStore = useRecommendationStore()
const tasteType = ref('')
const perType = ref(3)

const tastes = [
  { value: '', label: '최근 취향 결과 자동 사용' },
  { value: 'TREND', label: '유행 탑승형' },
  { value: 'MONGLE', label: '마음 몽글형' },
  { value: 'WORLD', label: '세계관 과몰입형' },
  { value: 'KNOWLEDGE', label: '지식 냠냠형' },
  { value: 'FESTIVAL', label: '축제 팔랑귀형' },
  { value: 'TOGETHER', label: '같이보기 찰떡형' },
]

const sections = computed(() => {
  const recommendations = recommendationStore.result?.recommendations || {}
  return [
    { key: 'book', title: '도서 추천', items: recommendations.book || [] },
    { key: 'movie', title: '영화 추천', items: recommendations.movie || [] },
    { key: 'culture', title: '문화 콘텐츠 추천', items: recommendations.culture || [] },
  ]
})

async function generate() {
  try {
    await recommendationStore.generateRecommendations({
      tasteType: tasteType.value,
      perType: perType.value,
    })
  } catch {
    // Store의 오류 메시지를 화면에 표시한다.
  }
}
</script>

<template>
  <main class="recommendation-page">
    <section class="recommendation-container">
      <header class="recommendation-header">
        <h1>AI 맞춤 추천</h1>
        <p>취향과 서비스 DB의 실제 콘텐츠를 바탕으로 도서·영화·문화를 추천합니다.</p>
      </header>

      <form class="recommendation-controls" @submit.prevent="generate">
        <label>
          추천 취향
          <select v-model="tasteType">
            <option v-for="taste in tastes" :key="taste.value" :value="taste.value">
              {{ taste.label }}
            </option>
          </select>
        </label>
        <label>
          유형별 추천 수
          <select v-model.number="perType">
            <option v-for="count in 5" :key="count" :value="count">{{ count }}개</option>
          </select>
        </label>
        <button type="submit" :disabled="recommendationStore.loading">
          {{ recommendationStore.loading ? '추천 생성 중...' : '맞춤 추천 받기' }}
        </button>
      </form>

      <p v-if="recommendationStore.error" class="recommendation-error">
        {{ recommendationStore.error }}
      </p>

      <template v-if="recommendationStore.result">
        <p v-if="recommendationStore.result.warning" class="recommendation-notice">
          {{ recommendationStore.result.warning }}
        </p>
        <div class="recommendation-profile">
          적용 취향: <strong>{{ recommendationStore.result.profile.taste_label }}</strong>
          <span v-if="recommendationStore.result.source === 'database_fallback'">
            · DB 안전 추천
          </span>
          <span v-else> · AI 생성 추천</span>
        </div>

        <div class="recommendation-sections">
          <section v-for="section in sections" :key="section.key" class="recommendation-section">
            <h2>{{ section.title }}</h2>
            <p v-if="section.items.length === 0" class="recommendation-empty">
              추천 가능한 콘텐츠가 없습니다. 먼저 전체 콘텐츠를 DB에 동기화해 주세요.
            </p>
            <div v-else class="recommendation-grid">
              <article v-for="item in section.items" :key="item.content_item_id" class="recommendation-card">
                <img :src="item.thumbnail_url" :alt="`${item.title} 이미지`" />
                <div class="recommendation-card-body">
                  <h3>{{ item.title }}</h3>
                  <p class="recommendation-reason">{{ item.reason }}</p>
                  <p v-if="item.summary" class="recommendation-summary">{{ item.summary }}</p>
                  <a
                    v-if="item.source_url"
                    class="recommendation-link"
                    :href="item.source_url"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    자세히 보기
                  </a>
                </div>
              </article>
            </div>
          </section>
        </div>
      </template>
    </section>
  </main>
</template>
