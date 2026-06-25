<script setup>
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { useTasteTestStore } from '../stores/tasteTest'
import logoImage from '../../../UI 가이드 사진/로고.png'


const authStore = useAuthStore()
const tasteTestStore = useTasteTestStore()
const router = useRouter()

async function handleLogout() {
  await authStore.logout()
  tasteTestStore.clearResultData()
  tasteTestStore.startNewTest()
  await router.push('/')
}
</script>

<template>
  <header class="app-header">
    <RouterLink class="brand" to="/" aria-label="GotYA 홈">
      <img :src="logoImage" alt="GotYA">
    </RouterLink>

    <nav class="primary-nav" aria-label="주요 메뉴">
      <RouterLink to="/">홈</RouterLink>
      <RouterLink to="/taste-test">취향 테스트</RouterLink>
      <RouterLink to="/movies">영화</RouterLink>
      <RouterLink to="/books">도서</RouterLink>
      <RouterLink to="/cultures">문화생활</RouterLink>
      <RouterLink class="ai-link" to="/recommendations">
        AI 추천
        <span>AI</span>
      </RouterLink>
      <RouterLink to="/community">커뮤니티</RouterLink>
    </nav>

    <div class="header-actions" aria-label="사용자 메뉴">
      <RouterLink class="icon-action search-action" to="/contents" aria-label="콘텐츠 검색">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="m21 21-4.35-4.35m2.35-5.15a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0Z" />
        </svg>
      </RouterLink>
      <RouterLink class="icon-action" to="/community" aria-label="커뮤니티">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="9" />
          <path d="M12 17v-5" />
          <path d="M12 8h.01" />
        </svg>
      </RouterLink>
      <RouterLink
        v-if="authStore.isAuthenticated"
        class="icon-action"
        to="/mypage"
        :aria-label="`${authStore.user.nickname}님 마이페이지`"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M20 21a8 8 0 0 0-16 0" />
          <circle cx="12" cy="7" r="4" />
        </svg>
      </RouterLink>
      <RouterLink v-else class="icon-action" to="/login" aria-label="로그인">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M20 21a8 8 0 0 0-16 0" />
          <circle cx="12" cy="7" r="4" />
        </svg>
      </RouterLink>
      <RouterLink class="icon-action" to="/cultures/map" aria-label="문화지도">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M9 18 3 21V6l6-3 6 3 6-3v15l-6 3-6-3Z" />
          <path d="M9 3v15" />
          <path d="M15 6v15" />
        </svg>
      </RouterLink>
      <span class="language-chip" aria-label="언어">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="10" />
          <path d="M2 12h20" />
          <path d="M12 2a15 15 0 0 1 0 20" />
          <path d="M12 2a15 15 0 0 0 0 20" />
        </svg>
        한국어
        <svg class="chevron" viewBox="0 0 24 24" aria-hidden="true">
          <path d="m6 9 6 6 6-6" />
        </svg>
      </span>
      <span v-if="authStore.isAuthenticated" class="user-name">{{ authStore.user.nickname }}님</span>
      <button v-if="authStore.isAuthenticated" class="text-action" type="button" @click="handleLogout">로그아웃</button>
      <RouterLink v-else class="text-action" to="/signup">회원가입</RouterLink>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  position: sticky;
  z-index: 50;
  top: 0;
  display: grid;
  grid-template-columns: minmax(170px, 1fr) auto minmax(170px, 1fr);
  align-items: center;
  gap: 2rem;
  min-height: 92px;
  padding: 0 4.5rem;
  border-top: 1px solid #dbe7ef;
  border-bottom: 1px solid rgba(26, 31, 46, 0.08);
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 5px 14px rgba(26, 31, 46, 0.08);
  backdrop-filter: blur(14px);
}

.brand {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-self: start;
  text-decoration: none;
}

.brand img {
  display: block;
  width: auto;
  height: 56px;
  object-fit: contain;
}

.primary-nav {
  display: flex;
  align-items: center;
  justify-content: center;
  justify-self: center;
  gap: clamp(1.4rem, 2.5vw, 3.2rem);
  width: auto;
}

.primary-nav a {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 2.1rem 0;
  color: #20242d;
  font-size: 1rem;
  font-weight: 850;
  text-decoration: none;
  white-space: nowrap;
}

.primary-nav a::after {
  position: absolute;
  right: 0;
  bottom: 1.45rem;
  left: 0;
  height: 3px;
  border-radius: 999px;
  background: transparent;
  content: '';
}

.primary-nav a:hover {
  color: #2563eb;
}

.primary-nav a.router-link-active,
.primary-nav a.router-link-exact-active {
  color: var(--gotya-navy);
  font-weight: 900;
}

.primary-nav a.router-link-active::after,
.primary-nav a.router-link-exact-active::after {
  background: #2563eb;
}

.ai-link span {
  display: inline-grid;
  place-items: center;
  min-width: 1rem;
  height: 1rem;
  border-radius: 0.3rem;
  background: #2563eb;
  color: #fff;
  font-size: 0.58rem;
  font-weight: 950;
  line-height: 1;
}

.header-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  justify-self: end;
  gap: 0.85rem;
  min-width: 0;
}

.icon-action,
.language-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #20242d;
  text-decoration: none;
  white-space: nowrap;
}

.icon-action {
  width: 2.35rem;
  height: 2.35rem;
  border-radius: 999px;
}

.icon-action svg,
.language-chip svg {
  width: 1.35rem;
  height: 1.35rem;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.8;
}

.icon-action:hover,
.language-chip:hover {
  color: #2563eb;
  background: rgba(37, 99, 235, 0.08);
}

.search-action {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 10px 18px rgba(37, 99, 235, 0.18);
}

.search-action:hover {
  color: #fff;
  background: #1d4ed8;
  transform: translateY(-1px);
}

.language-chip {
  gap: 0.32rem;
  border-radius: 999px;
  padding: 0.45rem 0.1rem 0.45rem 0.25rem;
  font-size: 0.92rem;
  font-weight: 720;
}

.language-chip .chevron {
  width: 0.95rem;
  height: 0.95rem;
}

.user-name {
  flex: none;
  color: #3f4858;
  font-size: 0.9rem;
  font-weight: 760;
  white-space: nowrap;
}

.text-action {
  border: 0;
  border-radius: 999px;
  padding: 0.58rem 0.82rem;
  background: transparent;
  color: #3f4858;
  font-size: 0.9rem;
  font-weight: 800;
  cursor: pointer;
  text-decoration: none;
  white-space: nowrap;
}

.text-action:hover {
  color: #2563eb;
  background: rgba(37, 99, 235, 0.08);
}

@media (max-width: 1180px) {
  .app-header {
    grid-template-columns: auto 1fr;
    gap: 0.9rem 1.25rem;
    min-height: 0;
    padding: 0.85rem 1.5rem 1rem;
  }

  .primary-nav {
    grid-column: 1 / -1;
    grid-row: 2;
    justify-content: flex-start;
    justify-self: stretch;
    overflow-x: auto;
    gap: 1.35rem;
    padding-bottom: 0.1rem;
  }

  .header-actions {
    grid-column: 2;
    justify-self: end;
  }

  .primary-nav a {
    padding: 0.25rem 0 0.65rem;
    font-size: 0.9rem;
  }

  .primary-nav a::after {
    bottom: 0.25rem;
  }
}

@media (max-width: 720px) {
  .app-header {
    padding: 0.75rem 1rem 0.9rem;
  }

  .brand img {
    height: 44px;
  }

  .header-actions {
    gap: 0.35rem;
  }

  .icon-action {
    width: 2rem;
    height: 2rem;
  }

  .icon-action svg,
  .language-chip svg {
    width: 1.15rem;
    height: 1.15rem;
  }

  .language-chip,
  .user-name {
    display: none;
  }

  .text-action {
    padding: 0.45rem 0.58rem;
    font-size: 0.82rem;
  }
}
</style>
