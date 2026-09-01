<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import BackToDashboard from "../components/BackToDashboard.vue";
import api from "../api/axios";

const incidents = ref([]);
const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");
const searchQuery = ref("");

const showFormModal = ref(false);
const showViewModal = ref(false);

const editingIncident = ref(null);
const selectedIncident = ref(null);

/*
|--------------------------------------------------------------------------
| PAGINATION
|--------------------------------------------------------------------------
*/

const currentPage = ref(1);
const totalIncidents = ref(0);
const pageSize = 10;

const hasNextPage = ref(false);
const hasPreviousPage = ref(false);

const totalPages = computed(() => {
  if (totalIncidents.value === 0) {
    return 1;
  }

  return Math.ceil(totalIncidents.value / pageSize);
});

const showingFrom = computed(() => {
  if (totalIncidents.value === 0) {
    return 0;
  }

  return (currentPage.value - 1) * pageSize + 1;
});

const showingTo = computed(() => {
  if (totalIncidents.value === 0) {
    return 0;
  }

  return Math.min(
    currentPage.value * pageSize,
    totalIncidents.value
  );
});

const emptyForm = () => ({
  incident_number: "",
  title: "",
  description: "",
  severity: "MEDIUM",
  incident_type: "",
  status: "REPORTED",
  occurred_at: "",
  reported_by: "",
  equipment: "",
  is_resolved: false,
  resolution_notes: "",
});

const form = reactive(emptyForm());

// Some APIs return related fields as a bare id (5) and others as a
// nested object ({ id: 5, name: "..." }). Normalize either shape to
// a plain id so number inputs and payloads never receive an object.
function extractId(value) {
  if (value === null || value === undefined || value === "") {
    return "";
  }

  if (typeof value === "object") {
    return value.id ?? "";
  }

  return value;
}

function getListData(response) {
  if (Array.isArray(response.data)) {
    return response.data;
  }

  return response.data?.results || [];
}

function getErrorMessage(err, fallback) {
  if (err.response?.status === 401) {
    return "Your session has expired or you are not authenticated. Please log in again.";
  }

  const data = err.response?.data;

  if (!data) {
    return fallback;
  }

  if (typeof data === "string") {
    return data;
  }

  if (data.detail) {
    return data.detail;
  }

  if (typeof data === "object") {
    const messages = Object.entries(data).map(([field, value]) => {
      const message = Array.isArray(value)
        ? value.join(", ")
        : String(value);

      return `${field}: ${message}`;
    });

    if (messages.length) {
      return messages.join(" | ");
    }
  }

  return fallback;
}

/*
|--------------------------------------------------------------------------
| FETCH INCIDENTS
|--------------------------------------------------------------------------
*/

async function fetchIncidents(page = currentPage.value) {
  loading.value = true;
  error.value = "";

  try {
    const params = new URLSearchParams({ page: String(page) });

    const query = searchQuery.value.trim();

    if (query) {
      params.set("search", query);
    }

    const response = await api.get(
      `/incidents/?${params.toString()}`
    );

    incidents.value = getListData(response);

    totalIncidents.value =
      response.data?.count ?? incidents.value.length;

    hasNextPage.value = Boolean(response.data?.next);
    hasPreviousPage.value = Boolean(response.data?.previous);

    currentPage.value = page;
  } catch (err) {
    console.error("Failed to load incidents:", err);

    error.value = getErrorMessage(
      err,
      "Unable to load incidents."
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

  fetchIncidents(currentPage.value + 1);
}

function goToPreviousPage() {
  if (!hasPreviousPage.value || loading.value) {
    return;
  }

  fetchIncidents(currentPage.value - 1);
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

  fetchIncidents(page);
}

/*
|--------------------------------------------------------------------------
| SEARCH
|--------------------------------------------------------------------------
| Search is performed server-side (via the `search` query param) since
| the incident list is paginated and a client-side filter would only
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
    fetchIncidents(1);
  }, 300);
});

onUnmounted(() => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }
});

function resetForm() {
  Object.assign(form, emptyForm());
}

function openCreateModal() {
  editingIncident.value = null;
  formError.value = "";

  resetForm();

  showFormModal.value = true;
}

function openEditModal(incident) {
  editingIncident.value = incident;
  formError.value = "";

  Object.assign(form, {
    incident_number: incident.incident_number || "",
    title: incident.title || "",
    description: incident.description || "",
    severity: incident.severity || "MEDIUM",
    incident_type: incident.incident_type || "",
    status: incident.status || "REPORTED",
    occurred_at: formatDateTimeForInput(
      incident.occurred_at
    ),
    reported_by:
      extractId(incident.reported_by) ||
      incident.reported_by_id ||
      "",
    equipment:
      extractId(incident.equipment) ||
      incident.equipment_id ||
      "",
    is_resolved: incident.is_resolved ?? false,
    resolution_notes:
      incident.resolution_notes || "",
  });

  showFormModal.value = true;
}

function closeFormModal() {
  showFormModal.value = false;
  editingIncident.value = null;
  formError.value = "";

  resetForm();
}

function openViewModal(incident) {
  selectedIncident.value = incident;
  showViewModal.value = true;
}

function closeViewModal() {
  showViewModal.value = false;
  selectedIncident.value = null;
}

function editFromView() {
  if (!selectedIncident.value) {
    return;
  }

  const incident = selectedIncident.value;

  closeViewModal();
  openEditModal(incident);
}

async function saveIncident() {
  saving.value = true;
  formError.value = "";

  try {
    const payload = {
      incident_number: form.incident_number.trim(),
      title: form.title.trim(),
      description: form.description.trim(),
      severity: form.severity,
      incident_type: form.incident_type.trim(),
      status: form.status,
      occurred_at: form.occurred_at || null,
      is_resolved: form.is_resolved,
      resolution_notes: form.resolution_notes.trim(),
    };

    // Always include these keys (as null when cleared) so that
    // editing an incident can actually remove a previously-set
    // reported_by/equipment value instead of silently keeping it.
    payload.reported_by = form.reported_by
      ? Number(form.reported_by)
      : null;

    payload.equipment = form.equipment
      ? Number(form.equipment)
      : null;

    if (editingIncident.value) {
      await api.put(
        `/incidents/${editingIncident.value.id}/`,
        payload
      );
    } else {
      await api.post(
        "/incidents/",
        payload
      );
    }

    closeFormModal();

    await fetchIncidents(currentPage.value);
  } catch (err) {
    console.error("Failed to save incident:", err);

    formError.value = getErrorMessage(
      err,
      "Unable to save incident. Please try again."
    );
  } finally {
    saving.value = false;
  }
}

async function deleteIncident(incident) {
  const confirmed = window.confirm(
    `Are you sure you want to delete "${incident.title}"?`
  );

  if (!confirmed) {
    return;
  }

  try {
    await api.delete(
      `/incidents/${incident.id}/`
    );

    if (
      incidents.value.length === 1 &&
      currentPage.value > 1
    ) {
      await fetchIncidents(currentPage.value - 1);
    } else {
      await fetchIncidents(currentPage.value);
    }

    if (selectedIncident.value?.id === incident.id) {
      closeViewModal();
    }
  } catch (err) {
    console.error("Failed to delete incident:", err);

    window.alert(
      getErrorMessage(
        err,
        "Unable to delete incident."
      )
    );
  }
}

function formatStatus(status) {
  if (!status) {
    return "Unknown";
  }

  return String(status)
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function getStatusClass(status) {
  if (!status) {
    return "";
  }

  return String(status)
    .toLowerCase()
    .replaceAll("_", "-");
}

function getSeverityClass(severity) {
  if (!severity) {
    return "";
  }

  return String(severity)
    .toLowerCase()
    .replaceAll("_", "-");
}

function formatDateTime(value) {
  if (!value) {
    return "—";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString();
}

function formatDateTimeForInput(value) {
  if (!value) {
    return "";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "";
  }

  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");

  return `${year}-${month}-${day}T${hours}:${minutes}`;
}

function getReportedBy(incident) {
  return (
    incident.reported_by_name ||
    incident.reported_by_username ||
    incident.reported_by ||
    incident.reported_by_id ||
    "—"
  );
}

function getEquipment(incident) {
  return (
    incident.equipment_name ||
    incident.equipment ||
    incident.equipment_id ||
    "—"
  );
}

onMounted(() => fetchIncidents(1));
</script>

<template>
  <div class="incidents-page">
    <BackToDashboard />

    <div class="page-header">
      <div>
        <h1>Incidents</h1>
        <p>
          Record, monitor, and manage workplace incidents.
        </p>
      </div>

      <button
        class="add-button"
        type="button"
        @click="openCreateModal"
      >
        + Add Incident
      </button>
    </div>

    <div
      v-if="loading"
      class="state-message"
    >
      Loading incidents...
    </div>

    <div
      v-else-if="error"
      class="error-message"
    >
      <div>{{ error }}</div>

      <button
        class="retry-button"
        type="button"
        @click="fetchIncidents(currentPage)"
      >
        Retry
      </button>
    </div>

    <div
      v-else
      class="table-card"
    >
      <div class="table-header">
        <div>
          <h2>Incident List</h2>

          <p class="total-text">
            Total Incidents:
            {{ totalIncidents }}
          </p>
        </div>

        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          placeholder="Search incidents..."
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
              <th>Occurred</th>
              <th>Reported By</th>
              <th>Equipment</th>
              <th>Resolved</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="incident in incidents"
              :key="incident.id"
            >
              <td>
                <strong>
                  {{ incident.incident_number || "—" }}
                </strong>
              </td>

              <td>
                {{ incident.title || "—" }}
              </td>

              <td>
                {{ incident.incident_type || "—" }}
              </td>

              <td>
                <span
                  class="severity"
                  :class="getSeverityClass(incident.severity)"
                >
                  {{ formatStatus(incident.severity) }}
                </span>
              </td>

              <td>
                <span
                  class="status"
                  :class="getStatusClass(incident.status)"
                >
                  {{ formatStatus(incident.status) }}
                </span>
              </td>

              <td>
                {{ formatDateTime(incident.occurred_at) }}
              </td>

              <td>
                {{ getReportedBy(incident) }}
              </td>

              <td>
                {{ getEquipment(incident) }}
              </td>

              <td>
                <span
                  class="resolved-badge"
                  :class="
                    incident.is_resolved
                      ? 'resolved'
                      : 'unresolved'
                  "
                >
                  {{ incident.is_resolved ? "Yes" : "No" }}
                </span>
              </td>

              <td class="actions-cell">
                <button
                  class="action-button view"
                  type="button"
                  @click="openViewModal(incident)"
                >
                  View
                </button>

                <button
                  class="action-button edit"
                  type="button"
                  @click="openEditModal(incident)"
                >
                  Edit
                </button>

                <button
                  class="action-button delete"
                  type="button"
                  @click="deleteIncident(incident)"
                >
                  Delete
                </button>
              </td>
            </tr>

            <tr v-if="incidents.length === 0">
              <td
                colspan="10"
                class="empty-message"
              >
                No incidents found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div
        v-if="totalIncidents > 0"
        class="pagination-container"
      >
        <div class="pagination-info">
          Showing
          <strong>{{ showingFrom }}</strong>
          –
          <strong>{{ showingTo }}</strong>
          of
          <strong>{{ totalIncidents }}</strong>
          incidents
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

    <!-- Add / Edit Modal -->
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
                editingIncident
                  ? "Edit Incident"
                  : "Add Incident"
              }}
            </h2>

            <p>
              {{
                editingIncident
                  ? "Update incident information."
                  : "Enter the incident information."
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

        <form @submit.prevent="saveIncident">
          <div class="form-grid">
            <div class="form-group">
              <label for="incident_number">
                Incident Number
              </label>

              <input
                id="incident_number"
                v-model="form.incident_number"
                type="text"
                placeholder="e.g. INC-001"
                required
              />
            </div>

            <div class="form-group">
              <label for="incident_title">
                Title
              </label>

              <input
                id="incident_title"
                v-model="form.title"
                type="text"
                placeholder="Incident title"
                required
              />
            </div>

            <div class="form-group">
              <label for="incident_type">
                Incident Type
              </label>

              <input
                id="incident_type"
                v-model="form.incident_type"
                type="text"
                placeholder="e.g. Equipment Failure"
                required
              />
            </div>

            <div class="form-group">
              <label for="severity">
                Severity
              </label>

              <select
                id="severity"
                v-model="form.severity"
                required
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="CRITICAL">Critical</option>
              </select>
            </div>

            <div class="form-group">
              <label for="incident_status">
                Status
              </label>

              <select
                id="incident_status"
                v-model="form.status"
                required
              >
                <option value="REPORTED">Reported</option>
                <option value="INVESTIGATING">
                  Investigating
                </option>
                <option value="RESOLVED">
                  Resolved
                </option>
                <option value="CLOSED">
                  Closed
                </option>
              </select>
            </div>

            <div class="form-group">
              <label for="occurred_at">
                Occurred At
              </label>

              <input
                id="occurred_at"
                v-model="form.occurred_at"
                type="datetime-local"
                required
              />
            </div>

            <div class="form-group">
              <label for="reported_by">
                Reported By Employee ID
              </label>

              <input
                id="reported_by"
                v-model="form.reported_by"
                type="number"
                min="1"
                placeholder="Employee ID"
              />
            </div>

            <div class="form-group">
              <label for="equipment">
                Equipment ID
              </label>

              <input
                id="equipment"
                v-model="form.equipment"
                type="number"
                min="1"
                placeholder="Equipment ID"
              />
            </div>

            <div class="form-group checkbox-group">
              <label>
                <input
                  v-model="form.is_resolved"
                  type="checkbox"
                />

                Incident Resolved
              </label>
            </div>

            <div class="form-group full-width">
              <label for="resolution_notes">
                Resolution Notes
              </label>

              <textarea
                id="resolution_notes"
                v-model="form.resolution_notes"
                rows="3"
                placeholder="Add resolution notes if applicable..."
              ></textarea>
            </div>

            <div class="form-group full-width">
              <label for="description">
                Description
              </label>

              <textarea
                id="description"
                v-model="form.description"
                rows="5"
                placeholder="Describe the incident..."
                required
              ></textarea>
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
                  : editingIncident
                    ? "Update Incident"
                    : "Save Incident"
              }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- View Modal -->
    <div
      v-if="showViewModal"
      class="modal-overlay"
      @click.self="closeViewModal"
    >
      <div class="modal view-modal">
        <div class="modal-header">
          <div>
            <h2>Incident Details</h2>

            <p>
              Complete information about this incident.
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
          v-if="selectedIncident"
          class="details-grid"
        >
          <div class="detail-item">
            <span>Incident Number</span>

            <strong>
              {{ selectedIncident.incident_number || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Title</span>

            <strong>
              {{ selectedIncident.title || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Incident Type</span>

            <strong>
              {{ selectedIncident.incident_type || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Severity</span>

            <span
              class="severity"
              :class="
                getSeverityClass(
                  selectedIncident.severity
                )
              "
            >
              {{ formatStatus(selectedIncident.severity) }}
            </span>
          </div>

          <div class="detail-item">
            <span>Status</span>

            <span
              class="status"
              :class="
                getStatusClass(
                  selectedIncident.status
                )
              "
            >
              {{ formatStatus(selectedIncident.status) }}
            </span>
          </div>

          <div class="detail-item">
            <span>Occurred At</span>

            <strong>
              {{ formatDateTime(selectedIncident.occurred_at) }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Reported By</span>

            <strong>
              {{ getReportedBy(selectedIncident) }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Equipment</span>

            <strong>
              {{ getEquipment(selectedIncident) }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Resolved</span>

            <strong>
              {{ selectedIncident.is_resolved ? "Yes" : "No" }}
            </strong>
          </div>

          <div class="detail-item full-width">
            <span>Description</span>

            <p>
              {{
                selectedIncident.description ||
                "No description provided."
              }}
            </p>
          </div>

          <div class="detail-item full-width">
            <span>Resolution Notes</span>

            <p>
              {{
                selectedIncident.resolution_notes ||
                "No resolution notes."
              }}
            </p>
          </div>
        </div>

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
            class="edit-button-large"
            @click="editFromView"
          >
            Edit Incident
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.incidents-page {
  width: 100%;
  padding: 24px;
  box-sizing: border-box;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0 0 6px;
  font-size: 28px;
  color: #0f172a;
}

.page-header p {
  margin: 0;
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
  white-space: nowrap;
}

.add-button:hover {
  background: #1d4ed8;
}

.table-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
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
  color: #0f172a;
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
  box-sizing: border-box;
}

.search-input:focus {
  border-color: #2563eb;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  min-width: 1300px;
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
  background: #f9fafb;
  color: #6b7280;
  font-size: 13px;
}

td {
  color: #334155;
  font-size: 14px;
}

.status,
.severity,
.resolved-badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.reported {
  background: #dbeafe;
  color: #1d4ed8;
}

.investigating {
  background: #fef3c7;
  color: #92400e;
}

.resolved,
.closed {
  background: #dcfce7;
  color: #166534;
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

.unresolved {
  background: #fee2e2;
  color: #991b1b;
}

.actions-cell {
  white-space: nowrap;
}

.action-button {
  border: none;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  margin-right: 5px;
  font-size: 12px;
  font-weight: 600;
}

.action-button.view {
  background: #e0f2fe;
  color: #0369a1;
}

.action-button.edit {
  background: #e0e7ff;
  color: #3730a3;
}

.action-button.delete {
  background: #fee2e2;
  color: #991b1b;
}

.state-message,
.empty-message {
  padding: 40px;
  text-align: center;
  color: #6b7280;
}

.error-message {
  padding: 18px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
  text-align: center;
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
  border: 1px solid #d1d5db;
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

.view-modal {
  max-width: 750px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 22px;
}

.modal-header h2 {
  margin: 0;
  color: #0f172a;
}

.modal-header p {
  margin: 6px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  line-height: 1;
  cursor: pointer;
  color: #64748b;
}

.form-grid,
.details-grid {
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

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  font: inherit;
  outline: none;
  background: white;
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
  align-items: center;
  gap: 8px;
}

.checkbox-group input {
  width: auto;
}

.full-width {
  grid-column: 1 / -1;
}

.form-error {
  margin-top: 18px;
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
}

.cancel-button {
  border: 1px solid #d1d5db;
  background: white;
  color: #374151;
  padding: 10px 18px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.save-button,
.edit-button-large {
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

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 7px;
  padding: 14px;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.detail-item > span:first-child {
  font-size: 12px;
  color: #64748b;
  font-weight: 600;
}

.detail-item strong {
  color: #0f172a;
}

.detail-item p {
  margin: 0;
  color: #334155;
  line-height: 1.6;
  white-space: pre-wrap;
}

@media (max-width: 800px) {
  .incidents-page {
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

  .full-width {
    grid-column: auto;
  }

  .modal {
    padding: 18px;
  }
}
</style>