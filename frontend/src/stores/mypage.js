import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import api from '../api'


export const useMyPageStore = defineStore('mypage', () => {
  const bookmarks = ref([])
  const count = ref(0)
  const next = ref(null)
  const selectedType = ref('')
  const page = ref(1)
  const loading = ref(false)
  const error = ref('')

  const hasMore = computed(() => Boolean(next.value))

  function messageFrom(requestError, fallback) {
    return requestError.response?.data?.detail || fallback
  }

  async function fetchBookmarks({ contentType = selectedType.value, targetPage = 1, append = false } = {}) {
    if (loading.value) return null

    loading.value = true
    error.value = ''
    try {
      const params = { page: targetPage, page_size: 12 }
      if (contentType) params.content_type = contentType

      const { data } = await api.get('/tastes/bookmarks/', { params })
      selectedType.value = contentType
      page.value = targetPage
      bookmarks.value = append ? [...bookmarks.value, ...data.results] : data.results
      count.value = data.count
      next.value = data.next
      return data
    } catch (requestError) {
      error.value = messageFrom(requestError, '찜 목록을 불러오지 못했습니다.')
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function fetchNextBookmarks() {
    if (!next.value || loading.value) return null
    return fetchBookmarks({
      contentType: selectedType.value,
      targetPage: page.value + 1,
      append: true,
    })
  }

  function reset() {
    bookmarks.value = []
    count.value = 0
    next.value = null
    page.value = 1
    error.value = ''
  }

  return {
    bookmarks,
    count,
    next,
    selectedType,
    page,
    loading,
    error,
    hasMore,
    fetchBookmarks,
    fetchNextBookmarks,
    reset,
  }
})
