<template>
  <div class="employees-page">
    <div class="page-header">
      <div>
        <h1>Employees</h1>
        <p>Manage employees and their employment information.</p>
      </div>

```
  <button class="add-button" @click="openCreateModal">
    + Add Employee
  </button>
</div>

<div v-if="loading" class="state-message">
  Loading employees...
</div>

<div v-else-if="error" class="error-message">
  {{ error }}
</div>

<div v-else class="table-card">
  <div class="table-header">
    <h2>Employee List</h2>

    <input
      v-model="searchQuery"
      type="text"
      placeholder="Search employees..."
      class="search-input"
    />
  </div>

  <div class="table-wrapper">
    <table>
      <thead>
        <tr>
          <th>Employee ID</th>
          <th>Name</th>
          <th>Username</th>
          <th>Email</th>
          <th>Department</th>
          <th>Job Title</th>
          <th>Status</th>
          <th>Phone</th>
          <th>Actions</th>
        </tr>
      </thead>

      <tbody>
        <tr
          v-for="employee in filteredEmployees"
          :key="employee.id"
        >
          <td>{{ employee.employee_id }}</td>

          <td>
            {{ getFullName(employee) }}
          </td>

          <td>
            {{ employee.username || "—" }}
          </td>

          <td>
            {{ employee.email || "—" }}
          </td>

          <td>
            {{ employee.department || "—" }}
          </td>

          <td>
            {{ employee.job_title || "—" }}
          </td>

          <td>
            <span
              class="status"
              :class="getStatusClass(employee.employment_status)"
            >
              {{ formatStatus(employee.employment_status) }}
            </span>
          </td>

          <td>
            {{ employee.phone || "—" }}
          </td>

          <td>
            <button
              class="action-button edit"
              type="button"
              @click="openEditModal(employee)"
            >
              Edit
            </button>

            <button
              class="action-button delete"
              type="button"
              @click="deleteEmployee(employee.id)"
            >
              Delete
            </button>
          </td>
        </tr>

        <tr v-if="filteredEmployees.length === 0">
          <td colspan="9" class="empty-message">
            No employees found.
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</div>

<!-- Employee Modal -->
<div
  v-if="showModal"
  class="modal-overlay"
  @click.self="closeModal"
>
  <div class="modal">
    <div class="modal-header">
      <h2>
        {{ editingEmployee ? "Edit Employee" : "Add Employee" }}
      </h2>

      <button
        class="close-button"
        type="button"
        @click="closeModal"
      >
        ×
      </button>
    </div>

    <form @submit.prevent="saveEmployee">
      <div class="form-grid">
        <div class="form-group">
          <label>Employee ID</label>

          <input
            v-model="form.employee_id"
            type="text"
            required
          />
        </div>

        <div class="form-group">
          <label>Username</label>

          <input
            v-model="form.username"
            type="text"
            required
          />
        </div>

        <div class="form-group">
          <label>Email</label>

          <input
            v-model="form.email"
            type="email"
            required
          />
        </div>

        <div class="form-group">
          <label>
            {{ editingEmployee ? "Password (optional)" : "Password" }}
          </label>

          <input
            v-model="form.password"
            type="password"
            :required="!editingEmployee"
            :placeholder="
              editingEmployee
                ? 'Leave blank to keep current password'
                : 'Enter password'
            "
          />
        </div>

        <div class="form-group">
          <label>First Name</label>

          <input
            v-model="form.first_name"
            type="text"
          />
        </div>

        <div class="form-group">
          <label>Last Name</label>

          <input
            v-model="form.last_name"
            type="text"
          />
        </div>

        <div class="form-group">
          <label>Department</label>

          <input
            v-model="form.department"
            type="text"
            required
          />
        </div>

        <div class="form-group">
          <label>Job Title</label>

          <input
            v-model="form.job_title"
            type="text"
            required
          />
        </div>

        <div class="form-group">
          <label>Phone</label>

          <input
            v-model="form.phone"
            type="text"
          />
        </div>

        <div class="form-group">
          <label>Date Joined</label>

          <input
            v-model="form.date_joined"
            type="date"
            required
          />
        </div>

        <div class="form-group">
          <label>Employment Status</label>

          <select
            v-model="form.employment_status"
            required
          >
            <option value="ACTIVE">Active</option>
            <option value="ON_LEAVE">On Leave</option>
            <option value="SUSPENDED">Suspended</option>
            <option value="TERMINATED">Terminated</option>
          </select>
        </div>
      </div>

      <div
        v-if="formError"
        class="form-error"
      >
        {{ formError }}
      </div>

      <div class="modal-actions">
        <button
          type="button"
          class="cancel-button"
          @click="closeModal"
        >
          Cancel
        </button>

        <button
          type="submit"
          class="save-button"
          :disabled="saving"
        >
          {{ saving ? "Saving..." : "Save Employee" }}
        </button>
      </div>
    </form>
  </div>
</div>
```

  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import api from "../api/axios";

const employees = ref([]);

const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const searchQuery = ref("");

const showModal = ref(false);
const editingEmployee = ref(null);

const form = reactive({
  employee_id: "",
  username: "",
  email: "",
  first_name: "",
  last_name: "",
  password: "",
  department: "",
  job_title: "",
  phone: "",
  date_joined: "",
  employment_status: "ACTIVE",
});

const filteredEmployees = computed(() => {
  const query = searchQuery.value.toLowerCase().trim();

  if (!query) {
    return employees.value;
  }

  return employees.value.filter((employee) => {
    const fullName = getFullName(employee).toLowerCase();

    return (
      employee.employee_id?.toLowerCase().includes(query) ||
      fullName.includes(query) ||
      employee.username?.toLowerCase().includes(query) ||
      employee.email?.toLowerCase().includes(query) ||
      employee.department?.toLowerCase().includes(query) ||
      employee.job_title?.toLowerCase().includes(query) ||
      employee.employment_status?.toLowerCase().includes(query)
    );
  });
});

function resetForm() {
  Object.assign(form, {
    employee_id: "",
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    department: "",
    job_title: "",
    phone: "",
    date_joined: "",
    employment_status: "ACTIVE",
  });
}

function openCreateModal() {
  editingEmployee.value = null;
  formError.value = "";

  resetForm();

  showModal.value = true;
}

function openEditModal(employee) {
  editingEmployee.value = employee;
  formError.value = "";

  Object.assign(form, {
    employee_id: employee.employee_id || "",
    username: employee.username || "",
    email: employee.email || "",
    first_name: employee.first_name || "",
    last_name: employee.last_name || "",
    password: "",
    department: employee.department || "",
    job_title: employee.job_title || "",
    phone: employee.phone || "",
    date_joined: employee.date_joined || "",
    employment_status: employee.employment_status || "ACTIVE",
  });

  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
  formError.value = "";
  editingEmployee.value = null;
}

async function fetchEmployees() {
  loading.value = true;
  error.value = "";

  try {
    const response = await api.get("/employees/");

    employees.value = Array.isArray(response.data)
      ? response.data
      : response.data.results || [];
  } catch (err) {
    console.error("Failed to load employees:", err);
    error.value = "Unable to load employees.";
  } finally {
    loading.value = false;
  }
}

async function saveEmployee() {
  saving.value = true;
  formError.value = "";

  try {
    const payload = {
      employee_id: form.employee_id,
      username: form.username,
      email: form.email,
      first_name: form.first_name,
      last_name: form.last_name,
      department: form.department,
      job_title: form.job_title,
      phone: form.phone,
      date_joined: form.date_joined,
      employment_status: form.employment_status,
    };

    if (form.password) {
      payload.password = form.password;
    }

    if (editingEmployee.value) {
      const response = await api.put(
        `/employees/${editingEmployee.value.id}/`,
        payload
      );

      const index = employees.value.findIndex(
        (employee) => employee.id === editingEmployee.value.id
      );

      if (index !== -1) {
        employees.value[index] = response.data;
      }
    } else {
      if (!form.password) {
        formError.value =
          "Password is required when creating an employee.";

        return;
      }

      const response = await api.post(
        "/employees/",
        payload
      );

      employees.value.push(response.data);
    }

    closeModal();
  } catch (err) {
    console.error("Failed to save employee:", err);

    const data = err.response?.data;

    if (data) {
      const messages = [];

      Object.entries(data).forEach(([field, value]) => {
        if (Array.isArray(value)) {
          messages.push(`${field}: ${value.join(" ")}`);
        } else {
          messages.push(`${field}: ${value}`);
        }
      });

      formError.value =
        messages.join(" | ") ||
        "Unable to save employee.";
    } else {
      formError.value =
        "Unable to save employee. Please try again.";
    }
  } finally {
    saving.value = false;
  }
}

async function deleteEmployee(id) {
  const confirmed = window.confirm(
    "Are you sure you want to delete this employee?"
  );

  if (!confirmed) {
    return;
  }

  try {
    await api.delete(`/employees/${id}/`);

    employees.value = employees.value.filter(
      (employee) => employee.id !== id
    );
  } catch (err) {
    console.error("Failed to delete employee:", err);

    alert("Unable to delete employee.");
  }
}

function getFullName(employee) {
  const firstName = employee.first_name || "";
  const lastName = employee.last_name || "";

  const fullName = `${firstName} ${lastName}`.trim();

  return fullName || employee.username || "—";
}

function formatStatus(status) {
  if (!status) {
    return "Unknown";
  }

  return status
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function getStatusClass(status) {
  if (!status) {
    return "";
  }

  return status
    .toLowerCase()
    .replaceAll("_", "-");
}

onMounted(() => {
  fetchEmployees();
});
</script>

<style scoped>
.employees-page {
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0;
  font-size: 28px;
  color: #0f172a;
}

.page-header p {
  margin: 6px 0 0;
  color: #6b7280;
}

.add-button {
  border: none;
  border-radius: 8px;
  padding: 11px 18px;
  background: #2563eb;
  color: white;
  cursor: pointer;
  font-weight: 600;
}

.add-button:hover {
  background: #1d4ed8;
}

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}

.table-header h2 {
  margin: 0;
  color: #0f172a;
}

.search-input {
  width: 260px;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  outline: none;
}

.search-input:focus {
  border-color: #2563eb;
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
  padding: 13px;
  text-align: left;
  border-bottom: 1px solid #e5e7eb;
  white-space: nowrap;
}

th {
  font-size: 13px;
  color: #6b7280;
  background: #f9fafb;
}

td {
  color: #334155;
  font-size: 14px;
}

.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.active {
  background: #dcfce7;
  color: #166534;
}

.on-leave {
  background: #fef3c7;
  color: #92400e;
}

.suspended {
  background: #fee2e2;
  color: #991b1b;
}

.terminated {
  background: #e5e7eb;
  color: #374151;
}

.action-button {
  border: none;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  margin-right: 5px;
}

.edit {
  background: #e0e7ff;
  color: #3730a3;
}

.delete {
  background: #fee2e2;
  color: #991b1b;
}

.state-message,
.empty-message {
  text-align: center;
  padding: 40px;
  color: #6b7280;
}

.error-message,
.form-error {
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
}

.form-error {
  margin-top: 10px;
  color: #991b1b;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal {
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 12px;
  padding: 24px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.modal-header h2 {
  margin: 0;
  color: #0f172a;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  cursor: pointer;
  color: #64748b;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 16px;
}

.form-group label {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  font: inherit;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #2563eb;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.cancel-button {
  border: 1px solid #d1d5db;
  background: white;
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
}

.save-button {
  border: none;
  background: #2563eb;
  color: white;
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 800px) {
  .page-header,
  .table-header {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .search-input {
    width: 100%;
    box-sizing: border-box;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .employees-page {
    padding: 16px;
  }
}
</style>
