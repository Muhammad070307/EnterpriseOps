<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";
import BackToDashboard from "../components/BackToDashboard.vue";
import api from "../api/axios";

/*
|--------------------------------------------------------------------------
| State
|--------------------------------------------------------------------------
*/

const equipmentItems = ref([]);

const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const searchQuery = ref("");

const showFormModal = ref(false);
const showViewModal = ref(false);

const editingEquipment = ref(null);
const selectedEquipment = ref(null);

/*
|--------------------------------------------------------------------------
| Pagination
|--------------------------------------------------------------------------
*/

const currentPage = ref(1);
const totalEquipment = ref(0);
const pageSize = 10;

const hasNextPage = ref(false);
const hasPreviousPage = ref(false);

/*
|--------------------------------------------------------------------------
| Form
|--------------------------------------------------------------------------
*/

const emptyForm = () => ({
  equipment_id: "",
  name: "",
  category: "",
  description: "",
  location: "",
  manufacturer: "",
  model_number: "",
  serial_number: "",
  purchase_date: "",
  warranty_expiry: "",
  status: "OPERATIONAL",
});

const form = reactive(emptyForm());

/*
|--------------------------------------------------------------------------
| Helpers
|--------------------------------------------------------------------------
*/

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

  if (err.response?.data) {
    const data = err.response.data;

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
  }

  return fallback;
}

/*
|--------------------------------------------------------------------------
| Pagination Information
|--------------------------------------------------------------------------
*/

const totalPages = computed(() => {
  if (totalEquipment.value === 0) {
    return 1;
  }

  return Math.ceil(totalEquipment.value / pageSize);
});

const showingFrom = computed(() => {
  if (totalEquipment.value === 0) {
    return 0;
  }

  return (currentPage.value - 1) * pageSize + 1;
});

const showingTo = computed(() => {
  if (totalEquipment.value === 0) {
    return 0;
  }

  return Math.min(
    currentPage.value * pageSize,
    totalEquipment.value
  );
});

/*
|--------------------------------------------------------------------------
| Fetch Equipment
|--------------------------------------------------------------------------
*/

async function fetchEquipment(page = currentPage.value) {
  loading.value = true;
  error.value = "";

  try {
    const params = new URLSearchParams({ page: String(page) });

    const query = searchQuery.value.trim();

    if (query) {
      params.set("search", query);
    }

    const response = await api.get(
      `/equipment/?${params.toString()}`
    );

    equipmentItems.value = getListData(response);

    totalEquipment.value = response.data?.count ?? equipmentItems.value.length;

    hasNextPage.value = Boolean(response.data?.next);
    hasPreviousPage.value = Boolean(response.data?.previous);

    currentPage.value = page;
  } catch (err) {
    console.error("Failed to load equipment:", err);

    error.value = getErrorMessage(
      err,
      "Unable to load equipment."
    );
  } finally {
    loading.value = false;
  }
}

/*
|--------------------------------------------------------------------------
| Pagination Actions
|--------------------------------------------------------------------------
*/

function goToNextPage() {
  if (!hasNextPage.value || loading.value) {
    return;
  }

  fetchEquipment(currentPage.value + 1);
}

function goToPreviousPage() {
  if (!hasPreviousPage.value || loading.value) {
    return;
  }

  fetchEquipment(currentPage.value - 1);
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

  fetchEquipment(page);
}

/*
|--------------------------------------------------------------------------
| Search
|--------------------------------------------------------------------------
| Search is performed server-side (via the `search` query param) rather
| than by filtering whatever page happens to already be loaded, since
| the equipment list is paginated and a client-side filter would only
| ever see the current page's 10 items. Debounced so we don't fire a
| request on every keystroke.
|--------------------------------------------------------------------------
*/

let searchDebounceTimer = null;

watch(searchQuery, () => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }

  searchDebounceTimer = setTimeout(() => {
    fetchEquipment(1);
  }, 300);
});

onUnmounted(() => {
  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }
});

/*
|--------------------------------------------------------------------------
| Reset Form
|--------------------------------------------------------------------------
*/

function resetForm() {
  Object.assign(form, emptyForm());
}

/*
|--------------------------------------------------------------------------
| Create Equipment
|--------------------------------------------------------------------------
*/

function openCreateModal() {
  editingEquipment.value = null;
  formError.value = "";

  resetForm();

  showFormModal.value = true;
}

/*
|--------------------------------------------------------------------------
| Edit Equipment
|--------------------------------------------------------------------------
*/

function openEditModal(item) {
  editingEquipment.value = item;
  formError.value = "";

  Object.assign(form, {
    equipment_id: item.equipment_id || "",
    name: item.name || "",
    category: item.category || "",
    description: item.description || "",
    location: item.location || "",
    manufacturer: item.manufacturer || "",
    model_number: item.model_number || "",
    serial_number: item.serial_number || "",
    purchase_date: item.purchase_date || "",
    warranty_expiry: item.warranty_expiry || "",
    status: item.status || "OPERATIONAL",
  });

  showFormModal.value = true;
}

/*
|--------------------------------------------------------------------------
| View Equipment
|--------------------------------------------------------------------------
*/

function openViewModal(item) {
  selectedEquipment.value = item;
  showViewModal.value = true;
}

/*
|--------------------------------------------------------------------------
| Edit From View
|--------------------------------------------------------------------------
*/

function editFromView() {
  if (!selectedEquipment.value) {
    return;
  }

  const item = selectedEquipment.value;

  closeViewModal();

  openEditModal(item);
}

/*
|--------------------------------------------------------------------------
| Close Form Modal
|--------------------------------------------------------------------------
*/

function closeFormModal() {
  showFormModal.value = false;
  editingEquipment.value = null;
  formError.value = "";

  resetForm();
}

/*
|--------------------------------------------------------------------------
| Close View Modal
|--------------------------------------------------------------------------
*/

function closeViewModal() {
  showViewModal.value = false;
  selectedEquipment.value = null;
}

/*
|--------------------------------------------------------------------------
| Save Equipment
|--------------------------------------------------------------------------
*/

async function saveEquipment() {
  saving.value = true;
  formError.value = "";

  try {
    const payload = {
      equipment_id: form.equipment_id.trim(),
      name: form.name.trim(),
      category: form.category.trim(),
      description: form.description.trim(),
      location: form.location.trim(),
      manufacturer: form.manufacturer.trim(),
      model_number: form.model_number.trim(),
      serial_number: form.serial_number.trim(),
      purchase_date: form.purchase_date || null,
      warranty_expiry: form.warranty_expiry || null,
      status: form.status,
    };

    if (editingEquipment.value) {
      await api.put(
        `/equipment/${editingEquipment.value.id}/`,
        payload
      );
    } else {
      await api.post(
        "/equipment/",
        payload
      );
    }

    closeFormModal();

    await fetchEquipment(currentPage.value);
  } catch (err) {
    console.error("Failed to save equipment:", err);

    formError.value = getErrorMessage(
      err,
      "Unable to save equipment. Please try again."
    );
  } finally {
    saving.value = false;
  }
}

/*
|--------------------------------------------------------------------------
| Delete Equipment
|--------------------------------------------------------------------------
*/

async function deleteEquipment(item) {
  const confirmed = window.confirm(
    `Are you sure you want to delete "${item.name}"?`
  );

  if (!confirmed) {
    return;
  }

  try {
    await api.delete(`/equipment/${item.id}/`);

    if (
      equipmentItems.value.length === 1 &&
      currentPage.value > 1
    ) {
      await fetchEquipment(currentPage.value - 1);
    } else {
      await fetchEquipment(currentPage.value);
    }

    if (selectedEquipment.value?.id === item.id) {
      closeViewModal();
    }
  } catch (err) {
    console.error("Failed to delete equipment:", err);

    window.alert(
      getErrorMessage(
        err,
        "Unable to delete equipment."
      )
    );
  }
}

/*
|--------------------------------------------------------------------------
| Status Formatting
|--------------------------------------------------------------------------
*/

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

/*
|--------------------------------------------------------------------------
| Initial Load
|--------------------------------------------------------------------------
*/

onMounted(() => {
  fetchEquipment(1);
});
</script>

<template>
  <div class="equipment-page">

    <BackToDashboard />

    <!-- Header -->
    <div class="page-header">
      <div>
        <h1>Equipment</h1>

        <p>
          Manage equipment, assets, locations,
          and maintenance information.
        </p>
      </div>

      <button
        class="add-button"
        type="button"
        @click="openCreateModal"
      >
        + Add Equipment
      </button>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="state-message"
    >
      Loading equipment...
    </div>

    <!-- Error -->
    <div
      v-else-if="error"
      class="error-message"
    >
      <p>{{ error }}</p>

      <button
        class="retry-button"
        type="button"
        @click="fetchEquipment(currentPage)"
      >
        Retry
      </button>
    </div>

    <!-- Equipment Table -->
    <div
      v-else
      class="table-card"
    >

      <div class="table-header">
        <div>
          <h2>Equipment List</h2>

          <p class="total-text">
            Total Equipment:
            {{ totalEquipment }}
          </p>
        </div>

        <input
          v-model="searchQuery"
          type="text"
          class="search-input"
          placeholder="Search equipment..."
        />
      </div>

      <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Equipment ID</th>
              <th>Name</th>
              <th>Category</th>
              <th>Location</th>
              <th>Manufacturer</th>
              <th>Model</th>
              <th>Serial Number</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="item in equipmentItems"
              :key="item.id"
            >
              <td>
                <strong>
                  {{ item.equipment_id || "—" }}
                </strong>
              </td>

              <td>
                {{ item.name || "—" }}
              </td>

              <td>
                {{ item.category || "—" }}
              </td>

              <td>
                {{ item.location || "—" }}
              </td>

              <td>
                {{ item.manufacturer || "—" }}
              </td>

              <td>
                {{ item.model_number || "—" }}
              </td>

              <td>
                {{ item.serial_number || "—" }}
              </td>

              <td>
                <span
                  class="status"
                  :class="getStatusClass(item.status)"
                >
                  {{ formatStatus(item.status) }}
                </span>
              </td>

              <td class="actions-cell">

                <button
                  class="action-button view"
                  type="button"
                  @click="openViewModal(item)"
                >
                  View
                </button>

                <button
                  class="action-button edit"
                  type="button"
                  @click="openEditModal(item)"
                >
                  Edit
                </button>

                <button
                  class="action-button delete"
                  type="button"
                  @click="deleteEquipment(item)"
                >
                  Delete
                </button>

              </td>
            </tr>

            <tr
              v-if="equipmentItems.length === 0"
            >
              <td
                colspan="9"
                class="empty-message"
              >
                No equipment found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div
        v-if="totalEquipment > 0"
        class="pagination-container"
      >
        <div class="pagination-info">
          Showing
          <strong>{{ showingFrom }}</strong>
          –
          <strong>{{ showingTo }}</strong>
          of
          <strong>{{ totalEquipment }}</strong>
          equipment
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

    <!-- =========================================================
         ADD / EDIT MODAL
    ========================================================== -->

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
                editingEquipment
                  ? "Edit Equipment"
                  : "Add Equipment"
              }}
            </h2>

            <p>
              {{
                editingEquipment
                  ? "Update equipment information."
                  : "Enter the equipment information."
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

        <form @submit.prevent="saveEquipment">

          <div class="form-grid">

            <div class="form-group">
              <label for="equipment_id">
                Equipment ID
              </label>

              <input
                id="equipment_id"
                v-model="form.equipment_id"
                type="text"
                placeholder="e.g. EQ-001"
                required
              />
            </div>

            <div class="form-group">
              <label for="equipment_name">
                Equipment Name
              </label>

              <input
                id="equipment_name"
                v-model="form.name"
                type="text"
                placeholder="e.g. Generator"
                required
              />
            </div>

            <div class="form-group">
              <label for="category">
                Category
              </label>

              <input
                id="category"
                v-model="form.category"
                type="text"
                placeholder="e.g. Electrical"
                required
              />
            </div>

            <div class="form-group">
              <label for="location">
                Location
              </label>

              <input
                id="location"
                v-model="form.location"
                type="text"
                placeholder="e.g. Building A"
              />
            </div>

            <div class="form-group">
              <label for="manufacturer">
                Manufacturer
              </label>

              <input
                id="manufacturer"
                v-model="form.manufacturer"
                type="text"
                placeholder="Manufacturer"
              />
            </div>

            <div class="form-group">
              <label for="model_number">
                Model
              </label>

              <input
                id="model_number"
                v-model="form.model_number"
                type="text"
                placeholder="Model number"
              />
            </div>

            <div class="form-group">
              <label for="serial_number">
                Serial Number
              </label>

              <input
                id="serial_number"
                v-model="form.serial_number"
                type="text"
                placeholder="Serial number"
              />
            </div>

            <div class="form-group">
              <label for="status">
                Status
              </label>

              <select
                id="status"
                v-model="form.status"
                required
              >
                <option value="OPERATIONAL">
                  Operational
                </option>

                <option value="UNDER_MAINTENANCE">
                  Under Maintenance
                </option>

                <option value="OUT_OF_SERVICE">
                  Out of Service
                </option>

                <option value="RETIRED">
                  Retired
                </option>
              </select>
            </div>

            <div class="form-group">
              <label for="purchase_date">
                Purchase Date
              </label>

              <input
                id="purchase_date"
                v-model="form.purchase_date"
                type="date"
              />
            </div>

            <div class="form-group">
              <label for="warranty_expiry">
                Warranty Expiry
              </label>

              <input
                id="warranty_expiry"
                v-model="form.warranty_expiry"
                type="date"
              />
            </div>

            <div class="form-group full-width">
              <label for="description">
                Description
              </label>

              <textarea
                id="description"
                v-model="form.description"
                rows="4"
                placeholder="Enter equipment description..."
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
                  : editingEquipment
                    ? "Update Equipment"
                    : "Save Equipment"
              }}
            </button>

          </div>

        </form>
      </div>
    </div>

    <!-- =========================================================
         VIEW MODAL
    ========================================================== -->

    <div
      v-if="showViewModal"
      class="modal-overlay"
      @click.self="closeViewModal"
    >
      <div class="modal view-modal">

        <div class="modal-header">

          <div>
            <h2>Equipment Details</h2>

            <p>
              Complete information about this equipment.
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
          v-if="selectedEquipment"
          class="details-grid"
        >

          <div class="detail-item">
            <span>Equipment ID</span>
            <strong>
              {{ selectedEquipment.equipment_id || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Name</span>
            <strong>
              {{ selectedEquipment.name || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Category</span>
            <strong>
              {{ selectedEquipment.category || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Location</span>
            <strong>
              {{ selectedEquipment.location || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Manufacturer</span>
            <strong>
              {{ selectedEquipment.manufacturer || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Model</span>
            <strong>
              {{ selectedEquipment.model_number || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Serial Number</span>
            <strong>
              {{ selectedEquipment.serial_number || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Status</span>

            <span
              class="status"
              :class="
                getStatusClass(
                  selectedEquipment.status
                )
              "
            >
              {{
                formatStatus(
                  selectedEquipment.status
                )
              }}
            </span>
          </div>

          <div class="detail-item">
            <span>Purchase Date</span>
            <strong>
              {{ selectedEquipment.purchase_date || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Warranty Expiry</span>
            <strong>
              {{ selectedEquipment.warranty_expiry || "—" }}
            </strong>
          </div>

          <div class="detail-item full-width">
            <span>Description</span>

            <p>
              {{
                selectedEquipment.description ||
                "No description provided."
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
            class="edit-large-button"
            @click="editFromView"
          >
            Edit Equipment
          </button>

        </div>

      </div>
    </div>

  </div>
</template>

<style scoped>
.equipment-page {
  padding: 24px;
  width: 100%;
  box-sizing: border-box;
}

/* Header */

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
}

.add-button:hover {
  background: #1d4ed8;
}

/* Table */

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #e5e7eb;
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
}

.search-input:focus {
  border-color: #2563eb;
}

.table-wrapper {
  overflow-x: auto;
}

table {
  width: 100%;
  min-width: 1200px;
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

/* Status */

.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.operational {
  background: #dcfce7;
  color: #166534;
}

.under-maintenance {
  background: #fef3c7;
  color: #92400e;
}

.out-of-service {
  background: #fee2e2;
  color: #991b1b;
}

.retired {
  background: #e5e7eb;
  color: #374151;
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
  font-size: 12px;
  font-weight: 600;
}

.view {
  background: #dbeafe;
  color: #1d4ed8;
}

.view:hover {
  background: #bfdbfe;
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

.state-message {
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

.empty-message {
  padding: 40px;
  text-align: center;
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
  max-width: 820px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-sizing: border-box;
}

.view-modal {
  max-width: 760px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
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

.close-button:hover {
  color: #0f172a;
}

/* Form */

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

.full-width {
  grid-column: 1 / -1;
}

/* Details */

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 13px;
  border-radius: 8px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
}

.detail-item > span:first-child {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
}

.detail-item strong {
  color: #0f172a;
}

.detail-item p {
  margin: 0;
  color: #334155;
  line-height: 1.6;
}

/* Errors */

.form-error {
  margin-top: 18px;
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
}

/* Modal Actions */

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

.cancel-button:hover {
  background: #f9fafb;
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

/* Responsive */

@media (max-width: 800px) {
  .equipment-page {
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