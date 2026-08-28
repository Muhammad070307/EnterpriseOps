<template>
  <div class="equipment-page">

    <!-- Page Header -->
    <div class="page-header">
      <div>
        <h1>Equipment</h1>
        <p>
          Manage company equipment, assignments and maintenance.
        </p>
      </div>

      <button class="add-button" @click="openCreateModal">
        + Add Equipment
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="state-message">
      Loading equipment...
    </div>

    <!-- Error -->
    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Equipment Table -->
    <div v-else class="table-card">

      <div class="table-header">

        <div>
          <h2>Equipment List</h2>
          <p>{{ filteredEquipment.length }} equipment records</p>
        </div>

        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search equipment..."
          class="search-input"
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
              <th>Status</th>
              <th>Assigned Employee</th>
              <th>Next Maintenance</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>

            <tr
              v-for="item in filteredEquipment"
              :key="item.id"
            >

              <td>
                <strong>{{ item.equipment_id }}</strong>
              </td>

              <td>
                {{ item.name }}
              </td>

              <td>
                {{ item.category }}
              </td>

              <td>
                {{ item.location || "—" }}
              </td>

              <td>
                <span
                  class="status"
                  :class="getStatusClass(item.status)"
                >
                  {{ formatStatus(item.status) }}
                </span>
              </td>

              <td>
                {{ getEmployeeName(item.assigned_employee) }}
              </td>

              <td>
                {{ item.next_maintenance_date || "—" }}
              </td>

              <td class="actions">

                <button
                  class="edit-button"
                  @click="openEditModal(item)"
                >
                  Edit
                </button>

                <button
                  class="delete-button"
                  @click="deleteEquipment(item.id)"
                >
                  Delete
                </button>

              </td>

            </tr>

            <tr v-if="filteredEquipment.length === 0">
              <td
                colspan="8"
                class="empty-message"
              >
                No equipment found.
              </td>
            </tr>

          </tbody>

        </table>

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

          <div>
            <h2>
              {{
                editingEquipment
                  ? "Edit Equipment"
                  : "Add Equipment"
              }}
            </h2>

            <p>
              Enter the equipment information below.
            </p>
          </div>

          <button
            class="close-button"
            @click="closeModal"
          >
            ×
          </button>

        </div>

        <form @submit.prevent="saveEquipment">

          <div class="form-grid">

            <div class="form-group">
              <label>Equipment ID</label>

              <input
                v-model="form.equipment_id"
                type="text"
                required
              />
            </div>

            <div class="form-group">
              <label>Name</label>

              <input
                v-model="form.name"
                type="text"
                required
              />
            </div>

            <div class="form-group">
              <label>Category</label>

              <input
                v-model="form.category"
                type="text"
                required
              />
            </div>

            <div class="form-group">
              <label>Manufacturer</label>

              <input
                v-model="form.manufacturer"
                type="text"
              />
            </div>

            <div class="form-group">
              <label>Model Number</label>

              <input
                v-model="form.model_number"
                type="text"
              />
            </div>

            <div class="form-group">
              <label>Serial Number</label>

              <input
                v-model="form.serial_number"
                type="text"
              />
            </div>

            <div class="form-group">
              <label>Location</label>

              <input
                v-model="form.location"
                type="text"
              />
            </div>

            <div class="form-group">
              <label>Status</label>

              <select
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
              <label>Assigned Employee</label>

              <select v-model="form.assigned_employee">

                <option :value="null">
                  Unassigned
                </option>

                <option
                  v-for="employee in employees"
                  :key="employee.id"
                  :value="employee.id"
                >
                  {{ employee.first_name }}
                  {{ employee.last_name }}
                </option>

              </select>

            </div>

            <div class="form-group">
              <label>Purchase Date</label>

              <input
                v-model="form.purchase_date"
                type="date"
              />
            </div>

            <div class="form-group">
              <label>Last Maintenance</label>

              <input
                v-model="form.last_maintenance_date"
                type="date"
              />
            </div>

            <div class="form-group">
              <label>Next Maintenance</label>

              <input
                v-model="form.next_maintenance_date"
                type="date"
              />
            </div>

          </div>

          <div class="form-group">

            <label>Description</label>

            <textarea
              v-model="form.description"
              rows="4"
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
                  : "Save Equipment"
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

const equipment = ref([]);
const employees = ref([]);

const loading = ref(true);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const searchQuery = ref("");

const showModal = ref(false);
const editingEquipment = ref(null);

const form = reactive({
  equipment_id: "",
  name: "",
  category: "",
  description: "",
  serial_number: "",
  manufacturer: "",
  model_number: "",
  location: "",
  purchase_date: "",
  status: "OPERATIONAL",
  assigned_employee: null,
  last_maintenance_date: "",
  next_maintenance_date: "",
});


/* Search */
const filteredEquipment = computed(() => {

  const query = searchQuery.value
    .toLowerCase()
    .trim();

  if (!query) {
    return equipment.value;
  }

  return equipment.value.filter((item) => {

    return (
      item.equipment_id
        ?.toLowerCase()
        .includes(query) ||

      item.name
        ?.toLowerCase()
        .includes(query) ||

      item.category
        ?.toLowerCase()
        .includes(query) ||

      item.location
        ?.toLowerCase()
        .includes(query) ||

      item.status
        ?.toLowerCase()
        .includes(query)
    );

  });

});


/* Fetch Equipment */
async function fetchEquipment() {

  try {

    const response =
      await api.get("/equipment/");

    equipment.value =
      response.data;

  } catch (err) {

    console.error(err);

    error.value =
      "Unable to load equipment.";

  } finally {

    loading.value = false;

  }

}


/* Fetch Employees */
async function fetchEmployees() {

  try {

    const response =
      await api.get("/employees/");

    employees.value =
      response.data;

  } catch (err) {

    console.error(err);

  }

}


/* Employee Name */
function getEmployeeName(employeeId) {

  if (!employeeId) {
    return "Unassigned";
  }

  const employee =
    employees.value.find(
      (item) => item.id === employeeId
    );

  if (!employee) {
    return `Employee #${employeeId}`;
  }

  return `${employee.first_name} ${employee.last_name}`;

}


/* Status formatting */
function formatStatus(status) {

  if (!status) {
    return "";
  }

  return status
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(
      /\b\w/g,
      (letter) => letter.toUpperCase()
    );

}


function getStatusClass(status) {

  if (!status) {
    return "";
  }

  return status
    .toLowerCase()
    .replaceAll("_", "-");

}


/* Reset form */
function resetForm() {

  Object.assign(form, {

    equipment_id: "",
    name: "",
    category: "",
    description: "",
    serial_number: "",
    manufacturer: "",
    model_number: "",
    location: "",
    purchase_date: "",
    status: "OPERATIONAL",
    assigned_employee: null,
    last_maintenance_date: "",
    next_maintenance_date: "",

  });

}


/* Create */
function openCreateModal() {

  editingEquipment.value = null;

  formError.value = "";

  resetForm();

  showModal.value = true;

}


/* Edit */
function openEditModal(item) {

  editingEquipment.value = item;

  formError.value = "";

  Object.assign(form, {

    equipment_id:
      item.equipment_id || "",

    name:
      item.name || "",

    category:
      item.category || "",

    description:
      item.description || "",

    serial_number:
      item.serial_number || "",

    manufacturer:
      item.manufacturer || "",

    model_number:
      item.model_number || "",

    location:
      item.location || "",

    purchase_date:
      item.purchase_date || "",

    status:
      item.status || "OPERATIONAL",

    assigned_employee:
      item.assigned_employee ?? null,

    last_maintenance_date:
      item.last_maintenance_date || "",

    next_maintenance_date:
      item.next_maintenance_date || "",

  });

  showModal.value = true;

}


/* Close modal */
function closeModal() {

  showModal.value = false;

  formError.value = "";

}


/* Save */
async function saveEquipment() {

  saving.value = true;

  formError.value = "";

  try {

    const payload = {
      ...form,
      assigned_employee:
        form.assigned_employee || null,
    };


    if (editingEquipment.value) {

      const response =
        await api.put(
          `/equipment/${editingEquipment.value.id}/`,
          payload
        );

      const index =
        equipment.value.findIndex(
          (item) =>
            item.id ===
            editingEquipment.value.id
        );

      if (index !== -1) {

        equipment.value[index] =
          response.data;

      }

    } else {

      const response =
        await api.post(
          "/equipment/",
          payload
        );

      equipment.value.push(
        response.data
      );

    }

    closeModal();

  } catch (err) {

    console.error(err);

    if (
      err.response?.data?.assigned_employee
    ) {

      formError.value =
        err.response.data.assigned_employee.join(
          " "
        );

    } else {

      formError.value =
        "Unable to save equipment. Please check the information and try again.";

    }

  } finally {

    saving.value = false;

  }

}


/* Delete */
async function deleteEquipment(id) {

  const confirmed =
    window.confirm(
      "Are you sure you want to delete this equipment?"
    );

  if (!confirmed) {
    return;
  }

  try {

    await api.delete(
      `/equipment/${id}/`
    );

    equipment.value =
      equipment.value.filter(
        (item) => item.id !== id
      );

  } catch (err) {

    console.error(err);

    alert(
      "Unable to delete equipment."
    );

  }

}


/* Load data */
onMounted(async () => {

  await Promise.all([
    fetchEquipment(),
    fetchEmployees(),
  ]);

});
</script>

<style scoped>

.equipment-page {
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
}

.page-header p {
  margin-top: 6px;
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

.table-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.06);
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

.table-header p {
  margin: 5px 0 0;
  color: #6b7280;
  font-size: 14px;
}

.search-input {
  width: 260px;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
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

.actions {
  display: flex;
  gap: 6px;
}

.edit-button,
.delete-button {
  border: none;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
}

.edit-button {
  background: #e0e7ff;
  color: #3730a3;
}

.delete-button {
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

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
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
}

.modal-header p {
  color: #6b7280;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  cursor: pointer;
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
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  font: inherit;
}

.form-group textarea {
  resize: vertical;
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

@media (max-width: 700px) {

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

  .equipment-page {
    padding: 16px;
  }

}

</style>