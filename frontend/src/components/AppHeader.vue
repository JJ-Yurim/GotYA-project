<script setup>
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { useTasteTestStore } from '../stores/tasteTest'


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
    <RouterLink class="brand" to="/">오늘뭐함?</RouterLink>

    <nav>
      <RouterLink to="/taste-test">취향 테스트</RouterLink>
      <RouterLink to="/movies">영화</RouterLink>
      <RouterLink to="/books">도서</RouterLink>
      <RouterLink to="/cultures">문화생활</RouterLink>
      <RouterLink to="/recommendations">AI 추천</RouterLink>
      <RouterLink to="/community">커뮤니티</RouterLink>
      <template v-if="authStore.isAuthenticated">
        <RouterLink to="/mypage">마이페이지</RouterLink>
        <span>{{ authStore.user.nickname }}님</span>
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
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid #e5e7eb;
  background: white;
}

.brand {
  flex: none;
  color: #111827;
  font-size: 1.25rem;
  font-weight: 700;
  text-decoration: none;
}

nav {
  display: flex;
  align-items: center;
  gap: 1rem;
}

nav a {
  color: #374151;
  text-decoration: none;
}

nav a.router-link-active:not(.brand) {
  color: #111827;
  font-weight: 800;
}

button {
  border: 0;
  border-radius: 0.5rem;
  padding: 0.55rem 0.9rem;
  background: #111827;
  color: white;
  cursor: pointer;
}

@media (max-width: 760px) {
  .app-header {
    align-items: flex-start;
    padding: 0.9rem 1rem;
  }

  nav {
    justify-content: flex-end;
    flex-wrap: wrap;
    gap: 0.65rem 0.9rem;
    font-size: 0.88rem;
  }
}
</style>
