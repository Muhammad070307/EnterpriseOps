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

    dashboardStats.value = {
      total_employees: response.data?.total_employees ?? 0,
      work_orders: response.data?.work_orders ?? 0,
      open_incidents: response.data?.open_incidents ?? 0,
      equipment: response.data?.equipment ?? 0,
    }
  } catch (err) {
    console.error('Failed to load admin dashboard:', err)

    error.value =
      err.response?.data?.detail ||
      err.response?.data?.message ||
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

```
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

    <button
      type="button"
      class="icon-button"
      title="Notifications"
    >
      🔔
    </button>

    <div class="profile">

      <div class="avatar">
        {{ displayName.charAt(0).toUpperCase() }}
      </div>

      <div class="profile-info">
        <strong>{{ displayName }}</strong>
        <span>Administrator</span>
      </div>

    </div>

  </div>

</header>

<!-- Error Message -->
<div v-if="error" class="error-banner">

  <div>
    <strong>Dashboard unavailable</strong>

    <p>{{ error }}</p>
  </div>

  <button
    type="button"
    class="retry-button"
    @click="loadDashboard"
  >
    Retry
  </button>

</div>

<!-- Statistics -->
<section class="stats-grid">

  <!-- Employees -->
  <article class="stat-card">

    <div class="stat-icon blue">
      👥
    </div>

    <div class="stat-content">

      <span>Total Employees</span>

      <strong v-if="!loading">
        {{ dashboardStats.total_employees }}
      </strong>

      <strong v-else class="loading-value">
        ...
      </strong>

      <small>
        Organization-wide
      </small>

    </div>

  </article>

  <!-- Work Orders -->
  <article class="stat-card">

    <div class="stat-icon purple">
      🔧
    </div>

    <div class="stat-content">

      <span>Work Orders</span>

      <strong v-if="!loading">
        {{ dashboardStats.work_orders }}
      </strong>

      <strong v-else class="loading-value">
        ...
      </strong>

      <small>
        All work orders
      </small>

    </div>

  </article>

  <!-- Open Incidents -->
  <article class="stat-card">

    <div class="stat-icon orange">
      ⚠️
    </div>

    <div class="stat-content">

      <span>Open Incidents</span>

      <strong v-if="!loading">
        {{ dashboardStats.open_incidents }}
      </strong>

      <strong v-else class="loading-value">
        ...
      </strong>

      <small>
        Requires attention
      </small>

    </div>

  </article>

  <!-- Equipment -->
  <article class="stat-card">

    <div class="stat-icon green">
      ⚙️
    </div>

    <div class="stat-content">

      <span>Equipment</span>

      <strong v-if="!loading">
        {{ dashboardStats.equipment }}
      </strong>

      <strong v-else class="loading-value">
        ...
      </strong>

      <small>
        Registered equipment
      </small>

    </div>

  </article>

</section>

<!-- Main Content -->
<section class="content-grid">

  <!-- Operational Overview -->
  <div class="panel">

    <div class="panel-header">

      <div>
        <h2>Operational Overview</h2>

        <p>
          Organization-wide operational activity.
        </p>
      </div>

    </div>

    <div class="overview-content">

      <div class="overview-item">

        <div class="overview-icon">
          👥
        </div>

        <div>
          <span>Employees</span>

          <strong v-if="!loading">
            {{ dashboardStats.total_employees }}
          </strong>

          <strong v-else>
            ...
          </strong>
        </div>

      </div>

      <div class="overview-item">

        <div class="overview-icon">
          🔧
        </div>

        <div>
          <span>Work Orders</span>

          <strong v-if="!loading">
            {{ dashboardStats.work_orders }}
          </strong>

          <strong v-else>
            ...
          </strong>
        </div>

      </div>

      <div class="overview-item">

        <div class="overview-icon">
          ⚠️
        </div>

        <div>
          <span>Open Incidents</span>

          <strong v-if="!loading">
            {{ dashboardStats.open_incidents }}
          </strong>

          <strong v-else>
            ...
          </strong>
        </div>

      </div>

      <div class="overview-item">

        <div class="overview-icon">
          ⚙️
        </div>

        <div>
          <span>Equipment</span>

          <strong v-if="!loading">
            {{ dashboardStats.equipment }}
          </strong>

          <strong v-else>
            ...
          </strong>
        </div>

      </div>

    </div>

  </div>

  <!-- System Status -->
  <div class="panel">

    <div class="panel-header">

      <div>
        <h2>System Status</h2>

        <p>
          EnterpriseOps platform health.
        </p>
      </div>

    </div>

    <div class="status-list">

      <div class="status-row">

        <span>
          <i class="status-dot online"></i>
          API Service
        </span>

        <strong>
          Operational
        </strong>

      </div>

      <div class="status-row">

        <span>
          <i class="status-dot online"></i>
          Authentication
        </span>

        <strong>
          Operational
        </strong>

      </div>

      <div class="status-row">

        <span>
          <i class="status-dot online"></i>
          Database
        </span>

        <strong>
          Operational
        </strong>

      </div>

    </div>

  </div>

</section>

<!-- Quick Actions -->
<section class="panel quick-actions">

  <div class="panel-header">

    <div>
      <h2>Quick Actions</h2>

      <p>
        Frequently used administrative functions.
      </p>
    </div>

  </div>

  <div class="actions-grid">

    <router-link
      to="/users"
      class="action-card"
    >
      <span>👤</span>

      <div>
        <strong>Manage Users</strong>

        <small>
          Create users, assign roles and manage access.
        </small>
      </div>
    </router-link>

    <router-link
      to="/employees"
      class="action-card"
    >
      <span>👥</span>

      <div>
        <strong>Manage Employees</strong>

        <small>
          View and manage employee records.
        </small>
      </div>
    </router-link>

    <router-link
      to="/inventory"
      class="action-card"
    >
      <span>📦</span>

      <div>
        <strong>Manage Inventory</strong>

        <small>
          Monitor organizational stock.
        </small>
      </div>
    </router-link>

    <router-link
      to="/equipment"
      class="action-card"
    >
      <span>⚙️</span>

      <div>
        <strong>Manage Equipment</strong>

        <small>
          Monitor equipment and maintenance.
        </small>
      </div>
    </router-link>

    <router-link
      to="/work-orders"
      class="action-card"
    >
      <span>🔧</span>

      <div>
        <strong>Work Orders</strong>

        <small>
          Review and manage operational work.
        </small>
      </div>
    </router-link>

    <router-link
      to="/incidents"
      class="action-card"
    >
      <span>🚨</span>

      <div>
        <strong>Incidents</strong>

        <small>
          Review operational incidents.
        </small>
      </div>
    </router-link>

    <router-link
      to="/reports"
      class="action-card"
    >
      <span>📈</span>

      <div>
        <strong>Reports</strong>

        <small>
          View operational reports.
        </small>
      </div>
    </router-link>

  </div>

</section>
```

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
  gap: 30px;
  margin-bottom: 30px;
}

.eyebrow {
  color: #2563eb;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.dashboard-header h1 {
  margin: 8px 0 6px;
  font-size: 30px;
  letter-spacing: -0.7px;
}

.dashboard-header p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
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
  font-size: 17px;
}

.icon-button:hover {
  background: #f8fafc;
}

.profile {
  display: flex;
  align-items: center;
  gap: 10px;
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
}

.profile-info strong,
.profile-info span {
  display: block;
}

.profile-info strong {
  font-size: 13px;
}

.profile-info span {
  margin-top: 2px;
  color: #64748b;
  font-size: 11px;
}

/* Error */

.error-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 22px;
  padding: 15px 18px;
  border: 1px solid #fecaca;
  border-radius: 10px;
  background: #fef2f2;
}

.error-banner strong {
  color: #991b1b;
  font-size: 13px;
}

.error-banner p {
  margin: 4px 0 0;
  color: #b91c1c;
  font-size: 12px;
}

.retry-button {
  padding: 8px 14px;
  border: none;
  border-radius: 7px;
  background: #dc2626;
  color: white;
  font-size: 12px;
  cursor: pointer;
}

.retry-button:hover {
  background: #b91c1c;
}

/* Statistics */

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  margin-bottom: 22px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 10px;
  font-size: 21px;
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

.stat-content span,
.stat-content small {
  display: block;
}

.stat-content span {
  color: #64748b;
  font-size: 12px;
}

.stat-content strong {
  display: block;
  margin: 5px 0;
  font-size: 26px;
  color: #0f172a;
}

.stat-content small {
  color: #94a3b8;
  font-size: 10px;
}

.loading-value {
  color: #94a3b8 !important;
}

/* Main Content */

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
}

.panel-header {
  padding: 20px;
  border-bottom: 1px solid #eef2f7;
}

.panel-header h2 {
  margin: 0;
  font-size: 16px;
}

.panel-header p {
  margin: 5px 0 0;
  color: #64748b;
  font-size: 12px;
}

/* Overview */

.overview-content {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  border-bottom: 1px solid #eef2f7;
}

.overview-item:nth-child(odd) {
  border-right: 1px solid #eef2f7;
}

.overview-item:nth-child(3),
.overview-item:nth-child(4) {
  border-bottom: none;
}

.overview-icon {
  width: 38px;
  height: 38px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: #f8fafc;
  font-size: 18px;
}

.overview-item span,
.overview-item strong {
  display: block;
}

.overview-item span {
  color: #64748b;
  font-size: 11px;
}

.overview-item strong {
  margin-top: 3px;
  font-size: 18px;
}

/* System Status */

.status-list {
  padding: 10px 20px;
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #f1f5f9;
  font-size: 13px;
}

.status-row:last-child {
  border-bottom: none;
}

.status-row span {
  display: flex;
  align-items: center;
  gap: 9px;
}

.status-row strong {
  color: #16a34a;
  font-size: 11px;
}

.status-dot {
  width: 8px;
  height: 8px;
  display: inline-block;
  border-radius: 50%;
}

.online {
  background: #22c55e;
}

/* Quick Actions */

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
  transition: background 0.2s;
}

.action-card:hover {
  background: #f8fafc;
}

.action-card > span {
  flex-shrink: 0;
  font-size: 23px;
}

.action-card strong,
.action-card small {
  display: block;
}

.action-card strong {
  font-size: 13px;
}

.action-card small {
  margin-top: 4px;
  color: #64748b;
  font-size: 10px;
  line-height: 1.4;
}

/* Responsive */

@media (max-width: 1100px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .content-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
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

  .overview-content {
    grid-template-columns: 1fr;
  }

  .overview-item:nth-child(odd) {
    border-right: none;
  }

  .overview-item:nth-child(3) {
    border-bottom: 1px solid #eef2f7;
  }

  .overview-item:nth-child(4) {
    border-bottom: none;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
