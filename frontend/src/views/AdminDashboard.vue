<script setup>
import { computed, onMounted, ref } from 'vue'
import BackToDashboard from '../components/BackToDashboard.vue'
import api from '../api/axios'
import { useAuthStore } from '../stores/auth'

const authStore = useAuthStore()

const user = computed(() => authStore.user)

const displayName = computed(() => {
  if (user.value?.first_name) {
    return user.value.first_name
  }

  return user.value?.username || 'Administrator'
})

const dashboardStats = ref({
  total_employees: 0,
  work_orders: 0,
  open_incidents: 0,
  equipment: 0,
})

const loading = ref(true)
const error = ref('')

const loadDashboard = async () => {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/dashboard/admin/')

    dashboardStats.value = response.data
  } catch (err) {
    console.error('Failed to load admin dashboard:', err)

    error.value =
      err.response?.data?.detail ||
      'Unable to load dashboard statistics.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDashboard()
})
</script>

<template>
  <div class="admin-dashboard">
    <BackToDashboard />

    <!-- Header -->
    <header class="dashboard-header">
      <div>
        <span class="eyebrow">ADMINISTRATION</span>

        <h1>Admin Dashboard</h1>

        <p>
          Welcome back, {{ displayName }}.
          Here's an overview of your organization's operations.
        </p>
      </div>

      <div class="header-actions">
        <button class="icon-button" title="Notifications">
          🔔
        </button>

        <div class="profile">
          <div class="avatar">
            {{ displayName.charAt(0).toUpperCase() }}
          </div>

          <div>
            <strong>{{ displayName }}</strong>
            <span>Administrator</span>
          </div>
        </div>
      </div>
    </header>

    <!-- KPI Cards -->
    <section
      v-if="error"
      class="error-message"
    >
      <strong>Unable to load dashboard statistics</strong>
      <span>{{ error }}</span>

      <button
        type="button"
        class="retry-button"
        @click="loadDashboard"
      >
        Retry
      </button>
    </section>

    <section
      v-else
      class="stats-grid"
    >

      <article class="stat-card">
        <div class="stat-icon blue">
          👥
        </div>

        <div>
          <span>Total Employees</span>
          <strong>
            {{
              loading
                ? "…"
                : dashboardStats.total_employees
            }}
          </strong>
          <small>Organization-wide</small>
        </div>
      </article>

      <article class="stat-card">
        <div class="stat-icon purple">
          🔧
        </div>

        <div>
          <span>Work Orders</span>
          <strong>
            {{
              loading
                ? "…"
                : dashboardStats.work_orders
            }}
          </strong>
          <small>All work orders</small>
        </div>
      </article>

      <article class="stat-card">
        <div class="stat-icon orange">
          ⚠️
        </div>

        <div>
          <span>Open Incidents</span>
          <strong>
            {{
              loading
                ? "…"
                : dashboardStats.open_incidents
            }}
          </strong>
          <small>Requires attention</small>
        </div>
      </article>

      <article class="stat-card">
        <div class="stat-icon green">
          ⚙️
        </div>

        <div>
          <span>Equipment</span>
          <strong>
            {{
              loading
                ? "…"
                : dashboardStats.equipment
            }}
          </strong>
          <small>Registered equipment</small>
        </div>
      </article>

    </section>

    <!-- Main Grid -->
    <section class="content-grid">

      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>Operational Overview</h2>
            <p>Organization-wide operational activity.</p>
          </div>
        </div>

        <div class="empty-state">
          <div class="empty-icon">
            📊
          </div>

          <h3>Analytics coming next</h3>

          <p>
            Real-time operational metrics will appear here
            once the dashboard API is connected.
          </p>
        </div>
      </div>

      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>System Status</h2>
            <p>EnterpriseOps platform health.</p>
          </div>
        </div>

        <div class="status-list">

          <div class="status-row">
            <span>
              <i class="status-dot online"></i>
              API Service
            </span>

            <strong>Operational</strong>
          </div>

          <div class="status-row">
            <span>
              <i class="status-dot online"></i>
              Authentication
            </span>

            <strong>Operational</strong>
          </div>

          <div class="status-row">
            <span>
              <i class="status-dot online"></i>
              Database
            </span>

            <strong>Operational</strong>
          </div>

        </div>
      </div>

    </section>

    <!-- Quick Actions -->
    <section class="panel quick-actions">

      <div class="panel-header">
        <div>
          <h2>Quick Actions</h2>
          <p>Frequently used administrative functions.</p>
        </div>
      </div>

      <div class="actions-grid">

        <router-link to="/users" class="action-card">
         <span>👤</span>
         <div>
         <strong>Manage Users</strong>
         <small>Create users, assign roles and manage access</small>
         </div>
        </router-link>

        <router-link to="/employees" class="action-card">
          <span>👥</span>
          <div>
            <strong>Manage Employees</strong>
            <small>View and manage employee records</small>
          </div>
        </router-link>

        <router-link to="/inventory" class="action-card">
          <span>📦</span>
          <div>
            <strong>Manage Inventory</strong>
            <small>Monitor organizational stock</small>
          </div>
        </router-link>

        <router-link to="/equipment" class="action-card">
          <span>⚙️</span>
          <div>
            <strong>Manage Equipment</strong>
            <small>Monitor equipment and maintenance</small>
          </div>
        </router-link>

        <router-link to="/work-orders" class="action-card">
          <span>🔧</span>
          <div>
            <strong>Work Orders</strong>
            <small>Review operational work</small>
          </div>
        </router-link>

        <router-link to="/incidents" class="action-card">
          <span>🚨</span>
          <div>
            <strong>Incidents</strong>
            <small>Review operational incidents</small>
          </div>
        </router-link>

        <router-link to="/reports" class="action-card">
          <span>📈</span>
          <div>
            <strong>Reports</strong>
            <small>View operational reports</small>
          </div>
        </router-link>

      </div>

    </section>

  </div>
</template>

<style scoped>
.admin-dashboard {
  min-height: 100vh;
  padding: 30px;
  background: #f8fafc;
  color: #0f172a;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 30px;
}

.eyebrow {
  color: #2563eb;
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.dashboard-header h1 {
  margin: 8px 0 6px;
  font-size: 34px;
  letter-spacing: -0.7px;
}

.dashboard-header p {
  margin: 0;
  color: #64748b;
  font-size: 16px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.icon-button {
  width: 42px;
  height: 42px;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  background: white;
  cursor: pointer;
  font-size: 16px;
}

.profile {
  display: flex;
  align-items: center;
  gap: 10px;
}

.profile strong,
.profile span {
  display: block;
}

.profile strong {
  font-size: 15px;
  font-weight: 700;
}

.profile span {
  margin-top: 2px;
  color: #64748b;
  font-size: 13px;
}

.avatar {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: #2563eb;
  color: white;
  font-weight: 700;
  font-size: 16px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  margin-bottom: 22px;
}

.error-message {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 16px 20px;
  border-radius: 12px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  margin-bottom: 22px;
}

.error-message strong {
  font-size: 15px;
  font-weight: 700;
}

.error-message span {
  font-size: 15px;
  font-weight: 700;
}

.retry-button {
  margin-left: auto;
  border: none;
  background: white;
  color: #991b1b;
  padding: 8px 14px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 700;
  font-size: 13px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
  border-color: #cbd5e1;
}

.stat-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 23px;
}

.blue {
  background: #eff6ff;
}

.purple {
  background: #f5f3ff;
}

.orange {
  background: #fff7ed;
}

.green {
  background: #f0fdf4;
}

.stat-card span,
.stat-card small {
  display: block;
}

.stat-card span {
  color: #64748b;
  font-size: 14px;
  font-weight: 700;
}

.stat-card strong {
  display: block;
  margin: 5px 0;
  font-size: 30px;
  font-weight: 700;
}

.stat-card small {
  color: #94a3b8;
  font-size: 12px;
  font-weight: 700;
}

.content-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.panel {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.panel:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
  border-color: #cbd5e1;
}

.panel-header {
  padding: 20px;
  border-bottom: 1px solid #eef2f7;
}

.panel-header h2 {
  margin: 0;
  font-size: 18px;
}

.panel-header p {
  margin: 5px 0 0;
  color: #64748b;
  font-size: 14px;
}

.empty-state {
  padding: 50px 25px;
  text-align: center;
}

.empty-icon {
  font-size: 36px;
  margin-bottom: 12px;
}

.empty-state h3 {
  margin: 0 0 6px;
  font-size: 17px;
}

.empty-state p {
  max-width: 400px;
  margin: auto;
  color: #64748b;
  font-size: 14px;
  line-height: 1.6;
}

.status-list {
  padding: 10px 20px;
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #f1f5f9;
  font-size: 15px;
  font-weight: 700;
}

.status-row:last-child {
  border-bottom: none;
}

.status-row span {
  display: flex;
  align-items: center;
  gap: 9px;
  font-weight: 700;
}

.status-row strong {
  color: #16a34a;
  font-size: 13px;
  font-weight: 700;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}

.online {
  background: #22c55e;
}

.quick-actions {
  margin-bottom: 30px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1px;
  background: #eef2f7;
}

.action-card {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 18px;
  background: white;
  color: inherit;
  text-decoration: none;
  cursor: pointer;
  position: relative;
  z-index: 1;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.action-card:hover {
  background: #f8fafc;
  transform: translateY(-3px);
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
  z-index: 2;
}

.action-card > span {
  font-size: 25px;
}

.action-card strong,
.action-card small {
  display: block;
}

.action-card strong {
  font-size: 15px;
  font-weight: 700;
}

.action-card small {
  margin-top: 4px;
  color: #64748b;
  font-size: 12px;
  font-weight: 700;
}

@media (max-width: 1100px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .content-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .admin-dashboard {
    padding: 20px 15px;
  }

  .dashboard-header {
    flex-direction: column;
    gap: 20px;
  }

  .header-actions {
    width: 100%;
    justify-content: space-between;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>