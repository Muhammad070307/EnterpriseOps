
<script setup>
import {
  computed,
  onMounted,
  ref,
} from "vue";

import { getReportData } from "../api/reports";
import BackToDashboard from "../components/BackToDashboard.vue";


// ======================================================
// DATA
// ======================================================

const employees = ref([]);
const inventory = ref([]);
const equipment = ref([]);
const workOrders = ref([]);
const incidents = ref([]);

const loading = ref(false);
const hasLoaded = ref(false);
const fatalError = ref("");

const errors = ref({
  employees: false,
  inventory: false,
  equipment: false,
  workOrders: false,
  incidents: false,
});


// ======================================================
// EMPLOYEE STATISTICS
// ======================================================

const employeeStats = computed(() => ({
  active: employees.value.filter(
    (item) => item.employment_status === "ACTIVE"
  ).length,

  onLeave: employees.value.filter(
    (item) => item.employment_status === "ON_LEAVE"
  ).length,

  suspended: employees.value.filter(
    (item) => item.employment_status === "SUSPENDED"
  ).length,

  terminated: employees.value.filter(
    (item) => item.employment_status === "TERMINATED"
  ).length,
}));


// ======================================================
// INVENTORY STATISTICS
// ======================================================

const inventoryStats = computed(() => ({
  inStock: inventory.value.filter(
    (item) => item.stock_status === "IN_STOCK"
  ).length,

  lowStock: inventory.value.filter(
    (item) => item.stock_status === "LOW_STOCK"
  ).length,

  outOfStock: inventory.value.filter(
    (item) => item.stock_status === "OUT_OF_STOCK"
  ).length,

  active: inventory.value.filter(
    (item) => item.is_active === true
  ).length,
}));


// ======================================================
// EQUIPMENT STATISTICS
// ======================================================

const equipmentStats = computed(() => ({
  operational: equipment.value.filter(
    (item) => item.status === "OPERATIONAL"
  ).length,

  maintenance: equipment.value.filter(
    (item) => item.status === "UNDER_MAINTENANCE"
  ).length,

  outOfService: equipment.value.filter(
    (item) => item.status === "OUT_OF_SERVICE"
  ).length,

  retired: equipment.value.filter(
    (item) => item.status === "RETIRED"
  ).length,
}));


// ======================================================
// WORK ORDER STATISTICS
// ======================================================

const workOrderStats = computed(() => ({
  open: workOrders.value.filter(
    (item) => item.status === "OPEN"
  ).length,

  assigned: workOrders.value.filter(
    (item) => item.status === "ASSIGNED"
  ).length,

  inProgress: workOrders.value.filter(
    (item) => item.status === "IN_PROGRESS"
  ).length,

  onHold: workOrders.value.filter(
    (item) => item.status === "ON_HOLD"
  ).length,

  completed: workOrders.value.filter(
    (item) => item.status === "COMPLETED"
  ).length,

  cancelled: workOrders.value.filter(
    (item) => item.status === "CANCELLED"
  ).length,
}));


// ======================================================
// INCIDENT STATISTICS
// ======================================================

const incidentStats = computed(() => ({
  reported: incidents.value.filter(
    (item) => item.status === "REPORTED"
  ).length,

  investigating: incidents.value.filter(
    (item) => item.status === "INVESTIGATING"
  ).length,

  resolved: incidents.value.filter(
    (item) => item.status === "RESOLVED"
  ).length,

  closed: incidents.value.filter(
    (item) => item.status === "CLOSED"
  ).length,

  critical: incidents.value.filter(
    (item) => item.severity === "CRITICAL"
  ).length,

  unresolved: incidents.value.filter(
    (item) => item.is_resolved !== true
  ).length,
}));


// ======================================================
// API WARNINGS
// ======================================================

const apiWarnings = computed(() => {
  const warnings = [];

  if (errors.value.employees) {
    warnings.push("Employee data could not be loaded.");
  }

  if (errors.value.inventory) {
    warnings.push("Inventory data could not be loaded.");
  }

  if (errors.value.equipment) {
    warnings.push("Equipment data could not be loaded.");
  }

  if (errors.value.workOrders) {
    warnings.push("Work order data could not be loaded.");
  }

  if (errors.value.incidents) {
    warnings.push("Incident data could not be loaded.");
  }

  return warnings;
});


// ======================================================
// LOAD REPORT DATA
// ======================================================

async function loadReports() {
  loading.value = true;
  fatalError.value = "";

  try {
    const data = await getReportData();

    employees.value = Array.isArray(data.employees)
      ? data.employees
      : [];

    inventory.value = Array.isArray(data.inventory)
      ? data.inventory
      : [];

    equipment.value = Array.isArray(data.equipment)
      ? data.equipment
      : [];

    workOrders.value = Array.isArray(data.workOrders)
      ? data.workOrders
      : [];

    incidents.value = Array.isArray(data.incidents)
      ? data.incidents
      : [];

    errors.value = {
      employees: Boolean(data.errors?.employees),
      inventory: Boolean(data.errors?.inventory),
      equipment: Boolean(data.errors?.equipment),
      workOrders: Boolean(data.errors?.workOrders),
      incidents: Boolean(data.errors?.incidents),
    };

  } catch (error) {
    console.error(
      "Reports loading error:",
      error
    );

    fatalError.value =
      "Unable to load reports. Please try again.";
  } finally {
    loading.value = false;
    hasLoaded.value = true;
  }
}


// ======================================================
// INITIAL LOAD
// ======================================================

onMounted(() => {
  loadReports();
});
</script>


<template>
  <div class="reports-page">

    <!-- BACK TO DASHBOARD -->
    <BackToDashboard />


    <!-- HEADER -->
    <header class="reports-header">

      <div>
        <span class="eyebrow">
          ENTERPRISEOPS
        </span>

        <h1>
          Reports & Analytics
        </h1>

        <p>
          Operational overview across employees, inventory,
          equipment, work orders, and incidents.
        </p>
      </div>


      <button
        class="refresh-button"
        type="button"
        :disabled="loading"
        @click="loadReports"
      >
        {{ loading ? "Refreshing..." : "Refresh Data" }}
      </button>

    </header>


    <!-- ERROR -->
    <div
      v-if="fatalError"
      class="error-banner"
    >
      {{ fatalError }}
    </div>


    <!-- LOADING -->
    <div
      v-if="loading && !hasLoaded"
      class="loading-state"
    >

      <div class="spinner"></div>

      <p>
        Loading operational reports...
      </p>

    </div>


    <!-- REPORT CONTENT -->
    <main
      v-else
      class="reports-content"
    >


      <!-- OVERVIEW CARDS -->
      <section class="overview-grid">


        <!-- EMPLOYEES -->
        <article class="stat-card">

          <div class="stat-icon employees-icon">
            👥
          </div>

          <div>
            <span class="stat-label">
              Employees
            </span>

            <strong>
              {{ employees.length }}
            </strong>

            <small>
              {{ employeeStats.active }} active
            </small>
          </div>

        </article>


        <!-- INVENTORY -->
        <article class="stat-card">

          <div class="stat-icon inventory-icon">
            📦
          </div>

          <div>
            <span class="stat-label">
              Inventory Items
            </span>

            <strong>
              {{ inventory.length }}
            </strong>

            <small>
              {{ inventoryStats.lowStock }} low stock
            </small>
          </div>

        </article>


        <!-- EQUIPMENT -->
        <article class="stat-card">

          <div class="stat-icon equipment-icon">
            ⚙️
          </div>

          <div>
            <span class="stat-label">
              Equipment
            </span>

            <strong>
              {{ equipment.length }}
            </strong>

            <small>
              {{ equipmentStats.operational }} operational
            </small>
          </div>

        </article>


        <!-- WORK ORDERS -->
        <article class="stat-card">

          <div class="stat-icon work-icon">
            🔧
          </div>

          <div>
            <span class="stat-label">
              Work Orders
            </span>

            <strong>
              {{ workOrders.length }}
            </strong>

            <small>
              {{ workOrderStats.open }} open
            </small>
          </div>

        </article>


        <!-- INCIDENTS -->
        <article class="stat-card">

          <div class="stat-icon incident-icon">
            ⚠️
          </div>

          <div>
            <span class="stat-label">
              Incidents
            </span>

            <strong>
              {{ incidents.length }}
            </strong>

            <small>
              {{ incidentStats.unresolved }} unresolved
            </small>
          </div>

        </article>

      </section>


      <!-- WORK ORDERS + INCIDENTS -->
      <section class="reports-grid">


        <!-- WORK ORDERS -->
        <article class="report-card">

          <div class="card-header">

            <div>
              <span class="card-eyebrow">
                WORK ORDERS
              </span>

              <h2>
                Status Overview
              </h2>
            </div>

            <span class="total-badge">
              {{ workOrders.length }} total
            </span>

          </div>


          <div class="status-list">

            <div class="status-row">
              <span>Open</span>
              <strong>
                {{ workOrderStats.open }}
              </strong>
            </div>

            <div class="status-row">
              <span>Assigned</span>
              <strong>
                {{ workOrderStats.assigned }}
              </strong>
            </div>

            <div class="status-row">
              <span>In Progress</span>
              <strong>
                {{ workOrderStats.inProgress }}
              </strong>
            </div>

            <div class="status-row">
              <span>On Hold</span>
              <strong>
                {{ workOrderStats.onHold }}
              </strong>
            </div>

            <div class="status-row success">
              <span>Completed</span>
              <strong>
                {{ workOrderStats.completed }}
              </strong>
            </div>

            <div class="status-row danger">
              <span>Cancelled</span>
              <strong>
                {{ workOrderStats.cancelled }}
              </strong>
            </div>

          </div>

        </article>


        <!-- INCIDENTS -->
        <article class="report-card">

          <div class="card-header">

            <div>
              <span class="card-eyebrow">
                INCIDENTS
              </span>

              <h2>
                Status Overview
              </h2>
            </div>

            <span class="total-badge">
              {{ incidents.length }} total
            </span>

          </div>


          <div class="status-list">

            <div class="status-row">
              <span>Reported</span>
              <strong>
                {{ incidentStats.reported }}
              </strong>
            </div>

            <div class="status-row warning">
              <span>Investigating</span>
              <strong>
                {{ incidentStats.investigating }}
              </strong>
            </div>

            <div class="status-row success">
              <span>Resolved</span>
              <strong>
                {{ incidentStats.resolved }}
              </strong>
            </div>

            <div class="status-row">
              <span>Closed</span>
              <strong>
                {{ incidentStats.closed }}
              </strong>
            </div>

            <div class="status-row danger">
              <span>Critical</span>
              <strong>
                {{ incidentStats.critical }}
              </strong>
            </div>

          </div>

        </article>

      </section>


      <!-- EQUIPMENT + INVENTORY -->
      <section class="reports-grid">


        <!-- EQUIPMENT -->
        <article class="report-card">

          <div class="card-header">

            <div>
              <span class="card-eyebrow">
                EQUIPMENT
              </span>

              <h2>
                Equipment Health
              </h2>
            </div>

          </div>


          <div class="health-grid">

            <div class="health-item">
              <strong>
                {{ equipmentStats.operational }}
              </strong>

              <span>
                Operational
              </span>
            </div>

            <div class="health-item">
              <strong>
                {{ equipmentStats.maintenance }}
              </strong>

              <span>
                Maintenance
              </span>
            </div>

            <div class="health-item">
              <strong>
                {{ equipmentStats.outOfService }}
              </strong>

              <span>
                Out of Service
              </span>
            </div>

            <div class="health-item">
              <strong>
                {{ equipmentStats.retired }}
              </strong>

              <span>
                Retired
              </span>
            </div>

          </div>

        </article>


        <!-- INVENTORY -->
        <article class="report-card">

          <div class="card-header">

            <div>
              <span class="card-eyebrow">
                INVENTORY
              </span>

              <h2>
                Stock Overview
              </h2>
            </div>

          </div>


          <div class="health-grid">

            <div class="health-item">
              <strong>
                {{ inventoryStats.inStock }}
              </strong>

              <span>
                In Stock
              </span>
            </div>

            <div class="health-item warning">
              <strong>
                {{ inventoryStats.lowStock }}
              </strong>

              <span>
                Low Stock
              </span>
            </div>

            <div class="health-item danger">
              <strong>
                {{ inventoryStats.outOfStock }}
              </strong>

              <span>
                Out of Stock
              </span>
            </div>

            <div class="health-item">
              <strong>
                {{ inventoryStats.active }}
              </strong>

              <span>
                Active Items
              </span>
            </div>

          </div>

        </article>

      </section>


      <!-- EMPLOYEE REPORT -->
      <section class="report-card">

        <div class="card-header">

          <div>
            <span class="card-eyebrow">
              EMPLOYEES
            </span>

            <h2>
              Employment Status
            </h2>
          </div>

          <span class="total-badge">
            {{ employees.length }} total
          </span>

        </div>


        <div class="employee-status-grid">

          <div>
            <strong>
              {{ employeeStats.active }}
            </strong>

            <span>
              Active
            </span>
          </div>

          <div>
            <strong>
              {{ employeeStats.onLeave }}
            </strong>

            <span>
              On Leave
            </span>
          </div>

          <div>
            <strong>
              {{ employeeStats.suspended }}
            </strong>

            <span>
              Suspended
            </span>
          </div>

          <div>
            <strong>
              {{ employeeStats.terminated }}
            </strong>

            <span>
              Terminated
            </span>
          </div>

        </div>

      </section>


      <!-- API WARNINGS -->
      <section
        v-if="apiWarnings.length"
        class="warnings"
      >

        <h3>
          Some report data could not be loaded
        </h3>

        <ul>

          <li
            v-for="warning in apiWarnings"
            :key="warning"
          >
            {{ warning }}
          </li>

        </ul>

      </section>

    </main>

  </div>
</template>


<style scoped>

.reports-page {
  min-height: 100vh;
  padding: 35px;
  background: var(--bg-primary, #f8fafc);
  color: var(--text-primary, #0f172a);
}


.reports-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 25px;
  margin-bottom: 30px;
}


.eyebrow {
  display: block;
  margin-bottom: 8px;
  color: var(--primary, #2563eb);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.4px;
}


.reports-header h1 {
  margin: 0;
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.8px;
}


.reports-header p {
  margin: 9px 0 0;
  color: var(--text-secondary, #64748b);
  font-size: 14px;
}


.refresh-button {
  min-width: 125px;
  height: 42px;
  padding: 0 18px;
  border: none;
  border-radius: 8px;
  background: var(--primary, #2563eb);
  color: white;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}


.refresh-button:hover:not(:disabled) {
  opacity: 0.9;
}


.refresh-button:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}


.overview-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}


.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 120px;
  padding: 20px;
  border: 1px solid var(--border-color, #e2e8f0);
  border-radius: 12px;
  background: var(--bg-secondary, white);
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}


.stat-icon {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: #eff6ff;
  font-size: 20px;
}


.stat-label {
  display: block;
  margin-bottom: 4px;
  color: var(--text-secondary, #64748b);
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
}


.stat-card strong {
  display: block;
  font-size: 25px;
  font-weight: 800;
}


.stat-card small {
  display: block;
  margin-top: 3px;
  color: var(--text-secondary, #64748b);
  font-size: 11px;
}


.reports-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}


.report-card {
  padding: 24px;
  border: 1px solid var(--border-color, #e2e8f0);
  border-radius: 12px;
  background: var(--bg-secondary, white);
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
}


.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 22px;
}


.card-eyebrow {
  color: var(--text-secondary, #64748b);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.2px;
}


.card-header h2 {
  margin: 5px 0 0;
  font-size: 19px;
  font-weight: 800;
}


.total-badge {
  padding: 5px 9px;
  border-radius: 20px;
  background: #eff6ff;
  color: #2563eb;
  font-size: 11px;
  font-weight: 700;
}


.status-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}


.status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 13px;
  border-radius: 7px;
  background: #f8fafc;
}


.status-row span {
  color: #475569;
  font-size: 13px;
}


.status-row strong {
  font-size: 14px;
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
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}


.health-item {
  padding: 18px;
  border-radius: 9px;
  background: #f8fafc;
}


.health-item strong {
  display: block;
  font-size: 25px;
  font-weight: 800;
}


.health-item span {
  display: block;
  margin-top: 4px;
  color: #64748b;
  font-size: 12px;
}


.health-item.warning {
  background: #fffbeb;
}


.health-item.danger {
  background: #fef2f2;
}


.employee-status-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}


.employee-status-grid > div {
  padding: 18px;
  border-radius: 9px;
  background: #f8fafc;
}


.employee-status-grid strong {
  display: block;
  font-size: 25px;
  font-weight: 800;
}


.employee-status-grid span {
  display: block;
  margin-top: 4px;
  color: #64748b;
  font-size: 12px;
}


.warnings {
  margin-top: 20px;
  padding: 18px;
  border: 1px solid #fde68a;
  border-radius: 10px;
  background: #fffbeb;
}


.warnings h3 {
  margin: 0 0 8px;
  font-size: 14px;
}


.warnings ul {
  margin: 0;
  padding-left: 20px;
  color: #92400e;
  font-size: 13px;
}


.error-banner {
  margin-bottom: 20px;
  padding: 14px 16px;
  border: 1px solid #fecaca;
  border-radius: 8px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 13px;
  font-weight: 600;
}


.loading-state {
  min-height: 400px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #64748b;
}


.spinner {
  width: 30px;
  height: 30px;
  margin-bottom: 15px;
  border: 3px solid #e2e8f0;
  border-top-color: #2563eb;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}


@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}


@media (max-width: 1200px) {
  .overview-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}


@media (max-width: 800px) {

  .reports-page {
    padding: 20px;
  }

  .reports-header {
    flex-direction: column;
  }

  .overview-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .reports-grid {
    grid-template-columns: 1fr;
  }

  .employee-status-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}


@media (max-width: 500px) {

  .overview-grid {
    grid-template-columns: 1fr;
  }

  .health-grid {
    grid-template-columns: 1fr;
  }

  .reports-header h1 {
    font-size: 26px;
  }

  .employee-status-grid {
    grid-template-columns: 1fr;
  }
}

</style>
