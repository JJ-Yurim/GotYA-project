<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'

import { loadKakaoMap } from '../utils/loadKakaoMap'


const emit = defineEmits(['ready'])

const mapContainer = ref(null)
const loading = ref(true)
const error = ref('')
let map = null

async function initializeMap() {
  loading.value = true
  error.value = ''

  try {
    const kakao = await loadKakaoMap()
    map = new kakao.maps.Map(mapContainer.value, {
      center: new kakao.maps.LatLng(35.1595, 126.8526),
      level: 7,
    })
    emit('ready', map)
  } catch (loadError) {
    error.value = loadError.message || '지도를 불러오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

onMounted(initializeMap)

onBeforeUnmount(() => {
  map = null
})
</script>

<template>
  <div class="culture-map-frame">
    <div ref="mapContainer" class="culture-map-canvas" aria-label="광주 문화행사 지도"></div>
    <div v-if="loading" class="culture-map-status">지도를 불러오는 중입니다.</div>
    <div v-else-if="error" class="culture-map-status culture-map-error">
      <p>{{ error }}</p>
      <button type="button" @click="initializeMap">다시 시도</button>
    </div>
  </div>
</template>

<style scoped>
.culture-map-frame {
  position: relative;
  overflow: hidden;
  min-height: 560px;
  border: 1px solid #dde4dd;
  border-radius: 1.25rem;
  background: #eef1ec;
}

.culture-map-canvas {
  width: 100%;
  height: 560px;
}

.culture-map-status {
  position: absolute;
  z-index: 2;
  inset: 0;
  display: grid;
  place-content: center;
  gap: 0.75rem;
  text-align: center;
  color: #59635b;
  background: rgba(248, 250, 247, 0.92);
}

.culture-map-status p {
  margin: 0;
}

.culture-map-status button {
  justify-self: center;
  border: 0;
  border-radius: 999px;
  padding: 0.65rem 1rem;
  color: white;
  background: #2f6b4f;
  cursor: pointer;
}

.culture-map-error {
  color: #a83e2a;
}

@media (max-width: 680px) {
  .culture-map-frame,
  .culture-map-canvas {
    min-height: 460px;
    height: 460px;
  }
}
</style>
