<template>
  <main class="home-page">
    <section class="home-hero">
      <span>오늘의 취향에서 시작하는 문화생활</span>
      <h1>오늘뭐함?</h1>
      <p>도서·영화·문화생활을 내 취향에 맞게 발견해 보세요.</p>
      <div>
        <RouterLink class="home-primary-link" to="/taste-test">
          내 취향 알아보기
        </RouterLink>
        <RouterLink class="home-secondary-link" to="/recommendations">
          추천 둘러보기
        </RouterLink>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home-page {
  min-height: calc(100vh - 70px);
  padding: 3rem 1.25rem;
  background: #f7f9fc;
}

.home-hero {
  width: min(100%, 1100px);
  margin: 0 auto;
  padding: clamp(3rem, 9vw, 7rem) clamp(1.5rem, 7vw, 5rem);
  border: 1px solid #dbe3ed;
  border-radius: 1.5rem;
  background: linear-gradient(135deg, #fff, #eaf1fa);
  color: #13213a;
}

.home-hero > span {
  color: #587098;
  font-weight: 800;
}

.home-hero h1 {
  margin: 0.5rem 0;
  font-size: clamp(3rem, 9vw, 6.5rem);
  letter-spacing: -0.06em;
}

.home-hero p {
  color: #5f6f84;
  font-size: 1.1rem;
}

.home-hero > div {
  display: flex;
  gap: 0.75rem;
  margin-top: 2rem;
}

.home-primary-link,
.home-secondary-link {
  padding: 0.8rem 1.2rem;
  border-radius: 0.7rem;
  font-weight: 800;
  text-decoration: none;
}

.home-primary-link {
  background: #13213a;
  color: white;
}

.home-secondary-link {
  border: 1px solid #bcc9da;
  background: white;
  color: #13213a;
}
</style>
