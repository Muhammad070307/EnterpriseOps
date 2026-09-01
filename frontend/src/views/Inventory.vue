<template>
  <div class="inventory-page">

    <!-- Back to Dashboard -->
    <BackToDashboard />

    <!-- Header -->
    <div class="page-header">
      <div>
        <div class="eyebrow">
          Asset & Inventory Management
        </div>

        <h1>Inventory</h1>

        <p>
          Manage inventory items, stock levels, suppliers and storage locations.
        </p>
      </div>

      <button
        v-if="canCreate"
        class="add-button"
        type="button"
        @click="openAddModal"
      >
        + Add Inventory Item
      </button>
    </div>

    <!-- Role Banner -->
    <div class="role-banner">
      <div class="role-icon">
        {{ roleInitial }}
      </div>

      <div>
        <strong>{{ roleLabel }}</strong>

        <span>
          {{ roleDescription }}
        </span>
      </div>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="state-message"
    >
      <div class="spinner"></div>
      Loading inventory...
    </div>

    <!-- Error -->
    <div
      v-else-if="error"
      class="error-message page-error"
    >
      <div>
        <strong>Unable to load inventory</strong>
        <span>{{ error }}</span>
      </div>

      <button
        type="button"
        class="retry-button"
        @click="fetchInventory(currentPage)"
      >
        Retry
      </button>
    </div>

    <!-- Main Content -->
    <div v-else>

      <!-- Summary -->
      <div class="summary-grid">

        <div class="summary-card">
          <div class="summary-icon total">
            INV
          </div>

          <div>
            <span>Total Items</span>
            <strong>{{ totalInventory }}</strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon stock">
            ✓
          </div>

          <div>
            <span>In Stock (this page)</span>
            <strong>{{ countStockStatus("IN_STOCK") }}</strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon low">
            !
          </div>

          <div>
            <span>Low Stock (this page)</span>
            <strong>{{ countStockStatus("LOW_STOCK") }}</strong>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon out">
            0
          </div>

          <div>
            <span>Out of Stock (this page)</span>
            <strong>{{ countStockStatus("OUT_OF_STOCK") }}</strong>
          </div>
        </div>

      </div>

      <!-- Inventory Table -->
      <div class="table-card">

        <!-- Table Header -->
        <div class="table-header">

          <div>
            <h2>Inventory Items</h2>

            <p>
              {{ totalInventory }}
              item{{ totalInventory === 1 ? "" : "s" }}
              total
            </p>
          </div>

          <input
            v-model="searchQuery"
            type="text"
            class="search-input"
            placeholder="Search inventory..."
          />

        </div>

        <!-- Table -->
        <div class="table-wrapper">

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

                <!-- Item Code -->
                <td>
                  <div class="item-code">
                    {{ item.item_code }}
                  </div>
                </td>

                <!-- Name -->
                <td>
                  <div class="title-cell">
                    <strong>
                      {{ item.name }}
                    </strong>

                    <span>
                      {{ truncate(item.description, 50) }}
                    </span>
                  </div>
                </td>

                <!-- Category -->
                <td>
                  {{ item.category || "—" }}
                </td>

                <!-- Quantity -->
                <td>
                  <strong>
                    {{ item.quantity }}
                  </strong>
                </td>

                <!-- Unit -->
                <td>
                  {{ item.unit || "—" }}
                </td>

                <!-- Stock Status -->
                <td>
                  <span
                    class="stock-badge"
                    :class="getStockStatusClass(item.stock_status)"
                  >
                    {{ formatStockStatus(item.stock_status) }}
                  </span>
                </td>

                <!-- Location -->
                <td>
                  <span
                    v-if="item.storage_location"
                    class="reference-value"
                  >
                    {{ item.storage_location }}
                  </span>

                  <span
                    v-else
                    class="muted"
                  >
                    Unassigned
                  </span>
                </td>

                <!-- Supplier -->
                <td>
                  <span
                    v-if="item.supplier"
                    class="reference-value"
                  >
                    {{ item.supplier }}
                  </span>

                  <span
                    v-else
                    class="muted"
                  >
                    Not specified
                  </span>
                </td>

                <!-- Active Status -->
                <td>
                  <span
                    class="active-badge"
                    :class="item.is_active ? 'active' : 'inactive'"
                  >
                    {{ item.is_active ? "Active" : "Inactive" }}
                  </span>
                </td>

                <!-- Actions -->
                <td>
                  <div class="actions">

                    <button
                      type="button"
                      class="action-button view"
                      @click="viewItem(item)"
                    >
                      View
                    </button>

                    <button
                      v-if="canEdit"
                      type="button"
                      class="action-button edit"
                      @click="editItem(item)"
                    >
                      Edit
                    </button>

                    <button
                      v-if="canDelete"
                      type="button"
                      class="action-button delete"
                      @click="deleteItem(item)"
                    >
                      Delete
                    </button>

                    <span
                      v-if="!canEdit && !canDelete"
                      class="no-action"
                    >
                      View only
                    </span>

                  </div>
                </td>

              </tr>

              <!-- Empty Search -->
              <tr
                v-if="inventoryItems.length === 0"
              >
                <td
                  colspan="10"
                  class="empty-message"
                >
                  <div class="empty-icon">
                    INV
                  </div>

                  <strong>
                    No inventory items found
                  </strong>

                  <span>
                    Try changing your search criteria.
                  </span>
                </td>
              </tr>

            </tbody>

          </table>

        </div>

        <!-- Pagination -->
        <div
          v-if="totalInventory > 0"
          class="pagination-container"
        >
          <div class="pagination-info">
            Showing
            <strong>{{ showingFrom }}</strong>
            –
            <strong>{{ showingTo }}</strong>
            of
            <strong>{{ totalInventory }}</strong>
            items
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

    <!-- =========================================================
         ADD / EDIT MODAL
    ========================================================== -->

    <div
      v-if="showFormModal"
      class="modal-overlay"
      @click.self="closeFormModal"
    >

      <div class="modal">

        <!-- Modal Header -->
        <div class="modal-header">

          <div>
            <div class="modal-eyebrow">
              {{ editingItem ? "UPDATE" : "CREATE" }}
            </div>

            <h2>
              {{
                editingItem
                  ? "Edit Inventory Item"
                  : "Add Inventory Item"
              }}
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
            type="button"
            class="close-button"
            @click="closeFormModal"
          >
            ×
          </button>

        </div>

        <!-- Technician Notice -->
        <div
          v-if="isTechnician && editingItem"
          class="permission-notice"
        >
          <strong>Technician mode</strong>

          <span>
            You have view-only access to inventory records.
            Inventory changes are controlled by management.
          </span>
        </div>

        <!-- Form -->
        <form @submit.prevent="saveItem">

          <div class="form-grid">

            <!-- Item Code -->
            <div class="form-group">

              <label for="item_code">
                Item Code
              </label>

              <input
                id="item_code"
                v-model="form.item_code"
                type="text"
                placeholder="e.g. INV-001"
                required
                :disabled="!canEditItemCode"
              />

              <small v-if="!canEditItemCode">
                Item code cannot be changed by your role.
              </small>

            </div>

            <!-- Name -->
            <div class="form-group">

              <label for="name">
                Item Name
              </label>

              <input
                id="name"
                v-model="form.name"
                type="text"
                placeholder="e.g. Laptop"
                required
                :disabled="!canEdit"
              />

            </div>

            <!-- Category -->
            <div class="form-group">

              <label for="category">
                Category
              </label>

              <input
                id="category"
                v-model="form.category"
                type="text"
                placeholder="e.g. Electronics"
                required
                :disabled="!canEdit"
              />

            </div>

            <!-- Quantity -->
            <div class="form-group">

              <label for="quantity">
                Quantity
              </label>

              <input
                id="quantity"
                v-model.number="form.quantity"
                type="number"
                min="0"
                required
                :disabled="!canEdit"
              />

            </div>

            <!-- Minimum Stock -->
            <div class="form-group">

              <label for="minimum_stock_level">
                Minimum Stock Level
              </label>

              <input
                id="minimum_stock_level"
                v-model.number="form.minimum_stock_level"
                type="number"
                min="0"
                required
                :disabled="!canEdit"
              />

            </div>

            <!-- Unit -->
            <div class="form-group">

              <label for="unit">
                Unit
              </label>

              <input
                id="unit"
                v-model="form.unit"
                type="text"
                placeholder="piece"
                required
                :disabled="!canEdit"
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
                :disabled="!canEdit"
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
                :disabled="!canEdit"
              />

            </div>

            <!-- Stock Status -->
            <div class="form-group">

              <label for="stock_status">
                Stock Status
              </label>

              <select
                id="stock_status"
                v-model="form.stock_status"
                required
                :disabled="!canEdit"
              >
                <option value="IN_STOCK">
                  In Stock
                </option>

                <option value="LOW_STOCK">
                  Low Stock
                </option>

                <option value="OUT_OF_STOCK">
                  Out of Stock
                </option>
              </select>

            </div>

            <!-- Active -->
            <div class="form-group checkbox-group">

              <label>
                <input
                  v-model="form.is_active"
                  type="checkbox"
                  :disabled="!canEdit"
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
                :disabled="!canEdit"
              ></textarea>

            </div>

          </div>

          <!-- Form Error -->
          <div
            v-if="formError"
            class="form-error"
          >
            <strong>Unable to save</strong>

            <span>
              {{ formError }}
            </span>
          </div>

          <!-- Modal Actions -->
          <div class="modal-actions">

            <button
              type="button"
              class="cancel-button"
              @click="closeFormModal"
            >
              Cancel
            </button>

            <button
              v-if="canEdit"
              type="submit"
              class="save-button"
              :disabled="saving"
            >
              {{
                saving
                  ? "Saving..."
                  : editingItem
                    ? "Update Item"
                    : "Add Item"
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

        <!-- Header -->
        <div class="modal-header">

          <div>
            <div class="modal-eyebrow">
              INVENTORY DETAILS
            </div>

            <h2>
              Inventory Item Details
            </h2>

            <p>
              View complete inventory information.
            </p>
          </div>

          <button
            type="button"
            class="close-button"
            @click="closeViewModal"
          >
            ×
          </button>

        </div>

        <!-- Details -->
        <div
          v-if="selectedItem"
          class="details-grid"
        >

          <div class="detail-item">
            <span>Item Code</span>

            <strong>
              {{ selectedItem.item_code }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Name</span>

            <strong>
              {{ selectedItem.name }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Category</span>

            <strong>
              {{ selectedItem.category || "—" }}
            </strong>
          </div>

          <div class="detail-item">
            <span>Quantity</span>

            <strong>
              {{ selectedItem.quantity }}
              {{ selectedItem.unit }}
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
              :class="
                getStockStatusClass(
                  selectedItem.stock_status
                )
              "
            >
              {{
                formatStockStatus(
                  selectedItem.stock_status
                )
              }}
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

            <span
              class="active-badge"
              :class="
                selectedItem.is_active
                  ? 'active'
                  : 'inactive'
              "
            >
              {{
                selectedItem.is_active
                  ? "Active"
                  : "Inactive"
              }}
            </span>
          </div>

          <div class="detail-item full-width">
            <span>Description</span>

            <p>
              {{
                selectedItem.description ||
                "No description provided."
              }}
            </p>
          </div>

        </div>

        <!-- View Actions -->
        <div class="modal-actions">

          <button
            type="button"
            class="cancel-button"
            @click="closeViewModal"
          >
            Close
          </button>

          <button
            v-if="canEdit"
            type="button"
            class="edit-large-button"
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
import {
  computed,
  onMounted,
  onUnmounted,
  reactive,
  ref,
  watch
} from "vue";

import BackToDashboard from "../components/BackToDashboard.vue";

import api from "../api/axios";

import { useAuthStore } from "../stores/auth";


/* =========================================================
   AUTH
========================================================= */

const authStore = useAuthStore();

const role = computed(() => {
  return authStore.user?.role || "";
});

const isAdmin = computed(() => {
  return role.value === "ADMIN";
});

const isManager = computed(() => {
  return role.value === "MANAGER";
});

const isSupervisor = computed(() => {
  return role.value === "SUPERVISOR";
});

const isTechnician = computed(() => {
  return role.value === "TECHNICIAN";
});


/* =========================================================
   ROLE INFORMATION
========================================================= */

const roleLabel = computed(() => {

  switch (role.value) {

    case "ADMIN":
      return "Administrator";

    case "MANAGER":
      return "Manager";

    case "SUPERVISOR":
      return "Supervisor";

    case "TECHNICIAN":
      return "Technician";

    default:
      return "User";

  }

});


const roleDescription = computed(() => {

  switch (role.value) {

    case "ADMIN":
      return "Full inventory management access.";

    case "MANAGER":
      return "Manage inventory, stock levels and suppliers.";

    case "SUPERVISOR":
      return "Manage operational inventory records.";

    case "TECHNICIAN":
      return "View inventory items and stock information.";

    default:
      return "Limited inventory access.";

  }

});


const roleInitial = computed(() => {

  return roleLabel.value.charAt(0);

});


/* =========================================================
   PERMISSIONS
========================================================= */

/*
 * Inventory creation.
 *
 * Management roles can create inventory.
 */
const canCreate = computed(() => {

  return (
    isAdmin.value ||
    isManager.value ||
    isSupervisor.value
  );

});


/*
 * Inventory editing.
 *
 * Technicians are view-only.
 */
const canEdit = computed(() => {

  return (
    isAdmin.value ||
    isManager.value ||
    isSupervisor.value
  );

});


/*
 * Inventory deletion.
 *
 * Keep deletion restricted to Admin and Manager.
 */
const canDelete = computed(() => {

  return (
    isAdmin.value ||
    isManager.value
  );

});


/*
 * Item code is treated as an identifier.
 *
 * It can be created but not changed during
 * normal editing.
 */
const canEditItemCode = computed(() => {

  return (
    isAdmin.value ||
    !editingItem.value
  );

});


/* =========================================================
   STATE
========================================================= */

const inventoryItems = ref([]);

const loading = ref(false);

const saving = ref(false);

const error = ref("");

const formError = ref("");

const searchQuery = ref("");

const showFormModal = ref(false);

const showViewModal = ref(false);

const editingItem = ref(null);

const selectedItem = ref(null);


/* =========================================================
   PAGINATION
========================================================= */

const currentPage = ref(1);
const totalInventory = ref(0);
const pageSize = 10;

const hasNextPage = ref(false);
const hasPreviousPage = ref(false);


const totalPages = computed(() => {

  if (totalInventory.value === 0) {
    return 1;
  }

  return Math.ceil(totalInventory.value / pageSize);

});

const showingFrom = computed(() => {

  if (totalInventory.value === 0) {
    return 0;
  }

  return (currentPage.value - 1) * pageSize + 1;

});

const showingTo = computed(() => {

  if (totalInventory.value === 0) {
    return 0;
  }

  return Math.min(
    currentPage.value * pageSize,
    totalInventory.value
  );

});


/* =========================================================
   FORM
========================================================= */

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

  is_active: true

});


const form = reactive(
  emptyForm()
);


/* =========================================================
   FETCH INVENTORY
========================================================= */

async function fetchInventory(page = currentPage.value) {

  loading.value = true;

  error.value = "";

  try {

    const params = new URLSearchParams({ page: String(page) });

    const query = searchQuery.value.trim();

    if (query) {
      params.set("search", query);
    }

    const response =
      await api.get(
        `/inventory/?${params.toString()}`
      );

    if (
      Array.isArray(
        response.data
      )
    ) {

      inventoryItems.value =
        response.data;

      totalInventory.value =
        inventoryItems.value.length;

      hasNextPage.value = false;
      hasPreviousPage.value = false;

    }

    else if (
      Array.isArray(
        response.data?.results
      )
    ) {

      inventoryItems.value =
        response.data.results;

      totalInventory.value =
        response.data?.count ??
        inventoryItems.value.length;

      hasNextPage.value =
        Boolean(response.data?.next);

      hasPreviousPage.value =
        Boolean(response.data?.previous);

    }

    else {

      inventoryItems.value = [];

      totalInventory.value = 0;

      hasNextPage.value = false;
      hasPreviousPage.value = false;

    }

    currentPage.value = page;

  }

  catch (err) {

    console.error(
      "Failed to load inventory:",
      err
    );

    error.value =
      getErrorMessage(
        err,
        "Failed to load inventory items."
      );

  }

  finally {

    loading.value = false;

  }

}


/* =========================================================
   PAGINATION ACTIONS
========================================================= */

function goToNextPage() {

  if (!hasNextPage.value || loading.value) {
    return;
  }

  fetchInventory(currentPage.value + 1);

}

function goToPreviousPage() {

  if (!hasPreviousPage.value || loading.value) {
    return;
  }

  fetchInventory(currentPage.value - 1);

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

  fetchInventory(page);

}


/* =========================================================
   SEARCH
========================================================= */

/*
 * Search is performed server-side (via the `search` query
 * param) since the inventory list is paginated and a
 * client-side filter would only ever see the current page's
 * items. Debounced so we don't fire a request per keystroke.
 */

let searchDebounceTimer = null;

watch(searchQuery, () => {

  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }

  searchDebounceTimer = setTimeout(() => {
    fetchInventory(1);
  }, 300);

});

onUnmounted(() => {

  if (searchDebounceTimer) {
    clearTimeout(searchDebounceTimer);
  }

});


/* =========================================================
   OPEN ADD MODAL
========================================================= */

function openAddModal() {

  if (!canCreate.value) {

    return;

  }

  editingItem.value = null;

  formError.value = "";

  Object.assign(
    form,
    emptyForm()
  );

  showFormModal.value = true;

}


/* =========================================================
   EDIT ITEM
========================================================= */

function editItem(item) {

  if (!canEdit.value) {

    return;

  }

  editingItem.value = item;

  formError.value = "";

  Object.assign(
    form,
    {

      item_code:
        item.item_code || "",

      name:
        item.name || "",

      category:
        item.category || "",

      description:
        item.description || "",

      quantity:
        item.quantity ?? 0,

      minimum_stock_level:
        item.minimum_stock_level ?? 0,

      unit:
        item.unit || "piece",

      storage_location:
        item.storage_location || "",

      supplier:
        item.supplier || "",

      stock_status:
        item.stock_status ||
        "IN_STOCK",

      is_active:
        item.is_active ?? true

    }
  );

  showFormModal.value = true;

}


/* =========================================================
   SAVE ITEM
========================================================= */

async function saveItem() {

  if (!canEdit.value) {

    formError.value =
      "You do not have permission to modify inventory.";

    return;

  }

  saving.value = true;

  formError.value = "";

  try {

    const payload = {

      /*
       * Item code is included on creation.
       *
       * During editing we intentionally omit it
       * because it is treated as an identifier.
       */
    };

    if (!editingItem.value) {

      payload.item_code =
        form.item_code;

    }

    payload.name =
      form.name;

    payload.category =
      form.category;

    payload.description =
      form.description;

    payload.quantity =
      form.quantity;

    payload.minimum_stock_level =
      form.minimum_stock_level;

    payload.unit =
      form.unit;

    payload.storage_location =
      form.storage_location;

    payload.supplier =
      form.supplier;

    payload.stock_status =
      form.stock_status;

    payload.is_active =
      form.is_active;


    /*
     * CREATE
     */
    if (!editingItem.value) {

      await api.post(
        "/inventory/",
        payload
      );

    }


    /*
     * UPDATE
     */
    else {

      await api.patch(
        `/inventory/${editingItem.value.id}/`,
        payload
      );

    }


    closeFormModal();

    await fetchInventory(currentPage.value);

  }

  catch (err) {

    console.error(
      "Failed to save inventory item:",
      err
    );

    formError.value =
      getErrorMessage(
        err,
        "Failed to save inventory item."
      );

  }

  finally {

    saving.value = false;

  }

}


/* =========================================================
   VIEW ITEM
========================================================= */

function viewItem(item) {

  selectedItem.value = item;

  showViewModal.value = true;

}


/* =========================================================
   EDIT FROM VIEW
========================================================= */

function editFromView() {

  if (!selectedItem.value) {

    return;

  }

  if (!canEdit.value) {

    return;

  }

  const item =
    selectedItem.value;

  closeViewModal();

  editItem(item);

}


/* =========================================================
   DELETE ITEM
========================================================= */

async function deleteItem(item) {

  if (!canDelete.value) {

    return;

  }

  const confirmed =
    window.confirm(
      `Are you sure you want to delete "${item.name}"?`
    );

  if (!confirmed) {

    return;

  }

  try {

    await api.delete(
      `/inventory/${item.id}/`
    );

    if (
      inventoryItems.value.length === 1 &&
      currentPage.value > 1
    ) {

      await fetchInventory(currentPage.value - 1);

    } else {

      await fetchInventory(currentPage.value);

    }

    if (selectedItem.value?.id === item.id) {

      closeViewModal();

    }

  }

  catch (err) {

    console.error(
      "Failed to delete inventory item:",
      err
    );

    window.alert(
      getErrorMessage(
        err,
        "Failed to delete inventory item."
      )
    );

  }

}


/* =========================================================
   CLOSE FORM MODAL
========================================================= */

function closeFormModal() {

  showFormModal.value = false;

  editingItem.value = null;

  formError.value = "";

  Object.assign(
    form,
    emptyForm()
  );

}


/* =========================================================
   CLOSE VIEW MODAL
========================================================= */

function closeViewModal() {

  showViewModal.value = false;

  selectedItem.value = null;

}


/* =========================================================
   STOCK COUNT
========================================================= */

/*
 * NOTE: this only counts items in the currently loaded page
 * (see labels in the summary cards). Getting an accurate
 * count across the entire inventory would require a
 * dedicated aggregate endpoint from the backend.
 */
function countStockStatus(status) {

  return inventoryItems.value.filter(
    (item) =>
      item.stock_status === status
  ).length;

}


/* =========================================================
   STOCK STATUS FORMAT
========================================================= */

function formatStockStatus(status) {

  switch (status) {

    case "IN_STOCK":
      return "In Stock";

    case "LOW_STOCK":
      return "Low Stock";

    case "OUT_OF_STOCK":
      return "Out of Stock";

    default:
      return status || "Unknown";

  }

}


/* =========================================================
   STOCK STATUS CLASS
========================================================= */

function getStockStatusClass(status) {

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

}


/* =========================================================
   TRUNCATE
========================================================= */

function truncate(value, length) {

  if (!value) {

    return "No description";

  }

  if (value.length <= length) {

    return value;

  }

  return (
    value.substring(0, length) +
    "..."
  );

}


/* =========================================================
   ERROR MESSAGE
========================================================= */

function getErrorMessage(
  err,
  fallback = "Something went wrong."
) {

  const data =
    err.response?.data;


  if (!data) {

    return (
      err.message ||
      fallback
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

      }

      else if (
        typeof value === "object" &&
        value !== null
      ) {

        messages.push(
          `${field}: ${JSON.stringify(value)}`
        );

      }

      else {

        messages.push(
          `${field}: ${value}`
        );

      }

    }
  );


  return (
    messages.join(" ") ||
    fallback
  );

}


/* =========================================================
   INITIAL LOAD
========================================================= */

onMounted(() => {

  fetchInventory(1);

});
</script>


<style scoped>

.inventory-page {
  padding: 28px;
  min-height: 100vh;
}


/* =========================================================
   HEADER
========================================================= */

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
  font-weight: 750;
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
  transition: 0.2s;
  box-shadow:
    0 4px 12px
    rgba(37, 99, 235, 0.18);
}

.add-button:hover {
  background: #1d4ed8;
  transform: translateY(-1px);
}


/* =========================================================
   ROLE BANNER
========================================================= */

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

.role-banner strong {
  display: block;
  color: #1e3a8a;
  font-size: 14px;
}

.role-banner span {
  display: block;
  color: #4b5563;
  font-size: 12px;
  margin-top: 2px;
}


/* =========================================================
   SUMMARY
========================================================= */

.summary-grid {
  display: grid;
  grid-template-columns:
    repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.summary-card {
  background: white;
  padding: 18px;
  border-radius: 12px;
  box-shadow:
    0 2px 10px
    rgba(0, 0, 0, 0.06);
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
  font-size: 12px;
  font-weight: 800;
}

.summary-icon.total {
  background: #eef2ff;
  color: #4338ca;
}

.summary-icon.stock {
  background: #dcfce7;
  color: #166534;
}

.summary-icon.low {
  background: #fef3c7;
  color: #92400e;
}

.summary-icon.out {
  background: #fee2e2;
  color: #991b1b;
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


/* =========================================================
   TABLE
========================================================= */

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
  gap: 20px;
  margin-bottom: 18px;
}

.table-header h2 {
  margin: 0;
  font-size: 18px;
  color: #111827;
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
  font: inherit;
  outline: none;
}

.search-input:focus {
  border-color: #2563eb;
  box-shadow:
    0 0 0 3px
    rgba(37, 99, 235, 0.08);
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
  font-size: 12px;
  color: #6b7280;
  background: #f9fafb;
  font-weight: 700;
}

td {
  font-size: 13px;
  color: #374151;
}

tbody tr:hover {
  background: #fafafa;
}

.item-code {
  font-weight: 750;
  color: #1d4ed8;
}

.title-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
  max-width: 230px;
  white-space: normal;
}

.title-cell strong {
  color: #111827;
}

.title-cell span {
  color: #9ca3af;
  font-size: 11px;
}

.reference-value {
  color: #374151;
}

.muted {
  color: #9ca3af;
}


/* =========================================================
   BADGES
========================================================= */

.stock-badge,
.active-badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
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
  color: #991b1b;
}

.active {
  background: #dcfce7;
  color: #166534;
}

.inactive {
  background: #e5e7eb;
  color: #374151;
}


/* =========================================================
   ACTIONS
========================================================= */

.actions {
  display: flex;
  align-items: center;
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

.action-button.view {
  background: #e0f2fe;
  color: #0369a1;
}

.action-button.view:hover {
  background: #bae6fd;
}

.action-button.edit {
  background: #fef3c7;
  color: #92400e;
}

.action-button.edit:hover {
  background: #fde68a;
}

.action-button.delete {
  background: #fee2e2;
  color: #991b1b;
}

.action-button.delete:hover {
  background: #fecaca;
}

.no-action {
  color: #9ca3af;
  font-size: 11px;
}


/* =========================================================
   STATES
========================================================= */

.state-message {
  background: white;
  border-radius: 12px;
  padding: 60px;
  text-align: center;
  color: #6b7280;
  box-shadow:
    0 2px 10px
    rgba(0, 0, 0, 0.06);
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
  border-radius: 9px;
  padding: 13px 15px;
  background: #fee2e2;
  color: #991b1b;
}

.page-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.page-error strong,
.page-error span {
  display: block;
}

.page-error span {
  font-size: 13px;
  margin-top: 3px;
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


/* =========================================================
   EMPTY
========================================================= */

.empty-message {
  text-align: center;
  padding: 55px !important;
  color: #6b7280;
}

.empty-message strong,
.empty-message span {
  display: block;
}

.empty-message span {
  margin-top: 5px;
  font-size: 12px;
}

.empty-icon {
  width: 45px;
  height: 45px;
  margin: 0 auto 10px;
  border-radius: 10px;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-weight: 800;
}


/* =========================================================
   PAGINATION
========================================================= */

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


/* =========================================================
   MODAL
========================================================= */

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
  max-width: 850px;
  max-height: 92vh;
  overflow-y: auto;
  background: white;
  border-radius: 14px;
  padding: 25px;
  box-shadow:
    0 20px 50px
    rgba(0, 0, 0, 0.18);
}

.view-modal {
  max-width: 750px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 20px;
}

.modal-header h2 {
  margin: 0;
  color: #111827;
}

.modal-header p {
  margin: 5px 0 0;
  color: #6b7280;
  font-size: 13px;
}

.close-button {
  border: none;
  background: transparent;
  color: #6b7280;
  font-size: 29px;
  line-height: 1;
  cursor: pointer;
}

.close-button:hover {
  color: #111827;
}


/* =========================================================
   PERMISSION NOTICE
========================================================= */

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

.permission-notice strong {
  font-size: 13px;
}


/* =========================================================
   FORM
========================================================= */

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
  font-size: 13px;
  font-weight: 700;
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
  box-shadow:
    0 0 0 3px
    rgba(37, 99, 235, 0.08);
}

.form-group input:disabled,
.form-group select:disabled,
.form-group textarea:disabled {
  background: #f3f4f6;
  color: #6b7280;
  cursor: not-allowed;
}

.form-group textarea {
  resize: vertical;
}

.form-group small {
  color: #9ca3af;
  font-size: 10px;
}

.full-width {
  grid-column: 1 / -1;
}


/* =========================================================
   CHECKBOX
========================================================= */

.checkbox-group {
  justify-content: center;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-group input {
  width: auto;
}


/* =========================================================
   FORM ERROR
========================================================= */

.form-error {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 12px;
  border-radius: 8px;
  background: #fee2e2;
  color: #991b1b;
  margin-top: 4px;
  font-size: 12px;
}

.form-error strong {
  font-size: 13px;
}


/* =========================================================
   MODAL BUTTONS
========================================================= */

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid #e5e7eb;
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
  padding: 10px 20px;
  border-radius: 7px;
  cursor: pointer;
  font-weight: 700;
}

.save-button:hover,
.edit-large-button:hover {
  background: #1d4ed8;
}

.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}


/* =========================================================
   DETAILS
========================================================= */

.details-grid {
  display: grid;
  grid-template-columns:
    repeat(2, 1fr);
  gap: 14px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 13px;
  background: #f9fafb;
  border-radius: 8px;
}

.detail-item > span:first-child {
  font-size: 11px;
  color: #6b7280;
  font-weight: 600;
}

.detail-item strong {
  color: #111827;
}

.detail-item p {
  margin: 0;
  color: #374151;
  line-height: 1.6;
}


/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 1000px) {

  .summary-grid {
    grid-template-columns:
      repeat(2, 1fr);
  }

}


@media (max-width: 750px) {

  .inventory-page {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
  }

  .table-header {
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

}


@media (max-width: 500px) {

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .modal {
    padding: 18px;
  }

  .modal-actions {
    flex-direction: column-reverse;
  }

  .modal-actions button {
    width: 100%;
  }

}

</style>