import axios from 'axios'
import type { TripFormData, TripPlanResponse } from '@/types'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json'
  }
})

function getTripPlanTimeoutMs(travelDays: number): number {
  const minimumTimeout = 120000
  const maximumTimeout = 480000
  const adaptiveTimeout = travelDays * 20000

  return Math.min(Math.max(adaptiveTimeout, minimumTimeout), maximumTimeout)
}

function normalizeApiError(error: any): string {
  const status = error?.response?.status
  const detail = error?.response?.data?.detail || ''
  const rawMessage = detail || error?.message || ''

  if (status === 401 || /401/.test(rawMessage) || /无效的sk token/i.test(rawMessage)) {
    return 'LLM 配置无效：请检查 backend/.env 中的 LLM_API_KEY 和 LLM_BASE_URL，并重启后端服务'
  }

  if (/未配置 LLM_API_KEY/i.test(rawMessage) || /OPENAI_API_KEY/i.test(rawMessage)) {
    return '未配置 LLM Key：请在 backend/.env 中设置 LLM_API_KEY，并重启后端服务'
  }

  if (/AMAP_API_KEY/i.test(rawMessage)) {
    return '未配置高德地图服务 Key：请检查 backend/.env 中的 AMAP_API_KEY'
  }

  if (error?.code === 'ECONNABORTED' || /timeout/i.test(rawMessage)) {
    return '生成时间超过当前等待上限。长天数行程会更慢，请稍后重试或先缩短旅行天数。'
  }

  return rawMessage || '生成旅行计划失败，请稍后重试'
}

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    console.log('发送请求:', config.method?.toUpperCase(), config.url)
    return config
  },
  (error) => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    console.log('收到响应:', response.status, response.config.url)
    return response
  },
  (error) => {
    console.error('响应错误:', error.response?.status, error.message)
    return Promise.reject(error)
  }
)

/**
 * 生成旅行计划
 */
export async function generateTripPlan(formData: TripFormData): Promise<TripPlanResponse> {
  try {
    const response = await apiClient.post<TripPlanResponse>('/api/trip/plan', formData, {
      timeout: getTripPlanTimeoutMs(formData.travel_days)
    })
    return response.data
  } catch (error: any) {
    console.error('生成旅行计划失败:', error)
    throw new Error(normalizeApiError(error))
  }
}

/**
 * 健康检查
 */
export async function healthCheck(): Promise<any> {
  try {
    const response = await apiClient.get('/health')
    return response.data
  } catch (error: any) {
    console.error('健康检查失败:', error)
    throw new Error(error.message || '健康检查失败')
  }
}

export default apiClient
