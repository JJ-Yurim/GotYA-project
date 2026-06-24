<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'

import { useAuthStore } from '../stores/auth'
import { useMyPageStore } from '../stores/mypage'
import { useTasteTestStore } from '../stores/tasteTest'
import '../assets/mypage.css'


const authStore = useAuthStore()
const myPageStore = useMyPageStore()
const tasteTestStore = useTasteTestStore()
const sentinel = ref(null)
const profileImageInput = ref(null)
const profileImageUploading = ref(false)
const profileImageError = ref('')
let observer = null

const typeTabs = [
  { value: '', label: '전체' },
  { value: 'book', label: '도서' },
  { value: 'movie', label: '영화' },
  { value: 'culture', label: '문화' },
]

const tasteLabels = {
  TREND: '유행 탑승형',
  MONGLE: '마음 몽글형',
  WORLD: '세계관 과몰입형',
  KNOWLEDGE: '지식 냠냠형',
  FESTIVAL: '축제 팔랑귀형',
  TOGETHER: '같이보기 찰떡형',
}

const contentTypeLabels = {
  book: '도서',
  movie: '영화',
  culture: '문화',
}

const profileInitial = computed(() => (
  authStore.user?.nickname?.trim()?.[0] || authStore.user?.login_id?.trim()?.[0] || '나'
))
const latestTaste = computed(() => tasteTestStore.latestResult)
const tasteName = computed(() => latestTaste.value?.result?.name || '아직 취향 결과가 없어요')
const tasteSummary = computed(() => latestTaste.value?.result?.summary || '취향 테스트를 완료하면 나의 문화 취향과 구성도를 확인할 수 있어요.')
const tasteKeywords = computed(() => latestTaste.value?.result?.keywords || [])
const tasteScores = computed(() => {
  const percentages = latestTaste.value?.percentages || {}
  return Object.entries(tasteLabels).map(([code, label]) => ({
    code,
    label,
    value: Number(percentages[code] || 0),
  }))
})

function formatDate(value) {
  if (!value) return '-'
  return new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  }).format(new Date(value))
}

function contentIcon(type) {
  if (type === 'movie') return '🎬'
  if (type === 'book') return '📚'
  return '🎟️'
}

function shortSummary(value) {
  return value || '상세 설명이 준비되지 않았습니다.'
}

function openProfileImagePicker() {
  profileImageInput.value?.click()
}

async function handleProfileImageChange(event) {
  const [file] = event.target.files || []
  if (!file) return

  profileImageError.value = ''
  if (!file.type.startsWith('image/')) {
    profileImageError.value = '이미지 파일만 등록할 수 있습니다.'
    event.target.value = ''
    return
  }

  profileImageUploading.value = true
  try {
    await authStore.uploadProfileImage(file)
  } catch (requestError) {
    const data = requestError.response?.data
    profileImageError.value = data?.profile_image?.[0] || data?.detail || '프로필 사진을 등록하지 못했습니다.'
  } finally {
    profileImageUploading.value = false
    event.target.value = ''
  }
}

async function changeType(type) {
  if (myPageStore.selectedType === type && myPageStore.bookmarks.length) return
  await myPageStore.fetchBookmarks({ contentType: type, targetPage: 1, append: false })
  await nextTick()
  observeSentinel()
}

function observeSentinel() {
  if (!sentinel.value) return
  observer?.disconnect()
  observer = new IntersectionObserver((entries) => {
    if (entries[0]?.isIntersecting) {
      myPageStore.fetchNextBookmarks().catch(() => {})
    }
  }, { rootMargin: '180px' })
  observer.observe(sentinel.value)
}

onMounted(async () => {
  if (!authStore.user && authStore.token) {
    await authStore.fetchCurrentUser().catch(() => {})
  }

  await Promise.allSettled([
    tasteTestStore.fetchLatestResult(),
    myPageStore.fetchBookmarks({ targetPage: 1, append: false }),
  ])
  await nextTick()
  observeSentinel()
})

onBeforeUnmount(() => {
  observer?.disconnect()
  myPageStore.reset()
})
</script>

<template>
  <main class="mypage">
    <section class="mypage-hero">
      <div class="profile-card">
        <div>
          <button
            class="profile-image profile-image-button"
            type="button"
            :disabled="profileImageUploading"
            aria-label="프로필 사진 등록"
            title="프로필 사진 등록"
            @click="openProfileImagePicker"
          >
            <img
              v-if="authStore.user?.profile_image"
              :src="authStore.user.profile_image"
              :alt="`${authStore.user.nickname} 프로필`"
            >
            <span v-else>{{ profileInitial }}</span>
            <em>{{ profileImageUploading ? '업로드 중' : '사진 변경' }}</em>
          </button>
          <input
            ref="profileImageInput"
            class="profile-image-input"
            type="file"
            accept="image/*"
            @change="handleProfileImageChange"
          >
          <p v-if="profileImageError" class="profile-image-error">
            {{ profileImageError }}
          </p>
        </div>
        <div>
          <p class="eyebrow">MY PAGE</p>
          <div class="profile-title-row">
            <h1>{{ authStore.user?.nickname || '사용자' }}님</h1>
            <RouterLink class="profile-edit-link" to="/mypage/edit">
              회원정보 수정
            </RouterLink>
          </div>
          <p>{{ authStore.user?.login_id }} 계정으로 오늘뭐함?을 이용 중입니다.</p>
          <dl>
            <div>
              <dt>가입일</dt>
              <dd>{{ formatDate(authStore.user?.created_at) }}</dd>
            </div>
            <div>
              <dt>찜한 콘텐츠</dt>
              <dd>{{ myPageStore.count }}개</dd>
            </div>
          </dl>
        </div>
      </div>

      <div class="taste-card">
        <div class="taste-card-header">
          <div>
            <p class="eyebrow">MY CULTURE TASTE</p>
            <h2>나의 취향</h2>
          </div>
          <RouterLink to="/taste-test">다시 테스트하기</RouterLink>
        </div>

        <strong class="taste-name">{{ tasteName }}</strong>
        <p>{{ tasteSummary }}</p>

        <div v-if="tasteKeywords.length" class="keyword-list">
          <span v-for="keyword in tasteKeywords" :key="keyword">#{{ keyword }}</span>
        </div>

        <div v-if="latestTaste" class="score-list" aria-label="취향 구성도">
          <div
            v-for="score in tasteScores"
            :key="score.code"
            class="score-row"
          >
            <span>{{ score.label }}</span>
            <div class="score-track">
              <i :style="{ width: `${score.value}%` }" />
            </div>
            <strong>{{ score.value.toFixed(1) }}%</strong>
          </div>
        </div>

        <RouterLink v-else class="taste-start-link" to="/taste-test">
          취향 테스트 시작하기
        </RouterLink>
      </div>
    </section>

    <section class="bookmark-section">
      <div class="section-heading">
        <div>
          <p class="eyebrow">BOOKMARKS</p>
          <h2>나의 찜 목록</h2>
        </div>
        <p>관심 있는 도서, 영화, 문화 콘텐츠를 한 번에 확인해요.</p>
      </div>

      <div class="bookmark-tabs" aria-label="찜 목록 필터">
        <button
          v-for="tab in typeTabs"
          :key="tab.value || 'all'"
          type="button"
          :class="{ active: myPageStore.selectedType === tab.value }"
          @click="changeType(tab.value)"
        >
          {{ tab.label }}
        </button>
      </div>

      <p v-if="myPageStore.error" class="mypage-error">{{ myPageStore.error }}</p>

      <div v-if="myPageStore.bookmarks.length" class="bookmark-grid">
        <article
          v-for="bookmark in myPageStore.bookmarks"
          :key="bookmark.id"
          class="bookmark-card"
        >
          <div class="bookmark-cover">
            <img
              v-if="bookmark.thumbnail_url"
              :src="bookmark.thumbnail_url"
              :alt="bookmark.title"
            >
            <span v-else>{{ contentIcon(bookmark.content_type) }}</span>
          </div>
          <div class="bookmark-body">
            <span class="content-badge">
              {{ contentTypeLabels[bookmark.content_type] || bookmark.content_type }}
            </span>
            <h3>{{ bookmark.title }}</h3>
            <p>{{ shortSummary(bookmark.summary) }}</p>
            <div class="bookmark-footer">
              <span>{{ formatDate(bookmark.created_at) }} 찜</span>
              <a
                v-if="bookmark.source_url"
                :href="bookmark.source_url"
                target="_blank"
                rel="noreferrer"
              >
                자세히 보기
              </a>
            </div>
          </div>
        </article>
      </div>

      <div v-else-if="!myPageStore.loading" class="empty-bookmarks">
        <strong>아직 찜한 콘텐츠가 없어요.</strong>
        <p>라운지에서 마음에 드는 콘텐츠를 발견하면 이곳에 모아볼 수 있습니다.</p>
        <div>
          <RouterLink to="/books">도서 둘러보기</RouterLink>
          <RouterLink to="/movies">영화 둘러보기</RouterLink>
          <RouterLink to="/cultures">문화 둘러보기</RouterLink>
        </div>
      </div>

      <div ref="sentinel" class="bookmark-sentinel">
        <span v-if="myPageStore.loading">찜 목록을 불러오는 중...</span>
        <span v-else-if="myPageStore.hasMore">아래로 스크롤하면 더 불러와요.</span>
        <span v-else-if="myPageStore.bookmarks.length">모든 찜 목록을 확인했어요.</span>
      </div>
    </section>
  </main>
</template>
