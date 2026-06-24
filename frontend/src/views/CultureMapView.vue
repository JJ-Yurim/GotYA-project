<script setup>
import { onMounted } from 'vue'

import CultureMap from '../components/CultureMap.vue'
import { useContentsStore } from '../stores/contents'
import '../assets/culture-map.css'


const contentStore = useContentsStore()

async function loadMapEvents() {
  try {
    await contentStore.fetchCultureMapItems()
  } catch {
    // 스토어의 mapError를 화면에 표시한다.
  }
}

onMounted(loadMapEvents)
</script>

<template>
  <main class="culture-map-page">
    <header class="culture-map-header">
      <div>
        <p>GWANGJU CULTURE MAP</p>
        <h1>지역별 문화지도</h1>
        <span>광주의 문화행사를 지도에서 한눈에 둘러보세요.</span>
      </div>
      <RouterLink to="/cultures">문화생활 목록으로</RouterLink>
    </header>

    <section class="culture-map-summary" aria-live="polite">
      <p v-if="contentStore.mapLoading">좌표가 있는 문화행사를 불러오는 중입니다.</p>
      <p v-else-if="contentStore.mapError" class="culture-map-api-error">
        {{ contentStore.mapError }}
        <button type="button" @click="loadMapEvents">다시 시도</button>
      </p>
      <p v-else>
        좌표가 확인된 행사 {{ contentStore.mapCount.toLocaleString() }}개 중
        {{ contentStore.mapItems.length.toLocaleString() }}개를 불러왔습니다.
      </p>
    </section>

    <CultureMap />

    <p class="culture-map-next-step">
      다음 단계에서 불러온 행사 좌표를 마커로 표시하고 상세 팝업과 연결합니다.
    </p>
  </main>
</template>
