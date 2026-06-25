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
        <div class="gacha-machine">
          <div class="gacha-top">
            <span></span><span></span><span></span>
          </div>
          <div class="gacha-window">
            <i class="capsule capsule-mint"></i>
            <i class="capsule capsule-blue"></i>
            <i class="capsule capsule-purple"></i>
            <i class="capsule capsule-peach"></i>
            <i class="capsule capsule-mint small"></i>
          </div>
          <div class="gacha-panel">
            <strong>GotYA</strong>
            <button type="button" tabindex="-1">PUSH</button>
          </div>
        </div>
        <div class="floating-capsules">
          <i class="capsule capsule-blue"></i>
          <i class="capsule capsule-peach"></i>
          <i class="capsule capsule-purple"></i>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
.home-page {
  min-height: calc(100vh - 82px);
  padding: clamp(2.2rem, 5vw, 5rem) 1.25rem;
  background:
    linear-gradient(180deg, rgba(245, 246, 248, 0.6), rgba(255, 255, 255, 0.96)),
    #fff;
}

.home-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(320px, 0.95fr);
  align-items: center;
  gap: clamp(2rem, 6vw, 5rem);
  width: min(1180px, 100%);
  margin: 0 auto;
  padding: clamp(2rem, 5vw, 4.4rem);
  border: 1px solid rgba(230, 234, 240, 0.9);
  border-radius: 32px;
  background:
    radial-gradient(circle at 80% 14%, rgba(92, 207, 195, 0.2), transparent 18rem),
    radial-gradient(circle at 18% 92%, rgba(255, 127, 127, 0.14), transparent 16rem),
    rgba(255, 255, 255, 0.88);
  box-shadow: var(--gotya-shadow-strong);
}

.home-eyebrow {
  margin: 0 0 1rem;
  color: var(--gotya-mint-dark);
  font-size: 0.82rem;
  font-weight: 950;
  letter-spacing: 0.16em;
}

.home-copy h1 {
  margin: 0;
  color: var(--gotya-navy);
  font-size: clamp(2.35rem, 5.4vw, 5.4rem);
  line-height: 1.06;
  letter-spacing: -0.072em;
}

.home-copy h1 span {
  color: var(--gotya-mint-dark);
}

.home-description {
  margin: 1.35rem 0 0;
  color: #536176;
  font-size: clamp(1.05rem, 2vw, 1.35rem);
  font-weight: 750;
  line-height: 1.7;
}

.home-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 2.25rem;
}

.home-primary-link,
.home-secondary-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 54px;
  border-radius: var(--gotya-radius-button);
  padding: 0.92rem 1.35rem;
  font-weight: 920;
  text-decoration: none;
}

.home-primary-link {
  border: 1px solid var(--gotya-mint);
  color: var(--gotya-navy);
  background: var(--gotya-mint);
  box-shadow: 0 14px 30px rgba(92, 207, 195, 0.28);
}

.home-primary-link:hover,
.home-secondary-link:hover {
  transform: translateY(-3px);
}

.home-secondary-link {
  border: 1px solid var(--gotya-border);
  color: var(--gotya-navy);
  background: white;
}

.gacha-stage {
  position: relative;
  display: grid;
  min-height: 470px;
  place-items: center;
}

.gacha-machine {
  position: relative;
  width: min(360px, 100%);
  border: 10px solid var(--gotya-navy);
  border-radius: 36px;
  padding: 1.15rem;
  background: linear-gradient(180deg, #fff, #f7fbfb);
  box-shadow:
    0 24px 0 #111625,
    0 36px 70px rgba(26, 31, 46, 0.18);
}

.gacha-top {
  display: flex;
  justify-content: center;
  gap: 0.55rem;
  margin-bottom: 0.9rem;
}

.gacha-top span {
  width: 0.85rem;
  height: 0.85rem;
  border-radius: 50%;
  background: var(--gotya-peach);
}

.gacha-top span:nth-child(2) {
  background: var(--gotya-mint);
}

.gacha-top span:nth-child(3) {
  background: var(--gotya-purple);
}

.gacha-window {
  position: relative;
  overflow: hidden;
  height: 245px;
  border: 8px solid #e9edf3;
  border-radius: 28px;
  background:
    radial-gradient(circle at 26% 28%, rgba(255, 255, 255, 0.85), transparent 6rem),
    linear-gradient(160deg, rgba(92, 207, 195, 0.22), rgba(139, 108, 246, 0.18));
}

.gacha-window .capsule {
  position: absolute;
}

.gacha-window .capsule:nth-child(1) { top: 24px; left: 38px; transform: rotate(-20deg); }
.gacha-window .capsule:nth-child(2) { top: 82px; right: 36px; transform: rotate(18deg); }
.gacha-window .capsule:nth-child(3) { bottom: 28px; left: 70px; transform: rotate(10deg); }
.gacha-window .capsule:nth-child(4) { bottom: 42px; right: 78px; transform: rotate(-12deg); }
.gacha-window .capsule:nth-child(5) { top: 128px; left: 142px; }

.gacha-panel {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 1rem;
  border-radius: 24px;
  padding: 1rem;
  background: var(--gotya-gray);
}

.gacha-panel strong {
  font-size: 1.35rem;
  letter-spacing: -0.04em;
}

.gacha-panel button {
  border: 0;
  border-radius: 999px;
  padding: 0.85rem 1.05rem;
  color: white;
  background: var(--gotya-peach);
  font-weight: 950;
}

.capsule {
  display: inline-block;
  width: 74px;
  height: 48px;
  border: 4px solid rgba(26, 31, 46, 0.88);
  border-radius: 999px;
  background: linear-gradient(90deg, currentColor 0 50%, #fff 50% 100%);
  box-shadow: 0 12px 24px rgba(26, 31, 46, 0.12);
}

.capsule.small {
  width: 52px;
  height: 34px;
}

.capsule-mint { color: var(--gotya-mint); }
.capsule-blue { color: var(--gotya-blue); }
.capsule-purple { color: var(--gotya-purple); }
.capsule-peach { color: var(--gotya-peach); }

.floating-capsules .capsule {
  position: absolute;
}

.floating-capsules .capsule:nth-child(1) { top: 16px; right: 18px; transform: rotate(20deg); }
.floating-capsules .capsule:nth-child(2) { right: 0; bottom: 42px; transform: rotate(-18deg); }
.floating-capsules .capsule:nth-child(3) { bottom: 10px; left: 16px; transform: rotate(16deg); }

@media (max-width: 900px) {
  .home-hero {
    grid-template-columns: 1fr;
  }

  .gacha-stage {
    min-height: 390px;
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

  .home-primary-link,
  .home-secondary-link {
    width: 100%;
  }
}
</style>
