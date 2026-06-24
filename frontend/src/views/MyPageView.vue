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

const collectionTabs = [
  { value: 'bookmarks', label: '나의 찜 목록' },
  { value: 'dislikes', label: '싫어요 목록' },
]

const typeTabs = [
  { value: '', label: '전체' },
  { value: 'book', label: '도서' },
  { value: 'movie', label: '영화' },
  { value: 'culture', label: '문화' },
]

const contentTypeLabels = {
  book: '도서',
  movie: '영화',
  culture: '문화',
}

const selectedCollectionLabel = computed(() => (
  collectionTabs.find((tab) => tab.value === myPageStore.selectedCollection)?.label || '나의 찜 목록'
))
const collectionEyebrow = computed(() => (
  myPageStore.selectedCollection === 'dislikes' ? 'HIDDEN CONTENTS' : 'BOOKMARKS'
))
const collectionDescription = computed(() => (
  myPageStore.selectedCollection === 'dislikes'
    ? 'AI 추천에서 제외한 콘텐츠를 한 번에 확인해요.'
    : '관심 있는 도서, 영화, 문화 콘텐츠를 한 번에 확인해요.'
))
const emptyTitle = computed(() => (
  myPageStore.selectedCollection === 'dislikes'
    ? '아직 다시 보지 않기로 설정한 콘텐츠가 없어요.'
    : '아직 찜한 콘텐츠가 없어요.'
))
const emptyDescription = computed(() => (
  myPageStore.selectedCollection === 'dislikes'
    ? '콘텐츠 팝업에서 다시 보지 않기를 누르면 이곳에 모입니다.'
    : '라운지에서 마음에 드는 콘텐츠를 발견하면 하트로 모아볼 수 있어요.'
))
const itemDateSuffix = computed(() => (
  myPageStore.selectedCollection === 'dislikes' ? '설정' : '찜'
))

const profileInitial = computed(() => (
  authStore.user?.nickname?.trim()?.[0] || authStore.user?.login_id?.trim()?.[0] || '?'
))
const latestTaste = computed(() => tasteTestStore.latestResult)
const tasteName = computed(() => latestTaste.value?.result?.name || '아직 취향 결과가 없어요')
const tasteSummary = computed(() => latestTaste.value?.result?.summary || '취향 테스트를 완료하면 나의 문화 취향과 성향축을 확인할 수 있어요.')
const tasteKeywords = computed(() => latestTaste.value?.result?.keywords || [])
const tasteAxisRows = computed(() => latestTaste.value?.axis_percentages || [])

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
  return '🎭'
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

async function changeCollection(collection) {
  if (myPageStore.selectedCollection === collection && myPageStore.bookmarks.length) return
  await myPageStore.fetchCollection({
    collection,
    contentType: myPageStore.selectedType,
    targetPage: 1,
    append: false,
  })
  await nextTick()
  observeSentinel()
}

async function changeType(type) {
  if (myPageStore.selectedType === type && myPageStore.bookmarks.length) return
  await myPageStore.fetchCollection({
    collection: myPageStore.selectedCollection,
    contentType: type,
    targetPage: 1,
    append: false,
  })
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
    myPageStore.fetchCollection({ collection: 'bookmarks', targetPage: 1, append: false }),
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
          <p>{{ authStore.user?.login_id }} 계정으로 오늘뭐함을 이용 중입니다.</p>
          <dl>
            <div>
              <dt>가입일</dt>
              <dd>{{ formatDate(authStore.user?.created_at) }}</dd>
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

        <div v-if="latestTaste" class="score-list" aria-label="취향 성향축">
          <div
            v-for="score in tasteAxisRows"
            :key="score.key"
            class="score-row"
          >
            <span>{{ score.left_label }}</span>
            <div class="score-track">
              <i :style="{ width: `${score.left_percentage}%` }" />
            </div>
            <strong>{{ Number(score.left_percentage).toFixed(1) }}%</strong>
            <span>{{ score.right_label }}</span>
            <strong>{{ Number(score.right_percentage).toFixed(1) }}%</strong>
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
          <p class="eyebrow">{{ collectionEyebrow }}</p>
          <h2>{{ selectedCollectionLabel }}</h2>
        </div>
        <p>{{ collectionDescription }}</p>
      </div>

      <div class="collection-switch" aria-label="마이페이지 콘텐츠 목록 선택">
        <button
          v-for="tab in collectionTabs"
          :key="tab.value"
          type="button"
          :class="{ active: myPageStore.selectedCollection === tab.value }"
          @click="changeCollection(tab.value)"
        >
          {{ tab.label }}
        </button>
      </div>

      <div class="bookmark-tabs" aria-label="콘텐츠 유형 필터">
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
          v-for="item in myPageStore.bookmarks"
          :key="`${myPageStore.selectedCollection}-${item.id}`"
          class="bookmark-card"
        >
          <div class="bookmark-cover">
            <img
              v-if="item.thumbnail_url"
              :src="item.thumbnail_url"
              :alt="item.title"
            >
            <span v-else>{{ contentIcon(item.content_type) }}</span>
          </div>
          <div class="bookmark-body">
            <span class="content-badge">
              {{ contentTypeLabels[item.content_type] || item.content_type }}
            </span>
            <h3>{{ item.title }}</h3>
            <p>{{ shortSummary(item.summary) }}</p>
            <div class="bookmark-footer">
              <a
                v-if="item.source_url"
                :href="item.source_url"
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
        <strong>{{ emptyTitle }}</strong>
        <p>{{ emptyDescription }}</p>
        <div>
          <RouterLink to="/books">도서 둘러보기</RouterLink>
          <RouterLink to="/movies">영화 둘러보기</RouterLink>
          <RouterLink to="/cultures">문화 둘러보기</RouterLink>
        </div>
      </div>

      <div ref="sentinel" class="bookmark-sentinel">
        <span v-if="myPageStore.loading">목록을 불러오는 중이에요.</span>
        <span v-else-if="myPageStore.hasMore">아래로 스크롤하면 더 불러와요.</span>
        <span v-else-if="myPageStore.bookmarks.length">모든 목록을 확인했어요.</span>
      </div>
    </section>
  </main>
</template>
