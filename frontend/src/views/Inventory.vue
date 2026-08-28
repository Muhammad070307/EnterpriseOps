<template>
  <div class="inventory-page">
    <!-- Header -->
    <div class="page-header">
      <div>
        <h1>Inventory</h1>
        <p>Manage inventory items, stock levels, and suppliers.</p>
      </div>

      <button class="add-button" @click="openAddModal">
        + Add Inventory Item
      </button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="state-message">
      Loading inventory...
    </div>

    <!-- Error -->
    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <!-- Empty State -->
    <div v-else-if="inventoryItems.length === 0" class="empty-state">
      <h3>No inventory items found</h3>
      <p>Click the "+ Add Inventory Item" button to create your first item.</p>
    </div>

    <!-- Inventory Table -->
    <div v-else class="table-container">
      <table>
        <thead>
          <tr>
            <th>Item Code</th>
            <th>Name</th>
            <th>Category</th>
            <th>Quantity</th>
            <th>Unit</th>
            <th>Stock Status</th>
            <th>Location</th>
            <th>Supplier</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="item in inventoryItems"
            :key="item.id"
          >
            <td>{{ item.item_code }}</td>

            <td>
              <strong>{{ item.name }}</strong>
            </td>

            <td>{{ item.category }}</td>

            <td>{{ item.quantity }}</td>

            <td>{{ item.unit }}</td>

            <td>
              <span
                class="stock-badge"
                :class="getStockStatusClass(item.stock_status)"
              >
                {{ formatStockStatus(item.stock_status) }}
              </span>
            </td>

            <td>
              {{ item.storage_location || "—" }}
            </td>

            <td>
              {{ item.supplier || "—" }}
            </td>

            <td>
              <span
                class="active-badge"
                :class="item.is_active ? 'active' : 'inactive'"
              >
                {{ item.is_active ? "Active" : "Inactive" }}
              </span>
            </td>

            <td>
              <div class="actions">
                <button
                  class="view-button"
                  @click="viewItem(item)"
                >
                  View
                </button>

                <button
                  class="edit-button"
                  @click="editItem(item)"
                >
                  Edit
                </button>

                <button
                  class="delete-button"
                  @click="deleteItem(item)"
                >
                  Delete
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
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
              {{ editingItem ? "Edit Inventory Item" : "Add Inventory Item" }}
            </h2>

            <p>
              {{
                editingItem
                  ? "Update the inventory item details."
                  : "Enter the details for the new inventory item."
              }}
            </p>
          </div>

          <button
            class="close-button"
            @click="closeFormModal"
          >
            ×
          </button>
        </div>

        <form @submit.prevent="saveItem">
          <div class="form-grid">

            <!-- Item Code -->
            <div class="form-group">
              <label for="item_code">
                Item Code <span>*</span>
              </label>

              <input
                id="item_code"
                v-model="form.item_code"
                type="text"
                placeholder="e.g. INV-001"
                required
              />
            </div>

            <!-- Name -->
            <div class="form-group">
              <label for="name">
                Item Name <span>*</span>
              </label>

              <input
                id="name"
                v-model="form.name"
                type="text"
                placeholder="e.g. Laptop"
                required
              />
            </div>

            <!-- Category -->
            <div class="form-group">
              <label for="category">
                Category <span>*</span>
              </label>

              <input
                id="category"
                v-model="form.category"
                type="text"
                placeholder="e.g. Electronics"
                required
              />
            </div>

            <!-- Quantity -->
            <div class="form-group">
              <label for="quantity">
                Quantity <span>*</span>
              </label>

              <input
                id="quantity"
                v-model.number="form.quantity"
                type="number"
                min="0"
                required
              />
            </div>

            <!-- Minimum Stock -->
            <div class="form-group">
              <label for="minimum_stock_level">
                Minimum Stock Level <span>*</span>
              </label>

              <input
                id="minimum_stock_level"
                v-model.number="form.minimum_stock_level"
                type="number"
                min="0"
                required
              />
            </div>

            <!-- Unit -->
            <div class="form-group">
              <label for="unit">
                Unit <span>*</span>
              </label>

              <input
                id="unit"
                v-model="form.unit"
                type="text"
                placeholder="piece"
                required
              />
            </div>

            <!-- Storage Location -->
            <div class="form-group">
              <label for="storage_location">
                Storage Location
              </label>

              <input
                id="storage_location"
                v-model="form.storage_location"
                type="text"
                placeholder="e.g. Store A"
              />
            </div>

            <!-- Supplier -->
            <div class="form-group">
              <label for="supplier">
                Supplier
              </label>

              <input
                id="supplier"
                v-model="form.supplier"
                type="text"
                placeholder="e.g. ABC Supplies"
              />
            </div>

            <!-- Stock Status -->
            <div class="form-group">
              <label for="stock_status">
                Stock Status <span>*</span>
              </label>

              <select
                id="stock_status"
                v-model="form.stock_status"
                required
              >
                <option value="IN_STOCK">In Stock</option>
                <option value="LOW_STOCK">Low Stock</option>
                <option value="OUT_OF_STOCK">Out of Stock</option>
              </select>
            </div>

            <!-- Active -->
            <div class="form-group checkbox-group">
              <label>
                <input
                  v-model="form.is_active"
                  type="checkbox"
                />

                Active Inventory Item
              </label>
            </div>

            <!-- Description -->
            <div class="form-group full-width">
              <label for="description">
                Description
              </label>

              <textarea
                id="description"
                v-model="form.description"
                rows="4"
                placeholder="Enter item description..."
              ></textarea>
            </div>
          </div>

          <!-- Form Error -->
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
              @click="closeFormModal"
            >
              Cancel
            </button>

            <button
              type="submit"
              class="save-button"
              :disabled="saving"
            >
              {{ saving ? "Saving..." : editingItem ? "Update Item" : "Add Item" }}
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
            <h2>Inventory Item Details</h2>
            <p>View complete inventory information.</p>
          </div>

          <button
            class="close-button"
            @click="closeViewModal"
          >
            ×
          </button>
        </div>

        <div
          v-if="selectedItem"
          class="details-grid"
        >
          <div class="detail-item">
            <span>Item Code</span>
            <strong>{{ selectedItem.item_code }}</strong>
          </div>

          <div class="detail-item">
            <span>Name</span>
            <strong>{{ selectedItem.name }}</strong>
          </div>

          <div class="detail-item">
            <span>Category</span>
            <strong>{{ selectedItem.category }}</strong>
          </div>

          <div class="detail-item">
            <span>Quantity</span>
            <strong>
              {{ selectedItem.quantity }} {{ selectedItem.unit }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Minimum Stock Level</span>
            <strong>
              {{ selectedItem.minimum_stock_level }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Stock Status</span>

            <span
              class="stock-badge"
              :class="getStockStatusClass(selectedItem.stock_status)"
            >
              {{ formatStockStatus(selectedItem.stock_status) }}
            </span>
          </div>

          <div class="detail-item">
            <span>Storage Location</span>
            <strong>
              {{ selectedItem.storage_location || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Supplier</span>
            <strong>
              {{ selectedItem.supplier || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Status</span>

            <strong>
              {{ selectedItem.is_active ? "Active" : "Inactive" }}
            </strong>
          </div>

          <div class="detail-item full-width">
            <span>Description</span>

            <p>
              {{ selectedItem.description || "No description provided." }}
            </p>
          </div>
        </div>

        <div class="modal-actions">
          <button
            class="cancel-button"
            @click="closeViewModal"
          >
            Close
          </button>

          <button
            class="edit-button large-button"
            @click="editFromView"
          >
            Edit Item
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import axios from "axios";

/*
|--------------------------------------------------------------------------
| State
|--------------------------------------------------------------------------
*/

const inventoryItems = ref([]);

const loading = ref(false);
const saving = ref(false);

const error = ref("");
const formError = ref("");

const showFormModal = ref(false);
const showViewModal = ref(false);

const editingItem = ref(null);
const selectedItem = ref(null);

/*
|--------------------------------------------------------------------------
| Form
|--------------------------------------------------------------------------
*/

const emptyForm = () => ({
  item_code: "",
  name: "",
  category: "",
  description: "",
  quantity: 0,
  minimum_stock_level: 0,
  unit: "piece",
  storage_location: "",
  supplier: "",
  stock_status: "IN_STOCK",
  is_active: true,
});

const form = reactive(emptyForm());

/*
|--------------------------------------------------------------------------
| API
|--------------------------------------------------------------------------
*/

const API_URL = "http://127.0.0.1:8000/api/inventory/";

/*
|--------------------------------------------------------------------------
| Authentication
|--------------------------------------------------------------------------
*/

const getAuthHeaders = () => {
  const token =
    localStorage.getItem("access") ||
    localStorage.getItem("access_token") ||
    localStorage.getItem("token");

  if (!token) {
    return {};
  }

  return {
    Authorization: `Bearer ${token}`,
  };
};

/*
|--------------------------------------------------------------------------
| Load Inventory
|--------------------------------------------------------------------------
*/

const fetchInventory = async () => {
  loading.value = true;
  error.value = "";

  try {
    const response = await axios.get(API_URL, {
      headers: getAuthHeaders(),
    });

    inventoryItems.value = response.data;
  } catch (err) {
    console.error("Failed to load inventory:", err);

    if (err.response?.status === 401) {
      error.value =
        "Your session has expired or you are not authenticated. Please log in again.";
    } else {
      error.value =
        err.response?.data?.detail ||
        "Failed to load inventory items.";
    }
  } finally {
    loading.value = false;
  }
};

/*
|--------------------------------------------------------------------------
| Open Add Modal
|--------------------------------------------------------------------------
*/

const openAddModal = () => {
  editingItem.value = null;
  formError.value = "";

  Object.assign(form, emptyForm());

  showFormModal.value = true;
};

/*
|--------------------------------------------------------------------------
| Edit Item
|--------------------------------------------------------------------------
*/

const editItem = (item) => {
  editingItem.value = item;
  formError.value = "";

  Object.assign(form, {
    item_code: item.item_code || "",
    name: item.name || "",
    category: item.category || "",
    description: item.description || "",
    quantity: item.quantity ?? 0,
    minimum_stock_level: item.minimum_stock_level ?? 0,
    unit: item.unit || "piece",
    storage_location: item.storage_location || "",
    supplier: item.supplier || "",
    stock_status: item.stock_status || "IN_STOCK",
    is_active: item.is_active ?? true,
  });

  showFormModal.value = true;
};

/*
|--------------------------------------------------------------------------
| Save Item
|--------------------------------------------------------------------------
*/

const saveItem = async () => {
  saving.value = true;
  formError.value = "";

  try {
    const payload = {
      item_code: form.item_code,
      name: form.name,
      category: form.category,
      description: form.description,
      quantity: form.quantity,
      minimum_stock_level: form.minimum_stock_level,
      unit: form.unit,
      storage_location: form.storage_location,
      supplier: form.supplier,
      stock_status: form.stock_status,
      is_active: form.is_active,
    };

    if (editingItem.value) {
      await axios.put(
        `${API_URL}${editingItem.value.id}/`,
        payload,
        {
          headers: getAuthHeaders(),
        }
      );
    } else {
      await axios.post(
        API_URL,
        payload,
        {
          headers: getAuthHeaders(),
        }
      );
    }

    closeFormModal();

    await fetchInventory();
  } catch (err) {
    console.error("Failed to save inventory item:", err);

    if (err.response?.status === 401) {
      formError.value =
        "You are not authenticated. Please log in again.";
    } else if (err.response?.data) {
      formError.value =
        typeof err.response.data === "object"
          ? Object.entries(err.response.data)
              .map(([field, messages]) => {
                const message = Array.isArray(messages)
                  ? messages.join(", ")
                  : messages;

                return `${field}: ${message}`;
              })
              .join(" | ")
          : "Failed to save inventory item.";
    } else {
      formError.value = "Failed to save inventory item.";
    }
  } finally {
    saving.value = false;
  }
};

/*
|--------------------------------------------------------------------------
| View Item
|--------------------------------------------------------------------------
*/

const viewItem = (item) => {
  selectedItem.value = item;
  showViewModal.value = true;
};

/*
|--------------------------------------------------------------------------
| Edit From View
|--------------------------------------------------------------------------
*/

const editFromView = () => {
  if (!selectedItem.value) {
    return;
  }

  const item = selectedItem.value;

  closeViewModal();

  editItem(item);
};

/*
|--------------------------------------------------------------------------
| Delete Item
|--------------------------------------------------------------------------
*/

const deleteItem = async (item) => {
  const confirmed = window.confirm(
    `Are you sure you want to delete "${item.name}"?`
  );

  if (!confirmed) {
    return;
  }

  try {
    await axios.delete(
      `${API_URL}${item.id}/`,
      {
        headers: getAuthHeaders(),
      }
    );

    await fetchInventory();
  } catch (err) {
    console.error("Failed to delete inventory item:", err);

    if (err.response?.status === 401) {
      alert("You are not authenticated. Please log in again.");
    } else {
      alert(
        err.response?.data?.detail ||
          "Failed to delete inventory item."
      );
    }
  }
};

/*
|--------------------------------------------------------------------------
| Close Form Modal
|--------------------------------------------------------------------------
*/

const closeFormModal = () => {
  showFormModal.value = false;
  editingItem.value = null;
  formError.value = "";

  Object.assign(form, emptyForm());
};

/*
|--------------------------------------------------------------------------
| Close View Modal
|--------------------------------------------------------------------------
*/

const closeViewModal = () => {
  showViewModal.value = false;
  selectedItem.value = null;
};

/*
|--------------------------------------------------------------------------
| Stock Status
|--------------------------------------------------------------------------
*/

const formatStockStatus = (status) => {
  switch (status) {
    case "IN_STOCK":
      return "In Stock";

    case "LOW_STOCK":
      return "Low Stock";

    case "OUT_OF_STOCK":
      return "Out of Stock";

    default:
      return status;
  }
};

const getStockStatusClass = (status) => {
  switch (status) {
    case "IN_STOCK":
      return "stock-in";

    case "LOW_STOCK":
      return "stock-low";

    case "OUT_OF_STOCK":
      return "stock-out";

    default:
      return "";
  }
};

/*
|--------------------------------------------------------------------------
| Initial Load
|--------------------------------------------------------------------------
*/

onMounted(() => {
  fetchInventory();
});
</script>

<style scoped>
.inventory-page {
  padding: 24px;
  width: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-header h1 {
  margin: 0 0 6px;
  font-size: 28px;
}

.page-header p {
  margin: 0;
  color: #6b7280;
}

.add-button,
.save-button {
  border: none;
  border-radius: 8px;
  padding: 11px 18px;
  cursor: pointer;
  font-weight: 600;
}

.add-button {
  background: #2563eb;
  color: white;
}

.add-button:hover,
.save-button:hover {
  opacity: 0.9;
}

.table-container {
  background: white;
  border-radius: 12px;
  overflow-x: auto;
  border: 1px solid #e5e7eb;
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 1100px;
}

th,
td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid #e5e7eb;
}

th {
  background: #f9fafb;
  font-size: 13px;
  color: #4b5563;
}

td {
  font-size: 14px;
}

.actions {
  display: flex;
  gap: 6px;
}

.actions button {
  border: none;
  border-radius: 6px;
  padding: 7px 10px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
}

.view-button {
  background: #e0f2fe;
  color: #0369a1;
}

.edit-button {
  background: #fef3c7;
  color: #92400e;
}

.delete-button {
  background: #fee2e2;
  color: #b91c1c;
}

.large-button {
  padding: 10px 18px;
  border: none;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 600;
}

.stock-badge,
.active-badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.stock-in {
  background: #dcfce7;
  color: #166534;
}

.stock-low {
  background: #fef3c7;
  color: #92400e;
}

.stock-out {
  background: #fee2e2;
  color: #b91c1c;
}

.active {
  background: #dcfce7;
  color: #166534;
}

.inactive {
  background: #e5e7eb;
  color: #374151;
}

.state-message,
.empty-state,
.error-message {
  padding: 40px;
  text-align: center;
  border-radius: 10px;
}

.empty-state {
  background: #f9fafb;
}

.error-message,
.form-error {
  color: #b91c1c;
  background: #fee2e2;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal {
  background: white;
  width: 100%;
  max-width: 800px;
  max-height: 90vh;
  overflow-y: auto;
  border-radius: 14px;
  padding: 24px;
}

.view-modal {
  max-width: 700px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.modal-header h2 {
  margin: 0 0 5px;
}

.modal-header p {
  margin: 0;
  color: #6b7280;
}

.close-button {
  border: none;
  background: transparent;
  font-size: 28px;
  cursor: pointer;
  color: #6b7280;
}

.form-grid,
.details-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.form-group label {
  font-weight: 600;
  font-size: 14px;
}

.form-group label span {
  color: #dc2626;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #d1d5db;
  border-radius: 7px;
  padding: 10px 12px;
  font-size: 14px;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #2563eb;
}

.full-width {
  grid-column: 1 / -1;
}

.checkbox-group {
  justify-content: center;
}

.checkbox-group label {
  display: flex;
  gap: 8px;
  align-items: center;
}

.form-error {
  margin-top: 18px;
  padding: 12px;
  border-radius: 7px;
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
  border-radius: 7px;
  padding: 10px 18px;
  cursor: pointer;
  font-weight: 600;
}

.save-button {
  background: #2563eb;
  color: white;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
}

.detail-item span:first-child {
  font-size: 12px;
  color: #6b7280;
}

.detail-item p {
  margin: 0;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .form-grid,
  .details-grid {
    grid-template-columns: 1fr;
  }

  .full-width {
    grid-column: auto;
  }
}
</style>