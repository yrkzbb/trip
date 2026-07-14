<template>
  <main class="result-shell">
    <template v-if="tripPlan">
      <header class="topbar">
        <div>
          <span class="eyebrow">Route board</span>
          <h1>{{ tripPlan.city }}旅行计划</h1>
          <p>{{ tripPlan.start_date }} 至 {{ tripPlan.end_date }}</p>
        </div>
        <a-space wrap>
          <a-button @click="goBack">返回创建</a-button>
          <a-button v-if="!editMode" @click="toggleEditMode">编辑行程</a-button>
          <a-button v-else type="primary" @click="saveChanges">保存修改</a-button>
          <a-button v-if="editMode" @click="cancelEdit">取消编辑</a-button>
          <a-dropdown v-if="!editMode">
            <template #overlay>
              <a-menu>
                <a-menu-item key="image" @click="exportAsImage">导出为图片</a-menu-item>
                <a-menu-item key="pdf" @click="exportAsPDF">导出为PDF</a-menu-item>
              </a-menu>
            </template>
            <a-button>导出行程 <DownOutlined /></a-button>
          </a-dropdown>
        </a-space>
      </header>

      <section class="board main-content">
        <aside class="summary-rail">
          <div class="summary-block">
            <span class="summary-label">总天数</span>
            <strong>{{ tripPlan.days.length }}</strong>
          </div>
          <div class="summary-block">
            <span class="summary-label">景点数</span>
            <strong>{{ totalAttractions }}</strong>
          </div>
          <div class="summary-block" v-if="tripPlan.budget">
            <span class="summary-label">预估总费用</span>
            <strong>¥{{ tripPlan.budget.total }}</strong>
          </div>
          <nav class="section-nav">
            <button @click="scrollToSection({ key: 'overview' })">概览</button>
            <button v-if="tripPlan.budget" @click="scrollToSection({ key: 'budget' })">预算</button>
            <button @click="scrollToSection({ key: 'map' })">地图</button>
            <button @click="scrollToSection({ key: 'days' })">每日路线</button>
            <button v-if="tripPlan.weather_info?.length" @click="scrollToSection({ key: 'weather' })">天气</button>
          </nav>
        </aside>

        <section class="route-canvas">
          <section id="overview" class="hero-strip">
            <div>
              <span class="eyebrow">Overall suggestion</span>
              <p>{{ tripPlan.overall_suggestions }}</p>
            </div>
          </section>

          <section class="split-grid">
            <div id="budget" v-if="tripPlan.budget" class="budget-panel">
              <div class="panel-heading">
                <span class="eyebrow">Budget</span>
                <h2>费用预估</h2>
              </div>
              <div class="budget-lines">
                <div>
                  <span>景点门票</span>
                  <strong>¥{{ tripPlan.budget.total_attractions }}</strong>
                </div>
                <div>
                  <span>酒店住宿</span>
                  <strong>¥{{ tripPlan.budget.total_hotels }}</strong>
                </div>
                <div>
                  <span>餐饮费用</span>
                  <strong>¥{{ tripPlan.budget.total_meals }}</strong>
                </div>
                <div>
                  <span>交通费用</span>
                  <strong>¥{{ tripPlan.budget.total_transportation }}</strong>
                </div>
              </div>
              <div class="budget-total">
                <span>总计</span>
                <strong>¥{{ tripPlan.budget.total }}</strong>
              </div>
            </div>

            <div id="map" class="map-panel">
              <div class="panel-heading">
                <span class="eyebrow">Map</span>
                <h2>路线地图</h2>
              </div>
              <div class="map-container">
                <div id="amap-container"></div>
                <div v-if="mapError" class="map-error-overlay">
                  <strong>地图加载失败</strong>
                  <span>{{ mapError }}</span>
                </div>
              </div>
            </div>
          </section>

          <section id="days" class="days-board">
            <div class="panel-heading">
              <span class="eyebrow">Daily route</span>
              <h2>每日路线</h2>
            </div>

            <article v-for="(day, dayIndex) in tripPlan.days" :key="dayIndex" :id="`day-${dayIndex}`" class="day-row">
              <div class="day-stamp">
                <strong>Day {{ day.day_index + 1 }}</strong>
                <span>{{ day.date }}</span>
              </div>

              <div class="day-content">
                <div class="day-note">
                  <p>{{ day.description }}</p>
                  <div class="day-tags">
                    <span>{{ day.transportation }}</span>
                    <span>{{ day.accommodation }}</span>
                  </div>
                </div>

                <div class="attraction-list">
                  <div v-for="(item, index) in day.attractions" :key="`${dayIndex}-${index}-${item.name}`" class="place-item">
                    <div class="place-image-wrap">
                      <img
                        :src="getAttractionImage(item.name, index)"
                        :alt="item.name"
                        class="place-image"
                        @error="handleImageError"
                      />
                      <span class="place-index">{{ index + 1 }}</span>
                    </div>
                    <div class="place-copy">
                      <div class="place-title-line">
                        <h3>{{ item.name }}</h3>
                        <span v-if="item.ticket_price">¥{{ item.ticket_price }}</span>
                      </div>

                      <template v-if="editMode">
                        <a-input v-model:value="item.address" size="small" />
                        <a-input-number v-model:value="item.visit_duration" :min="10" :max="480" size="small" class="duration-input" />
                        <a-textarea v-model:value="item.description" :rows="2" size="small" />
                        <a-space class="edit-actions">
                          <a-button size="small" @click="moveAttraction(day.day_index, index, 'up')" :disabled="index === 0">上移</a-button>
                          <a-button size="small" @click="moveAttraction(day.day_index, index, 'down')" :disabled="index === day.attractions.length - 1">下移</a-button>
                          <a-button size="small" danger @click="deleteAttraction(day.day_index, index)">删除</a-button>
                        </a-space>
                      </template>

                      <template v-else>
                        <p class="place-address">{{ item.address }}</p>
                        <p>{{ item.description }}</p>
                        <div class="place-meta">
                          <span>{{ item.visit_duration }} 分钟</span>
                          <span v-if="item.rating">评分 {{ item.rating }}</span>
                        </div>
                      </template>
                    </div>
                  </div>
                </div>

                <div class="support-grid">
                  <div v-if="day.hotel" class="support-panel">
                    <span class="mini-title">住宿推荐</span>
                    <strong>{{ day.hotel.name }}</strong>
                    <p>{{ day.hotel.address }}</p>
                    <p>{{ day.hotel.type }} · {{ day.hotel.price_range }} · {{ day.hotel.rating }}</p>
                  </div>
                  <div class="support-panel">
                    <span class="mini-title">餐饮安排</span>
                    <div v-for="meal in day.meals" :key="meal.type" class="meal-line">
                      <span>{{ getMealLabel(meal.type) }}</span>
                      <strong>{{ meal.name }}</strong>
                    </div>
                  </div>
                </div>
              </div>
            </article>
          </section>

          <section id="weather" v-if="tripPlan.weather_info && tripPlan.weather_info.length > 0" class="weather-board">
            <div class="panel-heading">
              <span class="eyebrow">Weather</span>
              <h2>天气参考</h2>
            </div>
            <div class="weather-grid">
              <div v-for="item in tripPlan.weather_info" :key="item.date" class="weather-tile">
                <strong>{{ item.date }}</strong>
                <span>白天 {{ item.day_weather }} {{ item.day_temp }}°C</span>
                <span>夜间 {{ item.night_weather }} {{ item.night_temp }}°C</span>
                <small>{{ item.wind_direction }} {{ item.wind_power }}</small>
              </div>
            </div>
          </section>
        </section>
      </section>

      <a-back-top :visibility-height="300">
        <div class="back-top-button">↑</div>
      </a-back-top>
    </template>

    <a-empty v-else description="没有找到旅行计划数据" class="empty-state">
      <a-button type="primary" @click="goBack">返回首页创建行程</a-button>
    </a-empty>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, computed } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { DownOutlined } from '@ant-design/icons-vue'
import AMapLoader from '@amap/amap-jsapi-loader'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'
import type { TripPlan } from '@/types'

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')
const router = useRouter()
const tripPlan = ref<TripPlan | null>(null)
const editMode = ref(false)
const originalPlan = ref<TripPlan | null>(null)
const attractionPhotos = ref<Record<string, string>>({})
const mapError = ref('')
const activeSection = ref('overview')
let map: any = null

const totalAttractions = computed(() => {
  return tripPlan.value?.days.reduce((total, day) => total + day.attractions.length, 0) || 0
})

onMounted(async () => {
  const data = sessionStorage.getItem('tripPlan')
  if (data) {
    tripPlan.value = JSON.parse(data)
    await loadAttractionPhotos()
    await nextTick()
    initMap()
  }
})

const goBack = () => {
  router.push('/')
}

const scrollToSection = ({ key }: { key: string }) => {
  activeSection.value = key
  const element = document.getElementById(key)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const toggleEditMode = () => {
  editMode.value = true
  originalPlan.value = JSON.parse(JSON.stringify(tripPlan.value))
  message.info('进入编辑模式')
}

const saveChanges = () => {
  editMode.value = false
  if (tripPlan.value) {
    sessionStorage.setItem('tripPlan', JSON.stringify(tripPlan.value))
  }
  message.success('修改已保存')

  if (map) {
    map.destroy()
  }
  nextTick(() => {
    initMap()
  })
}

const cancelEdit = () => {
  if (originalPlan.value) {
    tripPlan.value = JSON.parse(JSON.stringify(originalPlan.value))
  }
  editMode.value = false
  message.info('已取消编辑')
}

const deleteAttraction = (dayIndex: number, attrIndex: number) => {
  if (!tripPlan.value) return

  const day = tripPlan.value.days[dayIndex]
  if (day.attractions.length <= 1) {
    message.warning('每天至少需要保留一个景点')
    return
  }

  day.attractions.splice(attrIndex, 1)
  message.success('景点已删除')
}

const moveAttraction = (dayIndex: number, attrIndex: number, direction: 'up' | 'down') => {
  if (!tripPlan.value) return

  const day = tripPlan.value.days[dayIndex]
  const attractions = day.attractions

  if (direction === 'up' && attrIndex > 0) {
    [attractions[attrIndex], attractions[attrIndex - 1]] = [attractions[attrIndex - 1], attractions[attrIndex]]
  } else if (direction === 'down' && attrIndex < attractions.length - 1) {
    [attractions[attrIndex], attractions[attrIndex + 1]] = [attractions[attrIndex + 1], attractions[attrIndex]]
  }
}

const getMealLabel = (type: string): string => {
  const labels: Record<string, string> = {
    breakfast: '早餐',
    lunch: '午餐',
    dinner: '晚餐',
    snack: '小吃'
  }
  return labels[type] || type
}

const loadAttractionPhotos = async () => {
  if (!tripPlan.value) return

  const promises: Promise<void>[] = []

  tripPlan.value.days.forEach(day => {
    day.attractions.forEach(attraction => {
      const params = new URLSearchParams({
        name: attraction.name,
        city: tripPlan.value?.city || ''
      })
      const promise = fetch(`${apiBaseUrl}/api/poi/photo?${params.toString()}`)
        .then(res => res.json())
        .then(data => {
          if (data.success && data.data.photo_url) {
            attractionPhotos.value[attraction.name] = data.data.photo_url
          }
        })
        .catch(err => {
          console.error(`获取${attraction.name}图片失败:`, err)
        })

      promises.push(promise)
    })
  })

  await Promise.all(promises)
}

const getAttractionImage = (name: string, index: number): string => {
  if (attractionPhotos.value[name]) {
    return attractionPhotos.value[name]
  }

  const colors = [
    { start: '#0f766e', end: '#f2c14e' },
    { start: '#12312f', end: '#e85d4f' },
    { start: '#2f6f8f', end: '#e6a756' },
    { start: '#4f6f52', end: '#d65f4b' },
    { start: '#5d5965', end: '#0f766e' }
  ]
  const colorIndex = index % colors.length
  const { start, end } = colors[colorIndex]

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300">
    <defs>
      <linearGradient id="grad${index}" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:${start};stop-opacity:1" />
        <stop offset="100%" style="stop-color:${end};stop-opacity:1" />
      </linearGradient>
    </defs>
    <rect width="400" height="300" fill="url(#grad${index})"/>
    <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="bold" fill="white">${name}</text>
  </svg>`

  return `data:image/svg+xml;base64,${btoa(unescape(encodeURIComponent(svg)))}`
}

const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="300"%3E%3Crect width="400" height="300" fill="%23ece7d9"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" font-family="sans-serif" font-size="18" fill="%2353615f"%3E图片加载失败%3C/text%3E%3C/svg%3E'
}

const exportAsImage = async () => {
  try {
    message.loading({ content: '正在生成图片...', key: 'export', duration: 0 })

    const element = document.querySelector('.main-content') as HTMLElement
    if (!element) {
      throw new Error('未找到内容元素')
    }

    const exportContainer = document.createElement('div')
    exportContainer.style.width = element.offsetWidth + 'px'
    exportContainer.style.backgroundColor = '#f7f5ef'
    exportContainer.style.padding = '20px'
    exportContainer.innerHTML = element.innerHTML

    const mapContainer = document.getElementById('amap-container')
    if (mapContainer && map) {
      const mapCanvas = mapContainer.querySelector('canvas')
      if (mapCanvas) {
        const mapSnapshot = mapCanvas.toDataURL('image/png')
        const exportMapContainer = exportContainer.querySelector('#amap-container')
        if (exportMapContainer) {
          exportMapContainer.innerHTML = `<img src="${mapSnapshot}" style="width:100%;height:100%;object-fit:cover;" />`
        }
      }
    }

    exportContainer.style.position = 'absolute'
    exportContainer.style.left = '-9999px'
    document.body.appendChild(exportContainer)

    const canvas = await html2canvas(exportContainer, {
      backgroundColor: '#f7f5ef',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true
    })

    document.body.removeChild(exportContainer)

    const link = document.createElement('a')
    link.download = `旅行计划_${tripPlan.value?.city}_${new Date().getTime()}.png`
    link.href = canvas.toDataURL('image/png')
    link.click()

    message.success({ content: '图片导出成功', key: 'export' })
  } catch (error: any) {
    console.error('导出图片失败:', error)
    message.error({ content: `导出图片失败: ${error.message}`, key: 'export' })
  }
}

const exportAsPDF = async () => {
  try {
    message.loading({ content: '正在生成PDF...', key: 'export', duration: 0 })

    const element = document.querySelector('.main-content') as HTMLElement
    if (!element) {
      throw new Error('未找到内容元素')
    }

    const exportContainer = document.createElement('div')
    exportContainer.style.width = element.offsetWidth + 'px'
    exportContainer.style.backgroundColor = '#f7f5ef'
    exportContainer.style.padding = '20px'
    exportContainer.innerHTML = element.innerHTML

    const mapContainer = document.getElementById('amap-container')
    if (mapContainer && map) {
      const mapCanvas = mapContainer.querySelector('canvas')
      if (mapCanvas) {
        const mapSnapshot = mapCanvas.toDataURL('image/png')
        const exportMapContainer = exportContainer.querySelector('#amap-container')
        if (exportMapContainer) {
          exportMapContainer.innerHTML = `<img src="${mapSnapshot}" style="width:100%;height:100%;object-fit:cover;" />`
        }
      }
    }

    exportContainer.style.position = 'absolute'
    exportContainer.style.left = '-9999px'
    document.body.appendChild(exportContainer)

    const canvas = await html2canvas(exportContainer, {
      backgroundColor: '#f7f5ef',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true
    })

    document.body.removeChild(exportContainer)

    const imgData = canvas.toDataURL('image/png')
    const pdf = new jsPDF({
      orientation: 'portrait',
      unit: 'mm',
      format: 'a4'
    })

    const imgWidth = 210
    const imgHeight = (canvas.height * imgWidth) / canvas.width
    let heightLeft = imgHeight
    let position = 0

    pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
    heightLeft -= 297

    while (heightLeft > 0) {
      position = heightLeft - imgHeight
      pdf.addPage()
      pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight)
      heightLeft -= 297
    }

    pdf.save(`旅行计划_${tripPlan.value?.city}_${new Date().getTime()}.pdf`)
    message.success({ content: 'PDF导出成功', key: 'export' })
  } catch (error: any) {
    console.error('导出PDF失败:', error)
    message.error({ content: `导出PDF失败: ${error.message}`, key: 'export' })
  }
}

const initMap = async () => {
  try {
    mapError.value = ''

    const amapWebJsKey = import.meta.env.VITE_AMAP_WEB_JS_KEY
    if (!amapWebJsKey) {
      mapError.value = '未配置前端高德地图 JS API Key。请在 frontend/.env 中设置 VITE_AMAP_WEB_JS_KEY，然后重启前端开发服务器。'
      message.error('缺少高德地图 JS API Key')
      return
    }

    const AMap = await AMapLoader.load({
      key: amapWebJsKey,
      version: '2.0',
      plugins: ['AMap.Marker', 'AMap.Polyline', 'AMap.InfoWindow']
    })

    map = new AMap.Map('amap-container', {
      zoom: 12,
      center: [116.397128, 39.916527],
      viewMode: '3D'
    })

    addAttractionMarkers(AMap)
  } catch (error) {
    console.error('地图加载失败:', error)
    const errorMessage = error instanceof Error ? error.message : '请检查高德地图 JS API Key、域名白名单和浏览器控制台'
    mapError.value = errorMessage
    message.error('地图加载失败')
  }
}

const addAttractionMarkers = (AMap: any) => {
  if (!tripPlan.value) return

  const markers: any[] = []
  const allAttractions: any[] = []

  tripPlan.value.days.forEach((day, dayIndex) => {
    day.attractions.forEach((attraction, attrIndex) => {
      if (attraction.location && attraction.location.longitude && attraction.location.latitude) {
        allAttractions.push({
          ...attraction,
          dayIndex,
          attrIndex
        })
      }
    })
  })

  allAttractions.forEach((attraction, index) => {
    const marker = new AMap.Marker({
      position: [attraction.location.longitude, attraction.location.latitude],
      title: attraction.name,
      label: {
        content: `<div style="background: #0f766e; color: white; padding: 4px 8px; font-size: 12px;">${index + 1}</div>`,
        offset: new AMap.Pixel(0, -30)
      }
    })

    const infoWindow = new AMap.InfoWindow({
      content: `
        <div style="padding: 10px;">
          <h4 style="margin: 0 0 8px 0;">${attraction.name}</h4>
          <p style="margin: 4px 0;"><strong>地址:</strong> ${attraction.address}</p>
          <p style="margin: 4px 0;"><strong>游览时长:</strong> ${attraction.visit_duration}分钟</p>
          <p style="margin: 4px 0;"><strong>描述:</strong> ${attraction.description}</p>
          <p style="margin: 4px 0; color: #0f766e;"><strong>第${attraction.dayIndex + 1}天 景点${attraction.attrIndex + 1}</strong></p>
        </div>
      `,
      offset: new AMap.Pixel(0, -30)
    })

    marker.on('click', () => {
      infoWindow.open(map, marker.getPosition())
    })

    markers.push(marker)
  })

  map.add(markers)

  if (allAttractions.length > 0) {
    map.setFitView(markers)
  }

  drawRoutes(AMap, allAttractions)
}

const drawRoutes = (AMap: any, attractions: any[]) => {
  if (attractions.length < 2) return

  const dayGroups: any = {}
  attractions.forEach(attr => {
    if (!dayGroups[attr.dayIndex]) {
      dayGroups[attr.dayIndex] = []
    }
    dayGroups[attr.dayIndex].push(attr)
  })

  Object.values(dayGroups).forEach((dayAttractions: any) => {
    if (dayAttractions.length < 2) return

    const path = dayAttractions.map((attr: any) => [
      attr.location.longitude,
      attr.location.latitude
    ])

    const polyline = new AMap.Polyline({
      path: path,
      strokeColor: '#e85d4f',
      strokeWeight: 4,
      strokeOpacity: 0.85,
      strokeStyle: 'solid',
      showDir: true
    })

    map.add(polyline)
  })
}
</script>

<style scoped>
.result-shell {
  min-height: calc(100vh - 112px);
  padding: 28px;
  background: #f7f5ef;
  color: #152321;
}

.topbar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  max-width: 1500px;
  margin: 0 auto 24px;
  padding: 24px 0;
  border-bottom: 1px solid #d8d2c2;
}

.topbar h1 {
  margin: 6px 0;
  font-size: 42px;
  line-height: 1.1;
  font-weight: 850;
  letter-spacing: 0;
}

.topbar p {
  margin: 0;
  color: #53615f;
}

.eyebrow {
  color: #d65f4b;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.board {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  gap: 24px;
  max-width: 1500px;
  margin: 0 auto;
}

.summary-rail {
  position: sticky;
  top: 24px;
  align-self: start;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.summary-block {
  padding: 18px;
  border: 1px solid #d8d2c2;
  background: #fffcf4;
}

.summary-label {
  display: block;
  color: #6b756f;
  font-size: 13px;
  margin-bottom: 8px;
}

.summary-block strong {
  font-size: 28px;
  line-height: 1;
}

.section-nav {
  display: grid;
  gap: 8px;
  margin-top: 8px;
}

.section-nav button {
  height: 42px;
  border: 1px solid #d8d2c2;
  background: #ffffff;
  color: #152321;
  cursor: pointer;
  text-align: left;
  padding: 0 14px;
  font-weight: 700;
}

.section-nav button:hover {
  border-color: #0f766e;
  color: #0f766e;
}

.route-canvas {
  display: flex;
  flex-direction: column;
  gap: 24px;
  min-width: 0;
}

.hero-strip,
.budget-panel,
.map-panel,
.days-board,
.weather-board {
  border: 1px solid #d8d2c2;
  background: #fffcf4;
}

.hero-strip {
  padding: 34px;
  background: #12312f;
}

.hero-strip p {
  max-width: 950px;
  margin: 10px 0 0;
  color: #edf8f5;
  font-size: 22px;
  line-height: 1.7;
}

.split-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.36fr) minmax(0, 0.64fr);
  gap: 24px;
}

.panel-heading {
  padding: 24px 24px 0;
}

.panel-heading h2 {
  margin: 6px 0 0;
  font-size: 26px;
  font-weight: 850;
}

.budget-lines {
  display: grid;
  gap: 14px;
  padding: 24px;
}

.budget-lines div,
.budget-total {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 0;
  border-bottom: 1px solid #e3dccb;
}

.budget-lines span {
  color: #53615f;
}

.budget-total {
  margin: 0 24px 24px;
  padding: 18px;
  border: 0;
  background: #e85d4f;
  color: #ffffff;
}

.budget-total strong {
  font-size: 28px;
}

.map-panel {
  min-height: 520px;
}

.map-container {
  position: relative;
  height: 430px;
  margin: 24px;
  border: 1px solid #d8d2c2;
  background: #ece7d9;
}

#amap-container {
  width: 100%;
  height: 100%;
}

.map-error-overlay {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 12px;
  padding: 24px;
  background: rgba(255, 252, 244, 0.94);
  text-align: center;
}

.map-error-overlay strong {
  color: #d65f4b;
  font-size: 20px;
}

.map-error-overlay span {
  max-width: 520px;
  color: #53615f;
  line-height: 1.7;
  white-space: pre-wrap;
}

.days-board,
.weather-board {
  padding-bottom: 24px;
}

.day-row {
  display: grid;
  grid-template-columns: 150px minmax(0, 1fr);
  gap: 24px;
  margin: 0 24px;
  padding: 28px 0;
  border-top: 1px solid #e3dccb;
}

.day-stamp {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.day-stamp strong {
  color: #0f766e;
  font-size: 22px;
}

.day-stamp span,
.place-address,
.place-copy p,
.support-panel p {
  color: #53615f;
}

.day-content {
  min-width: 0;
}

.day-note {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 18px;
}

.day-note p {
  margin: 0;
  font-size: 17px;
  line-height: 1.7;
}

.day-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-content: flex-start;
  flex-shrink: 0;
}

.day-tags span,
.place-meta span {
  padding: 6px 10px;
  background: #e6f3ef;
  color: #0f766e;
  font-size: 13px;
  font-weight: 700;
}

.attraction-list {
  display: grid;
  gap: 14px;
}

.place-item {
  display: grid;
  grid-template-columns: 210px minmax(0, 1fr);
  gap: 18px;
  padding: 14px;
  border: 1px solid #e3dccb;
  background: #ffffff;
}

.place-image-wrap {
  position: relative;
  height: 150px;
  overflow: hidden;
  background: #ece7d9;
}

.place-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.place-index {
  position: absolute;
  top: 10px;
  left: 10px;
  display: grid;
  width: 30px;
  height: 30px;
  place-items: center;
  background: #12312f;
  color: #ffffff;
  font-weight: 800;
}

.place-copy {
  min-width: 0;
}

.place-title-line {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: flex-start;
}

.place-title-line h3 {
  margin: 0;
  font-size: 21px;
  font-weight: 850;
}

.place-title-line span {
  color: #d65f4b;
  font-weight: 850;
}

.place-copy p {
  margin: 8px 0 0;
  line-height: 1.7;
}

.place-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
}

.duration-input {
  width: 100%;
  margin: 8px 0;
}

.edit-actions {
  margin-top: 10px;
}

.support-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-top: 14px;
}

.support-panel {
  padding: 18px;
  border: 1px solid #e3dccb;
  background: #f7f5ef;
}

.support-panel strong {
  display: block;
  margin-top: 8px;
  font-size: 18px;
}

.mini-title {
  color: #d65f4b;
  font-size: 12px;
  font-weight: 800;
}

.meal-line {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #e3dccb;
}

.meal-line:last-child {
  border-bottom: 0;
}

.meal-line span {
  color: #53615f;
}

.weather-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  padding: 24px;
}

.weather-tile {
  display: grid;
  gap: 8px;
  padding: 18px;
  border: 1px solid #e3dccb;
  background: #ffffff;
}

.weather-tile strong {
  color: #0f766e;
}

.weather-tile span,
.weather-tile small {
  color: #53615f;
}

.back-top-button {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  background: #0f766e;
  color: #ffffff;
  font-size: 20px;
  font-weight: 800;
}

.empty-state {
  padding-top: 15vh;
}

:deep(.ant-btn),
:deep(.ant-input),
:deep(.ant-input-number),
:deep(.ant-select-selector),
:deep(textarea.ant-input) {
  border-radius: 0 !important;
}

@media (max-width: 1100px) {
  .board,
  .split-grid {
    grid-template-columns: 1fr;
  }

  .summary-rail {
    position: static;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
  }

  .section-nav {
    grid-column: 1 / -1;
    grid-template-columns: repeat(5, 1fr);
  }
}

@media (max-width: 760px) {
  .result-shell {
    padding: 16px;
  }

  .topbar,
  .day-note {
    flex-direction: column;
    align-items: stretch;
  }

  .topbar h1 {
    font-size: 32px;
  }

  .summary-rail,
  .section-nav,
  .day-row,
  .place-item,
  .support-grid,
  .weather-grid {
    grid-template-columns: 1fr;
  }

  .map-container {
    height: 340px;
    margin: 16px;
  }

  .day-row {
    margin: 0 16px;
  }
}
</style>
