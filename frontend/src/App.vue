<template>
  <div id="app">
    <a-layout class="app-layout">
      <a-layout-header class="app-header">
        <div class="app-title">
          <span class="title-mark">HA</span>
          <span>HelloAgents Trip Studio</span>
        </div>
      </a-layout-header>
      <a-layout-content class="app-content">
        <router-view />
      </a-layout-content>
      <a-layout-footer class="app-footer">
        HelloAgents智能旅行助手 ©2025
      </a-layout-footer>
    </a-layout>
  </div>
</template>

<script setup lang="ts">
</script>

<style>
#app {
  min-height: 100vh;
  font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial,
    'Noto Sans', sans-serif;
  color: #152321;
}

.app-layout {
  min-height: 100vh;
  background: #f7f5ef;
}

.app-header {
  display: flex;
  align-items: center;
  height: 64px;
  padding: 0 32px;
  border-bottom: 1px solid #d8d2c2;
  background: #fffcf4;
}

.app-title {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #12312f;
  font-size: 18px;
  font-weight: 850;
}

.title-mark {
  display: inline-grid;
  width: 34px;
  height: 34px;
  place-items: center;
  background: #12312f;
  color: #f2c14e;
  font-size: 12px;
  font-weight: 900;
}

.app-content {
  padding: 0;
}

.app-footer {
  border-top: 1px solid #d8d2c2;
  background: #fffcf4;
  color: #53615f;
  text-align: center;
}
</style>
