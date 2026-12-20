<template>
  <div class="app">
    <nav class="nav">
      <router-link to="/hi">Первый компонент (/hi)</router-link>
      <router-link to="/warriors">Портал воинов (/warriors)</router-link>
    </nav>
    <router-view />
  </div>
</template>

<style>
body {
  font-family: system-ui, -apple-system, sans-serif;
  margin: 0;
  background: #f6f8fa;
}
.app {
  max-width: 780px;
  margin: 0 auto;
  padding: 24px;
}
.nav {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}
.nav a {
  color: #1565c0;
  text-decoration: none;
  font-weight: 600;
}
</style>
