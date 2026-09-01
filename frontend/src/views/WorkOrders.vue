<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import BackToDashboard from "../components/BackToDashboard.vue";
import api from "../api/axios";
import { useAuthStore } from "../stores/auth";

const authStore = useAuthStore();

const role = computed(() => authStore.user?.role || "");

const isAdmin = computed(() => role.value === "ADMIN");
const isManager = computed(() => role.value === "MANAGER");
const isSupervisor = computed(() => role.value === "SUPERVISOR");
const isTechnician = computed(() => role.value === "TECHNICIAN");

const currentEmployeeId = computed(() =>
  authStore.user?.employee_id ||
  authStore.user?.employee_profile?.id ||
  authStore.user?.employee_profile?.employee_id ||
  null
);

const canCreate = computed(() =>
  isAdmin.value || isManager.value || isSupervisor.value
);

const canDelete = computed(() =>
  isAdmin.value || isManager.value || isSupervisor.value
);

const canEditAssignment = computed(() =>
  isAdmin.value || isManager.value || isSupervisor.value
);

const canEditEquipment = computed(() =>
  isAdmin.value || isManager.value
);

const roleLabel = computed(() => {
  const labels = {
    ADMIN: "Administrator",
    MANAGER: "Manager",
    SUPERVISOR: "Supervisor",
    TECHNICIAN: "Technician",
  };

  return labels[role.value] || "User";
});

const roleDescription = computed(() => {
  const descriptions = {
    ADMIN: "Full work-order management access.",
    MANAGER: "Manage work orders, priorities and assignments.",
    SUPERVISOR: "Manage assignments and operational progress.",
    TECHNICIAN: "View assigned work orders and update progress.",
  };

  return descriptions[role.value] || "Limited work-order access.";
});

const roleInitial = computed(() =>
  roleLabel.value.charAt(0)
);

const workOrders = ref([]);
const loading = ref(false);
const saving = ref(false);
const error = ref("");
const formError = ref("");
const searchQuery = ref("");
const showModal = ref(false);
const editingWorkOrder = ref(null);
const isReadOnly = ref(false);

/*
|--------------------------------------------------------------------------
| PAGINATION
|--------------------------------------------------------------------------
*/

const currentPage = ref(1);
const totalWorkOrders = ref(0);
const pageSize = 10;

const hasNextPage = ref(false);
const hasPreviousPage = ref(false);

const totalPages = computed(() => {
  if (totalWorkOrders.value === 0) {
    return 1;
  }

  return Math.ceil(totalWorkOrders.value / pageSize);
});

const showingFrom = computed(() => {
  if (totalWorkOrders.value === 0) {
    return 0;
  }

  return (currentPage.value - 1) * pageSize + 1;
});

const showingTo = computed(() => {
  if (totalWorkOrders.value === 0) {
    return 0;
  }

  return Math.min(
    currentPage.value * pageSize,
    totalWorkOrders.value
  );
});

const form = reactive({
  work_order_number: "",
  title: "",
  description: "",
  priority: "MEDIUM",
  status: "OPEN",
  scheduled_date: "",
  started_at: "",
  completed_at: "",
  notes: "",
  equipment: null,
  assigned_to: null,
});

function getErrorMessage(
  err,
  fallback = "Something went wrong."
) {
  const data = err.response?.data;

  if (!data) {
    return err.message || fallback;
  }

  if (data.detail) {
    return data.detail;
  }

  if (typeof data === "string") {
    return data;
  }

  const messages = Object.entries(data).map(
    ([field, value]) => {
      const message = Array.isArray(value)
        ? value.join(" ")
        : typeof value === "object" && value !== null
          ? JSON.stringify(value)
          : String(value);

      return `${field}: ${message}`;
    }
  );

  return messages.join(" ") || fallback;
}

/*
|--------------------------------------------------------------------------
| FETCH WORK ORDERS
|--------------------------------------------------------------------------
*/

async function fetchWorkOrders(page = currentPage.value) {
  loading.value = true;
  error.value = "";

  try {
    const params = new URLSearchParams({ page: String(page) });

    const query = searchQuery.value.trim();

    if (query) {
      params.set("search", query);
    }

    const response = await api.get(
      `/work-orders/?${params.toString()}`
    );

    if (Array.isArray(response.data)) {
      workOrders.value = response.data;
      totalWorkOrders.value = workOrders.value.length;
      hasNextPage.value = false;
      hasPreviousPage.value = false;
    } else {
      workOrders.value = response.data?.results || [];
      totalWorkOrders.value =
        response.data?.count ?? workOrders.value.length;
      hasNextPage.value = Boolean(response.data?.next);
      hasPreviousPage.value = Boolean(response.data?.previous);
    }

    currentPage.value = page;
  } catch (err) {
    console.error(
      "Failed to load work orders:",
      err
    );

    error.value = getErrorMessage(
      err,
      "Unable to load work orders."
    );
  } finally {
    loading.value = false;
  }
}

/*
|--------------------------------------------------------------------------
| PAGINATION ACTIONS
|--------------------------------------------------------------------------
*/

function goToNextPage() {
  if (!hasNextPage.value || loading.value) {
    return;
  }

  fetchWorkOrders(currentPage.value + 1);
}

function goToPreviousPage() {
  if (!hasPreviousPage.value || loading.value) {
    return;
  }

  fetchWorkOrders(currentPage.value - 1);
}

function goToPage(page) {
  if (
    page < 1 ||
    page > totalPages.value ||
    page === currentPage.value ||
    loading.value
  ) {
    return;
  }

  fetchWorkOrders(page);
}

/*
|--------------------------------------------------------------------------
| SEARCH
|--------------------------------------------------------------------------
| Search is performed server-side (via the `search` query param) since
| the work order list is paginated and a client-side filter would only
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
    fetchWorkOrders(1);
  }, 300);
});

onUnmounted(() => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }
});

function resetForm() {
  Object.assign(form, {
    work_order_number: "",
    title: "",
    description: "",
    priority: "MEDIUM",
    status: "OPEN",
    scheduled_date: "",
    started_at: "",
    completed_at: "",
    notes: "",
    equipment: null,
    assigned_to: null,
  });
}

function openCreateModal() {
  if (!canCreate.value) return;

  editingWorkOrder.value = null;
  isReadOnly.value = false;
  resetForm();
  formError.value = "";
  showModal.value = true;
}

function canEdit(item) {
  if (
    isAdmin.value ||
    isManager.value ||
    isSupervisor.value
  ) {
    return true;
  }

  if (isTechnician.value) {
    return (
      currentEmployeeId.value &&
      Number(item.assigned_to) ===
        Number(currentEmployeeId.value)
    );
  }

  return false;
}

function populateForm(item) {
  Object.assign(form, {
    work_order_number:
      item.work_order_number || "",
    title: item.title || "",
    description: item.description || "",
    priority: item.priority || "MEDIUM",
    status: item.status || "OPEN",
    scheduled_date:
      toDateTimeLocal(item.scheduled_date),
    started_at:
      toDateTimeLocal(item.started_at),
    completed_at:
      toDateTimeLocal(item.completed_at),
    notes: item.notes || "",
    equipment: item.equipment || null,
    assigned_to: item.assigned_to || null,
  });
}

// Read-only view, available to anyone who can see the row —
// this is what backs the "View only" state for users without
// edit rights, instead of leaving them with no way to view at all.
function openViewModal(item) {
  editingWorkOrder.value = item;
  isReadOnly.value = true;
  formError.value = "";
  populateForm(item);
  showModal.value = true;
}

function openEditModal(item) {
  if (!canEdit(item)) return;

  editingWorkOrder.value = item;
  isReadOnly.value = false;
  formError.value = "";
  populateForm(item);
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
  editingWorkOrder.value = null;
  isReadOnly.value = false;
  formError.value = "";
  resetForm();
}

async function saveWorkOrder() {
  if (isReadOnly.value) return;

  saving.value = true;
  formError.value = "";

  try {
    let payload;

    if (!editingWorkOrder.value) {
      payload = {
        work_order_number:
          form.work_order_number.trim(),
        title: form.title.trim(),
        description:
          form.description.trim(),
        priority: form.priority,
        status: form.status,
        scheduled_date:
          toISOString(form.scheduled_date),
        started_at:
          toISOString(form.started_at),
        completed_at:
          toISOString(form.completed_at),
        notes: form.notes.trim(),
        equipment:
          form.equipment || null,
        assigned_to:
          form.assigned_to || null,
      };

      await api.post(
        "/work-orders/",
        payload
      );
    } else {
      if (!canEdit(editingWorkOrder.value)) {
        throw new Error(
          "You are not allowed to update this work order."
        );
      }

      if (isTechnician.value) {
        payload = {
          status: form.status,
          started_at:
            toISOString(form.started_at),
          completed_at:
            toISOString(form.completed_at),
          notes: form.notes.trim(),
        };
      } else {
        payload = {
          title: form.title.trim(),
          description:
            form.description.trim(),
          priority: form.priority,
          status: form.status,
          scheduled_date:
            toISOString(form.scheduled_date),
          started_at:
            toISOString(form.started_at),
          completed_at:
            toISOString(form.completed_at),
          notes: form.notes.trim(),
        };

        if (canEditAssignment.value) {
          payload.assigned_to =
            form.assigned_to || null;
        }

        if (canEditEquipment.value) {
          payload.equipment =
            form.equipment || null;
        }
      }

      await api.patch(
        `/work-orders/${editingWorkOrder.value.id}/`,
        payload
      );
    }

    closeModal();

    await fetchWorkOrders(currentPage.value);
  } catch (err) {
    console.error(
      "Failed to save work order:",
      err
    );

    formError.value = getErrorMessage(
      err,
      "Unable to save work order."
    );
  } finally {
    saving.value = false;
  }
}

async function deleteWorkOrder(item) {
  if (!canDelete.value) return;

  const confirmed = window.confirm(
    `Are you sure you want to delete "${item.work_order_number}"?`
  );

  if (!confirmed) return;

  try {
    await api.delete(
      `/work-orders/${item.id}/`
    );

    if (
      workOrders.value.length === 1 &&
      currentPage.value > 1
    ) {
      await fetchWorkOrders(currentPage.value - 1);
    } else {
      await fetchWorkOrders(currentPage.value);
    }
  } catch (err) {
    console.error(
      "Failed to delete work order:",
      err
    );

    window.alert(
      getErrorMessage(
        err,
        "Unable to delete work order."
      )
    );
  }
}

/*
 * NOTE: this only counts work orders in the currently loaded
 * page (see labels in the summary cards). Getting an accurate
 * count across every work order would require a dedicated
 * aggregate endpoint from the backend.
 */
function countStatus(status) {
  return workOrders.value.filter(
    (item) => item.status === status
  ).length;
}

function formatText(value) {
  if (!value) return "—";

  return String(value)
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(
      /\b\w/g,
      (letter) => letter.toUpperCase()
    );
}

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString();
}

function toDateTimeLocal(value) {
  if (!value) return "";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "";
  }

  const year = date.getFullYear();

  const month = String(
    date.getMonth() + 1
  ).padStart(2, "0");

  const day = String(
    date.getDate()
  ).padStart(2, "0");

  const hours = String(
    date.getHours()
  ).padStart(2, "0");

  const minutes = String(
    date.getMinutes()
  ).padStart(2, "0");

  return `${year}-${month}-${day}T${hours}:${minutes}`;
}

function toISOString(value) {
  if (!value) return null;

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return null;
  }

  return date.toISOString();
}

function priorityClass(priority) {
  return String(priority || "")
    .toLowerCase()
    .replaceAll("_", "-");
}

function statusClass(status) {
  return String(status || "")
    .toLowerCase()
    .replaceAll("_", "-");
}

function truncate(value, length) {
  if (!value) return "No description";

  return value.length > length
    ? `${value.substring(0, length)}...`
    : value;
}

onMounted(() => fetchWorkOrders(1));
</script>

<template>
  <div class="work-orders-page">
    <BackToDashboard />

    <div class="page-header">
      <div>
        <div class="eyebrow">
          Operations Management
        </div>

        <h1>Work Orders</h1>

        <p>
          Manage maintenance tasks, assignments
          and work progress.
        </p>
      </div>

      <button
        v-if="canCreate"
        class="add-button"
        type="button"
        @click="openCreateModal"
      >
        + Add Work Order
      </button>
    </div>

    <div class="role-banner">
      <div class="role-icon">
        {{ roleInitial }}
      </div>

      <div>
        <strong>{{ roleLabel }}</strong>
        <span>{{ roleDescription }}</span>
      </div>
    </div>

    <div
      v-if="loading"
      class="state-message"
    >
      <div class="spinner"></div>
      Loading work orders...
    </div>

    <div
      v-else-if="error"
      class="error-message"
    >
      <strong>
        Unable to load work orders
      </strong>

      <span>{{ error }}</span>

      <button
        type="button"
        class="retry-button"
        @click="fetchWorkOrders(currentPage)"
      >
        Retry
      </button>
    </div>

    <div v-else>
      <div class="summary-grid">
        <div class="summary-card">
          <div class="summary-icon total">
            WO
          </div>

          <div>
            <span>Total Work Orders</span>
            <strong>
              {{ totalWorkOrders }}
            </strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon open">
            O
          </div>

          <div>
            <span>Open (this page)</span>
            <strong>
              {{ countStatus("OPEN") }}
            </strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon progress">
            IP
          </div>

          <div>
            <span>In Progress (this page)</span>
            <strong>
              {{ countStatus("IN_PROGRESS") }}
            </strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon completed">
            ✓
          </div>

          <div>
            <span>Completed (this page)</span>
            <strong>
              {{ countStatus("COMPLETED") }}
            </strong>
          </div>
        </div>
      </div>

      <div class="table-card">
        <div class="table-header">
          <div>
            <h2>Work Order List</h2>

            <p>
              {{ totalWorkOrders }}
              work order{{
                totalWorkOrders === 1
                  ? ""
                  : "s"
              }}
              total
            </p>
          </div>

          <input
            v-model="searchQuery"
            type="text"
            class="search-input"
            placeholder="Search work orders..."
          />
        </div>

        <div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Work Order</th>
                <th>Title</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Equipment</th>
                <th>Assigned To</th>
                <th>Scheduled Date</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="item in workOrders"
                :key="item.id"
              >
                <td>
                  <strong
                    class="work-order-number"
                  >
                    {{
                      item.work_order_number ||
                      "—"
                    }}
                  </strong>
                </td>

                <td>
                  <div class="title-cell">
                    <strong>
                      {{ item.title || "—" }}
                    </strong>

                    <span>
                      {{
                        truncate(
                          item.description,
                          60
                        )
                      }}
                    </span>
                  </div>
                </td>

                <td>
                  <span
                    class="badge"
                    :class="
                      priorityClass(
                        item.priority
                      )
                    "
                  >
                    {{
                      formatText(
                        item.priority
                      )
                    }}
                  </span>
                </td>

                <td>
                  <span
                    class="badge"
                    :class="
                      statusClass(
                        item.status
                      )
                    "
                  >
                    {{
                      formatText(
                        item.status
                      )
                    }}
                  </span>
                </td>

                <td>
                  <span
                    v-if="item.equipment"
                  >
                    Equipment #{{
                      item.equipment
                    }}
                  </span>

                  <span
                    v-else
                    class="muted"
                  >
                    Unassigned
                  </span>
                </td>

                <td>
                  <span
                    v-if="item.assigned_to"
                  >
                    Employee #{{
                      item.assigned_to
                    }}

                    <span
                      v-if="
                        currentEmployeeId &&
                        Number(
                          item.assigned_to
                        ) ===
                          Number(
                            currentEmployeeId
                          )
                      "
                      class="you-badge"
                    >
                      You
                    </span>
                  </span>

                  <span
                    v-else
                    class="muted"
                  >
                    Unassigned
                  </span>
                </td>

                <td>
                  {{
                    formatDate(
                      item.scheduled_date
                    )
                  }}
                </td>

                <td>
                  <div class="actions">
                    <button
                      type="button"
                      class="action-button view"
                      @click="
                        openViewModal(item)
                      "
                    >
                      View
                    </button>

                    <button
                      v-if="canEdit(item)"
                      type="button"
                      class="action-button edit"
                      @click="
                        openEditModal(item)
                      "
                    >
                      Edit
                    </button>

                    <button
                      v-if="canDelete"
                      type="button"
                      class="action-button delete"
                      @click="
                        deleteWorkOrder(item)
                      "
                    >
                      Delete
                    </button>
                  </div>
                </td>
              </tr>

              <tr
                v-if="
                  workOrders.length === 0
                "
              >
                <td
                  colspan="8"
                  class="empty-message"
                >
                  No work orders found.
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div
          v-if="totalWorkOrders > 0"
          class="pagination-container"
        >
          <div class="pagination-info">
            Showing
            <strong>{{ showingFrom }}</strong>
            –
            <strong>{{ showingTo }}</strong>
            of
            <strong>{{ totalWorkOrders }}</strong>
            work orders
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
    </div>

    <div
      v-if="showModal"
      class="modal-overlay"
      @click.self="closeModal"
    >
      <div class="modal">
        <div class="modal-header">
          <div>
            <div class="modal-eyebrow">
              {{
                isReadOnly
                  ? "VIEW"
                  : editingWorkOrder
                    ? "UPDATE"
                    : "CREATE"
              }}
            </div>

            <h2>
              {{
                editingWorkOrder
                  ? "Work Order Details"
                  : "Add Work Order"
              }}
            </h2>
          </div>

          <button
            type="button"
            class="close-button"
            @click="closeModal"
          >
            ×
          </button>
        </div>

        <div
          v-if="
            !isReadOnly &&
            isTechnician &&
            editingWorkOrder
          "
          class="permission-notice"
        >
          <strong>
            Technician mode
          </strong>

          <span>
            You can update status, timestamps
            and notes for assigned work orders.
          </span>
        </div>

        <form
          @submit.prevent="saveWorkOrder"
        >
          <div class="form-grid">
            <div class="form-group">
              <label>
                Work Order Number
              </label>

              <input
                v-model="
                  form.work_order_number
                "
                type="text"
                required
                :disabled="
                  isReadOnly ||
                  !!editingWorkOrder
                "
              />
            </div>

            <div class="form-group">
              <label>Title</label>

              <input
                v-model="form.title"
                type="text"
                required
                :disabled="
                  isReadOnly ||
                  (isTechnician &&
                    !!editingWorkOrder)
                "
              />
            </div>

            <div class="form-group">
              <label>Priority</label>

              <select
                v-model="form.priority"
                required
                :disabled="
                  isReadOnly ||
                  (isTechnician &&
                    !!editingWorkOrder)
                "
              >
                <option value="LOW">
                  Low
                </option>

                <option value="MEDIUM">
                  Medium
                </option>

                <option value="HIGH">
                  High
                </option>

                <option value="CRITICAL">
                  Critical
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>Status</label>

              <select
                v-model="form.status"
                required
                :disabled="isReadOnly"
              >
                <option value="OPEN">
                  Open
                </option>

                <option value="ASSIGNED">
                  Assigned
                </option>

                <option value="IN_PROGRESS">
                  In Progress
                </option>

                <option value="ON_HOLD">
                  On Hold
                </option>

                <option value="COMPLETED">
                  Completed
                </option>

                <option value="CANCELLED">
                  Cancelled
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>
                Equipment ID
              </label>

              <input
                v-model.number="
                  form.equipment
                "
                type="number"
                min="1"
                :disabled="
                  isReadOnly ||
                  !canEditEquipment
                "
              />
            </div>

            <div class="form-group">
              <label>
                Assigned Employee ID
              </label>

              <input
                v-model.number="
                  form.assigned_to
                "
                type="number"
                min="1"
                :disabled="
                  isReadOnly ||
                  !canEditAssignment
                "
              />
            </div>

            <div class="form-group">
              <label>
                Scheduled Date
              </label>

              <input
                v-model="
                  form.scheduled_date
                "
                type="datetime-local"
                :disabled="
                  isReadOnly ||
                  (isTechnician &&
                    !!editingWorkOrder)
                "
              />
            </div>

            <div class="form-group">
              <label>Started At</label>

              <input
                v-model="form.started_at"
                type="datetime-local"
                :disabled="isReadOnly"
              />
            </div>

            <div class="form-group">
              <label>
                Completed At
              </label>

              <input
                v-model="
                  form.completed_at
                "
                type="datetime-local"
                :disabled="isReadOnly"
              />
            </div>
          </div>

          <div class="form-group">
            <label>Description</label>

            <textarea
              v-model="form.description"
              rows="4"
              :disabled="
                isReadOnly ||
                (isTechnician &&
                  !!editingWorkOrder)
              "
            ></textarea>
          </div>

          <div class="form-group">
            <label>Notes</label>

            <textarea
              v-model="form.notes"
              rows="4"
              placeholder="Enter work progress, observations or maintenance notes..."
              :disabled="isReadOnly"
            ></textarea>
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
              {{ isReadOnly ? "Close" : "Cancel" }}
            </button>

            <button
              v-if="!isReadOnly"
              type="submit"
              class="save-button"
              :disabled="saving"
            >
              {{
                saving
                  ? "Saving..."
                  : editingWorkOrder
                    ? "Update Work Order"
                    : "Create Work Order"
              }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.work-orders-page {
  padding: 28px;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 20px;
  margin-bottom: 20px;
}

.eyebrow,
.modal-eyebrow {
  color: #2563eb;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  margin-bottom: 6px;
}

.page-header h1 {
  margin: 0;
  font-size: 30px;
  color: #111827;
}

.page-header p {
  margin: 7px 0 0;
  color: #6b7280;
}

.add-button {
  border: none;
  background: #2563eb;
  color: white;
  padding: 12px 18px;
  border-radius: 9px;
  cursor: pointer;
  font-weight: 700;
}

.add-button:hover {
  background: #1d4ed8;
}

.role-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #eff6ff;
  border: 1px solid #dbeafe;
  border-radius: 10px;
  padding: 12px 15px;
  margin-bottom: 22px;
}

.role-icon {
  width: 38px;
  height: 38px;
  border-radius: 9px;
  background: #2563eb;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
}

.role-banner strong,
.role-banner span {
  display: block;
}

.role-banner strong {
  color: #1e3a8a;
  font-size: 14px;
}

.role-banner span {
  color: #4b5563;
  font-size: 12px;
  margin-top: 2px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.summary-card {
  background: white;
  padding: 18px;
  border-radius: 12px;
  box-shadow:
    0 2px 10px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  gap: 13px;
}

.summary-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
}

.summary-icon.total {
  background: #eef2ff;
  color: #4338ca;
}

.summary-icon.open {
  background: #dbeafe;
  color: #1d4ed8;
}

.summary-icon.progress {
  background: #fef3c7;
  color: #92400e;
}

.summary-icon.completed {
  background: #dcfce7;
  color: #166534;
}

.summary-card span {
  display: block;
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 5px;
}

.summary-card strong {
  font-size: 25px;
  color: #111827;
}

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow:
    0 2px 10px rgba(0, 0, 0, 0.06);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 18px;
}

.table-header h2 {
  margin: 0;
  font-size: 18px;
}

.table-header p {
  margin: 4px 0 0;
  color: #9ca3af;
  font-size: 12px;
}

.search-input {
  width: 280px;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  outline: none;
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
  font-size: 12px;
  color: #6b7280;
  background: #f9fafb;
}

td {
  font-size: 13px;
  color: #374151;
}

tbody tr:hover {
  background: #fafafa;
}

.work-order-number {
  color: #1d4ed8;
}

.title-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
  max-width: 240px;
  white-space: normal;
}

.title-cell span {
  color: #9ca3af;
  font-size: 11px;
}

.muted {
  color: #9ca3af;
}

.you-badge {
  display: inline-block;
  margin-left: 5px;
  padding: 2px 5px;
  border-radius: 5px;
  background: #dbeafe;
  color: #1d4ed8;
  font-size: 10px;
  font-weight: 700;
}

.badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}

.low {
  background: #dcfce7;
  color: #166534;
}

.medium {
  background: #fef3c7;
  color: #92400e;
}

.high {
  background: #fed7aa;
  color: #9a3412;
}

.critical {
  background: #fee2e2;
  color: #991b1b;
}

.open {
  background: #dbeafe;
  color: #1e40af;
}

.assigned {
  background: #ede9fe;
  color: #5b21b6;
}

.in-progress {
  background: #fef3c7;
  color: #92400e;
}

.on-hold {
  background: #f3f4f6;
  color: #4b5563;
}

.completed {
  background: #dcfce7;
  color: #166534;
}

.cancelled {
  background: #e5e7eb;
  color: #374151;
}

.actions {
  display: flex;
  gap: 5px;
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
  background: #dbeafe;
  color: #1d4ed8;
}

.edit {
  background: #e0e7ff;
  color: #3730a3;
}

.delete {
  background: #fee2e2;
  color: #991b1b;
}

.no-action {
  color: #9ca3af;
  font-size: 11px;
}

.state-message {
  background: white;
  border-radius: 12px;
  padding: 60px;
  text-align: center;
  color: #6b7280;
}

.spinner {
  width: 28px;
  height: 28px;
  border: 3px solid #dbeafe;
  border-top-color: #2563eb;
  border-radius: 50%;
  margin: 0 auto 12px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-message {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px;
  border-radius: 9px;
  background: #fee2e2;
  color: #991b1b;
}

.retry-button {
  border: none;
  background: white;
  color: #991b1b;
  padding: 7px 11px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 700;
}

.empty-message {
  text-align: center;
  padding: 50px !important;
  color: #6b7280;
}

/* Pagination */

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
  color: #6b7280;
  font-size: 13px;
}

.pagination-info strong {
  color: #111827;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 6px;
}

.pagination-button,
.page-number {
  border: 1px solid #d1d5db;
  background: white;
  color: #374151;
  min-height: 36px;
  border-radius: 7px;
  padding: 7px 12px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
}

.pagination-button:hover:not(:disabled),
.page-number:hover:not(:disabled) {
  background: #f9fafb;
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

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(17, 24, 39, 0.55);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal {
  width: 100%;
  max-width: 900px;
  max-height: 92vh;
  overflow-y: auto;
  background: white;
  border-radius: 14px;
  padding: 25px;
  box-sizing: border-box;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.modal-header h2 {
  margin: 0;
  color: #111827;
}

.close-button {
  border: none;
  background: transparent;
  color: #6b7280;
  font-size: 29px;
  cursor: pointer;
}

.permission-notice {
  display: flex;
  flex-direction: column;
  gap: 3px;
  background: #eff6ff;
  border: 1px solid #dbeafe;
  color: #1e40af;
  padding: 12px 14px;
  border-radius: 8px;
  margin-bottom: 18px;
  font-size: 12px;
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
  font-size: 13px;
  font-weight: 700;
  color: #374151;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  font: inherit;
  box-sizing: border-box;
  outline: none;
}

.form-group input:disabled,
.form-group select:disabled,
.form-group textarea:disabled {
  background: #f3f4f6;
  color: #6b7280;
}

.form-group textarea {
  resize: vertical;
}

.form-error {
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
  margin-top: 4px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid #e5e7eb;
}

.cancel-button,
.save-button {
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.cancel-button {
  border: 1px solid #d1d5db;
  background: white;
}

.save-button {
  border: none;
  background: #2563eb;
  color: white;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (max-width: 1000px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 750px) {
  .work-orders-page {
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
    box-sizing: border-box;
  }

  .pagination-controls {
    justify-content: center;
    flex-wrap: wrap;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 500px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }

  .modal {
    padding: 18px;
  }
}
</style>