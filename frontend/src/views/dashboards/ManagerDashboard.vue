<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import BackToDashboard from "../../components/BackToDashboard.vue";
import api from "../../api/axios";
import { useAuthStore } from "../../stores/auth";
import { useThemeStore } from "../../stores/theme";

const router = useRouter();
const authStore = useAuthStore();
const themeStore = useThemeStore();

const user = computed(() => authStore.user);

const displayName = computed(() => {
  if (user.value?.first_name) {
    return user.value.first_name;
  }

  return user.value?.username || "Manager";
});

const isDarkMode = computed(() => themeStore.isDark);

const loading = ref(true);
const error = ref("");

const employees = ref([]);
const workOrders = ref([]);
const incidents = ref([]);
const equipment = ref([]);
const inventory = ref([]);

const stats = computed(() => ({
  employees: employees.value.length,

  workOrders: workOrders.value.length,

  openWorkOrders: workOrders.value.filter(
    (item) => item.status === "OPEN"
  ).length,

  inProgressWorkOrders: workOrders.value.filter(
    (item) => item.status === "IN_PROGRESS"
  ).length,

  completedWorkOrders: workOrders.value.filter(
    (item) => item.status === "COMPLETED"
  ).length,

  incidents: incidents.value.length,

  openIncidents: incidents.value.filter(
    (item) =>
      item.status === "REPORTED" ||
      item.status === "INVESTIGATING"
  ).length,

  criticalIncidents: incidents.value.filter(
    (item) => item.severity === "CRITICAL"
  ).length,

  equipment: equipment.value.length,

  operationalEquipment: equipment.value.filter(
    (item) => item.status === "OPERATIONAL"
  ).length,

  maintenanceEquipment: equipment.value.filter(
    (item) => item.status === "UNDER_MAINTENANCE"
  ).length,

  inventory: inventory.value.length,

  lowStock: inventory.value.filter(
    (item) => item.stock_status === "LOW_STOCK"
  ).length,

  outOfStock: inventory.value.filter(
    (item) => item.stock_status === "OUT_OF_STOCK"
  ).length,
}));

async function loadDashboard() {
  loading.value = true;
  error.value = "";

  try {
    const results = await Promise.all([
      api.get("/employees/"),
      api.get("/work-orders/"),
      api.get("/incidents/"),
      api.get("/equipment/"),
      api.get("/inventory/"),
    ]);

    employees.value = Array.isArray(results[0].data)
      ? results[0].data
      : [];

    workOrders.value = Array.isArray(results[1].data)
      ? results[1].data
      : [];

    incidents.value = Array.isArray(results[2].data)
      ? results[2].data
      : [];

    equipment.value = Array.isArray(results[3].data)
      ? results[3].data
      : [];

    inventory.value = Array.isArray(results[4].data)
      ? results[4].data
      : [];
  } catch (err) {
    console.error(
      "Failed to load manager dashboard:",
      err
    );

    error.value =
      err.response?.data?.detail ||
      err.response?.data?.message ||
      "Unable to load manager dashboard.";
  } finally {
    loading.value = false;
  }
}

function toggleTheme() {
  themeStore.toggleTheme();
}

function logout() {
  authStore.logout();
  router.push("/login");
}

onMounted(() => {
  loadDashboard();
});
</script>

<template>
  <div class="manager-dashboard">
    <BackToDashboard />

    <!-- HEADER -->
    <header class="dashboard-header">
      <div class="header-title">
        <span class="eyebrow">MANAGEMENT</span>

        <h1>Manager Dashboard</h1>

        <p>
          Welcome back, {{ displayName }}.
          Here's your organization's operational overview.
        </p>
      </div>

      <div class="header-actions">
        <!-- REFRESH -->
        <button
          type="button"
          class="refresh-button"
          :disabled="loading"
          @click="loadDashboard"
        >
          <span>↻</span>
          {{ loading ? "Refreshing..." : "Refresh Data" }}
        </button>

        <!-- THEME -->
        <button
          type="button"
          class="theme-button"
          :title="
            isDarkMode
              ? 'Switch to light mode'
              : 'Switch to dark mode'
          "
          @click="toggleTheme"
        >
          <span v-if="isDarkMode">☀️</span>
          <span v-else>🌙</span>

          <span>
            {{ isDarkMode ? "Light" : "Dark" }}
          </span>
        </button>

        <!-- PROFILE -->
        <div class="profile">
          <div class="avatar">
            {{ displayName.charAt(0).toUpperCase() }}
          </div>

          <div class="profile-info">
            <strong>{{ displayName }}</strong>
            <span>Manager</span>
          </div>
        </div>
      </div>
    </header>

    <!-- ERROR -->
    <div
      v-if="error"
      class="error-banner"
    >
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

    <!-- MAIN STATS -->
    <section class="stats-grid">
      <!-- EMPLOYEES -->
      <article class="stat-card">
        <div class="stat-icon blue">
          👥
        </div>

        <div>
          <span>Employees</span>

          <strong v-if="!loading">
            {{ stats.employees }}
          </strong>

          <strong v-else>
            ...
          </strong>

          <small>
            Organization workforce
          </small>
        </div>
      </article>

      <!-- WORK ORDERS -->
      <article class="stat-card">
        <div class="stat-icon purple">
          🔧
        </div>

        <div>
          <span>Work Orders</span>

          <strong v-if="!loading">
            {{ stats.workOrders }}
          </strong>

          <strong v-else>
            ...
          </strong>

          <small>
            {{ stats.openWorkOrders }} currently open
          </small>
        </div>
      </article>

      <!-- INCIDENTS -->
      <article class="stat-card">
        <div class="stat-icon orange">
          ⚠️
        </div>

        <div>
          <span>Open Incidents</span>

          <strong v-if="!loading">
            {{ stats.openIncidents }}
          </strong>

          <strong v-else>
            ...
          </strong>

          <small>
            {{ stats.criticalIncidents }} critical
          </small>
        </div>
      </article>

      <!-- EQUIPMENT -->
      <article class="stat-card">
        <div class="stat-icon green">
          ⚙️
        </div>

        <div>
          <span>Equipment</span>

          <strong v-if="!loading">
            {{ stats.equipment }}
          </strong>

          <strong v-else>
            ...
          </strong>

          <small>
            {{ stats.operationalEquipment }} operational
          </small>
        </div>
      </article>

      <!-- INVENTORY -->
      <article class="stat-card">
        <div class="stat-icon cyan">
          📦
        </div>

        <div>
          <span>Inventory</span>

          <strong v-if="!loading">
            {{ stats.inventory }}
          </strong>

          <strong v-else>
            ...
          </strong>

          <small>
            {{ stats.lowStock }} low stock
          </small>
        </div>
      </article>
    </section>

    <!-- OPERATIONAL OVERVIEW -->
    <section class="content-grid">
      <!-- WORK ORDERS -->
      <article class="panel">
        <div class="panel-header">
          <div>
            <span class="section-label">
              WORK ORDERS
            </span>

            <h2>Operational Progress</h2>

            <p>
              Current work-order activity across the organization.
            </p>
          </div>

          <span class="total-badge">
            {{ stats.workOrders }} total
          </span>
        </div>

        <div class="status-list">
          <div class="status-row">
            <span>Open</span>

            <strong>
              {{ stats.openWorkOrders }}
            </strong>
          </div>

          <div class="status-row warning">
            <span>In Progress</span>

            <strong>
              {{ stats.inProgressWorkOrders }}
            </strong>
          </div>

          <div class="status-row success">
            <span>Completed</span>

            <strong>
              {{ stats.completedWorkOrders }}
            </strong>
          </div>
        </div>
      </article>

      <!-- INCIDENTS -->
      <article class="panel">
        <div class="panel-header">
          <div>
            <span class="section-label">
              INCIDENTS
            </span>

            <h2>Incident Monitoring</h2>

            <p>
              Current operational incidents requiring attention.
            </p>
          </div>

          <span class="total-badge">
            {{ stats.incidents }} total
          </span>
        </div>

        <div class="status-list">
          <div class="status-row warning">
            <span>Open Incidents</span>

            <strong>
              {{ stats.openIncidents }}
            </strong>
          </div>

          <div class="status-row danger">
            <span>Critical</span>

            <strong>
              {{ stats.criticalIncidents }}
            </strong>
          </div>
        </div>
      </article>
    </section>

    <!-- RESOURCE HEALTH -->
    <section class="content-grid">
      <!-- EQUIPMENT -->
      <article class="panel">
        <div class="panel-header">
          <div>
            <span class="section-label">
              EQUIPMENT
            </span>

            <h2>Equipment Health</h2>

            <p>
              Current equipment operational status.
            </p>
          </div>
        </div>

        <div class="health-grid">
          <div class="health-item success">
            <strong>
              {{ stats.operationalEquipment }}
            </strong>

            <span>Operational</span>
          </div>

          <div class="health-item warning">
            <strong>
              {{ stats.maintenanceEquipment }}
            </strong>

            <span>Maintenance</span>
          </div>

          <div class="health-item danger">
            <strong>
              {{
                Math.max(
                  0,
                  stats.equipment -
                  stats.operationalEquipment -
                  stats.maintenanceEquipment
                )
              }}
            </strong>

            <span>Other Status</span>
          </div>
        </div>
      </article>

      <!-- INVENTORY -->
      <article class="panel">
        <div class="panel-header">
          <div>
            <span class="section-label">
              INVENTORY
            </span>

            <h2>Stock Health</h2>

            <p>
              Inventory items requiring management attention.
            </p>
          </div>
        </div>

        <div class="health-grid">
          <div class="health-item">
            <strong>
              {{ stats.inventory }}
            </strong>

            <span>Total Items</span>
          </div>

          <div class="health-item warning">
            <strong>
              {{ stats.lowStock }}
            </strong>

            <span>Low Stock</span>
          </div>

          <div class="health-item danger">
            <strong>
              {{ stats.outOfStock }}
            </strong>

            <span>Out of Stock</span>
          </div>
        </div>
      </article>
    </section>

    <!-- QUICK ACTIONS -->
    <section class="panel quick-actions">
      <div class="panel-header">
        <div>
          <span class="section-label">
            MANAGEMENT
          </span>

          <h2>Quick Actions</h2>

          <p>
            Frequently used management functions.
          </p>
        </div>
      </div>

      <div class="actions-grid">
        <router-link
          to="/employees"
          class="action-card"
        >
          <span>👥</span>

          <div>
            <strong>Employees</strong>

            <small>
              View and manage employee records.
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
              Monitor and manage operational work.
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
              Monitor operational incidents.
            </small>
          </div>
        </router-link>

        <router-link
          to="/equipment"
          class="action-card"
        >
          <span>⚙️</span>

          <div>
            <strong>Equipment</strong>

            <small>
              Monitor equipment health.
            </small>
          </div>
        </router-link>

        <router-link
          to="/inventory"
          class="action-card"
        >
          <span>📦</span>

          <div>
            <strong>Inventory</strong>

            <small>
              Monitor stock and inventory.
            </small>
          </div>
        </router-link>

        <router-link
          to="/reports"
          class="action-card"
        >
          <span>📊</span>

          <div>
            <strong>Reports</strong>

            <small>
              Review organization-wide reports.
            </small>
          </div>
        </router-link>
      </div>
    </section>

    <!-- LOGOUT -->
    <div class="dashboard-logout">
      <button
        type="button"
        class="logout-button"
        @click="logout"
      >
        <span>↪</span>
        Logout
      </button>
    </div>
  </div>
</template>

<style scoped>
.manager-dashboard {
  min-height: 100vh;
  padding: 30px;
  padding-bottom: 100px;
  background: var(--bg-primary);
  color: var(--text-primary);
  transition:
    background-color 0.25s ease,
    color 0.25s ease;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 30px;
  margin-bottom: 30px;
}

.header-title {
  min-width: 0;
}

.eyebrow {
  color: var(--primary);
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
  color: var(--text-secondary);
  font-size: 14px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.refresh-button,
.theme-button,
.logout-button {
  height: 42px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  padding: 0 14px;
  border-radius: 9px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition:
    background-color 0.2s ease,
    border-color 0.2s ease,
    color 0.2s ease,
    transform 0.2s ease;
}

.refresh-button {
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  color: var(--primary);
}

.refresh-button:hover:not(:disabled) {
  border-color: var(--primary);
  transform: translateY(-1px);
}

.refresh-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.theme-button {
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.theme-button:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.profile {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: 5px;
}

.avatar {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--primary);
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
  color: var(--text-secondary);
  font-size: 11px;
}

/* BOTTOM-LEFT LOGOUT */
.dashboard-logout {
  position: fixed;
  left: 24px;
  bottom: 24px;
  z-index: 1000;
}

.logout-button {
  min-width: 105px;
  border: 1px solid #fecaca;
  background: #fef2f2;
  color: #b91c1c;
  box-shadow: var(--shadow);
}

.logout-button:hover {
  border-color: #f87171;
  background: #fee2e2;
  transform: translateY(-1px);
}

.error-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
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
  cursor: pointer;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 18px;
  margin-bottom: 22px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
  box-shadow: var(--shadow);
  transition:
    background-color 0.25s ease,
    border-color 0.25s ease;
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

.cyan {
  background: #ecfeff;
}

/* EMPLOYEES stat card text: larger, black + bold */
.stat-card span {
  display: block;
  color: #000000;
  font-size: 14px;
  font-weight: 700;
}

.stat-card strong {
  display: block;
  margin: 5px 0;
  color: #000000;
  font-size: 30px;
  font-weight: 700;
}

.stat-card small {
  display: block;
  color: #000000;
  font-size: 12px;
  font-weight: 700;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.panel {
  overflow: hidden;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
  box-shadow: var(--shadow);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
}

.section-label {
  color: var(--text-secondary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.panel-header h2 {
  margin: 5px 0 0;
  font-size: 17px;
}

.panel-header p {
  margin: 5px 0 0;
  color: var(--text-secondary);
  font-size: 12px;
}

.total-badge {
  height: fit-content;
  padding: 5px 9px;
  border-radius: 20px;
  background: #eff6ff;
  color: #2563eb;
  font-size: 11px;
  font-weight: 700;
}

.status-list {
  padding: 10px 20px 20px;
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 13px;
  margin-top: 5px;
  border-radius: 7px;
  background: var(--bg-tertiary);
  font-size: 15px;
}

/* WORK ORDERS (Operational Progress) & INCIDENTS text: larger, black + bold */
.status-row span {
  color: #000000;
  font-size: 15px;
  font-weight: 700;
}

.status-row strong {
  color: #000000;
  font-size: 17px;
  font-weight: 700;
}

.status-row.success {
  background: #f0fdf4;
}

.status-row.warning {
  background: #fffbeb;
}

.status-row.danger {
  background: #fef2f2;
}

.health-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  padding: 20px;
}

.health-item {
  padding: 18px;
  border-radius: 9px;
  background: var(--bg-tertiary);
}

/* EQUIPMENT (Equipment Health) & INVENTORY (Stock Health) text: larger, black + bold */
.health-item strong {
  display: block;
  color: #000000;
  font-size: 28px;
  font-weight: 700;
}

.health-item span {
  display: block;
  margin-top: 4px;
  color: #000000;
  font-size: 13px;
  font-weight: 700;
}

.health-item.success {
  background: #f0fdf4;
}

.health-item.warning {
  background: #fffbeb;
}

.health-item.danger {
  background: #fef2f2;
}

.quick-actions {
  margin-bottom: 30px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1px;
  background: var(--border-color);
}

.action-card {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 18px;
  background: var(--bg-secondary);
  color: inherit;
  text-decoration: none;
  transition:
    background-color 0.2s ease,
    color 0.2s ease;
}

.action-card:hover {
  background: var(--bg-tertiary);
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
  color: var(--text-secondary);
  font-size: 10px;
  line-height: 1.4;
}

@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .header-actions {
    justify-content: flex-end;
  }
}

@media (max-width: 900px) {
  .dashboard-header {
    flex-direction: column;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .content-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 700px) {
  .manager-dashboard {
    padding: 20px 15px;
    padding-bottom: 100px;
  }

  .dashboard-header h1 {
    font-size: 25px;
  }

  .header-actions {
    align-items: stretch;
  }

  .refresh-button,
  .theme-button {
    flex: 1;
  }

  .profile {
    order: -1;
    width: 100%;
    margin-bottom: 5px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .health-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: 1fr;
  }

  .error-banner {
    align-items: flex-start;
    flex-direction: column;
  }

  .dashboard-logout {
    left: 15px;
    bottom: 15px;
  }

  .logout-button {
    min-width: 100px;
  }
}
</style>