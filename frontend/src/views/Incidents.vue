<template>
  <div class="incidents-page">
    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1>Incidents</h1>
        <p>Report, monitor, and manage workplace incidents.</p>
      </div>

      <button class="add-button" @click="openCreateModal">
        + Report Incident
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="state-message">
      Loading incidents...
    </div>

    <!-- Error -->
    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Incidents Table -->
    <div v-else class="table-card">
      <div class="table-header">
        <div>
          <h2>Incident List</h2>
          <p class="total-text">
            Total Incidents: {{ filteredIncidents.length }}
          </p>
        </div>

        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search incidents..."
          class="search-input"
        />
      </div>

      <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Incident No.</th>
              <th>Title</th>
              <th>Type</th>
              <th>Severity</th>
              <th>Status</th>
              <th>Reported By</th>
              <th>Equipment</th>
              <th>Occurred At</th>
              <th>Resolved</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="incident in filteredIncidents"
              :key="incident.id"
            >
              <td>
                <strong>{{ incident.incident_number }}</strong>
              </td>

              <td>{{ incident.title }}</td>

              <td>{{ incident.incident_type }}</td>

              <td>
                <span
                  class="badge"
                  :class="getSeverityClass(incident.severity)"
                >
                  {{ formatValue(incident.severity) }}
                </span>
              </td>

              <td>
                <span
                  class="badge"
                  :class="getStatusClass(incident.status)"
                >
                  {{ formatValue(incident.status) }}
                </span>
              </td>

              <td>
                {{ getEmployeeName(incident.reported_by) }}
              </td>

              <td>
                {{ getEquipmentName(incident.equipment) }}
              </td>

              <td>
                {{ formatDate(incident.occurred_at) }}
              </td>

              <td>
                <span
                  class="resolved-badge"
                  :class="incident.is_resolved ? 'resolved' : 'unresolved'"
                >
                  {{ incident.is_resolved ? "Yes" : "No" }}
                </span>
              </td>

              <td class="actions-cell">
                <button
                  class="action-button edit"
                  @click="openEditModal(incident)"
                >
                  Edit
                </button>

                <button
                  class="action-button delete"
                  @click="deleteIncident(incident.id)"
                >
                  Delete
                </button>
              </td>
            </tr>

            <tr v-if="filteredIncidents.length === 0">
              <td colspan="10" class="empty-message">
                No incidents found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Incident Modal -->
    <div
      v-if="showModal"
      class="modal-overlay"
      @click.self="closeModal"
    >
      <div class="modal">
        <div class="modal-header">
          <div>
            <h2>
              {{
                editingIncident
                  ? "Edit Incident"
                  : "Report Incident"
              }}
            </h2>

            <p>
              {{
                editingIncident
                  ? "Update incident information."
                  : "Enter the details of the incident."
              }}
            </p>
          </div>

          <button
            type="button"
            class="close-button"
            @click="closeModal"
          >
            ×
          </button>
        </div>

        <form @submit.prevent="saveIncident">
          <div class="form-grid">
            <!-- Incident Number -->
            <div class="form-group">
              <label>Incident Number</label>

              <input
                v-model="form.incident_number"
                type="text"
                placeholder="e.g. INC-001"
                required
              />
            </div>

            <!-- Title -->
            <div class="form-group">
              <label>Title</label>

              <input
                v-model="form.title"
                type="text"
                placeholder="Incident title"
                required
              />
            </div>

            <!-- Incident Type -->
            <div class="form-group">
              <label>Incident Type</label>

              <input
                v-model="form.incident_type"
                type="text"
                placeholder="e.g. Equipment Failure"
                required
              />
            </div>

            <!-- Severity -->
            <div class="form-group">
              <label>Severity</label>

              <select
                v-model="form.severity"
                required
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="CRITICAL">Critical</option>
              </select>
            </div>

            <!-- Status -->
            <div class="form-group">
              <label>Status</label>

              <select
                v-model="form.status"
                required
              >
                <option value="REPORTED">Reported</option>
                <option value="INVESTIGATING">
                  Investigating
                </option>
                <option value="RESOLVED">Resolved</option>
                <option value="CLOSED">Closed</option>
              </select>
            </div>

            <!-- Occurred At -->
            <div class="form-group">
              <label>Occurred At</label>

              <input
                v-model="form.occurred_at"
                type="datetime-local"
                required
              />
            </div>

            <!-- Reported By -->
            <div class="form-group">
              <label>Reported By</label>

              <select
                v-model="form.reported_by"
              >
                <option :value="null">
                  Select Employee
                </option>

                <option
                  v-for="employee in employees"
                  :key="employee.id"
                  :value="employee.id"
                >
                  {{ getEmployeeFullName(employee) }}
                </option>
              </select>
            </div>

            <!-- Equipment -->
            <div class="form-group">
              <label>Equipment</label>

              <select
                v-model="form.equipment"
              >
                <option :value="null">
                  Select Equipment
                </option>

                <option
                  v-for="item in equipment"
                  :key="item.id"
                  :value="item.id"
                >
                  {{ item.equipment_id }} -
                  {{ item.name }}
                </option>
              </select>
            </div>

            <!-- Resolved -->
            <div class="form-group checkbox-group">
              <label>
                <input
                  v-model="form.is_resolved"
                  type="checkbox"
                />

                Incident Resolved
              </label>
            </div>
          </div>

          <!-- Description -->
          <div class="form-group">
            <label>Description</label>

            <textarea
              v-model="form.description"
              rows="4"
              placeholder="Describe what happened..."
              required
            ></textarea>
          </div>

          <!-- Resolution Notes -->
          <div class="form-group">
            <label>Resolution Notes</label>

            <textarea
              v-model="form.resolution_notes"
              rows="3"
              placeholder="Describe how the incident was resolved..."
            ></textarea>
          </div>

          <!-- Resolved At -->
          <div class="form-group">
            <label>Resolved At</label>

            <input
              v-model="form.resolved_at"
              type="datetime-local"
            />
          </div>

          <!-- Form Error -->
          <div
            v-if="formError"
            class="form-error"
          >
            {{ formError }}
          </div>

          <!-- Actions -->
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
                  : "Save Incident"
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
  ref,
} from "vue";

import api from "../api/axios";


// ================================
// STATE
// ================================

const incidents = ref([]);
const employees = ref([]);
const equipment = ref([]);

const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const searchQuery = ref("");

const showModal = ref(false);
const editingIncident = ref(null);


// ================================
// FORM
// ================================

const form = reactive({
  incident_number: "",
  title: "",
  description: "",
  severity: "MEDIUM",
  incident_type: "",
  status: "REPORTED",
  occurred_at: "",
  reported_by: null,
  equipment: null,
  is_resolved: false,
  resolution_notes: "",
  resolved_at: "",
});


// ================================
// FILTER
// ================================

const filteredIncidents = computed(() => {
  const query = searchQuery.value
    .toLowerCase()
    .trim();

  if (!query) {
    return incidents.value;
  }

  return incidents.value.filter((incident) => {
    return (
      incident.incident_number
        ?.toLowerCase()
        .includes(query) ||

      incident.title
        ?.toLowerCase()
        .includes(query) ||

      incident.incident_type
        ?.toLowerCase()
        .includes(query) ||

      incident.severity
        ?.toLowerCase()
        .includes(query) ||

      incident.status
        ?.toLowerCase()
        .includes(query)
    );
  });
});


// ================================
// RESET FORM
// ================================

function resetForm() {
  Object.assign(form, {
    incident_number: "",
    title: "",
    description: "",
    severity: "MEDIUM",
    incident_type: "",
    status: "REPORTED",
    occurred_at: "",
    reported_by: null,
    equipment: null,
    is_resolved: false,
    resolution_notes: "",
    resolved_at: "",
  });
}


// ================================
// CREATE MODAL
// ================================

function openCreateModal() {
  editingIncident.value = null;

  formError.value = "";

  resetForm();

  showModal.value = true;
}


// ================================
// EDIT MODAL
// ================================

function openEditModal(incident) {
  editingIncident.value = incident;

  formError.value = "";

  Object.assign(form, {
    incident_number:
      incident.incident_number || "",

    title:
      incident.title || "",

    description:
      incident.description || "",

    severity:
      incident.severity || "MEDIUM",

    incident_type:
      incident.incident_type || "",

    status:
      incident.status || "REPORTED",

    occurred_at:
      convertToDateTimeLocal(
        incident.occurred_at
      ),

    reported_by:
      incident.reported_by ?? null,

    equipment:
      incident.equipment ?? null,

    is_resolved:
      incident.is_resolved || false,

    resolution_notes:
      incident.resolution_notes || "",

    resolved_at:
      incident.resolved_at
        ? convertToDateTimeLocal(
            incident.resolved_at
          )
        : "",
  });

  showModal.value = true;
}


// ================================
// CLOSE MODAL
// ================================

function closeModal() {
  showModal.value = false;

  formError.value = "";

  editingIncident.value = null;
}


// ================================
// FETCH INCIDENTS
// ================================

async function fetchIncidents() {
  loading.value = true;

  error.value = "";

  try {
    const response = await api.get(
      "/incidents/"
    );

    incidents.value = Array.isArray(
      response.data
    )
      ? response.data
      : response.data.results || [];
  } catch (err) {
    console.error(
      "Failed to load incidents:",
      err
    );

    error.value =
      "Unable to load incidents.";
  } finally {
    loading.value = false;
  }
}


// ================================
// FETCH EMPLOYEES
// ================================

async function fetchEmployees() {
  try {
    const response = await api.get(
      "/employees/"
    );

    employees.value = Array.isArray(
      response.data
    )
      ? response.data
      : response.data.results || [];
  } catch (err) {
    console.error(
      "Failed to load employees:",
      err
    );
  }
}


// ================================
// FETCH EQUIPMENT
// ================================

async function fetchEquipment() {
  try {
    const response = await api.get(
      "/equipment/"
    );

    equipment.value = Array.isArray(
      response.data
    )
      ? response.data
      : response.data.results || [];
  } catch (err) {
    console.error(
      "Failed to load equipment:",
      err
    );
  }
}


// ================================
// SAVE INCIDENT
// ================================

async function saveIncident() {
  saving.value = true;

  formError.value = "";

  try {
    const payload = {
      incident_number:
        form.incident_number,

      title:
        form.title,

      description:
        form.description,

      severity:
        form.severity,

      incident_type:
        form.incident_type,

      status:
        form.status,

      occurred_at:
        convertToApiDateTime(
          form.occurred_at
        ),

      reported_by:
        form.reported_by || null,

      equipment:
        form.equipment || null,

      is_resolved:
        form.is_resolved,

      resolution_notes:
        form.resolution_notes || "",

      resolved_at:
        form.resolved_at
          ? convertToApiDateTime(
              form.resolved_at
            )
          : null,
    };


    // EDIT
    if (editingIncident.value) {
      const response = await api.put(
        `/incidents/${editingIncident.value.id}/`,
        payload
      );

      const index =
        incidents.value.findIndex(
          (item) =>
            item.id ===
            editingIncident.value.id
        );

      if (index !== -1) {
        incidents.value[index] =
          response.data;
      }
    }

    // CREATE
    else {
      const response = await api.post(
        "/incidents/",
        payload
      );

      incidents.value.push(
        response.data
      );
    }

    closeModal();

  } catch (err) {
    console.error(
      "Failed to save incident:",
      err
    );

    if (err.response?.data) {
      const data = err.response.data;

      const messages = [];

      Object.keys(data).forEach(
        (key) => {
          const value = data[key];

          if (Array.isArray(value)) {
            messages.push(
              `${key}: ${value.join(", ")}`
            );
          } else {
            messages.push(
              `${key}: ${value}`
            );
          }
        }
      );

      formError.value =
        messages.join(" | ") ||
        "Unable to save incident.";
    } else {
      formError.value =
        "Unable to save incident. Please try again.";
    }

  } finally {
    saving.value = false;
  }
}


// ================================
// DELETE INCIDENT
// ================================

async function deleteIncident(id) {
  const confirmed =
    window.confirm(
      "Are you sure you want to delete this incident?"
    );

  if (!confirmed) {
    return;
  }

  try {
    await api.delete(
      `/incidents/${id}/`
    );

    incidents.value =
      incidents.value.filter(
        (incident) =>
          incident.id !== id
      );

  } catch (err) {
    console.error(
      "Failed to delete incident:",
      err
    );

    window.alert(
      "Unable to delete incident."
    );
  }
}


// ================================
// EMPLOYEE NAME
// ================================

function getEmployeeName(employeeId) {
  if (!employeeId) {
    return "Unassigned";
  }

  const employee =
    employees.value.find(
      (item) =>
        item.id === employeeId
    );

  if (!employee) {
    return `Employee #${employeeId}`;
  }

  return getEmployeeFullName(
    employee
  );
}


function getEmployeeFullName(employee) {
  const firstName =
    employee.first_name || "";

  const lastName =
    employee.last_name || "";

  const fullName =
    `${firstName} ${lastName}`.trim();

  return (
    fullName ||
    employee.username ||
    `Employee #${employee.id}`
  );
}


// ================================
// EQUIPMENT NAME
// ================================

function getEquipmentName(
  equipmentId
) {
  if (!equipmentId) {
    return "None";
  }

  const item =
    equipment.value.find(
      (equipmentItem) =>
        equipmentItem.id === equipmentId
    );

  if (!item) {
    return `Equipment #${equipmentId}`;
  }

  return (
    item.equipment_id ||
    item.name ||
    `Equipment #${equipmentId}`
  );
}


// ================================
// FORMAT VALUE
// ================================

function formatValue(value) {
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


// ================================
// SEVERITY CLASS
// ================================

function getSeverityClass(
  severity
) {
  if (!severity) {
    return "";
  }

  return severity
    .toLowerCase()
    .replaceAll("_", "-");
}


// ================================
// STATUS CLASS
// ================================

function getStatusClass(status) {
  if (!status) {
    return "";
  }

  return status
    .toLowerCase()
    .replaceAll("_", "-");
}


// ================================
// FORMAT DATE
// ================================

function formatDate(date) {
  if (!date) {
    return "—";
  }

  try {
    return new Date(
      date
    ).toLocaleString();
  } catch {
    return date;
  }
}


// ================================
// DATETIME HELPERS
// ================================

function convertToDateTimeLocal(
  value
) {
  if (!value) {
    return "";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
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

  return `${year}-${month}-${day}T${hours}:${minutes}`;
}


function convertToApiDateTime(
  value
) {
  if (!value) {
    return null;
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return null;
  }

  return date.toISOString();
}


// ================================
// INITIAL LOAD
// ================================

onMounted(async () => {
  await Promise.all([
    fetchIncidents(),
    fetchEmployees(),
    fetchEquipment(),
  ]);
});
</script>

<style scoped>
.incidents-page {
  padding: 24px;
  min-height: 100%;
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
  color: #111827;
}

.page-header p {
  margin: 6px 0 0;
  color: #6b7280;
}

.add-button {
  border: none;
  border-radius: 8px;
  padding: 11px 18px;
  cursor: pointer;
  font-weight: 600;
  background: #2563eb;
  color: white;
}

.add-button:hover {
  background: #1d4ed8;
}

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
  color: #111827;
}

.total-text {
  margin: 5px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.search-input {
  width: 280px;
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
  font-size: 14px;
  color: #374151;
}

.badge,
.resolved-badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

/* Severity */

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

.reported {
  background: #dbeafe;
  color: #1e40af;
}

.investigating {
  background: #fef3c7;
  color: #92400e;
}

.resolved {
  background: #dcfce7;
  color: #166534;
}

.closed {
  background: #e5e7eb;
  color: #374151;
}

/* Resolved */

.unresolved {
  background: #fee2e2;
  color: #991b1b;
}

/* Actions */

.actions-cell {
  white-space: nowrap;
}

.action-button {
  border: none;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  margin-right: 5px;
  font-weight: 500;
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

.form-error {
  margin-top: 15px;
}

/* Modal */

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
  max-width: 850px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-sizing: border-box;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 22px;
}

.modal-header h2 {
  margin: 0;
  color: #111827;
}

.modal-header p {
  margin: 5px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  cursor: pointer;
  color: #6b7280;
}

.close-button:hover {
  color: #111827;
}

/* Form */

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
  color: #374151;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  font: inherit;
  box-sizing: border-box;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #2563eb;
}

.form-group textarea {
  resize: vertical;
}

.checkbox-group {
  justify-content: center;
}

.checkbox-group label {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-group input {
  width: 16px;
  height: 16px;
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

.cancel-button:hover {
  background: #f9fafb;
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

.save-button:hover {
  background: #1d4ed8;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}


/* Responsive */

@media (max-width: 800px) {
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

  .incidents-page {
    padding: 16px;
  }
}
</style>