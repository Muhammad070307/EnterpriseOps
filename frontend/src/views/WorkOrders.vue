```vue
<template>
  <div class="work-orders-page">

    <!-- Header -->
    <div class="page-header">
      <div>
        <h1>Work Orders</h1>
        <p>Manage maintenance tasks and work orders.</p>
      </div>

      <button class="add-button" @click="openCreateModal">
        + Add Work Order
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="state-message">
      Loading work orders...
    </div>

    <!-- Error -->
    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Main Content -->
    <div v-else>

      <!-- Summary -->
      <div class="summary-grid">

        <div class="summary-card">
          <span>Total Work Orders</span>
          <strong>{{ workOrders.length }}</strong>
        </div>

        <div class="summary-card">
          <span>Open</span>
          <strong>{{ countStatus("OPEN") }}</strong>
        </div>

        <div class="summary-card">
          <span>Assigned</span>
          <strong>{{ countStatus("ASSIGNED") }}</strong>
        </div>

        <div class="summary-card">
          <span>Completed</span>
          <strong>{{ countStatus("COMPLETED") }}</strong>
        </div>

      </div>

      <!-- Table -->
      <div class="table-card">

        <div class="table-header">
          <h2>Work Order List</h2>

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
                v-for="item in filteredWorkOrders"
                :key="item.id"
              >

                <td>
                  <strong>
                    {{ item.work_order_number }}
                  </strong>
                </td>

                <td>
                  {{ item.title }}
                </td>

                <td>
                  <span
                    class="badge"
                    :class="priorityClass(item.priority)"
                  >
                    {{ formatText(item.priority) }}
                  </span>
                </td>

                <td>
                  <span
                    class="badge"
                    :class="statusClass(item.status)"
                  >
                    {{ formatText(item.status) }}
                  </span>
                </td>

                <td>
                  {{
                    item.equipment
                      ? `Equipment #${item.equipment}`
                      : "Unassigned"
                  }}
                </td>

                <td>
                  {{
                    item.assigned_to
                      ? `Employee #${item.assigned_to}`
                      : "Unassigned"
                  }}
                </td>

                <td>
                  {{ formatDate(item.scheduled_date) }}
                </td>

                <td>
                  <button
                    class="action-button edit"
                    @click="openEditModal(item)"
                  >
                    Edit
                  </button>

                  <button
                    class="action-button delete"
                    @click="deleteWorkOrder(item.id)"
                  >
                    Delete
                  </button>
                </td>

              </tr>

              <tr v-if="filteredWorkOrders.length === 0">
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

      </div>

    </div>

    <!-- Modal -->
    <div
      v-if="showModal"
      class="modal-overlay"
      @click.self="closeModal"
    >

      <div class="modal">

        <div class="modal-header">

          <h2>
            {{
              editingWorkOrder
                ? "Edit Work Order"
                : "Add Work Order"
            }}
          </h2>

          <button
            class="close-button"
            type="button"
            @click="closeModal"
          >
            ×
          </button>

        </div>

        <form @submit.prevent="saveWorkOrder">

          <div class="form-grid">

            <!-- Work Order Number -->
            <div class="form-group">

              <label>
                Work Order Number
              </label>

              <input
                v-model="form.work_order_number"
                type="text"
                required
              />

            </div>

            <!-- Title -->
            <div class="form-group">

              <label>
                Title
              </label>

              <input
                v-model="form.title"
                type="text"
                required
              />

            </div>

            <!-- Priority -->
            <div class="form-group">

              <label>
                Priority
              </label>

              <select
                v-model="form.priority"
                required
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

            <!-- Status -->
            <div class="form-group">

              <label>
                Status
              </label>

              <select
                v-model="form.status"
                required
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

                <option value="COMPLETED">
                  Completed
                </option>

                <option value="CANCELLED">
                  Cancelled
                </option>

              </select>

            </div>

            <!-- Equipment -->
            <div class="form-group">

              <label>
                Equipment ID
              </label>

              <input
                v-model.number="form.equipment"
                type="number"
                min="1"
              />

            </div>

            <!-- Assigned Employee -->
            <div class="form-group">

              <label>
                Assigned Employee ID
              </label>

              <input
                v-model.number="form.assigned_to"
                type="number"
                min="1"
              />

            </div>

            <!-- Scheduled Date -->
            <div class="form-group">

              <label>
                Scheduled Date
              </label>

              <input
                v-model="form.scheduled_date"
                type="datetime-local"
              />

            </div>

            <!-- Started At -->
            <div class="form-group">

              <label>
                Started At
              </label>

              <input
                v-model="form.started_at"
                type="datetime-local"
              />

            </div>

            <!-- Completed At -->
            <div class="form-group">

              <label>
                Completed At
              </label>

              <input
                v-model="form.completed_at"
                type="datetime-local"
              />

            </div>

          </div>

          <!-- Description -->
          <div class="form-group">

            <label>
              Description
            </label>

            <textarea
              v-model="form.description"
              rows="4"
            ></textarea>

          </div>

          <!-- Notes -->
          <div class="form-group">

            <label>
              Notes
            </label>

            <textarea
              v-model="form.notes"
              rows="3"
            ></textarea>

          </div>

          <!-- Error -->
          <div
            v-if="formError"
            class="form-error"
          >
            {{ formError }}
          </div>

          <!-- Buttons -->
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
              {{
                saving
                  ? "Saving..."
                  : "Save Work Order"
              }}
            </button>

          </div>

        </form>

      </div>

    </div>

  </div>
</template>

<script setup>
import {
  computed,
  onMounted,
  reactive,
  ref
} from "vue";

import api from "../api/axios";

/* =========================
   STATE
========================= */

const workOrders = ref([]);

const loading = ref(false);

const saving = ref(false);

const error = ref("");

const formError = ref("");

const searchQuery = ref("");

const showModal = ref(false);

const editingWorkOrder = ref(null);


/* =========================
   FORM
========================= */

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
  assigned_to: null
});


/* =========================
   SEARCH
========================= */

const filteredWorkOrders = computed(() => {

  const query =
    searchQuery.value
      .toLowerCase()
      .trim();

  if (!query) {
    return workOrders.value;
  }

  return workOrders.value.filter(
    (item) => {

      return (
        item.work_order_number
          ?.toLowerCase()
          .includes(query) ||

        item.title
          ?.toLowerCase()
          .includes(query) ||

        item.priority
          ?.toLowerCase()
          .includes(query) ||

        item.status
          ?.toLowerCase()
          .includes(query)
      );

    }
  );
});


/* =========================
   FETCH WORK ORDERS
========================= */

async function fetchWorkOrders() {

  loading.value = true;

  error.value = "";

  try {

    const response =
      await api.get(
        "/work-orders/"
      );

    if (
      Array.isArray(
        response.data
      )
    ) {

      workOrders.value =
        response.data;

    } else if (
      Array.isArray(
        response.data.results
      )
    ) {

      workOrders.value =
        response.data.results;

    } else {

      workOrders.value = [];

    }

  } catch (err) {

    console.error(
      "Work orders error:",
      err
    );

    error.value =
      "Unable to load work orders.";

  } finally {

    loading.value = false;

  }
}


/* =========================
   OPEN CREATE
========================= */

function openCreateModal() {

  editingWorkOrder.value =
    null;

  resetForm();

  formError.value = "";

  showModal.value = true;
}


/* =========================
   OPEN EDIT
========================= */

function openEditModal(item) {

  editingWorkOrder.value =
    item;

  formError.value = "";

  Object.assign(form, {

    work_order_number:
      item.work_order_number || "",

    title:
      item.title || "",

    description:
      item.description || "",

    priority:
      item.priority || "MEDIUM",

    status:
      item.status || "OPEN",

    scheduled_date:
      toDateTimeLocal(
        item.scheduled_date
      ),

    started_at:
      toDateTimeLocal(
        item.started_at
      ),

    completed_at:
      toDateTimeLocal(
        item.completed_at
      ),

    notes:
      item.notes || "",

    equipment:
      item.equipment || null,

    assigned_to:
      item.assigned_to || null

  });

  showModal.value = true;
}


/* =========================
   RESET FORM
========================= */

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

    assigned_to: null

  });

}


/* =========================
   CLOSE MODAL
========================= */

function closeModal() {

  showModal.value = false;

  formError.value = "";

}


/* =========================
   SAVE
========================= */

async function saveWorkOrder() {

  saving.value = true;

  formError.value = "";

  try {

    const payload = {

      work_order_number:
        form.work_order_number,

      title:
        form.title,

      description:
        form.description,

      priority:
        form.priority,

      status:
        form.status,

      scheduled_date:
        form.scheduled_date
          ? form.scheduled_date
          : null,

      started_at:
        form.started_at
          ? form.started_at
          : null,

      completed_at:
        form.completed_at
          ? form.completed_at
          : null,

      notes:
        form.notes,

      equipment:
        form.equipment || null,

      assigned_to:
        form.assigned_to || null

    };


    /* EDIT */

    if (editingWorkOrder.value) {

      const response =
        await api.put(
          `/work-orders/${editingWorkOrder.value.id}/`,
          payload
        );

      const index =
        workOrders.value.findIndex(
          (item) =>
            item.id ===
            editingWorkOrder.value.id
        );

      if (index !== -1) {

        workOrders.value[index] =
          response.data;

      }

    }

    /* CREATE */

    else {

      const response =
        await api.post(
          "/work-orders/",
          payload
        );

      workOrders.value.push(
        response.data
      );

    }

    closeModal();

  } catch (err) {

    console.error(
      "Save work order error:",
      err
    );

    formError.value =
      getErrorMessage(err);

  } finally {

    saving.value = false;

  }
}


/* =========================
   DELETE
========================= */

async function deleteWorkOrder(id) {

  const confirmed =
    window.confirm(
      "Are you sure you want to delete this work order?"
    );

  if (!confirmed) {
    return;
  }

  try {

    await api.delete(
      `/work-orders/${id}/`
    );

    workOrders.value =
      workOrders.value.filter(
        (item) =>
          item.id !== id
      );

  } catch (err) {

    console.error(
      "Delete error:",
      err
    );

    window.alert(
      "Unable to delete work order."
    );

  }
}


/* =========================
   STATUS COUNT
========================= */

function countStatus(status) {

  return workOrders.value.filter(
    (item) =>
      item.status === status
  ).length;

}


/* =========================
   FORMAT TEXT
========================= */

function formatText(value) {

  if (!value) {
    return "—";
  }

  return value
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(
      /\b\w/g,
      (letter) =>
        letter.toUpperCase()
    );

}


/* =========================
   PRIORITY CLASS
========================= */

function priorityClass(priority) {

  if (!priority) {
    return "";
  }

  return priority
    .toLowerCase()
    .replaceAll("_", "-");

}


/* =========================
   STATUS CLASS
========================= */

function statusClass(status) {

  if (!status) {
    return "";
  }

  return status
    .toLowerCase()
    .replaceAll("_", "-");

}


/* =========================
   DATE FORMAT
========================= */

function formatDate(value) {

  if (!value) {
    return "—";
  }

  const date =
    new Date(value);

  if (
    Number.isNaN(
      date.getTime()
    )
  ) {

    return value;

  }

  return date.toLocaleString();

}


/* =========================
   DATE FOR INPUT
========================= */

function toDateTimeLocal(value) {

  if (!value) {
    return "";
  }

  const date =
    new Date(value);

  if (
    Number.isNaN(
      date.getTime()
    )
  ) {

    return "";

  }

  const year =
    date.getFullYear();

  const month =
    String(
      date.getMonth() + 1
    ).padStart(2, "0");

  const day =
    String(
      date.getDate()
    ).padStart(2, "0");

  const hours =
    String(
      date.getHours()
    ).padStart(2, "0");

  const minutes =
    String(
      date.getMinutes()
    ).padStart(2, "0");

  return (
    `${year}-${month}-${day}` +
    `T${hours}:${minutes}`
  );

}


/* =========================
   ERROR MESSAGE
========================= */

function getErrorMessage(err) {

  const data =
    err.response?.data;

  if (!data) {

    return (
      "Unable to save work order."
    );

  }

  if (data.detail) {

    return data.detail;

  }

  if (
    typeof data === "string"
  ) {

    return data;

  }

  const messages = [];

  Object.keys(data).forEach(
    (field) => {

      const value =
        data[field];

      if (
        Array.isArray(value)
      ) {

        messages.push(
          `${field}: ${value.join(" ")}`
        );

      } else {

        messages.push(
          `${field}: ${value}`
        );

      }

    }
  );

  return (
    messages.join(" ") ||
    "Unable to save work order."
  );

}


/* =========================
   START
========================= */

onMounted(() => {

  fetchWorkOrders();

});
</script>

<style scoped>

.work-orders-page {
  padding: 24px;
}

/* Header */

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0;
  font-size: 28px;
}

.page-header p {
  margin-top: 6px;
  color: #6b7280;
}

.add-button {
  border: none;
  background: #2563eb;
  color: white;
  padding: 11px 18px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

/* Summary */

.summary-grid {
  display: grid;
  grid-template-columns:
    repeat(4, 1fr);

  gap: 16px;

  margin-bottom: 24px;
}

.summary-card {
  background: white;
  padding: 20px;
  border-radius: 12px;

  box-shadow:
    0 2px 10px
    rgba(0, 0, 0, 0.06);
}

.summary-card span {
  display: block;
  color: #6b7280;
  font-size: 14px;
  margin-bottom: 8px;
}

.summary-card strong {
  font-size: 26px;
}

/* Table */

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;

  box-shadow:
    0 2px 10px
    rgba(0, 0, 0, 0.06);
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;

  margin-bottom: 18px;
}

.table-header h2 {
  margin: 0;
}

.search-input {
  width: 260px;

  padding: 10px 12px;

  border: 1px solid #d1d5db;

  border-radius: 7px;

  font: inherit;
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

  border-bottom:
    1px solid #e5e7eb;

  white-space: nowrap;
}

th {
  font-size: 13px;
  color: #6b7280;
  background: #f9fafb;
}

/* Badges */

.badge {
  display: inline-block;

  padding: 5px 9px;

  border-radius: 999px;

  font-size: 12px;

  font-weight: 600;
}

/* Priority */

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

/* Status */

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

.completed {
  background: #dcfce7;
  color: #166534;
}

.cancelled {
  background: #e5e7eb;
  color: #374151;
}

/* Actions */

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

/* States */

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

/* Modal */

.modal-overlay {
  position: fixed;

  inset: 0;

  background:
    rgba(0, 0, 0, 0.5);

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
}

.close-button {
  border: none;

  background: transparent;

  font-size: 28px;

  cursor: pointer;
}

/* Form */

.form-grid {
  display: grid;

  grid-template-columns:
    repeat(2, 1fr);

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
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 12px;

  border: 1px solid #d1d5db;

  border-radius: 7px;

  font: inherit;

  box-sizing: border-box;
}

.form-group textarea {
  resize: vertical;
}

/* Modal buttons */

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

/* Responsive */

@media (max-width: 900px) {

  .summary-grid {
    grid-template-columns:
      repeat(2, 1fr);
  }

}

@media (max-width: 700px) {

  .page-header,
  .table-header {
    flex-direction: column;

    align-items: stretch;

    gap: 12px;
  }

  .search-input {
    width: 100%;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .work-orders-page {
    padding: 16px;
  }

}

</style>

