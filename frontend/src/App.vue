<template>
  <div id="app">
    <a-layout class="app-layout">
      <a-layout-header class="app-header">
        <div class="app-title">
          <span class="title-mark" aria-hidden="true">
            <span class="logo-route"></span>
            <span class="logo-pin"></span>
            <span class="logo-arrow"></span>
          </span>
          <span>Trip</span>
        </div>
      </a-layout-header>
      <a-layout-content class="app-content">
        <router-view />
      </a-layout-content>
      <a-layout-footer class="app-footer">
        Trip ©2025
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
  position: relative;
  display: inline-block;
  width: 34px;
  height: 34px;
  flex: 0 0 auto;
  overflow: hidden;
  border: 1px solid rgba(18, 49, 47, 0.16);
  border-radius: 50%;
  background:
    radial-gradient(circle at 68% 30%, #f7d981 0 12%, transparent 13%),
    linear-gradient(135deg, #0f766e 0%, #12312f 54%, #e85d4f 100%);
  box-shadow: 0 8px 18px rgba(18, 49, 47, 0.14);
}

.title-mark .logo-route {
  position: absolute;
  left: 8px;
  top: 15px;
  width: 18px;
  height: 9px;
  border-top: 2px solid rgba(255, 252, 244, 0.92);
  border-radius: 50%;
  transform: rotate(-20deg);
}

.title-mark .logo-pin {
  position: absolute;
  left: 9px;
  top: 9px;
  width: 7px;
  height: 7px;
  border: 2px solid #fffcf4;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
}

.title-mark .logo-arrow {
  position: absolute;
  right: 7px;
  bottom: 8px;
  width: 0;
  height: 0;
  border-top: 5px solid transparent;
  border-bottom: 5px solid transparent;
  border-left: 10px solid #f2c14e;
  transform: rotate(-22deg);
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
