
<script setup>
import { onMounted } from "vue";
import { useThemeStore } from "./stores/theme";

const themeStore = useThemeStore();

onMounted(() => {
  themeStore.initializeTheme();
});
</script>

<template>
  <router-view />
</template>

<style>
:root {
  --bg-primary: #f3f4f6;
  --bg-secondary: #ffffff;
  --bg-tertiary: #f9fafb;

  --text-primary: #111827;
  --text-secondary: #64748b;
  --text-muted: #94a3b8;

  --border-color: #e5e7eb;

  --primary: #2563eb;
  --primary-hover: #1d4ed8;

  --danger: #dc2626;
  --success: #16a34a;

  --sidebar-bg: #111827;
  --sidebar-border: #374151;
  --sidebar-text: #d1d5db;

  --shadow: 0 4px 15px rgba(15, 23, 42, 0.06);
}

html.dark {
  --bg-primary: #0f172a;
  --bg-secondary: #111827;
  --bg-tertiary: #1f2937;

  --text-primary: #f8fafc;
  --text-secondary: #cbd5e1;
  --text-muted: #94a3b8;

  --border-color: #334155;

  --primary: #3b82f6;
  --primary-hover: #60a5fa;

  --danger: #f87171;
  --success: #4ade80;

  --sidebar-bg: #020617;
  --sidebar-border: #1e293b;
  --sidebar-text: #cbd5e1;

  --shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
}

* {
  box-sizing: border-box;
}

html,
body,
#app {
  margin: 0;
  min-height: 100%;
}

body {
  font-family:
    Inter,
    -apple-system,
    BlinkMacSystemFont,
    "Segoe UI",
    sans-serif;

  background: var(--bg-primary);
  color: var(--text-primary);

  transition:
    background-color 0.25s ease,
    color 0.25s ease;
}

button,
input,
select,
textarea {
  font: inherit;
}
</style>
