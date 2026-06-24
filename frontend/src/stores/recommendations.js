import { ref } from 'vue'
import { defineStore } from 'pinia'

import api from '../api'


export const useRecommendationStore = defineStore('recommendations', () => {
  const result = ref(null)
  const loading = ref(false)
  const error = ref('')

  function extractError(requestError) {
    if (requestError.code === 'ECONNABORTED') {
      return 'AI 추천 응답 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.'
    }
    const data = requestError.response?.data
    if (data?.detail) return data.detail
    if (data && typeof data === 'object') {
      const first = Object.values(data).flat()[0]
      if (first) return String(first)
    }
    return '추천 결과를 생성하지 못했습니다.'
  }

  async function generateRecommendations({ tasteType = '', perType = 3 } = {}) {
    loading.value = true
    error.value = ''
    try {
      const payload = { per_type: perType }
      if (tasteType) payload.taste_type = tasteType
      const { data } = await api.post(
        '/tastes/recommendations/generate/',
        payload,
        { timeout: 60000 },
      )
      result.value = data
      return data
    } catch (requestError) {
      error.value = extractError(requestError)
      throw requestError
    } finally {
      loading.value = false
    }
  }

  return {
    result,
    loading,
    error,
    generateRecommendations,
  }
})
