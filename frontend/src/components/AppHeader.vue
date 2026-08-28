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
  <header class="header">
    <div>
      <h1>Enterprise Operations</h1>
      <p>Manage your organization's operations from one place.</p>
    </div>

    <div class="user-section">
      <div class="avatar">
        M
      </div>

      <div class="user-info">
        <strong>Muhammad</strong>
        <span>Employee</span>
      </div>

      <button @click="logout">
        Logout
      </button>
    </div>
  </header>
</template>

<style scoped>
.header {
  height: 80px;
  background: white;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
}

.header h1 {
  margin: 0;
  font-size: 21px;
  color: #111827;
}

.header p {
  margin: 4px 0 0;
  font-size: 13px;
  color: #6b7280;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar {
  width: 38px;
  height: 38px;
  background: #2563eb;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.user-info strong {
  font-size: 13px;
}

.user-info span {
  font-size: 11px;
  color: #6b7280;
}

.user-section button {
  margin-left: 12px;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  background: white;
  border-radius: 6px;
  cursor: pointer;
}

.user-section button:hover {
  background: #f3f4f6;
}
</style>