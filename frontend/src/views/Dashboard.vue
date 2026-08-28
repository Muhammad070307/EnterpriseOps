<script setup>
import { onMounted, ref } from 'vue'
import api from '../api/axios'

import AppSidebar from '../components/AppSidebar.vue'
import AppHeader from '../components/AppHeader.vue'

const employees = ref([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const response = await api.get('/employees/')
    employees.value = response.data
  } catch (err) {
    console.error(err)
    error.value = 'Unable to load employees.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="app-layout">

    <AppSidebar />

    <div class="main-area">

      <AppHeader />

      <main class="dashboard">

        <div class="page-title">
          <h2>Dashboard</h2>
          <p>Overview of your organization's operations.</p>
        </div>

        <section class="stats-grid">

          <div class="stat-card">
            <div class="stat-icon">👥</div>

            <div>
              <span>Total Employees</span>
              <strong>{{ employees.length }}</strong>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">📦</div>

            <div>
              <span>Inventory Items</span>
              <strong>2</strong>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">⚙️</div>

            <div>
              <span>Equipment</span>
              <strong>2</strong>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon">🔧</div>

            <div>
              <span>Work Orders</span>
              <strong>2</strong>
            </div>
          </div>

        </section>

        <section class="content-card">

          <div class="card-header">
            <div>
              <h3>Employees</h3>
              <p>Recently available employee records.</p>
            </div>

            <router-link to="/employees">
              View all
            </router-link>
          </div>

          <div v-if="loading" class="message">
            Loading employees...
          </div>

          <div v-else-if="error" class="message error">
            {{ error }}
          </div>

          <table v-else>

            <thead>
              <tr>
                <th>Employee ID</th>
                <th>Department</th>
                <th>Job Title</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>

              <tr
                v-for="employee in employees"
                :key="employee.id"
              >
                <td>
                  <strong>{{ employee.employee_id }}</strong>
                </td>

                <td>
                  {{ employee.department }}
                </td>

                <td>
                  {{ employee.job_title }}
                </td>

                <td>
                  <span class="status">
                    {{ employee.employment_status }}
                  </span>
                </td>
              </tr>

            </tbody>

          </table>

        </section>

      </main>

    </div>

  </div>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
  background: #f3f4f6;
}

.main-area {
  margin-left: 250px;
}

.dashboard {
  padding: 30px;
}

.page-title {
  margin-bottom: 25px;
}

.page-title h2 {
  margin: 0;
  font-size: 25px;
  color: #111827;
}

.page-title p {
  margin-top: 6px;
  color: #6b7280;
  font-size: 14px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  margin-bottom: 25px;
}

.stat-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  background: #eff6ff;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
}

.stat-card span {
  display: block;
  color: #6b7280;
  font-size: 12px;
  margin-bottom: 5px;
}

.stat-card strong {
  display: block;
  font-size: 25px;
  color: #111827;
}

.content-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  overflow: hidden;
}

.card-header {
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e5e7eb;
}

.card-header h3 {
  margin: 0;
  font-size: 17px;
}

.card-header p {
  margin: 4px 0 0;
  color: #6b7280;
  font-size: 12px;
}

.card-header a {
  color: #2563eb;
  text-decoration: none;
  font-size: 13px;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 15px 20px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 13px;
}

th {
  background: #f9fafb;
  color: #6b7280;
  font-size: 12px;
}

.status {
  background: #dcfce7;
  color: #166534;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 11px;
}

.message {
  padding: 30px;
  text-align: center;
  color: #6b7280;
}

.error {
  color: #dc2626;
}

@media (max-width: 1000px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 700px) {
  .sidebar {
    width: 200px;
  }

  .main-area {
    margin-left: 200px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>