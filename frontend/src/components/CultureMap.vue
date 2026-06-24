<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import { loadKakaoMap } from '../utils/loadKakaoMap'


const emit = defineEmits(['select-region', 'select-event', 'select-category'])

const props = defineProps({
  compact: { type: Boolean, default: false },
  items: { type: Array, default: () => [] },
  regionSummaries: { type: Array, default: () => [] },
})

const REGION_META = [
  ['서울', '서울특별시', 37.5665, 126.9780],
  ['부산', '부산광역시', 35.1796, 129.0756],
  ['대구', '대구광역시', 35.8714, 128.6014],
  ['인천', '인천광역시', 37.4563, 126.7052],
  ['광주', '광주광역시', 35.1595, 126.8526],
  ['대전', '대전광역시', 36.3504, 127.3845],
  ['울산', '울산광역시', 35.5384, 129.3114],
  ['세종', '세종특별자치시', 36.4800, 127.2890],
  ['경기', '경기도', 37.4138, 127.5183],
  ['강원', '강원특별자치도', 37.8228, 128.1555],
  ['충북', '충청북도', 36.6357, 127.4917],
  ['충남', '충청남도', 36.6588, 126.6728],
  ['전북', '전북특별자치도', 35.8203, 127.1088],
  ['전남', '전라남도', 34.8161, 126.4629],
  ['경북', '경상북도', 36.4919, 128.8889],
  ['경남', '경상남도', 35.4606, 128.2132],
  ['제주', '제주특별자치도', 33.4890, 126.4983],
]
const MAP_CATEGORIES = [
  ['', '전체'],
  ['공연', '공연'],
  ['전시', '전시'],
  ['축제·행사', '축제·행사'],
]

const mapContainer = ref(null)
const loading = ref(true)
const error = ref('')
const selectedRegion = ref(null)
const selectedEvent = ref(null)
const selectedCategory = ref('')
let kakaoApi = null
let map = null
let regionOverlays = []
let markers = []
let markerRenderId = 0
const geocodeCache = new Map()
const mapPositions = new Map()

const countsByRegion = computed(() => Object.fromEntries(
  props.regionSummaries.map(({ area, count }) => [area, count]),
))
const visibleRegions = computed(() => REGION_META.map(([area, name, lat, lng]) => ({
  area, name, lat, lng, count: countsByRegion.value[area] || 0,
})))

function clearOverlays() {
  regionOverlays.forEach((overlay) => overlay.setMap(null))
  markers.forEach((marker) => marker.setMap(null))
  regionOverlays = []
  markers = []
}

function renderRegions() {
  if (!map || !kakaoApi || selectedRegion.value) return
  clearOverlays()
  visibleRegions.value.forEach((region) => {
    const button = document.createElement('button')
    button.type = 'button'
    button.className = `culture-region-badge${region.count ? '' : ' is-empty'}`
    button.innerHTML = `<strong>${region.name}</strong><span>${region.count.toLocaleString()}건</span>`
    button.addEventListener('click', () => selectRegion(region))
    const overlay = new kakaoApi.maps.CustomOverlay({
      map,
      position: new kakaoApi.maps.LatLng(region.lat, region.lng),
      content: button,
      yAnchor: 0.5,
    })
    regionOverlays.push(overlay)
  })
}

function findPlacePosition(item) {
  const cached = geocodeCache.get(item.seq)
  if (cached !== undefined) return Promise.resolve(cached)

  const placeName = item.place?.place_name
  if (!placeName || !kakaoApi?.maps?.services) return Promise.resolve(null)

  const query = [item.place?.area, item.place?.sigungu, placeName].filter(Boolean).join(' ')
  const places = new kakaoApi.maps.services.Places()
  return new Promise((resolve) => {
    places.keywordSearch(query, (results, status) => {
      const result = status === kakaoApi.maps.services.Status.OK ? results[0] : null
      const position = result ? { lat: Number(result.y), lng: Number(result.x) } : null
      geocodeCache.set(item.seq, position)
      resolve(position)
    })
  })
}

async function renderMarkers() {
  if (!map || !kakaoApi || !selectedRegion.value) return
  const currentRenderId = ++markerRenderId
  markers.forEach((marker) => marker.setMap(null))
  markers = []
  mapPositions.clear()
  const bounds = new kakaoApi.maps.LatLngBounds()

  const resolvedItems = await Promise.all(props.items.map(async (item) => {
    const rawLat = item.place?.latitude
    const rawLng = item.place?.longitude
    let lat = rawLat == null || rawLat === '' ? NaN : Number(rawLat)
    let lng = rawLng == null || rawLng === '' ? NaN : Number(rawLng)
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
      const found = await findPlacePosition(item)
      lat = found?.lat
      lng = found?.lng
    }
    return { item, lat, lng }
  }))

  if (currentRenderId !== markerRenderId || !selectedRegion.value) return
  resolvedItems.forEach(({ item, lat, lng }) => {
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) return
    const position = new kakaoApi.maps.LatLng(lat, lng)
    const marker = new kakaoApi.maps.Marker({ map, position, title: item.title })
    kakaoApi.maps.event.addListener(marker, 'click', () => selectEvent(item))
    markers.push(marker)
    mapPositions.set(item.seq, { lat, lng })
    bounds.extend(position)
  })

  if (markers.length) map.setBounds(bounds, 70, 70, 70, 70)
}

async function selectRegion(region) {
  selectedRegion.value = region
  selectedEvent.value = null
  regionOverlays.forEach((overlay) => overlay.setMap(null))
  regionOverlays = []
  map.setCenter(new kakaoApi.maps.LatLng(region.lat, region.lng))
  map.setLevel(region.area === '제주' ? 9 : 10)
  emit('select-region', region.area, selectedCategory.value)
  await nextTick()
  map.relayout()
}

async function selectEvent(item) {
  selectedEvent.value = item
  emit('select-event', item)
  await nextTick()
  map.relayout()
  const position = mapPositions.get(item.seq)
  if (position) map.panTo(new kakaoApi.maps.LatLng(position.lat, position.lng))
}

function selectCategory(category) {
  if (selectedCategory.value === category) return
  selectedCategory.value = category
  selectedEvent.value = null
  markers.forEach((marker) => marker.setMap(null))
  markers = []
  emit('select-category', category, selectedRegion.value?.area || '')
}

async function showNationwide() {
  selectedRegion.value = null
  selectedEvent.value = null
  clearOverlays()
  await nextTick()
  map.relayout()
  map.setCenter(new kakaoApi.maps.LatLng(36.25, 127.85))
  map.setLevel(13)
  renderRegions()
}

function formatDate(value) {
  if (!value) return '-'
  return new Intl.DateTimeFormat('ko-KR').format(new Date(`${value}T00:00:00`))
}

async function initializeMap() {
  loading.value = true
  error.value = ''
  try {
    kakaoApi = await loadKakaoMap()
    map = new kakaoApi.maps.Map(mapContainer.value, {
      center: new kakaoApi.maps.LatLng(36.25, 127.85),
      level: 13,
    })
    map.addControl(new kakaoApi.maps.ZoomControl(), kakaoApi.maps.ControlPosition.RIGHT)
    renderRegions()
  } catch (loadError) {
    error.value = loadError.message || '지도를 불러오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

watch(() => props.regionSummaries, renderRegions, { deep: true })
watch(() => props.items, renderMarkers, { deep: true })

onMounted(initializeMap)
onBeforeUnmount(() => {
  clearOverlays()
  map = null
})
</script>

<template>
  <div class="culture-map-widget">
    <div class="culture-map-categorybar" role="group" aria-label="문화지도 카테고리">
      <span>카테고리</span>
      <button
        v-for="category in MAP_CATEGORIES"
        :key="category[0]"
        type="button"
        :class="{ active: selectedCategory === category[0] }"
        @click="selectCategory(category[0])"
      >{{ category[1] }}</button>
    </div>
    <div
      class="culture-map-explorer"
      :class="{ 'is-compact': compact, 'has-results': selectedRegion }"
    >
    <section class="culture-map-pane">
      <div class="culture-map-toolbar">
        <button v-if="selectedRegion" type="button" @click="showNationwide">← 전국 지도</button>
        <p v-if="selectedRegion"><strong>{{ selectedRegion.name }}</strong> 문화행사 {{ items.length }}개</p>
        <p v-else><strong>지역을 선택해 주세요</strong><span>시·도별 행사 건수를 확인할 수 있어요.</span></p>
      </div>
      <div class="culture-map-frame">
        <div ref="mapContainer" class="culture-map-canvas" aria-label="전국 문화행사 지도"></div>
        <div v-if="loading" class="culture-map-status">지도를 불러오는 중입니다.</div>
        <div v-else-if="error" class="culture-map-status culture-map-error">
          <p>{{ error }}</p>
          <button type="button" @click="initializeMap">다시 시도</button>
        </div>
      </div>
    </section>

    <aside v-if="selectedRegion" class="culture-event-panel" aria-live="polite">
      <div class="culture-event-panel-heading">
        <div>
          <span>{{ selectedRegion.name }}</span>
          <h3>문화행사 목록</h3>
        </div>
        <button type="button" aria-label="전국 지도로 돌아가기" @click="showNationwide">×</button>
      </div>
      <button
        v-for="item in items"
        :key="item.seq"
        type="button"
        class="culture-event-row"
        :class="{ active: selectedEvent?.seq === item.seq }"
        @click="selectEvent(item)"
      >
        <img v-if="item.thumbnail_url" :src="item.thumbnail_url" :alt="`${item.title} 이미지`" />
        <div v-else class="culture-event-thumb">문화</div>
        <div>
          <span>{{ item.main_category }} · {{ item.place?.sigungu || selectedRegion.name }}</span>
          <strong>{{ item.title }}</strong>
          <p>{{ formatDate(item.start_date) }} ~ {{ formatDate(item.end_date) }}</p>
          <small>{{ item.place?.place_name || item.place?.address || '장소 정보 없음' }}</small>
        </div>
      </button>
    </aside>
    </div>
  </div>
</template>

<style scoped>
.culture-map-categorybar { display: flex; align-items: center; overflow-x: auto; gap: .45rem; margin-bottom: .7rem; }
.culture-map-categorybar > span { margin-right: .2rem; color: #68736b; font-size: .72rem; font-weight: 800; }
.culture-map-categorybar button { flex: 0 0 auto; border: 1px solid #dce5dc; border-radius: 999px; padding: .5rem .8rem; color: #59635b; background: #fff; font-weight: 700; cursor: pointer; }
.culture-map-categorybar button.active { border-color: #2f6b4f; color: #fff; background: #2f6b4f; }
.culture-map-explorer { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
.culture-map-explorer.has-results { grid-template-columns: minmax(0, 55fr) minmax(260px, 45fr); }
.culture-map-pane { min-width: 0; }
.culture-map-toolbar { display: flex; align-items: center; min-height: 3rem; gap: 1rem; padding: .65rem 1rem; border: 1px solid #dde4dd; border-bottom: 0; border-radius: 1.25rem 1.25rem 0 0; background: #fff; }
.culture-map-toolbar button { border: 0; border-radius: 999px; padding: .55rem .8rem; color: #fff; background: #2f6b4f; font-weight: 800; cursor: pointer; }
.culture-map-toolbar p { display: flex; align-items: center; gap: .6rem; margin: 0; color: #68736b; font-size: .82rem; }
.culture-map-toolbar p strong { color: #17221a; }
.culture-map-frame { position: relative; overflow: hidden; min-height: 520px; border: 1px solid #dde4dd; border-radius: 0 0 1.25rem 1.25rem; background: #ccecdf; }
.culture-map-canvas { width: 100%; height: 520px; }
.is-compact .culture-map-frame { min-height: 430px; }
.is-compact .culture-map-canvas { height: 430px; }
.has-results .culture-map-frame, .has-results .culture-map-canvas { min-height: 380px; height: 380px; }
.culture-map-status { position: absolute; z-index: 2; inset: 0; display: grid; place-content: center; gap: .75rem; text-align: center; color: #59635b; background: rgba(248, 250, 247, .92); }
.culture-map-status p { margin: 0; }
.culture-map-status button { justify-self: center; border: 0; border-radius: 999px; padding: .65rem 1rem; color: white; background: #2f6b4f; cursor: pointer; }
.culture-map-error { color: #a83e2a; }
.culture-event-panel { overflow-x: hidden; overflow-y: auto; min-width: 0; max-height: 444px; border: 1px solid #dde4dd; border-radius: 1.25rem; background: #fff; box-shadow: 0 14px 35px rgba(29, 42, 32, .08); }
.culture-event-panel-heading { position: sticky; z-index: 2; top: 0; display: flex; align-items: center; justify-content: space-between; padding: 1rem 1.1rem; border-bottom: 1px solid #e6eae5; background: rgba(255,255,255,.96); }
.culture-event-panel-heading span { color: #f0643a; font-size: .68rem; font-weight: 800; }
.culture-event-panel-heading h3 { margin: .15rem 0 0; }
.culture-event-panel-heading button { border: 0; color: #68736b; background: transparent; font-size: 1.6rem; cursor: pointer; }
.culture-event-row { display: grid; grid-template-columns: 72px minmax(0, 1fr); gap: .8rem; width: 100%; border: 0; border-bottom: 1px solid #edf0ec; padding: .9rem; text-align: left; color: #17221a; background: #fff; cursor: pointer; }
.culture-event-row:hover, .culture-event-row.active { background: #eff7f1; }
.culture-event-row img, .culture-event-thumb { display: block; width: 72px; min-width: 72px; max-width: 72px; height: 92px; min-height: 92px; max-height: 92px; border-radius: .65rem; object-fit: cover; }
.culture-event-thumb { display: grid; place-items: center; color: #2f6b4f; background: #dcecdf; font-size: .75rem; font-weight: 800; }
.culture-event-row > div:last-child { min-width: 0; }
.culture-event-row span, .culture-event-row p, .culture-event-row small { display: block; overflow: hidden; margin: 0; color: #68736b; font-size: .68rem; text-overflow: ellipsis; white-space: nowrap; }
.culture-event-row strong { display: block; overflow: hidden; margin: .35rem 0 .45rem; font-size: .88rem; text-overflow: ellipsis; white-space: nowrap; }
.culture-event-row small { margin-top: .35rem; }
:global(.culture-region-badge) { display: flex; align-items: center; gap: .35rem; border: 2px solid white; border-radius: 999px; padding: .5rem .7rem; color: #fff; background: #2876d8; box-shadow: 0 5px 14px rgba(22,61,104,.25); white-space: nowrap; cursor: pointer; transform: translate(-50%, -50%); }
:global(.culture-region-badge:hover) { z-index: 10; background: #ed6b24; transform: translate(-50%, -50%) scale(1.06); }
:global(.culture-region-badge strong) { font-size: .8rem; }
:global(.culture-region-badge span) { border-radius: 999px; padding: .15rem .35rem; color: #245e9f; background: #fff; font-size: .65rem; font-weight: 800; }
:global(.culture-region-badge.is-empty) { opacity: .68; background: #708078; }
@media (max-width: 680px) {
  .culture-map-explorer.has-results { grid-template-columns: minmax(0, 52fr) minmax(210px, 48fr); gap: .6rem; }
  .culture-event-row { grid-template-columns: 56px minmax(0, 1fr); gap: .55rem; padding: .65rem; }
  .culture-event-row img, .culture-event-thumb { width: 56px; min-width: 56px; max-width: 56px; height: 72px; min-height: 72px; max-height: 72px; }
  .culture-event-panel-heading { padding: .75rem; }
  .culture-event-panel-heading h3 { font-size: .9rem; }
}
@media (max-width: 680px) {
  .culture-map-toolbar p span { display: none; }
  .culture-map-frame, .culture-map-canvas, .is-compact .culture-map-frame, .is-compact .culture-map-canvas { min-height: 400px; height: 400px; }
  :global(.culture-region-badge) { padding: .38rem .5rem; }
  :global(.culture-region-badge strong) { font-size: .68rem; }
}
@media (max-width: 480px) {
  .culture-map-explorer.has-results { grid-template-columns: minmax(0, 1fr) minmax(180px, .9fr); }
  .culture-map-toolbar { padding: .5rem .65rem; }
  .culture-map-toolbar p { display: none; }
}
</style>
