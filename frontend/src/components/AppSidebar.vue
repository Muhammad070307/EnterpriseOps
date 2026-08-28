<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const logout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">
    <div class="logo">
      <div class="logo-icon">E</div>

      <div>
        <h2>EnterpriseOps</h2>
        <span>Operations Management</span>
      </div>
    </div>

    <nav class="navigation">
      <router-link to="/dashboard" class="nav-item">
        <span>📊</span>
        Dashboard
      </router-link>

      <router-link to="/employees" class="nav-item">
        <span>👥</span>
        Employees
      </router-link>

      <router-link to="/inventory" class="nav-item">
        <span>📦</span>
        Inventory
      </router-link>

      <router-link to="/equipment" class="nav-item">
        <span>⚙️</span>
        Equipment
      </router-link>

      <router-link to="/work-orders" class="nav-item">
        <span>🔧</span>
        Work Orders
      </router-link>

      <router-link to="/incidents" class="nav-item">
        <span>🚨</span>
        Incidents
      </router-link>

      <router-link to="/reports" class="nav-item">
        <span>📈</span>
        Reports
      </router-link>
    </nav>

    <div class="sidebar-bottom">
      <button class="logout-button" @click="logout">
        <span>🚪</span>
        Logout
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 250px;
  min-height: 100vh;
  background: #111827;
  color: white;
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px;
  border-bottom: 1px solid #374151;
}

.logo-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  background: #2563eb;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  font-weight: bold;
}

.logo h2 {
  margin: 0;
  font-size: 17px;
}

.logo span {
  font-size: 11px;
  color: #9ca3af;
}

.navigation {
  padding: 20px 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  color: #d1d5db;
  text-decoration: none;
  border-radius: 8px;
  font-size: 14px;
  transition: 0.2s;
}

.nav-item:hover {
  background: #1f2937;
  color: white;
}

.nav-item.router-link-active {
  background: #2563eb;
  color: white;
}

.sidebar-bottom {
  margin-top: auto;
  padding: 16px 12px;
  border-top: 1px solid #374151;
}

.logout-button {
  width: 100%;
  border: none;
  background: transparent;
  color: #d1d5db;
  padding: 12px 14px;
  text-align: left;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.logout-button:hover {
  background: #1f2937;
  color: white;
}
</style>