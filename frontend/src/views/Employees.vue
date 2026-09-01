<script setup>
import {
  computed,
  onMounted,
  onUnmounted,
  reactive,
  ref,
  watch,
} from "vue";

import BackToDashboard from "../components/BackToDashboard.vue";
import api from "../api/axios";

/*
|--------------------------------------------------------------------------
| STATE
|--------------------------------------------------------------------------
*/

const employees = ref([]);

const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const searchQuery = ref("");

const showFormModal = ref(false);
const showViewModal = ref(false);

const editingEmployee = ref(null);
const selectedEmployee = ref(null);

/*
|--------------------------------------------------------------------------
| PAGINATION
|--------------------------------------------------------------------------
*/

const currentPage = ref(1);
const totalEmployees = ref(0);
const pageSize = 10;

const hasNextPage = ref(false);
const hasPreviousPage = ref(false);

/*
|--------------------------------------------------------------------------
| FORM
|--------------------------------------------------------------------------
*/

const emptyForm = () => ({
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

const form = reactive(emptyForm());

/*
|--------------------------------------------------------------------------
| HELPERS
|--------------------------------------------------------------------------
*/

const getListData = (response) => {
  if (Array.isArray(response.data)) {
    return response.data;
  }

  return response.data?.results || [];
};

const getErrorMessage = (err, fallback) => {
  if (err.response?.status === 401) {
    return "Your session has expired or you are not authenticated. Please log in again.";
  }

  if (err.response?.status === 403) {
    return "You do not have permission to perform this action.";
  }

  if (err.response?.data) {
    const data = err.response.data;

    if (typeof data === "string") {
      return data;
    }

    if (data.detail) {
      return data.detail;
    }

    if (typeof data === "object") {
      const messages = Object.entries(data).map(
        ([field, messages]) => {
          const message = Array.isArray(messages)
            ? messages.join(", ")
            : messages;

          return `${field}: ${message}`;
        }
      );

      if (messages.length) {
        return messages.join(" | ");
      }
    }
  }

  return fallback;
};

/*
|--------------------------------------------------------------------------
| PAGINATION INFORMATION
|--------------------------------------------------------------------------
*/

const totalPages = computed(() => {
  if (totalEmployees.value === 0) {
    return 1;
  }

  return Math.ceil(totalEmployees.value / pageSize);
});

const showingFrom = computed(() => {
  if (totalEmployees.value === 0) {
    return 0;
  }

  return (currentPage.value - 1) * pageSize + 1;
});

const showingTo = computed(() => {
  if (totalEmployees.value === 0) {
    return 0;
  }

  return Math.min(
    currentPage.value * pageSize,
    totalEmployees.value
  );
});

/*
|--------------------------------------------------------------------------
| FETCH EMPLOYEES
|--------------------------------------------------------------------------
*/

const fetchEmployees = async (page = currentPage.value) => {
  loading.value = true;
  error.value = "";

  try {
    const params = new URLSearchParams({ page: String(page) });

    const query = searchQuery.value.trim();

    if (query) {
      params.set("search", query);
    }

    const response = await api.get(
      `/employees/?${params.toString()}`
    );

    employees.value = getListData(response);

    totalEmployees.value = response.data?.count ?? employees.value.length;

    hasNextPage.value = Boolean(response.data?.next);
    hasPreviousPage.value = Boolean(response.data?.previous);

    currentPage.value = page;
  } catch (err) {
    console.error(
      "Failed to load employees:",
      err
    );

    error.value = getErrorMessage(
      err,
      "Unable to load employees."
    );
  } finally {
    loading.value = false;
  }
};

/*
|--------------------------------------------------------------------------
| PAGINATION ACTIONS
|--------------------------------------------------------------------------
*/

const goToNextPage = () => {
  if (!hasNextPage.value || loading.value) {
    return;
  }

  fetchEmployees(currentPage.value + 1);
};

const goToPreviousPage = () => {
  if (!hasPreviousPage.value || loading.value) {
    return;
  }

  fetchEmployees(currentPage.value - 1);
};

const goToPage = (page) => {
  if (
    page < 1 ||
    page > totalPages.value ||
    page === currentPage.value ||
    loading.value
  ) {
    return;
  }

  fetchEmployees(page);
};

/*
|--------------------------------------------------------------------------
| SEARCH
|--------------------------------------------------------------------------
| Search is performed server-side (via the `search` query param) since
| the employee list is paginated and a client-side filter would only
| ever see the current page's items. Debounced so we don't fire a
| request on every keystroke.
|--------------------------------------------------------------------------
*/

let searchDebounceTimer = null;

watch(searchQuery, () => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }

  searchDebounceTimer = setTimeout(() => {
    fetchEmployees(1);
  }, 300);
});

onUnmounted(() => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }
});

/*
|--------------------------------------------------------------------------
| RESET FORM
|--------------------------------------------------------------------------
*/

const resetForm = () => {
  Object.assign(
    form,
    emptyForm()
  );
};

/*
|--------------------------------------------------------------------------
| ADD EMPLOYEE
|--------------------------------------------------------------------------
*/

const openCreateModal = () => {
  editingEmployee.value = null;
  formError.value = "";

  resetForm();

  showFormModal.value = true;
};

/*
|--------------------------------------------------------------------------
| EDIT EMPLOYEE
|--------------------------------------------------------------------------
*/

const openEditModal = (employee) => {
  editingEmployee.value = employee;
  formError.value = "";

  Object.assign(form, {
    employee_id:
      employee.employee_id || "",

    username:
      employee.username || "",

    email:
      employee.email || "",

    first_name:
      employee.first_name || "",

    last_name:
      employee.last_name || "",

    password: "",

    department:
      employee.department || "",

    job_title:
      employee.job_title || "",

    phone:
      employee.phone || "",

    date_joined:
      employee.date_joined || "",

    employment_status:
      employee.employment_status ||
      "ACTIVE",
  });

  showFormModal.value = true;
};

/*
|--------------------------------------------------------------------------
| VIEW EMPLOYEE
|--------------------------------------------------------------------------
*/

const openViewModal = (employee) => {
  selectedEmployee.value = employee;

  showViewModal.value = true;
};

/*
|--------------------------------------------------------------------------
| EDIT FROM VIEW
|--------------------------------------------------------------------------
*/

const editFromView = () => {
  if (!selectedEmployee.value) {
    return;
  }

  const employee =
    selectedEmployee.value;

  closeViewModal();

  openEditModal(employee);
};

/*
|--------------------------------------------------------------------------
| CLOSE FORM MODAL
|--------------------------------------------------------------------------
*/

const closeFormModal = () => {
  showFormModal.value = false;

  editingEmployee.value = null;

  formError.value = "";

  resetForm();
};

/*
|--------------------------------------------------------------------------
| CLOSE VIEW MODAL
|--------------------------------------------------------------------------
*/

const closeViewModal = () => {
  showViewModal.value = false;

  selectedEmployee.value = null;
};

/*
|--------------------------------------------------------------------------
| SAVE EMPLOYEE
|--------------------------------------------------------------------------
*/

const saveEmployee = async () => {
  saving.value = true;
  formError.value = "";

  try {
    const payload = {
      employee_id:
        form.employee_id.trim(),

      username:
        form.username.trim(),

      email:
        form.email.trim(),

      first_name:
        form.first_name.trim(),

      last_name:
        form.last_name.trim(),

      department:
        form.department.trim(),

      job_title:
        form.job_title.trim(),

      phone:
        form.phone.trim(),

      date_joined:
        form.date_joined,

      employment_status:
        form.employment_status,
    };

    /*
    |----------------------------------------------------------------------
    | Password
    |----------------------------------------------------------------------
    */

    if (form.password) {
      payload.password =
        form.password;
    }

    /*
    |----------------------------------------------------------------------
    | EDIT
    |----------------------------------------------------------------------
    */

    if (editingEmployee.value) {
      await api.put(
        `/employees/${editingEmployee.value.id}/`,
        payload
      );
    }

    /*
    |----------------------------------------------------------------------
    | CREATE
    |----------------------------------------------------------------------
    */

    else {
      if (!form.password) {
        formError.value =
          "Password is required when creating an employee.";

        saving.value = false;

        return;
      }

      await api.post(
        "/employees/",
        payload
      );
    }

    closeFormModal();

    await fetchEmployees(currentPage.value);
  } catch (err) {
    console.error(
      "Failed to save employee:",
      err
    );

    formError.value =
      getErrorMessage(
        err,
        "Unable to save employee. Please try again."
      );
  } finally {
    saving.value = false;
  }
};

/*
|--------------------------------------------------------------------------
| DELETE EMPLOYEE
|--------------------------------------------------------------------------
*/

const deleteEmployee = async (
  employee
) => {
  const confirmed =
    window.confirm(
      `Are you sure you want to delete "${getFullName(employee)}"?`
    );

  if (!confirmed) {
    return;
  }

  try {
    await api.delete(
      `/employees/${employee.id}/`
    );

    if (
      employees.value.length === 1 &&
      currentPage.value > 1
    ) {
      await fetchEmployees(currentPage.value - 1);
    } else {
      await fetchEmployees(currentPage.value);
    }

    if (
      selectedEmployee.value?.id ===
      employee.id
    ) {
      closeViewModal();
    }
  } catch (err) {
    console.error(
      "Failed to delete employee:",
      err
    );

    window.alert(
      getErrorMessage(
        err,
        "Unable to delete employee."
      )
    );
  }
};

/*
|--------------------------------------------------------------------------
| NAME
|--------------------------------------------------------------------------
*/

const getFullName = (
  employee
) => {
  const firstName =
    employee.first_name || "";

  const lastName =
    employee.last_name || "";

  const fullName =
    `${firstName} ${lastName}`.trim();

  return (
    fullName ||
    employee.username ||
    "—"
  );
};

/*
|--------------------------------------------------------------------------
| FORMAT STATUS
|--------------------------------------------------------------------------
*/

const formatStatus = (
  status
) => {
  if (!status) {
    return "Unknown";
  }

  return status
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(
      /\b\w/g,
      (letter) =>
        letter.toUpperCase()
    );
};

/*
|--------------------------------------------------------------------------
| STATUS CLASS
|--------------------------------------------------------------------------
*/

const getStatusClass = (
  status
) => {
  if (!status) {
    return "";
  }

  return status
    .toLowerCase()
    .replaceAll("_", "-");
};

/*
|--------------------------------------------------------------------------
| INITIAL LOAD
|--------------------------------------------------------------------------
*/

onMounted(() => {
  fetchEmployees(1);
});
</script>

<template>
  <div class="employees-page">

    <BackToDashboard />

    <!-- HEADER -->
    <div class="page-header">
      <div>
        <h1>Employees</h1>

        <p>
          Manage employees and their employment information.
        </p>
      </div>

      <button
        class="add-button"
        type="button"
        @click="openCreateModal"
      >
        + Add Employee
      </button>
    </div>

    <!-- LOADING -->
    <div
      v-if="loading"
      class="state-message"
    >
      Loading employees...
    </div>

    <!-- ERROR -->
    <div
      v-else-if="error"
      class="error-message"
    >
      <p>{{ error }}</p>

      <button
        class="retry-button"
        type="button"
        @click="fetchEmployees(currentPage)"
      >
        Retry
      </button>
    </div>

    <!-- TABLE -->
    <div
      v-else
      class="table-card"
    >
      <div class="table-header">

        <div>
          <h2>Employee List</h2>

          <p class="total-text">
            Total Employees:
            {{ totalEmployees }}
          </p>
        </div>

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
              v-for="employee in employees"
              :key="employee.id"
            >

              <td>
                <strong>
                  {{ employee.employee_id }}
                </strong>
              </td>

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
                  :class="
                    getStatusClass(
                      employee.employment_status
                    )
                  "
                >
                  {{
                    formatStatus(
                      employee.employment_status
                    )
                  }}
                </span>

              </td>

              <td>
                {{ employee.phone || "—" }}
              </td>

              <td>

                <div class="actions">

                  <!-- VIEW -->
                  <button
                    class="action-button view"
                    type="button"
                    @click="
                      openViewModal(employee)
                    "
                  >
                    View
                  </button>

                  <!-- EDIT -->
                  <button
                    class="action-button edit"
                    type="button"
                    @click="
                      openEditModal(employee)
                    "
                  >
                    Edit
                  </button>

                  <!-- DELETE -->
                  <button
                    class="action-button delete"
                    type="button"
                    @click="
                      deleteEmployee(employee)
                    "
                  >
                    Delete
                  </button>

                </div>

              </td>

            </tr>

            <tr
              v-if="
                employees.length === 0
              "
            >
              <td
                colspan="9"
                class="empty-message"
              >
                No employees found.
              </td>
            </tr>

          </tbody>

        </table>

      </div>

      <!-- PAGINATION -->
      <div
        v-if="totalEmployees > 0"
        class="pagination-container"
      >
        <div class="pagination-info">
          Showing
          <strong>{{ showingFrom }}</strong>
          –
          <strong>{{ showingTo }}</strong>
          of
          <strong>{{ totalEmployees }}</strong>
          employees
        </div>

        <div class="pagination-controls">

          <button
            type="button"
            class="pagination-button"
            :disabled="!hasPreviousPage || loading"
            @click="goToPreviousPage"
          >
            ← Previous
          </button>

          <button
            v-for="page in totalPages"
            :key="page"
            type="button"
            class="page-number"
            :class="{ active: currentPage === page }"
            :disabled="loading"
            @click="goToPage(page)"
          >
            {{ page }}
          </button>

          <button
            type="button"
            class="pagination-button"
            :disabled="!hasNextPage || loading"
            @click="goToNextPage"
          >
            Next →
          </button>

        </div>
      </div>

    </div>

    <!-- ============================================================= -->
    <!-- ADD / EDIT MODAL -->
    <!-- ============================================================= -->

    <div
      v-if="showFormModal"
      class="modal-overlay"
      @click.self="closeFormModal"
    >

      <div class="modal">

        <div class="modal-header">

          <div>
            <h2>
              {{
                editingEmployee
                  ? "Edit Employee"
                  : "Add Employee"
              }}
            </h2>

            <p>
              {{
                editingEmployee
                  ? "Update employee information."
                  : "Enter the details for the new employee."
              }}
            </p>
          </div>

          <button
            class="close-button"
            type="button"
            @click="closeFormModal"
          >
            ×
          </button>

        </div>

        <form
          @submit.prevent="saveEmployee"
        >

          <div class="form-grid">

            <!-- EMPLOYEE ID -->
            <div class="form-group">

              <label>
                Employee ID
                <span>*</span>
              </label>

              <input
                v-model="form.employee_id"
                type="text"
                placeholder="EMP-001"
                required
              />

            </div>

            <!-- USERNAME -->
            <div class="form-group">

              <label>
                Username
                <span>*</span>
              </label>

              <input
                v-model="form.username"
                type="text"
                placeholder="username"
                required
              />

            </div>

            <!-- EMAIL -->
            <div class="form-group">

              <label>
                Email
                <span>*</span>
              </label>

              <input
                v-model="form.email"
                type="email"
                placeholder="employee@example.com"
                required
              />

            </div>

            <!-- PASSWORD -->
            <div class="form-group">

              <label>
                {{
                  editingEmployee
                    ? "Password (optional)"
                    : "Password"
                }}

                <span
                  v-if="!editingEmployee"
                >
                  *
                </span>
              </label>

              <input
                v-model="form.password"
                type="password"
                :required="
                  !editingEmployee
                "
                :placeholder="
                  editingEmployee
                    ? 'Leave blank to keep current password'
                    : 'Enter password'
                "
              />

            </div>

            <!-- FIRST NAME -->
            <div class="form-group">

              <label>
                First Name
              </label>

              <input
                v-model="form.first_name"
                type="text"
                placeholder="First name"
              />

            </div>

            <!-- LAST NAME -->
            <div class="form-group">

              <label>
                Last Name
              </label>

              <input
                v-model="form.last_name"
                type="text"
                placeholder="Last name"
              />

            </div>

            <!-- DEPARTMENT -->
            <div class="form-group">

              <label>
                Department
                <span>*</span>
              </label>

              <input
                v-model="form.department"
                type="text"
                placeholder="IT"
                required
              />

            </div>

            <!-- JOB TITLE -->
            <div class="form-group">

              <label>
                Job Title
                <span>*</span>
              </label>

              <input
                v-model="form.job_title"
                type="text"
                placeholder="Software Engineer"
                required
              />

            </div>

            <!-- PHONE -->
            <div class="form-group">

              <label>
                Phone
              </label>

              <input
                v-model="form.phone"
                type="text"
                placeholder="+234..."
              />

            </div>

            <!-- DATE JOINED -->
            <div class="form-group">

              <label>
                Date Joined
                <span>*</span>
              </label>

              <input
                v-model="form.date_joined"
                type="date"
                required
              />

            </div>

            <!-- EMPLOYMENT STATUS -->
            <div class="form-group">

              <label>
                Employment Status
                <span>*</span>
              </label>

              <select
                v-model="
                  form.employment_status
                "
                required
              >

                <option value="ACTIVE">
                  Active
                </option>

                <option value="ON_LEAVE">
                  On Leave
                </option>

                <option value="SUSPENDED">
                  Suspended
                </option>

                <option value="TERMINATED">
                  Terminated
                </option>

              </select>

            </div>

          </div>

          <!-- ERROR -->
          <div
            v-if="formError"
            class="form-error"
          >
            {{ formError }}
          </div>

          <!-- ACTIONS -->
          <div class="modal-actions">

            <button
              type="button"
              class="cancel-button"
              @click="closeFormModal"
            >
              Cancel
            </button>

            <button
              type="submit"
              class="save-button"
              :disabled="saving"
            >
              {{
                saving
                  ? "Saving..."
                  : editingEmployee
                    ? "Update Employee"
                    : "Add Employee"
              }}
            </button>

          </div>

        </form>

      </div>

    </div>

    <!-- ============================================================= -->
    <!-- VIEW EMPLOYEE MODAL -->
    <!-- ============================================================= -->

    <div
      v-if="showViewModal"
      class="modal-overlay"
      @click.self="closeViewModal"
    >

      <div class="modal view-modal">

        <div class="modal-header">

          <div>
            <h2>
              Employee Details
            </h2>

            <p>
              View complete employee information.
            </p>
          </div>

          <button
            class="close-button"
            type="button"
            @click="closeViewModal"
          >
            ×
          </button>

        </div>

        <div
          v-if="selectedEmployee"
          class="details-grid"
        >

          <!-- EMPLOYEE ID -->
          <div class="detail-item">

            <span>
              Employee ID
            </span>

            <strong>
              {{
                selectedEmployee.employee_id ||
                "—"
              }}
            </strong>

          </div>

          <!-- NAME -->
          <div class="detail-item">

            <span>
              Full Name
            </span>

            <strong>
              {{
                getFullName(
                  selectedEmployee
                )
              }}
            </strong>

          </div>

          <!-- USERNAME -->
          <div class="detail-item">

            <span>
              Username
            </span>

            <strong>
              {{
                selectedEmployee.username ||
                "—"
              }}
            </strong>

          </div>

          <!-- EMAIL -->
          <div class="detail-item">

            <span>
              Email
            </span>

            <strong>
              {{
                selectedEmployee.email ||
                "—"
              }}
            </strong>

          </div>

          <!-- DEPARTMENT -->
          <div class="detail-item">

            <span>
              Department
            </span>

            <strong>
              {{
                selectedEmployee.department ||
                "—"
              }}
            </strong>

          </div>

          <!-- JOB TITLE -->
          <div class="detail-item">

            <span>
              Job Title
            </span>

            <strong>
              {{
                selectedEmployee.job_title ||
                "—"
              }}
            </strong>

          </div>

          <!-- PHONE -->
          <div class="detail-item">

            <span>
              Phone
            </span>

            <strong>
              {{
                selectedEmployee.phone ||
                "—"
              }}
            </strong>

          </div>

          <!-- DATE JOINED -->
          <div class="detail-item">

            <span>
              Date Joined
            </span>

            <strong>
              {{
                selectedEmployee.date_joined ||
                "—"
              }}
            </strong>

          </div>

          <!-- STATUS -->
          <div class="detail-item">

            <span>
              Employment Status
            </span>

            <span
              class="status"
              :class="
                getStatusClass(
                  selectedEmployee.employment_status
                )
              "
            >
              {{
                formatStatus(
                  selectedEmployee.employment_status
                )
              }}
            </span>

          </div>

          <!-- CREATED -->
          <div
            v-if="selectedEmployee.created_at"
            class="detail-item"
          >

            <span>
              Created At
            </span>

            <strong>
              {{
                new Date(
                  selectedEmployee.created_at
                ).toLocaleString()
              }}
            </strong>

          </div>

        </div>

        <!-- VIEW ACTIONS -->
        <div class="modal-actions">

          <button
            type="button"
            class="cancel-button"
            @click="closeViewModal"
          >
            Close
          </button>

          <button
            type="button"
            class="edit-large-button"
            @click="editFromView"
          >
            Edit Employee
          </button>

        </div>

      </div>

    </div>

  </div>
</template>

<style scoped>
.employees-page {
  width: 100%;
  min-height: 100%;
  padding: 24px;
  box-sizing: border-box;
}

/* ============================================================= */
/* HEADER */
/* ============================================================= */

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
  color: #64748b;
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

/* ============================================================= */
/* TABLE */
/* ============================================================= */

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 18px;
}

.table-header h2 {
  margin: 0;
  color: #0f172a;
}

.total-text {
  margin: 5px 0 0;
  color: #64748b;
  font-size: 14px;
}

.search-input {
  width: 280px;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  outline: none;
  box-sizing: border-box;
}

.search-input:focus {
  border-color: #2563eb;
}

.table-wrapper {
  width: 100%;
  overflow-x: auto;
}

table {
  width: 100%;
  min-width: 1150px;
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
  background: #f8fafc;
  color: #64748b;
  font-size: 13px;
}

td {
  color: #334155;
  font-size: 14px;
}

/* ============================================================= */
/* STATUS */
/* ============================================================= */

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

/* ============================================================= */
/* ACTIONS */
/* ============================================================= */

.actions {
  display: flex;
  gap: 6px;
}

.action-button {
  border: none;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
}

.view {
  background: #e0f2fe;
  color: #0369a1;
}

.view:hover {
  background: #bae6fd;
}

.edit {
  background: #e0e7ff;
  color: #3730a3;
}

.edit:hover {
  background: #c7d2fe;
}

.delete {
  background: #fee2e2;
  color: #991b1b;
}

.delete:hover {
  background: #fecaca;
}

/* ============================================================= */
/* STATES */
/* ============================================================= */

.state-message,
.empty-message {
  padding: 40px;
  text-align: center;
  color: #64748b;
}

.error-message {
  padding: 18px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
  text-align: center;
}

.error-message p {
  margin: 0;
}

.retry-button {
  display: block;
  margin: 12px auto 0;
  border: none;
  border-radius: 7px;
  padding: 9px 16px;
  background: #2563eb;
  color: white;
  cursor: pointer;
  font-weight: 600;
}

.form-error {
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
  margin-top: 18px;
}

/* ============================================================= */
/* PAGINATION */
/* ============================================================= */

.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid #e5e7eb;
}

.pagination-info {
  color: #64748b;
  font-size: 14px;
}

.pagination-info strong {
  color: #0f172a;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}

.pagination-button,
.page-number {
  border: 1px solid #cbd5e1;
  background: white;
  color: #334155;
  min-height: 36px;
  border-radius: 7px;
  padding: 7px 12px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
}

.pagination-button:hover:not(:disabled),
.page-number:hover:not(:disabled) {
  background: #f1f5f9;
}

.page-number.active {
  background: #2563eb;
  border-color: #2563eb;
  color: white;
}

.pagination-button:disabled,
.page-number:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ============================================================= */
/* MODAL */
/* ============================================================= */

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.55);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal {
  width: 100%;
  max-width: 850px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 14px;
  padding: 24px;
  box-sizing: border-box;
}

.view-modal {
  max-width: 750px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.modal-header h2 {
  margin: 0 0 5px;
  color: #0f172a;
}

.modal-header p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  cursor: pointer;
  color: #64748b;
  line-height: 1;
}

.close-button:hover {
  color: #0f172a;
}

/* ============================================================= */
/* FORM */
/* ============================================================= */

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group label {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
}

.form-group label span {
  color: #dc2626;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  font: inherit;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #2563eb;
}

/* ============================================================= */
/* DETAILS */
/* ============================================================= */

.details-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 14px;
  background: #f8fafc;
  border-radius: 9px;
  border: 1px solid #e5e7eb;
}

.detail-item > span:first-child {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
}

.detail-item strong {
  color: #0f172a;
  word-break: break-word;
}

/* ============================================================= */
/* MODAL ACTIONS */
/* ============================================================= */

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}

.cancel-button {
  border: 1px solid #cbd5e1;
  background: white;
  color: #334155;
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.cancel-button:hover {
  background: #f8fafc;
}

.save-button,
.edit-large-button {
  border: none;
  background: #2563eb;
  color: white;
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.save-button:hover,
.edit-large-button:hover {
  background: #1d4ed8;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ============================================================= */
/* RESPONSIVE */
/* ============================================================= */

@media (max-width: 800px) {
  .employees-page {
    padding: 16px;
  }

  .page-header,
  .table-header,
  .pagination-container {
    flex-direction: column;
    align-items: stretch;
  }

  .search-input {
    width: 100%;
  }

  .pagination-controls {
    justify-content: center;
    flex-wrap: wrap;
  }

  .form-grid,
  .details-grid {
    grid-template-columns: 1fr;
  }

  .modal {
    padding: 18px;
  }
}
</style>