```vue
<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import AppSidebar from "../../components/AppSidebar.vue";
import AppHeader from "../../components/AppHeader.vue";
import api from "../../api/axios";
import { useAuthStore } from "../../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const loading = ref(true);
const error = ref("");

const employees = ref([]);
const inventory = ref([]);
const equipment = ref([]);
const workOrders = ref([]);
const incidents = ref([]);

const user = computed(() => authStore.user);

const fullName = computed(() => {
  if (!user.value) return "Administrator";

  const name = `${user.value.first_name || ""} ${
    user.value.last_name || ""
  }`.trim();

  return name || user.value.username || "Administrator";
});

const stats = computed(() => ({
  employees: employees.value.length,

  activeEmployees: employees.value.filter(
    (employee) => employee.employment_status === "ACTIVE"
  ).length,

  equipment: equipment.value.length,

  operationalEquipment: equipment.value.filter(
    (item) => item.status === "OPERATIONAL"
  ).length,

  workOrders: workOrders.value.length,

  openWorkOrders: workOrders.value.filter(
    (order) =>
      ["OPEN", "ASSIGNED", "IN_PROGRESS", "ON_HOLD"].includes(
        order.status
      )
  ).length,

  incidents: incidents.value.length,

  criticalIncidents: incidents.value.filter(
    (incident) => incident.severity === "CRITICAL"
  ).length,

  inventory: inventory.value.length,

  lowStock: inventory.value.filter(
    (item) =>
      item.stock_status === "LOW_STOCK" ||
      item.stock_status === "OUT_OF_STOCK"
  ).length,
}));

const recentWorkOrders = computed(() => {
  return [...workOrders.value]
    .sort(
      (a, b) =>
        new Date(b.created_at || 0) -
        new Date(a.created_at || 0)
    )
    .slice(0, 5);
});

const recentIncidents = computed(() => {
  return [...incidents.value]
    .sort(
      (a, b) =>
        new Date(b.created_at || 0) -
        new Date(a.created_at || 0)
    )
    .slice(0, 5);
});

function statusLabel(status) {
  if (!status) return "Unknown";

  return status
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function statusClass(status) {
  if (!status) return "neutral";

  return status.toLowerCase().replaceAll("_", "-");
}

function formatDate(date) {
  if (!date) return "—";

  return new Date(date).toLocaleDateString(undefined, {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

async function loadDashboard() {
  loading.value = true;
  error.value = "";

  try {
    const [
      employeesResponse,
      inventoryResponse,
      equipmentResponse,
      workOrdersResponse,
      incidentsResponse,
    ] = await Promise.all([
      api.get("/employees/"),
      api.get("/inventory/"),
      api.get("/equipment/"),
      api.get("/work-orders/"),
      api.get("/incidents/"),
    ]);

    employees.value = Array.isArray(employeesResponse.data)
      ? employeesResponse.data
      : employeesResponse.data.results || [];

    inventory.value = Array.isArray(inventoryResponse.data)
      ? inventoryResponse.data
      : inventoryResponse.data.results || [];

    equipment.value = Array.isArray(equipmentResponse.data)
      ? equipmentResponse.data
      : equipmentResponse.data.results || [];

    workOrders.value = Array.isArray(workOrdersResponse.data)
      ? workOrdersResponse.data
      : workOrdersResponse.data.results || [];

    incidents.value = Array.isArray(incidentsResponse.data)
      ? incidentsResponse.data
      : incidentsResponse.data.results || [];
  } catch (err) {
    console.error("Admin dashboard error:", err);

    error.value =
      "Unable to load dashboard data. Please refresh the page.";
  } finally {
    loading.value = false;
  }
}

function goTo(path) {
  router.push(path);
}

onMounted(loadDashboard);
</script>

<template>
  <div class="admin-dashboard">
    <AppSidebar />

    <div class="main-area">
      <AppHeader />

      <main class="dashboard-content">

        <!-- HEADER -->
        <section class="welcome-section">
          <div>
            <div class="eyebrow">ADMINISTRATION</div>

            <h1>Good day, {{ fullName }}</h1>

            <p>
              Here's an overview of your organization's
              operational performance.
            </p>
          </div>

          <button
            class="refresh-button"
            @click="loadDashboard"
            :disabled="loading"
          >
            ↻
            {{ loading ? "Refreshing..." : "Refresh" }}
          </button>
        </section>

        <!-- ERROR -->
        <div v-if="error" class="alert error-alert">
          <strong>Dashboard unavailable</strong>
          <span>{{ error }}</span>
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="loading-state">
          <div class="spinner"></div>
          <p>Loading operational data...</p>
        </div>

        <template v-else>

          <!-- KPI CARDS -->
          <section class="stats-grid">

            <article class="stat-card">
              <div class="stat-top">
                <div class="stat-icon blue">👥</div>

                <span class="stat-label">
                  Employees
                </span>
              </div>

              <strong>{{ stats.employees }}</strong>

              <div class="stat-footer">
                <span class="positive">
                  {{ stats.activeEmployees }}
                </span>

                active employees
              </div>
            </article>

            <article class="stat-card">
              <div class="stat-top">
                <div class="stat-icon orange">🔧</div>

                <span class="stat-label">
                  Work Orders
                </span>
              </div>

              <strong>{{ stats.workOrders }}</strong>

              <div class="stat-footer">
                <span class="warning">
                  {{ stats.openWorkOrders }}
                </span>

                requiring attention
              </div>
            </article>

            <article class="stat-card">
              <div class="stat-top">
                <div class="stat-icon red">🚨</div>

                <span class="stat-label">
                  Incidents
                </span>
              </div>

              <strong>{{ stats.incidents }}</strong>

              <div class="stat-footer">
                <span class="danger">
                  {{ stats.criticalIncidents }}
                </span>

                critical
              </div>
            </article>

            <article class="stat-card">
              <div class="stat-top">
                <div class="stat-icon green">⚙️</div>

                <span class="stat-label">
                  Equipment
                </span>
              </div>

              <strong>{{ stats.equipment }}</strong>

              <div class="stat-footer">
                <span class="positive">
                  {{ stats.operationalEquipment }}
                </span>

                operational
              </div>
            </article>

          </section>

          <!-- SECONDARY METRICS -->
          <section class="secondary-grid">

            <article class="metric-card">
              <div class="metric-icon">📦</div>

              <div>
                <span>Inventory Items</span>
                <strong>{{ stats.inventory }}</strong>
              </div>

              <button @click="goTo('/inventory')">
                View
              </button>
            </article>

            <article class="metric-card alert-metric">
              <div class="metric-icon">⚠️</div>

              <div>
                <span>Stock Alerts</span>
                <strong>{{ stats.lowStock }}</strong>
              </div>

              <button @click="goTo('/inventory')">
                Review
              </button>
            </article>

            <article class="metric-card">
              <div class="metric-icon">📊</div>

              <div>
                <span>Operational Health</span>

                <strong>
                  {{
                    stats.equipment
                      ? Math.round(
                          (stats.operationalEquipment /
                            stats.equipment) *
                            100
                        )
                      : 0
                  }}%
                </strong>
              </div>
            </article>

          </section>

          <!-- MAIN CONTENT -->
          <section class="content-grid">

            <!-- WORK ORDERS -->
            <article class="panel">

              <div class="panel-header">
                <div>
                  <h2>Recent Work Orders</h2>
                  <p>
                    Latest maintenance and operational tasks.
                  </p>
                </div>

                <button @click="goTo('/work-orders')">
                  View all
                </button>
              </div>

              <div
                v-if="recentWorkOrders.length === 0"
                class="empty-state"
              >
                <span>🔧</span>
                <p>No work orders available.</p>
              </div>

              <div v-else class="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Work Order</th>
                      <th>Title</th>
                      <th>Priority</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr
                      v-for="order in recentWorkOrders"
                      :key="order.id"
                    >
                      <td>
                        <strong>
                          {{ order.work_order_number }}
                        </strong>
                      </td>

                      <td>
                        {{ order.title }}
                      </td>

                      <td>
                        <span
                          class="badge"
                          :class="
                            statusClass(order.priority)
                          "
                        >
                          {{ statusLabel(order.priority) }}
                        </span>
                      </td>

                      <td>
                        <span
                          class="badge"
                          :class="
                            statusClass(order.status)
                          "
                        >
                          {{ statusLabel(order.status) }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

            </article>

            <!-- INCIDENTS -->
            <article class="panel">

              <div class="panel-header">
                <div>
                  <h2>Recent Incidents</h2>
                  <p>
                    Latest operational incidents.
                  </p>
                </div>

                <button @click="goTo('/incidents')">
                  View all
                </button>
              </div>

              <div
                v-if="recentIncidents.length === 0"
                class="empty-state"
              >
                <span>🚨</span>
                <p>No incidents available.</p>
              </div>

              <div v-else class="incident-list">

                <div
                  v-for="incident in recentIncidents"
                  :key="incident.id"
                  class="incident-item"
                >
                  <div class="incident-icon">
                    🚨
                  </div>

                  <div class="incident-content">
                    <strong>
                      {{ incident.title }}
                    </strong>

                    <span>
                      {{ incident.incident_number }}
                      ·
                      {{ formatDate(incident.created_at) }}
                    </span>
                  </div>

                  <span
                    class="badge"
                    :class="
                      statusClass(incident.severity)
                    "
                  >
                    {{ statusLabel(incident.severity) }}
                  </span>
                </div>

              </div>

            </article>

          </section>

          <!-- QUICK ACTIONS -->
          <section class="quick-actions">

            <div class="section-heading">
              <div>
                <h2>Quick Actions</h2>
                <p>
                  Frequently used administration tools.
                </p>
              </div>
            </div>

            <div class="actions-grid">

              <button
                class="action-card"
                @click="goTo('/employees')"
              >
                <span>👥</span>
                <strong>Employees</strong>
                <small>Manage workforce</small>
              </button>

              <button
                class="action-card"
                @click="goTo('/inventory')"
              >
                <span>📦</span>
                <strong>Inventory</strong>
                <small>Manage stock</small>
              </button>

              <button
                class="action-card"
                @click="goTo('/equipment')"
              >
                <span>⚙️</span>
                <strong>Equipment</strong>
                <small>Monitor assets</small>
              </button>

              <button
                class="action-card"
                @click="goTo('/reports')"
              >
                <span>📈</span>
                <strong>Reports</strong>
                <small>Review analytics</small>
              </button>

            </div>

          </section>

        </template>
      </main>
    </div>
  </div>
</template>

<style scoped>
.admin-dashboard {
  min-height: 100vh;
  background: var(--bg-page, #f4f6f8);
  color: var(--text-primary, #111827);
}

.main-area {
  margin-left: 250px;
  min-height: 100vh;
}

.dashboard-content {
  padding: 30px;
  max-width: 1600px;
  margin: 0 auto;
}

.welcome-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 28px;
}

.eyebrow {
  margin-bottom: 8px;
  color: #2563eb;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.4px;
}

.welcome-section h1 {
  margin: 0;
  font-size: 28px;
  letter-spacing: -0.6px;
}

.welcome-section p {
  margin: 7px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.refresh-button {
  border: 1px solid #dbe1e8;
  border-radius: 8px;
  background: white;
  color: #374151;
  padding: 10px 15px;
  cursor: pointer;
  font-weight: 600;
}

.refresh-button:hover:not(:disabled) {
  background: #f8fafc;
}

.refresh-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  margin-bottom: 18px;
}

.stat-card {
  padding: 20px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: white;
  box-shadow: 0 2px 5px rgba(15, 23, 42, 0.03);
}

.stat-top {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
}

.stat-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  font-size: 19px;
}

.stat-icon.blue {
  background: #eff6ff;
}

.stat-icon.orange {
  background: #fff7ed;
}

.stat-icon.red {
  background: #fef2f2;
}

.stat-icon.green {
  background: #f0fdf4;
}

.stat-label {
  color: #6b7280;
  font-size: 12px;
  font-weight: 600;
}

.stat-card > strong {
  display: block;
  font-size: 30px;
  letter-spacing: -1px;
}

.stat-footer {
  margin-top: 8px;
  color: #9ca3af;
  font-size: 12px;
}

.positive {
  color: #15803d;
  font-weight: 700;
}

.warning {
  color: #c2410c;
  font-weight: 700;
}

.danger {
  color: #dc2626;
  font-weight: 700;
}

.secondary-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
  margin-bottom: 25px;
}

.metric-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 17px 20px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: white;
}

.metric-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: #f8fafc;
  font-size: 18px;
}

.metric-card span {
  display: block;
  color: #6b7280;
  font-size: 11px;
}

.metric-card strong {
  display: block;
  margin-top: 3px;
  font-size: 20px;
}

.metric-card button {
  margin-left: auto;
  border: none;
  background: transparent;
  color: #2563eb;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.content-grid {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: 20px;
}

.panel {
  min-width: 0;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: white;
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding: 20px;
  border-bottom: 1px solid #eef0f3;
}

.panel-header h2,
.section-heading h2 {
  margin: 0;
  font-size: 16px;
}

.panel-header p,
.section-heading p {
  margin: 5px 0 0;
  color: #6b7280;
  font-size: 12px;
}

.panel-header button {
  border: none;
  background: transparent;
  color: #2563eb;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 13px 18px;
  text-align: left;
  border-bottom: 1px solid #f1f3f5;
  white-space: nowrap;
}

th {
  background: #f9fafb;
  color: #6b7280;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

td {
  color: #374151;
  font-size: 12px;
}

td strong {
  color: #111827;
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 5px 8px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}

.badge.open,
.badge.assigned,
.badge.in-progress {
  background: #eff6ff;
  color: #1d4ed8;
}

.badge.completed,
.badge.resolved,
.badge.closed,
.badge.operational {
  background: #ecfdf5;
  color: #047857;
}

.badge.low {
  background: #f0fdf4;
  color: #15803d;
}

.badge.medium {
  background: #fffbeb;
  color: #a16207;
}

.badge.high,
.badge.investigating,
.badge.on-hold {
  background: #fff7ed;
  color: #c2410c;
}

.badge.critical {
  background: #fef2f2;
  color: #dc2626;
}

.badge.cancelled,
.badge.out-of-service {
  background: #f3f4f6;
  color: #4b5563;
}

.incident-list {
  padding: 5px 20px;
}

.incident-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px 0;
  border-bottom: 1px solid #f1f3f5;
}

.incident-item:last-child {
  border-bottom: none;
}

.incident-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: #fef2f2;
}

.incident-content {
  min-width: 0;
  flex: 1;
}

.incident-content strong {
  display: block;
  overflow: hidden;
  color: #111827;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.incident-content span {
  display: block;
  margin-top: 4px;
  color: #9ca3af;
  font-size: 10px;
}

.empty-state {
  min-height: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  gap: 8px;
}

.empty-state span {
  font-size: 28px;
}

.empty-state p {
  margin: 0;
  font-size: 12px;
}

.quick-actions {
  margin-top: 25px;
}

.section-heading {
  margin-bottom: 14px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
}

.action-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 5px;
  padding: 18px;
  border: 1px solid #e5e7eb;
  border-radius: 11px;
  background: white;
  text-align: left;
  cursor: pointer;
  transition: 0.2s;
}

.action-card:hover {
  border-color: #bfdbfe;
  transform: translateY(-1px);
  box-shadow: 0 5px 15px rgba(15, 23, 42, 0.06);
}

.action-card > span {
  font-size: 21px;
}

.action-card strong {
  color: #111827;
  font-size: 13px;
}

.action-card small {
  color: #9ca3af;
  font-size: 10px;
}

.alert {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
  padding: 13px 15px;
  border-radius: 9px;
  font-size: 12px;
}

.error-alert {
  border: 1px solid #fecaca;
  background: #fef2f2;
  color: #b91c1c;
}

.loading-state {
  min-height: 400px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #6b7280;
}

.spinner {
  width: 30px;
  height: 30px;
  margin-bottom: 12px;
  border: 3px solid #e5e7eb;
  border-top-color: #2563eb;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-state p {
  margin: 0;
  font-size: 13px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 1200px) {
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

@media (max-width: 800px) {
  .main-area {
    margin-left: 0;
  }

  .dashboard-content {
    padding: 20px 16px;
  }

  .welcome-section {
    align-items: flex-start;
    flex-direction: column;
  }

  .welcome-section h1 {
    font-size: 23px;
  }

  .refresh-button {
    width: 100%;
  }

  .stats-grid {
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }

  .secondary-grid {
    grid-template-columns: 1fr;
  }

  .content-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 520px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .actions-grid {
    grid-template-columns: 1fr 1fr;
  }

  .stat-card {
    padding: 16px;
  }

  .stat-card > strong {
    font-size: 26px;
  }

  .panel-header {
    padding: 16px;
  }

  th,
  td {
    padding: 11px 13px;
  }

  .incident-item {
    gap: 8px;
  }
}
</style>
```
