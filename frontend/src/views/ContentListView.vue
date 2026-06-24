<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import { useAuthStore } from '../stores/auth'
import { useContentsStore } from '../stores/contents'
import { useRecommendationStore } from '../stores/recommendations'
import { loadKakaoMap } from '../utils/loadKakaoMap'
import CultureMap from '../components/CultureMap.vue'
import '../assets/contents.css'


const props = defineProps({
  contentType: {
    type: String,
    required: true,
    validator: (value) => ['movies', 'books', 'cultures'].includes(value),
  },
})

const authStore = useAuthStore()
const contentStore = useContentsStore()
const recommendationStore = useRecommendationStore()

const search = ref('')
const appliedSearch = ref('')
const sort = ref('popular')
const selectedCategory = ref('')
const page = ref(1)
const sentinel = ref(null)
const modalOpen = ref(false)
let observer = null

const pageConfigs = {
  movies: {
    label: '영화',
    description: '지금 마음에 맞는 영화를 발견해 보세요.',
    icon: '🎬',
    recommendationKey: 'movie',
    categoryParam: 'genre',
    categories: [
      [28, '액션'], [12, '모험'], [16, '애니메이션'], [35, '코미디'], [80, '범죄'],
      [99, '다큐멘터리'], [18, '드라마'], [10751, '가족'], [14, '판타지'], [36, '역사'],
      [27, '공포'], [10402, '음악'], [9648, '미스터리'], [10749, '로맨스'], [878, 'SF'],
      [53, '스릴러'], [10752, '전쟁'], [37, '서부'],
    ],
  },
  books: {
    label: '도서',
    description: '오래 곁에 둘 이야기를 골라보세요.',
    icon: '📚',
    recommendationKey: 'book',
    categoryParam: 'category',
    categories: [
      [55890, '건강/취미'], [170, '경제경영'], [987, '과학'], [2551, '만화/라이트노벨'],
      [798, '사회과학'], [1, '소설/시/희곡'], [13789, '어린이'], [55889, '에세이'],
      [1196, '여행'], [74, '역사'], [517, '예술/대중문화'], [1322, '외국어'],
      [1230, '요리/살림'], [7600, '유아'], [656, '인문학'], [336, '자기계발'],
      [1238, '종교/역학'], [1137, '청소년'], [351, '컴퓨터/모바일'],
    ],
  },
  cultures: {
    label: '문화생활',
    description: '오늘 나가서 즐길 행사를 찾아보세요.',
    icon: '🎟️',
    recommendationKey: 'culture',
    categoryParam: 'main_category',
    categories: [
      ['공연', '공연'], ['전시', '전시'], ['교육·체험', '교육·체험'],
      ['축제·행사', '축제·행사'], ['가족·아동', '가족·아동'], ['스포츠·기타', '스포츠·기타'],
    ],
  },
}

const config = computed(() => pageConfigs[props.contentType])
const recommendedItems = computed(() => (
  recommendationStore.result?.recommendations?.[config.value.recommendationKey] || []
))
const cultureRegionTotal = computed(() => contentStore.regionSummaries.reduce(
  (total, region) => total + region.count,
  0,
))
const rankingItems = computed(() => contentStore.popularItems[props.contentType] || [])
const sortOptions = computed(() => props.contentType === 'cultures'
  ? [
      { value: 'ending', label: '마감 임박순' },
      { value: 'upcoming', label: '시작일순' },
      { value: 'latest', label: '최근 시작순' },
    ]
  : [
      { value: 'popular', label: '인기순' },
      { value: 'latest', label: '최신순' },
      { value: 'rating', label: '평점순' },
    ])

function itemId(item) {
  if (props.contentType === 'movies') return item.tmdb_id
  if (props.contentType === 'books') return item.item_id
  return item.seq
}

function recommendationId(item) {
  if (props.contentType === 'movies') return item.metadata?.tmdb_id
  if (props.contentType === 'books') return item.metadata?.aladin_item_id
  return item.metadata?.seq
}

function tags(item) {
  if (props.contentType === 'movies') return item.genres?.map((genre) => genre.name) || []
  if (props.contentType === 'books') return item.categories?.map((category) => category.name) || []
  return [item.main_category, item.sub_category].filter(Boolean)
}

function itemMeta(item) {
  if (props.contentType === 'movies') {
    return [item.release_date?.slice(0, 4), item.vote_average != null ? `★ ${item.vote_average.toFixed(1)}` : null]
  }
  if (props.contentType === 'books') return [item.author, item.publisher]
  return [formatDate(item.start_date), item.place?.place_name]
}

function formatDate(value) {
  if (!value) return '-'
  return new Intl.DateTimeFormat('ko-KR').format(new Date(`${value}T00:00:00`))
}

function queryParams(targetPage = 1) {
  const params = { page: targetPage, page_size: 20, sort: sort.value }
  if (appliedSearch.value) params.search = appliedSearch.value
  if (selectedCategory.value !== '') {
    params[config.value.categoryParam] = selectedCategory.value
  }
  return params
}

async function loadInitial() {
  page.value = 1
  try {
    await contentStore.fetchItems(props.contentType, queryParams(), false)
  } catch {
    // 오류 문구는 스토어에서 관리한다.
  }
}

async function loadMore() {
  if (contentStore.loading || !contentStore.next) return
  const nextPage = page.value + 1
  try {
    await contentStore.fetchItems(props.contentType, queryParams(nextPage), true)
    page.value = nextPage
  } catch {
    // 오류 문구는 스토어에서 관리한다.
  }
}

async function applySearch() {
  appliedSearch.value = search.value.trim()
  await loadInitial()
}

async function selectCategory(value) {
  if (selectedCategory.value === value) return
  selectedCategory.value = value
  await loadInitial()
}

async function selectMapRegion(area, category = '') {
  try {
    await contentStore.fetchCultureMapItems({
      area,
      ...(category ? { main_category: category } : {}),
    })
  } catch {
    // 지도 영역 안에서 API 오류 상태를 표시한다.
  }
}

async function selectMapCategory(category, area) {
  const params = category ? { main_category: category } : {}
  const tasks = [contentStore.fetchCultureRegionSummaries(params)]
  if (area) tasks.push(selectMapRegion(area, category))
  await Promise.allSettled(tasks)
}

async function openDetailById(id) {
  modalOpen.value = true
  document.body.classList.add('modal-lock')
  try {
    await contentStore.fetchDetail(props.contentType, id)
  } catch {
    // 팝업 내부에서 오류를 표시한다.
  }
}

function closeDetail() {
  modalOpen.value = false
  contentStore.clearDetail()
  document.body.classList.remove('modal-lock')
}

function onKeydown(event) {
  if (event.key === 'Escape' && modalOpen.value) closeDetail()
}

async function preparePage() {
  search.value = ''
  appliedSearch.value = ''
  selectedCategory.value = ''
  sort.value = props.contentType === 'cultures' ? 'ending' : 'popular'
  closeDetail()
  const tasks = [loadInitial()]
  if (props.contentType !== 'cultures') tasks.push(contentStore.fetchPopular(props.contentType))
  if (props.contentType === 'cultures') {
    tasks.push(contentStore.fetchCultureRegionSummaries())
    loadKakaoMap().catch(() => {
      // 지도 화면에서 오류와 재시도 버튼을 표시한다.
    })
  }
  await Promise.allSettled(tasks)
}

async function loadTasteRecommendations() {
  if (!authStore.isAuthenticated || recommendationStore.result || recommendationStore.loading) return
  try {
    await recommendationStore.generateRecommendations({ perType: 6 })
  } catch {
    // 취향 결과가 없거나 생성에 실패한 경우 안내 문구를 표시한다.
  }
}

watch(() => props.contentType, preparePage)

onMounted(async () => {
  await Promise.all([preparePage(), loadTasteRecommendations()])
  await nextTick()
  observer = new IntersectionObserver((entries) => {
    if (entries[0]?.isIntersecting) loadMore()
  }, { rootMargin: '240px' })
  if (sentinel.value) observer.observe(sentinel.value)
  window.addEventListener('keydown', onKeydown)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  window.removeEventListener('keydown', onKeydown)
  document.body.classList.remove('modal-lock')
})
</script>

<template>
  <main class="contents-page">
    <section class="contents-hero">
      <p class="eyebrow">DISCOVER YOUR NEXT FAVORITE</p>
      <h1>{{ config.label }}</h1>
      <p>{{ config.description }}</p>
    </section>

    <section class="contents-shell">
      <section class="taste-picks">
        <div class="section-title-row">
          <div>
            <p class="section-kicker">FOR YOUR TASTE</p>
            <h2>MY 취향 기반 추천</h2>
          </div>
          <RouterLink to="/recommendations">추천 더보기</RouterLink>
        </div>

        <p v-if="!authStore.isAuthenticated" class="taste-empty">
          로그인하면 취향 테스트 결과를 바탕으로 추천해 드려요.
          <RouterLink to="/login">로그인하기</RouterLink>
        </p>
        <p v-else-if="recommendationStore.loading" class="taste-empty">내 취향에 맞는 콘텐츠를 고르는 중...</p>
        <p v-else-if="recommendationStore.error" class="taste-empty">
          {{ recommendationStore.error }}
          <RouterLink to="/recommendations">취향 설정 확인하기</RouterLink>
        </p>
        <div v-else-if="recommendedItems.length" class="recommendation-strip">
          <button
            v-for="item in recommendedItems"
            :key="item.content_item_id"
            class="mini-content-card"
            type="button"
            @click="openDetailById(recommendationId(item))"
          >
            <img v-if="item.thumbnail_url" :src="item.thumbnail_url" :alt="`${item.title} 이미지`" />
            <div v-else class="poster-fallback">{{ config.icon }}</div>
            <div>
              <h3>{{ item.title }}</h3>
              <p>{{ item.reason }}</p>
            </div>
          </button>
        </div>
        <p v-else class="taste-empty">취향 추천을 받으려면 먼저 취향 결과를 만들어 주세요.</p>
      </section>

      <section v-if="contentType === 'cultures'" class="culture-map-preview">
        <div class="culture-map-preview-heading">
          <div>
            <p class="section-kicker">EXPLORE NEARBY</p>
            <h2>지역별 문화지도</h2>
            <p>광주의 문화행사를 지도에서 한눈에 둘러보세요.</p>
          </div>
          <RouterLink to="/cultures/map">전체 지도 보기 <span aria-hidden="true">→</span></RouterLink>
        </div>

        <p v-if="contentStore.mapLoading" class="culture-map-preview-status">
          좌표가 있는 문화행사를 불러오는 중입니다.
        </p>
        <p v-else-if="contentStore.mapError" class="culture-map-preview-status culture-map-preview-error">
          {{ contentStore.mapError }}
          <button type="button" @click="contentStore.fetchCultureMapItems()">다시 시도</button>
        </p>
        <p v-else class="culture-map-preview-status">
          전국 {{ contentStore.regionSummaries.length }}개 시·도에서 좌표가 확인된 행사
          {{ cultureRegionTotal.toLocaleString() }}개를 확인할 수 있습니다.
        </p>

        <CultureMap
          compact
          :items="contentStore.mapItems"
          :region-summaries="contentStore.regionSummaries"
          @select-region="selectMapRegion"
          @select-category="selectMapCategory"
        />
      </section>

      <section v-if="contentType !== 'cultures'" class="popular-ranking">
        <div class="section-title-row">
          <div>
            <p class="section-kicker">POPULAR NOW</p>
            <h2>지금 인기 순위</h2>
            <p class="ranking-description">
              {{ contentType === 'movies' ? 'TMDB 인기도' : '알라딘 판매지수' }}를 기준으로 정렬했어요.
            </p>
          </div>
        </div>

        <ol class="ranking-list">
          <li v-for="(item, index) in rankingItems" :key="itemId(item)">
            <button type="button" @click="openDetailById(itemId(item))">
              <strong class="rank-number">{{ index + 1 }}</strong>
              <div class="rank-cover">
                <img v-if="item.thumbnail_url" :src="item.thumbnail_url" :alt="`${item.title} 이미지`" />
                <div v-else class="poster-fallback">{{ config.icon }}</div>
              </div>
              <div class="rank-copy">
                <h3>{{ item.title }}</h3>
                <p>{{ itemMeta(item).filter(Boolean).join(' · ') }}</p>
              </div>
            </button>
          </li>
        </ol>
      </section>

      <section class="catalog-section">
        <div class="contents-heading">
          <div>
            <p class="section-kicker">BROWSE BY CATEGORY</p>
            <h2>{{ config.label }} 둘러보기</h2>
          </div>
          <strong>{{ contentStore.count.toLocaleString() }}개의 콘텐츠</strong>
        </div>

        <div class="category-clickbar" role="group" :aria-label="`${config.label} 분류 선택`">
          <button
            type="button"
            :class="{ active: selectedCategory === '' }"
            @click="selectCategory('')"
          >전체</button>
          <button
            v-for="category in config.categories"
            :key="category[0]"
            type="button"
            :class="{ active: selectedCategory === category[0] }"
            @click="selectCategory(category[0])"
          >{{ category[1] }}</button>
        </div>

        <form class="content-toolbar" @submit.prevent="applySearch">
          <label class="search-field">
            <span class="sr-only">콘텐츠 검색</span>
            <input v-model="search" type="search" :placeholder="`${config.label} 제목을 검색해 보세요`" />
            <button type="submit">검색</button>
          </label>
          <select v-model="sort" aria-label="정렬 방식" @change="loadInitial">
            <option v-for="option in sortOptions" :key="option.value" :value="option.value">{{ option.label }}</option>
          </select>
        </form>

        <p v-if="contentStore.error && !modalOpen" class="content-state error-state">
          {{ contentStore.error }} <button type="button" @click="loadInitial">다시 시도</button>
        </p>
        <p v-else-if="!contentStore.loading && contentStore.items.length === 0" class="content-state">
          조건에 맞는 콘텐츠가 없습니다.
        </p>

        <section v-else class="content-grid" :aria-busy="contentStore.loading">
          <button
            v-for="item in contentStore.items"
            :key="`${contentType}-${itemId(item)}`"
            class="content-card"
            type="button"
            @click="openDetailById(itemId(item))"
          >
            <div class="poster-frame" :class="{ 'book-poster-frame': contentType === 'books' }">
              <img v-if="item.thumbnail_url" :src="item.thumbnail_url" :alt="`${item.title} 포스터`" loading="lazy" />
              <div v-else class="poster-fallback">{{ config.icon }}</div>
              <span v-if="contentType === 'books' && item.has_ebook" class="ebook-badge">Ebook</span>
            </div>
            <div class="card-body">
              <div class="tag-row"><span v-for="tag in tags(item).slice(0, 2)" :key="tag">{{ tag }}</span></div>
              <h3>{{ item.title }}</h3>
              <p class="card-meta"><span v-for="meta in itemMeta(item).filter(Boolean)" :key="meta">{{ meta }}</span></p>
            </div>
          </button>
        </section>

        <div ref="sentinel" class="scroll-sentinel" aria-hidden="true"></div>
        <p v-if="contentStore.loading" class="loading-row">콘텐츠를 불러오는 중...</p>
        <p v-else-if="contentStore.items.length && !contentStore.next" class="end-row">모든 콘텐츠를 확인했습니다.</p>
      </section>
    </section>

    <Teleport to="body">
      <div v-if="modalOpen" class="detail-overlay" @click.self="closeDetail">
        <section class="detail-modal" role="dialog" aria-modal="true" aria-label="콘텐츠 상세 정보">
          <button class="modal-close" type="button" aria-label="닫기" @click="closeDetail">×</button>
          <p v-if="contentStore.detailLoading" class="content-state">상세 정보를 불러오는 중...</p>
          <p v-else-if="contentStore.error" class="content-state error-state">{{ contentStore.error }}</p>
          <template v-else-if="contentStore.currentDetail">
            <div class="detail-cover">
              <img v-if="contentStore.currentDetail.thumbnail_url" :src="contentStore.currentDetail.thumbnail_url" :alt="`${contentStore.currentDetail.title} 이미지`" />
              <div v-else class="poster-fallback">{{ config.icon }}</div>
            </div>
            <div class="detail-content">
              <p class="detail-kind">{{ config.label }}</p>
              <h2>{{ contentStore.currentDetail.title }}</h2>
              <div class="tag-row detail-tags"><span v-for="tag in tags(contentStore.currentDetail)" :key="tag">{{ tag }}</span></div>
              <dl v-if="contentType === 'movies'" class="detail-facts">
                <div><dt>개봉일</dt><dd>{{ formatDate(contentStore.currentDetail.release_date) }}</dd></div>
                <div><dt>평점</dt><dd>★ {{ contentStore.currentDetail.vote_average?.toFixed(1) }}</dd></div>
                <div><dt>원제</dt><dd>{{ contentStore.currentDetail.original_title || '-' }}</dd></div>
              </dl>
              <dl v-else-if="contentType === 'books'" class="detail-facts">
                <div><dt>저자</dt><dd>{{ contentStore.currentDetail.author || '-' }}</dd></div>
                <div><dt>출판사</dt><dd>{{ contentStore.currentDetail.publisher || '-' }}</dd></div>
                <div><dt>출간일</dt><dd>{{ formatDate(contentStore.currentDetail.pub_date) }}</dd></div>
                <div><dt>Ebook</dt><dd>{{ contentStore.currentDetail.has_ebook ? '있음' : '없음' }}</dd></div>
              </dl>
              <dl v-else class="detail-facts">
                <div><dt>기간</dt><dd>{{ formatDate(contentStore.currentDetail.start_date) }} ~ {{ formatDate(contentStore.currentDetail.end_date) }}</dd></div>
                <div><dt>장소</dt><dd>{{ contentStore.currentDetail.place?.place_name || '-' }}</dd></div>
                <div><dt>주소</dt><dd>{{ contentStore.currentDetail.place?.address || '-' }}</dd></div>
                <div><dt>가격</dt><dd>{{ contentStore.currentDetail.price || '-' }}</dd></div>
              </dl>
              <p v-if="contentStore.currentDetail.summary" class="detail-summary">{{ contentStore.currentDetail.summary }}</p>
              <a v-if="contentStore.currentDetail.source_url" class="source-link" :href="contentStore.currentDetail.source_url" target="_blank" rel="noopener noreferrer">원문 페이지 보기 ↗</a>
            </div>
          </template>
        </section>
      </div>
    </Teleport>
  </main>
</template>
