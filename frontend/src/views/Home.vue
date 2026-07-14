<template>
  <main class="planner-shell">
    <section class="workspace">
      <aside class="mission-panel">
        <div class="brand-line">
          <span class="brand-mark" aria-hidden="true">
            <span class="logo-route"></span>
            <span class="logo-pin"></span>
            <span class="logo-arrow"></span>
          </span>
          <span>Trip</span>
        </div>
        <h1>把旅行想法整理成可执行路线</h1>
        <p class="mission-copy">
          设定城市、日期和旅行偏好，系统会生成包含景点、住宿、餐饮、天气和预算的完整行程。
        </p>

        <div class="route-preview">
          <div class="preview-header">
            <span>当前任务</span>
            <strong>{{ formData.travel_days }} 天</strong>
          </div>
          <div class="preview-city">{{ formData.city || '尚未选择目的地' }}</div>
          <div class="preview-meta">
            <span>{{ formData.transportation }}</span>
            <span>{{ formData.accommodation }}</span>
          </div>
          <div class="preference-preview">
            <span v-for="item in formData.preferences" :key="item">{{ item }}</span>
            <span v-if="formData.preferences.length === 0">等待添加旅行偏好</span>
          </div>
        </div>

        <div class="signal-grid">
          <div>
            <strong>30</strong>
            <span>最长规划天数</span>
          </div>
          <div>
            <strong>5</strong>
            <span>核心信息模块</span>
          </div>
        </div>
      </aside>

      <section class="form-panel">
        <div class="form-heading">
          <div>
            <span class="eyebrow">New itinerary</span>
            <h2>创建旅行任务</h2>
          </div>
          <div class="days-chip">
            <span>{{ formData.travel_days }}</span>
            <small>天</small>
          </div>
        </div>

        <a-form :model="formData" layout="vertical" @finish="handleSubmit">
          <div class="form-block">
            <div class="block-title">
              <span class="step-number">01</span>
              <span>目的地与日期</span>
            </div>
            <a-row :gutter="[16, 8]">
              <a-col :xs="24" :lg="10">
                <a-form-item name="city" label="目的地城市" :rules="[{ required: true, message: '请输入目的地城市' }]">
                  <a-input v-model:value="formData.city" placeholder="例如: 北京" size="large" />
                </a-form-item>
              </a-col>
              <a-col :xs="24" :sm="12" :lg="7">
                <a-form-item name="start_date" label="开始日期" :rules="[{ required: true, message: '请选择开始日期' }]">
                  <a-date-picker v-model:value="formData.start_date" style="width: 100%" size="large" placeholder="选择日期" />
                </a-form-item>
              </a-col>
              <a-col :xs="24" :sm="12" :lg="7">
                <a-form-item name="end_date" label="结束日期" :rules="[{ required: true, message: '请选择结束日期' }]">
                  <a-date-picker v-model:value="formData.end_date" style="width: 100%" size="large" placeholder="选择日期" />
                </a-form-item>
              </a-col>
            </a-row>
          </div>

          <div class="form-block">
            <div class="block-title">
              <span class="step-number">02</span>
              <span>旅行方式</span>
            </div>
            <a-row :gutter="[16, 8]">
              <a-col :xs="24" :md="12">
                <a-form-item name="transportation" label="交通方式">
                  <a-segmented
                    v-model:value="formData.transportation"
                    block
                    :options="['公共交通', '自驾', '步行', '混合']"
                    size="large"
                  />
                </a-form-item>
              </a-col>
              <a-col :xs="24" :md="12">
                <a-form-item name="accommodation" label="住宿偏好">
                  <a-select v-model:value="formData.accommodation" size="large">
                    <a-select-option value="经济型酒店">经济型酒店</a-select-option>
                    <a-select-option value="舒适型酒店">舒适型酒店</a-select-option>
                    <a-select-option value="豪华酒店">豪华酒店</a-select-option>
                    <a-select-option value="民宿">民宿</a-select-option>
                  </a-select>
                </a-form-item>
              </a-col>
            </a-row>
          </div>

          <div class="form-block">
            <div class="block-title">
              <span class="step-number">03</span>
              <span>兴趣标签</span>
            </div>
            <a-form-item name="preferences">
              <a-checkbox-group v-model:value="formData.preferences" class="tag-board">
                <a-checkbox value="历史文化">历史文化</a-checkbox>
                <a-checkbox value="自然风光">自然风光</a-checkbox>
                <a-checkbox value="美食">美食</a-checkbox>
                <a-checkbox value="购物">购物</a-checkbox>
                <a-checkbox value="艺术">艺术</a-checkbox>
                <a-checkbox value="休闲">休闲</a-checkbox>
              </a-checkbox-group>
            </a-form-item>
          </div>

          <div class="form-block">
            <div class="block-title">
              <span class="step-number">04</span>
              <span>额外要求</span>
            </div>
            <a-form-item name="free_text_input">
              <a-textarea
                v-model:value="formData.free_text_input"
                placeholder="例如: 想去看升旗、需要无障碍设施、对海鲜过敏等"
                :rows="4"
                size="large"
              />
            </a-form-item>
          </div>

          <div class="submit-row">
            <a-button type="primary" html-type="submit" :loading="loading" size="large" class="submit-button">
              {{ loading ? '正在生成行程...' : '生成旅行路线' }}
            </a-button>
          </div>

          <div v-if="loading" class="loading-card">
            <a-progress :percent="loadingProgress" status="active" :stroke-color="{ '0%': '#0f766e', '100%': '#e85d4f' }" />
            <p>{{ loadingStatus }}</p>
          </div>
        </a-form>
      </section>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { generateTripPlan } from '@/services/api'
import type { TripFormData } from '@/types'
import type { Dayjs } from 'dayjs'

const router = useRouter()
const loading = ref(false)
const loadingProgress = ref(0)
const loadingStatus = ref('')

type TripFormState = Omit<TripFormData, 'start_date' | 'end_date'> & {
  start_date: Dayjs | null
  end_date: Dayjs | null
}

const formData = reactive<TripFormState>({
  city: '',
  start_date: null,
  end_date: null,
  travel_days: 1,
  transportation: '公共交通',
  accommodation: '经济型酒店',
  preferences: [],
  free_text_input: ''
})

watch([() => formData.start_date, () => formData.end_date], ([start, end]) => {
  if (start && end) {
    const days = end.diff(start, 'day') + 1
    if (days > 0 && days <= 30) {
      formData.travel_days = days
    } else if (days > 30) {
      message.warning('旅行天数不能超过30天')
      formData.end_date = null
    } else {
      message.warning('结束日期不能早于开始日期')
      formData.end_date = null
    }
  }
})

const handleSubmit = async () => {
  if (!formData.start_date || !formData.end_date) {
    message.error('请选择日期')
    return
  }

  loading.value = true
  loadingProgress.value = 0
  loadingStatus.value = '正在初始化...'

  const progressInterval = setInterval(() => {
    if (loadingProgress.value < 90) {
      loadingProgress.value += 10

      if (loadingProgress.value <= 30) {
        loadingStatus.value = '正在搜索景点...'
      } else if (loadingProgress.value <= 50) {
        loadingStatus.value = '正在查询天气...'
      } else if (loadingProgress.value <= 70) {
        loadingStatus.value = '正在推荐酒店...'
      } else {
        loadingStatus.value = '正在生成行程计划...'
      }
    }
  }, 500)

  try {
    const requestData: TripFormData = {
      city: formData.city,
      start_date: formData.start_date.format('YYYY-MM-DD'),
      end_date: formData.end_date.format('YYYY-MM-DD'),
      travel_days: formData.travel_days,
      transportation: formData.transportation,
      accommodation: formData.accommodation,
      preferences: formData.preferences,
      free_text_input: formData.free_text_input
    }

    const response = await generateTripPlan(requestData)

    clearInterval(progressInterval)
    loadingProgress.value = 100
    loadingStatus.value = '完成'

    if (response.success && response.data) {
      sessionStorage.setItem('tripPlan', JSON.stringify(response.data))
      message.success('旅行计划生成成功')
      setTimeout(() => {
        router.push('/result')
      }, 500)
    } else {
      message.error(response.message || '生成失败')
    }
  } catch (error: any) {
    clearInterval(progressInterval)
    message.error(error.message || '生成旅行计划失败,请稍后重试')
  } finally {
    setTimeout(() => {
      loading.value = false
      loadingProgress.value = 0
      loadingStatus.value = ''
    }, 1000)
  }
}
</script>

<style scoped>
.planner-shell {
  min-height: calc(100vh - 112px);
  padding: 32px;
  background:
    linear-gradient(90deg, rgba(15, 118, 110, 0.08) 1px, transparent 1px),
    linear-gradient(180deg, rgba(15, 118, 110, 0.08) 1px, transparent 1px),
    #f7f5ef;
  background-size: 40px 40px;
}

.workspace {
  display: grid;
  grid-template-columns: minmax(300px, 0.38fr) minmax(0, 0.62fr);
  max-width: 1380px;
  min-height: calc(100vh - 176px);
  margin: 0 auto;
  overflow: hidden;
  border: 1px solid #d8d2c2;
  background: #fffcf4;
}

.mission-panel {
  display: flex;
  flex-direction: column;
  gap: 26px;
  padding: 42px;
  color: #f8fafc;
  background: #12312f;
}

.brand-line {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #b8ded5;
  font-weight: 700;
}

.brand-mark {
  position: relative;
  display: inline-block;
  width: 42px;
  height: 42px;
  flex: 0 0 auto;
  overflow: hidden;
  border: 1px solid rgba(255, 252, 244, 0.22);
  border-radius: 50%;
  background:
    radial-gradient(circle at 68% 30%, #f7d981 0 12%, transparent 13%),
    linear-gradient(135deg, #0f766e 0%, #12312f 54%, #e85d4f 100%);
  box-shadow: 0 14px 26px rgba(0, 0, 0, 0.22);
}

.brand-mark .logo-route {
  position: absolute;
  left: 10px;
  top: 19px;
  width: 23px;
  height: 11px;
  border-top: 2px solid rgba(255, 252, 244, 0.92);
  border-radius: 50%;
  transform: rotate(-20deg);
}

.brand-mark .logo-pin {
  position: absolute;
  left: 11px;
  top: 10px;
  width: 9px;
  height: 9px;
  border: 2px solid #fffcf4;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
}

.brand-mark .logo-arrow {
  position: absolute;
  right: 8px;
  bottom: 9px;
  width: 0;
  height: 0;
  border-top: 6px solid transparent;
  border-bottom: 6px solid transparent;
  border-left: 12px solid #f2c14e;
  transform: rotate(-22deg);
}

.mission-panel h1 {
  max-width: 520px;
  margin: 22px 0 0;
  color: #ffffff;
  font-size: 48px;
  line-height: 1.08;
  font-weight: 800;
  letter-spacing: 0;
}

.mission-copy {
  max-width: 500px;
  margin: 0;
  color: #d7ebe6;
  font-size: 17px;
  line-height: 1.8;
}

.route-preview {
  margin-top: auto;
  padding: 24px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.08);
}

.preview-header,
.preview-meta,
.signal-grid {
  display: flex;
  justify-content: space-between;
  gap: 14px;
}

.preview-header {
  color: #b8ded5;
  font-size: 13px;
}

.preview-header strong {
  color: #f2c14e;
}

.preview-city {
  margin-top: 20px;
  color: #ffffff;
  font-size: 32px;
  font-weight: 800;
  word-break: break-word;
}

.preview-meta {
  margin-top: 14px;
  color: #d7ebe6;
}

.preference-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 22px;
}

.preference-preview span {
  padding: 6px 10px;
  background: rgba(242, 193, 78, 0.16);
  color: #ffe7a3;
  font-size: 13px;
}

.signal-grid {
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.16);
}

.signal-grid div {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.signal-grid strong {
  color: #ffffff;
  font-size: 34px;
}

.signal-grid span {
  color: #b8ded5;
  font-size: 13px;
}

.form-panel {
  padding: 42px;
  background: #fffcf4;
}

.form-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 28px;
}

.eyebrow {
  color: #d65f4b;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.form-heading h2 {
  margin: 6px 0 0;
  color: #152321;
  font-size: 32px;
  font-weight: 800;
}

.days-chip {
  display: flex;
  align-items: baseline;
  gap: 6px;
  min-width: 84px;
  padding: 12px 16px;
  justify-content: center;
  background: #e85d4f;
  color: #ffffff;
}

.days-chip span {
  font-size: 30px;
  font-weight: 800;
}

.days-chip small {
  font-size: 14px;
}

.form-block {
  padding: 24px 0;
  border-top: 1px solid #e3dccb;
}

.block-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 18px;
  color: #152321;
  font-size: 18px;
  font-weight: 800;
}

.step-number {
  color: #0f766e;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 13px;
}

.tag-board {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  width: 100%;
}

.tag-board :deep(.ant-checkbox-wrapper) {
  min-height: 48px;
  margin: 0;
  padding: 12px 14px;
  border: 1px solid #d8d2c2;
  background: #ffffff;
  transition: border-color 0.2s ease, background 0.2s ease;
}

.tag-board :deep(.ant-checkbox-wrapper:hover) {
  border-color: #0f766e;
}

.tag-board :deep(.ant-checkbox-wrapper-checked) {
  border-color: #0f766e;
  background: #e6f3ef;
}

.submit-row {
  display: flex;
  justify-content: flex-end;
  padding-top: 20px;
  border-top: 1px solid #e3dccb;
}

.submit-button {
  min-width: 220px;
  height: 52px;
  border: 0;
  background: #0f766e;
  font-weight: 800;
  box-shadow: none;
}

.submit-button:hover {
  background: #0b5f59 !important;
}

.loading-card {
  margin-top: 20px;
  padding: 18px;
  border: 1px solid #d8d2c2;
  background: #ffffff;
}

.loading-card p {
  margin: 10px 0 0;
  color: #53615f;
}

:deep(.ant-input),
:deep(.ant-picker),
:deep(.ant-select-selector),
:deep(.ant-input-affix-wrapper),
:deep(textarea.ant-input) {
  border-radius: 0 !important;
}

:deep(.ant-form-item-label > label) {
  color: #43514f;
  font-weight: 700;
}

:deep(.ant-segmented) {
  border-radius: 0;
  background: #ebe5d7;
}

:deep(.ant-segmented-item) {
  border-radius: 0;
}

:deep(.ant-segmented-item-selected) {
  background: #12312f;
  color: #ffffff;
}

@media (max-width: 980px) {
  .planner-shell {
    padding: 16px;
  }

  .workspace {
    grid-template-columns: 1fr;
  }

  .mission-panel,
  .form-panel {
    padding: 28px;
  }

  .mission-panel h1 {
    font-size: 36px;
  }
}

@media (max-width: 640px) {
  .form-heading,
  .submit-row {
    flex-direction: column;
    align-items: stretch;
  }

  .tag-board {
    grid-template-columns: 1fr;
  }

  .submit-button {
    width: 100%;
  }
}
</style>
