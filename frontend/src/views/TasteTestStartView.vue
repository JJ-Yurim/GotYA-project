<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useTasteTestStore } from '../stores/tasteTest'
import tasteBackground from '../assets/images/taste-test-background-empty.png'
import tasteMachine from '../assets/images/taste-gotya-machine.png'
import floatingCapsule from '../assets/images/taste-floating-capsule-orb.png'
import lastResultBackground from '../assets/images/taste-result/last-result-background.png'
import lastResultMachine from '../assets/images/taste-result/result-machine.png'
import '../assets/taste-test.css'

function capsuleStyle(left, top, size, hue, opacity, duration, delay, shiftX, shiftY, tilt, rotate) {
  return {
    '--capsule-left': left,
    '--capsule-top': top,
    '--capsule-size': size,
    '--capsule-hue': hue,
    '--capsule-opacity': opacity,
    '--capsule-duration': duration,
    '--capsule-delay': delay,
    '--capsule-shift-x': shiftX,
    '--capsule-shift-y': shiftY,
    '--capsule-tilt': tilt,
    '--capsule-rotate': rotate,
  }
}

const capsuleLayers = [
  { id: 1, depth: 'floor', mobile: true, style: capsuleStyle('-5%', '72%', 'clamp(170px, 16vw, 300px)', '315deg', '.9', '3.2s', '-1.1s', '5px', '-14px', '-3deg', '2deg') },
  { id: 3, depth: 'floor', mobile: false, style: capsuleStyle('14%', '70%', 'clamp(150px, 14vw, 265px)', '350deg', '.9', '3.9s', '-3.2s', '6px', '-16px', '-4deg', '3deg') },
  { id: 6, depth: 'floor', mobile: false, style: capsuleStyle('73%', '68%', 'clamp(150px, 14vw, 265px)', '0deg', '.9', '4.1s', '-3.7s', '-5px', '-17px', '3deg', '-3deg') },
  { id: 8, depth: 'floor', mobile: true, style: capsuleStyle('93%', '67%', 'clamp(150px, 14vw, 260px)', '110deg', '.86', '3.8s', '-3s', '-4px', '-15px', '4deg', '-2deg') },
  { id: 17, depth: 'air', mobile: true, style: capsuleStyle('6%', '18%', 'clamp(100px, 8.5vw, 160px)', '210deg', '.82', '2.6s', '-1.8s', '12px', '-52px', '-5deg', '4deg') },
  { id: 18, depth: 'air', mobile: false, style: capsuleStyle('20%', '28%', 'clamp(72px, 6vw, 110px)', '65deg', '.68', '3.2s', '-2.7s', '-10px', '-38px', '4deg', '-3deg') },
  { id: 19, depth: 'air', mobile: false, style: capsuleStyle('75%', '26%', 'clamp(76px, 6.4vw, 118px)', '300deg', '.7', '3.5s', '-3.3s', '11px', '-44px', '-4deg', '3deg') },
  { id: 20, depth: 'air', mobile: true, style: capsuleStyle('88%', '17%', 'clamp(105px, 9vw, 165px)', '340deg', '.84', '2.8s', '-2.3s', '-12px', '-48px', '5deg', '-4deg') },
]


const router = useRouter()
const route = useRoute()
const tasteTestStore = useTasteTestStore()
const showFreshStart = ref(route.query.restart === '1')
const previousResult = computed(() => (
  showFreshStart.value ? null : tasteTestStore.latestResult
))
const previousAxisRows = computed(() => previousResult.value?.axis_percentages || [])

function showStartPage() {
  tasteTestStore.startNewTest()
  showFreshStart.value = true
}

async function beginTest() {
  try {
    tasteTestStore.startNewTest()
    await router.push({ name: 'taste-test-questions' })
  } catch {
    // Route failures are surfaced by the current page state.
  }
}

onMounted(() => {
  Promise.all([
    tasteTestStore.fetchConfig(),
    tasteTestStore.fetchLatestResult(),
  ]).catch(() => {})
})
</script>

<template>
  <main
    class="taste-test-page taste-start-page"
    :class="{ 'taste-main-page': !previousResult, 'taste-last-result-page': previousResult }"
    :style="previousResult ? { '--last-result-bg-image': `url(${lastResultBackground})` } : {}"
  >
    <section class="taste-shell" :class="{ 'taste-main-shell': !previousResult }">
      <div v-if="previousResult" class="previous-taste-card">
        <img
          class="previous-result-machine"
          :src="lastResultMachine"
          alt=""
          aria-hidden="true"
        >
        <div class="result-capsule-visual" aria-hidden="true">
          <span class="gotya-capsule movie"></span>
          <span class="gotya-capsule book"></span>
        </div>

        <div class="previous-taste-copy">
          <span class="taste-kicker">MY LAST GOTYA</span>
          <p>이전에 뽑은 나의 문화 취향</p>
          <h1>{{ previousResult.result.name }}</h1>
          <strong>{{ previousResult.result.subtitle }}</strong>
          <p>{{ previousResult.result.summary }}</p>
          <div class="result-keywords">
            <span
              v-for="keyword in previousResult.result.keywords.slice(0, 8)"
              :key="keyword"
            >
              #{{ keyword }}
            </span>
          </div>
        </div>

        <div class="previous-taste-scores">
          <h2>나의 취향 구성</h2>
          <div v-for="row in previousAxisRows" :key="row.key" class="result-score-row">
            <div>
              <span>{{ row.left_label }}</span>
              <strong>{{ (Number(row.left_percentage) / 10).toFixed(1) }}</strong>
            </div>
            <div class="result-score-track" aria-hidden="true">
              <span :style="{ width: `${row.left_percentage}%` }"></span>
            </div>
            <div>
              <span>{{ row.right_label }}</span>
              <strong>{{ (Number(row.right_percentage) / 10).toFixed(1) }}</strong>
            </div>
          </div>
        </div>

        <button
          type="button"
          class="taste-primary-button previous-retest-button"
          @click="showStartPage"
        >
          다시 테스트하기
        </button>
      </div>

      <div
        v-else
        class="taste-start-hero"
        :style="{ '--taste-bg-image': `url(${tasteBackground})` }"
      >
        <div class="taste-floating-capsules" aria-hidden="true">
          <img
            v-for="capsule in capsuleLayers"
            :key="capsule.id"
            class="taste-floating-capsule"
            :class="[
              `taste-floating-capsule--${capsule.depth}`,
              { 'taste-floating-capsule--mobile': capsule.mobile },
            ]"
            :style="capsule.style"
            :src="floatingCapsule"
            alt=""
          >
        </div>

        <h1>GotYA World</h1>

        <img
          class="taste-machine-image"
          :src="tasteMachine"
          alt=""
          aria-hidden="true"
        >

        <div v-if="tasteTestStore.loading" class="taste-loading-card">
          취향 캡슐을 준비하고 있어요
        </div>
        <p v-else-if="tasteTestStore.error" class="taste-error">
          {{ tasteTestStore.error }}
        </p>

        <button
          type="button"
          class="taste-primary-button taste-gacha-start-button"
          :disabled="tasteTestStore.loading"
          @click="beginTest"
        >
          Start! <span aria-hidden="true"></span>
        </button>
      </div>
    </section>
  </main>
</template>
