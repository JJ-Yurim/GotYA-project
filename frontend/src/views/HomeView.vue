<script setup>
import { computed, onMounted, ref } from 'vue'

import { useRecommendationStore } from '../stores/recommendations'
import gachaImage from '../../../UI 가이드 사진/가챠.png'


const recommendationStore = useRecommendationStore()
const selectedTaste = ref('')

const tasteOptions = [
  { value: 'TREND', label: '유행 탑승형' },
  { value: 'MONGLE', label: '마음 몽글형' },
  { value: 'WORLD', label: '세계관 과몰입형' },
  { value: 'KNOWLEDGE', label: '지식 냠냠형' },
  { value: 'FESTIVAL', label: '축제 팔랑귀형' },
  { value: 'TOGETHER', label: '같이보기 찰떡형' },
]

const recommendationSections = computed(() => {
  const recommendations = recommendationStore.result?.recommendations || {}
  return [
    {
      key: 'movie',
      title: '영화 콘텐츠 추천',
      eyebrow: 'MOVIE GOTYA',
      moreTo: '/movies',
      items: recommendations.movie || [],
      fallback: '🎬',
    },
    {
      key: 'book',
      title: '도서 콘텐츠 추천',
      eyebrow: 'BOOK GOTYA',
      moreTo: '/books',
      items: recommendations.book || [],
      fallback: '📚',
    },
    {
      key: 'culture',
      title: '문화 콘텐츠 추천',
      eyebrow: 'CULTURE GOTYA',
      moreTo: '/cultures',
      items: recommendations.culture || [],
      fallback: '🎟',
    },
  ]
})

function formatCompactDate(value) {
  if (!value) return ''
  const date = new Date(`${value}T00:00:00`)
  if (Number.isNaN(date.getTime())) return ''
  return new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
  }).format(date)
}

function itemMetaText(item, type) {
  if (type === 'culture') {
    const startDate = formatCompactDate(item.metadata?.start_date)
    const endDate = formatCompactDate(item.metadata?.end_date)
    if (startDate && endDate) return `${startDate} ~ ${endDate}`
    return startDate || endDate || '기간 미정'
  }

  const labels = type === 'movie'
    ? item.metadata?.genres
    : item.metadata?.categories

  return labels?.filter(Boolean).slice(0, 2).join(' · ') || (type === 'movie' ? '영화' : '도서')
}

async function loadRecommendations(tasteType = '') {
  selectedTaste.value = tasteType
  try {
    await recommendationStore.generateRecommendations({
      tasteType,
      perType: 10,
      enhance: false,
    })
  } catch {
    // 홈에서는 추천 실패 시 빈 섹션으로만 보여줍니다.
  }
}

function toggleTaste(tasteType) {
  const nextTasteType = selectedTaste.value === tasteType ? '' : tasteType
  void loadRecommendations(nextTasteType)
}

onMounted(() => {
  void loadRecommendations('')
})
</script>

<template>
  <main class="home-page">
    <section class="home-hero">
      <div class="home-copy">
        <p class="home-eyebrow">GOT YOUR ACTIVITY</p>
        <h1>
          무지성 릴스는 그만!<br>
          오늘의 도파민은 <span>GotYA</span>가 책임진다.
        </h1>
        <p class="home-description">
          오늘의 도파민,<br>
          GotYA로 뽑아봐!
        </p>
        <div class="home-actions">
          <RouterLink class="home-primary-link" to="/taste-test">
            오늘의 GotYA 뽑기
          </RouterLink>
          <RouterLink class="home-secondary-link" to="/taste-test/recommendations">
            GotYA 추천 둘러보기
          </RouterLink>
        </div>
      </div>

      <div class="gacha-stage" aria-hidden="true">
        <img :src="gachaImage" alt="">
      </div>
    </section>

    <section class="home-content-shell">
      <section class="taste-filter-section" aria-label="취향 추천 선택">
        <button
          v-for="taste in tasteOptions"
          :key="taste.value"
          type="button"
          class="taste-filter-button"
          :class="{ active: selectedTaste === taste.value }"
          @click="toggleTaste(taste.value)"
        >
          {{ taste.label }}
        </button>
      </section>

      <p v-if="recommendationStore.error" class="home-recommendation-state error">
        추천 콘텐츠를 불러오지 못했어요.
      </p>

      <section
        v-for="section in recommendationSections"
        :key="section.key"
        class="home-recommendation-section"
      >
        <div class="home-section-heading">
          <div>
            <p>{{ section.eyebrow }}</p>
            <h2>{{ section.title }}</h2>
          </div>
          <RouterLink :to="section.moreTo">
            더보기 <span aria-hidden="true">›</span>
          </RouterLink>
        </div>

        <div v-if="section.items.length" class="home-card-row">
          <article
            v-for="item in section.items.slice(0, 6)"
            :key="item.content_item_id"
            class="home-content-card"
          >
            <div class="home-card-poster">
              <img v-if="item.thumbnail_url" :src="item.thumbnail_url" :alt="`${item.title} 이미지`">
              <span v-else>{{ section.fallback }}</span>
            </div>
            <p>{{ itemMetaText(item, section.key) }}</p>
            <h3>{{ item.title }}</h3>
          </article>
        </div>

        <p v-else class="home-empty-row">
          아직 추천 가능한 콘텐츠가 없어요.
        </p>
      </section>
    </section>
  </main>
</template>

<style scoped>
.home-page {
  min-height: calc(100vh - 96px);
  padding: clamp(2rem, 4vw, 3rem) 0 5rem;
  background:
    linear-gradient(180deg, rgba(245, 246, 248, 0.92), rgba(255, 255, 255, 0.98)),
    #fff;
}

.home-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(360px, 0.82fr);
  align-items: center;
  gap: clamp(2rem, 5vw, 5rem);
  width: min(100% - 1.5rem, 1880px);
  margin: 0 auto;
  padding: clamp(2.7rem, 5vw, 4.6rem) clamp(2rem, 5vw, 4.4rem);
  border: 0;
  border-radius: 34px;
  background:
    radial-gradient(circle at 84% 10%, rgba(92, 207, 195, 0.24), transparent 21rem),
    radial-gradient(circle at 12% 96%, rgba(255, 127, 127, 0.15), transparent 18rem),
    rgba(255, 255, 255, 0.92);
  box-shadow: none;
}

.home-eyebrow {
  margin: 0 0 1rem;
  color: var(--gotya-mint-dark);
  font-size: 0.82rem;
  font-weight: 950;
  letter-spacing: 0.18em;
}

.home-copy {
  display: flex;
  flex-direction: column;
  min-height: clamp(480px, 52vw, 650px);
}

.home-copy h1 {
  max-width: 980px;
  margin: 0;
  color: var(--gotya-navy);
  font-size: clamp(3.4rem, 6.1vw, 7.1rem);
  line-height: 1.02;
  letter-spacing: -0.08em;
}

.home-copy h1 span {
  color: var(--gotya-mint-dark);
}

.home-description {
  margin: 1.6rem 0 0;
  color: #536176;
  font-size: clamp(1.05rem, 1.7vw, 1.35rem);
  font-weight: 820;
  line-height: 1.65;
}

.home-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: auto;
  padding-top: 2.5rem;
}

.home-primary-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 60px;
  border: 0;
  border-radius: var(--gotya-radius-button);
  padding: 0.98rem 1.65rem;
  color: var(--gotya-navy);
  background: var(--gotya-mint);
  box-shadow: none;
  font-weight: 920;
  text-decoration: none;
}

.home-primary-link:hover {
  transform: translateY(-3px);
}

.gacha-stage {
  display: grid;
  min-height: 620px;
  place-items: center;
}

.gacha-stage img {
  display: block;
  width: min(100%, 560px);
  filter: none;
}

.home-content-shell {
  display: grid;
  gap: 3rem;
  width: min(100% - 3rem, 1480px);
  margin: 2rem auto 0;
}

.taste-filter-section {
  display: flex;
  overflow-x: auto;
  gap: 0.8rem;
  padding: 0.25rem 0 0.5rem;
}

.taste-filter-button {
  flex: 0 0 auto;
  border: 0;
  border-radius: 999px;
  padding: 0.88rem 1.2rem;
  color: var(--gotya-navy);
  background: #fff;
  box-shadow: none;
  font-weight: 900;
  cursor: pointer;
}

.taste-filter-button:hover,
.taste-filter-button.active {
  border-color: transparent;
  background: var(--gotya-mint);
  transform: translateY(-2px);
}

.home-recommendation-state {
  margin: -1.4rem 0 -1.6rem;
  border-radius: 1.1rem;
  padding: 1rem 1.2rem;
  color: #536176;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: none;
}

.home-recommendation-state.error {
  color: #b42318;
  background: #fff0ef;
}

.home-recommendation-section {
  position: relative;
  border: 0;
  border-radius: 28px;
  padding: clamp(1.2rem, 3vw, 2rem);
  background: #fff;
  box-shadow: none;
}

.home-section-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.4rem;
}

.home-section-heading p {
  margin: 0 0 0.35rem;
  color: var(--gotya-mint-dark);
  font-size: 0.72rem;
  font-weight: 950;
  letter-spacing: 0.15em;
}

.home-section-heading h2 {
  margin: 0;
  color: var(--gotya-navy);
  font-size: clamp(1.45rem, 2.5vw, 2.2rem);
  letter-spacing: -0.045em;
}

.home-section-heading a {
  flex: 0 0 auto;
  color: #536176;
  font-weight: 900;
  text-decoration: none;
}

.home-section-heading a:hover {
  color: var(--gotya-mint-dark);
}

.home-card-row {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: clamp(1rem, 1.5vw, 1.35rem);
}

.home-content-card {
  min-width: 0;
}

.home-card-poster {
  display: grid;
  overflow: hidden;
  place-items: center;
  aspect-ratio: 3 / 4;
  border: 0;
  border-radius: 1.25rem;
  background: var(--gotya-gray);
  box-shadow: none;
  transition: transform 0.22s ease;
}

.home-content-card:hover .home-card-poster {
  transform: translateY(-5px) scale(1.015);
  box-shadow: none;
}

.home-card-poster img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.home-card-poster span {
  font-size: 2.4rem;
}

.home-content-card p {
  overflow: hidden;
  margin: 0.85rem 0 0.35rem;
  color: #667085;
  font-size: 0.84rem;
  font-weight: 800;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.home-content-card h3 {
  display: -webkit-box;
  overflow: hidden;
  margin: 0;
  color: var(--gotya-navy);
  font-size: 1.02rem;
  font-weight: 900;
  line-height: 1.35;
  letter-spacing: -0.025em;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.home-empty-row {
  margin: 0;
  border: 0;
  border-radius: 1.2rem;
  padding: 2rem 1rem;
  color: #667085;
  background: var(--gotya-gray);
  box-shadow: none;
  text-align: center;
}

@media (max-width: 1100px) {
  .home-card-row {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .home-page {
    padding-inline: 1rem;
  }

  .home-hero,
  .home-content-shell {
    width: 100%;
  }

  .home-hero {
    grid-template-columns: 1fr;
  }

  .home-copy {
    min-height: auto;
  }

  .gacha-stage {
    min-height: auto;
  }

  .gacha-stage img {
    width: min(100%, 420px);
  }
}

@media (max-width: 640px) {
  .home-card-row {
    display: flex;
    overflow-x: auto;
    padding-bottom: 0.5rem;
  }

  .home-content-card {
    flex: 0 0 170px;
  }
}

@media (max-width: 560px) {
  .home-page {
    padding-inline: 0.85rem;
  }

  .home-hero {
    padding: 1.4rem;
    border-radius: 24px;
  }

  .home-primary-link {
    width: 100%;
  }
}
</style>
