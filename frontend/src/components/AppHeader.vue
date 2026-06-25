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

    <nav aria-label="주요 메뉴">
      <RouterLink to="/">홈</RouterLink>
      <RouterLink to="/taste-test">취향 테스트</RouterLink>
      <RouterLink to="/movies">영화</RouterLink>
      <RouterLink to="/books">도서</RouterLink>
      <RouterLink to="/cultures">문화생활</RouterLink>
      <RouterLink to="/recommendations">AI 추천</RouterLink>
      <RouterLink to="/community">커뮤니티</RouterLink>
      <template v-if="authStore.isAuthenticated">
        <RouterLink to="/mypage">마이페이지</RouterLink>
        <span class="user-name">{{ authStore.user.nickname }}님</span>
        <button type="button" @click="handleLogout">로그아웃</button>
      </template>
      <template v-else>
        <RouterLink to="/login">로그인</RouterLink>
        <RouterLink to="/signup">회원가입</RouterLink>
      </template>
    </nav>
  </header>
</template>

<style scoped>
.app-header {
  position: sticky;
  z-index: 50;
  top: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.5rem;
  min-height: 96px;
  padding: 0 2.4rem;
  border-bottom: 1px solid var(--gotya-border);
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 1px 0 rgba(26, 31, 46, 0.03);
  backdrop-filter: blur(18px);
}

.brand {
  flex: none;
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.brand img {
  display: block;
  width: auto;
  height: 64px;
  object-fit: contain;
}

nav {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 1.35rem;
  width: 100%;
}

nav a {
  position: relative;
  padding: 1.9rem 0;
  color: #3f4858;
  font-size: 0.98rem;
  font-weight: 780;
  text-decoration: none;
  white-space: nowrap;
}

nav a:not(.brand)::after {
  position: absolute;
  right: 0;
  bottom: 1.25rem;
  left: 0;
  height: 3px;
  border-radius: 999px;
  background: transparent;
  content: '';
}

nav a:hover {
  color: var(--gotya-mint-dark);
}

nav a.router-link-active:not(.brand),
nav a.router-link-exact-active:not(.brand) {
  color: var(--gotya-navy);
  font-weight: 900;
}

nav a.router-link-active:not(.brand)::after,
nav a.router-link-exact-active:not(.brand)::after {
  background: var(--gotya-mint);
}

.user-name {
  flex: none;
  color: var(--gotya-navy);
  font-weight: 850;
  white-space: nowrap;
}

button {
  border: 0;
  border-radius: 0.8rem;
  padding: 0.75rem 1.05rem;
  background: var(--gotya-navy);
  color: white;
  font-weight: 850;
  cursor: pointer;
  box-shadow: 0 10px 22px rgba(26, 31, 46, 0.14);
}

button:hover {
  transform: translateY(-2px);
  background: #0f1422;
}

@media (max-width: 980px) {
  .app-header {
    align-items: flex-start;
    flex-direction: column;
    min-height: 0;
    padding: 1rem 1.25rem;
  }

  nav {
    justify-content: flex-start;
    flex-wrap: wrap;
    gap: 0.55rem 0.95rem;
  }

  nav a {
    padding: 0.3rem 0 0.65rem;
    font-size: 0.9rem;
  }

  nav a:not(.brand)::after {
    bottom: 0.25rem;
  }
}
</style>
