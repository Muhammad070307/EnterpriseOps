
<script setup>
import { computed } from "vue";
import { useAuthStore } from "../stores/auth";
import { useThemeStore } from "../stores/theme";

const authStore = useAuthStore();
const themeStore = useThemeStore();

const user = computed(() => authStore.user);

const displayName = computed(() => {
  if (!user.value) {
    return "User";
  }

  const fullName = [
    user.value.first_name,
    user.value.last_name,
  ]
    .filter(Boolean)
    .join(" ");

  return fullName || user.value.username || "User";
});

const role = computed(() => {
  return user.value?.role || "USER";
});

const initials = computed(() => {
  const name = displayName.value.trim();

  if (!name || name === "User") {
    return "U";
  }

  const parts = name.split(/\s+/);

  if (parts.length >= 2) {
    return (
      parts[0].charAt(0) +
      parts[parts.length - 1].charAt(0)
    ).toUpperCase();
  }

  return name.substring(0, 2).toUpperCase();
});
</script>

<template>
  <header class="header">

    <!-- Application Title -->
    <div class="header-title">
      <h1>Enterprise Operations</h1>

      <p>
        Manage your organization's operations from one place.
      </p>
    </div>

    <!-- Header Actions -->
    <div class="header-actions">

      <!-- Theme Toggle -->
      <button
        class="theme-button"
        type="button"
        :aria-label="
          themeStore.isDark
            ? 'Switch to light mode'
            : 'Switch to dark mode'
        "
        :title="
          themeStore.isDark
            ? 'Switch to light mode'
            : 'Switch to dark mode'
        "
        @click="themeStore.toggleTheme()"
      >
        <span v-if="themeStore.isDark">☀️</span>
        <span v-else>🌙</span>
      </button>

      <!-- Current User -->
      <div class="user-section">

        <div class="avatar">
          {{ initials }}
        </div>

        <div class="user-info">
          <strong>{{ displayName }}</strong>
          <span>{{ role }}</span>
        </div>

      </div>

    </div>

  </header>
</template>

<style scoped>
.header {
  min-height: 80px;

  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);

  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 16px 30px;

  transition:
    background-color 0.25s ease,
    border-color 0.25s ease;
}

/* TITLE */

.header-title h1 {
  margin: 0;

  font-size: 21px;
  font-weight: 700;

  color: var(--text-primary);
}

.header-title p {
  margin: 4px 0 0;

  font-size: 13px;
  color: var(--text-secondary);
}

/* HEADER ACTIONS */

.header-actions {
  display: flex;
  align-items: center;
  gap: 18px;
}

/* THEME BUTTON */

.theme-button {
  width: 40px;
  height: 40px;

  display: flex;
  align-items: center;
  justify-content: center;

  border: 1px solid var(--border-color);
  border-radius: 9px;

  background: var(--bg-tertiary);
  color: var(--text-primary);

  cursor: pointer;

  font-size: 17px;

  transition:
    0.2s ease,
    background-color 0.25s ease,
    border-color 0.25s ease;
}

.theme-button:hover {
  border-color: var(--primary);
  transform: translateY(-1px);
}

/* USER */

.user-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

/* AVATAR */

.avatar {
  width: 38px;
  height: 38px;

  display: flex;
  align-items: center;
  justify-content: center;

  background: var(--primary);
  color: white;

  border-radius: 50%;

  font-size: 12px;
  font-weight: 700;
}

/* USER INFO */

.user-info {
  display: flex;
  flex-direction: column;

  min-width: 90px;
}

.user-info strong {
  font-size: 13px;
  font-weight: 700;

  color: var(--text-primary);
}

.user-info span {
  margin-top: 2px;

  font-size: 10px;
  font-weight: 700;

  color: var(--text-secondary);

  letter-spacing: 0.5px;
}

/* MOBILE */

@media (max-width: 700px) {
  .header {
    padding: 14px 18px;
  }

  .header-title p {
    display: none;
  }

  .header-title h1 {
    font-size: 16px;
  }

  .header-actions {
    gap: 10px;
  }

  .user-info {
    display: none;
  }
}
</style>
