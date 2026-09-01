<script setup>
import { computed, onMounted, ref } from "vue";
import api from "../api/axios";
import { useAuthStore } from "../stores/auth";
import BackToDashboard from "../components/BackToDashboard.vue";

const authStore = useAuthStore();

const users = ref([]);
const loading = ref(false);
const saving = ref(false);
const error = ref("");
const success = ref("");

const showModal = ref(false);
const editingUser = ref(null);

const form = ref({
  username: "",
  email: "",
  first_name: "",
  last_name: "",
  role: "TECHNICIAN",
  password: "",
});

const roles = [
  "ADMIN",
  "MANAGER",
  "SUPERVISOR",
  "TECHNICIAN",
];

const userRole = computed(() => authStore.user?.role || "");

async function fetchUsers() {
  loading.value = true;
  error.value = "";

  try {
    const response = await api.get("/users/");

    users.value = Array.isArray(response.data)
      ? response.data
      : response.data.results || [];
  } catch (err) {
    console.error("Failed to load users:", err);

    if (err.response?.status === 403) {
      error.value = "You do not have permission to manage users.";
    } else {
      error.value = "Unable to load users.";
    }
  } finally {
    loading.value = false;
  }
}

function openCreateModal() {
  editingUser.value = null;

  form.value = {
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    role: "TECHNICIAN",
    password: "",
  };

  error.value = "";
  success.value = "";
  showModal.value = true;
}

function openEditModal(user) {
  editingUser.value = user;

  form.value = {
    username: user.username || "",
    email: user.email || "",
    first_name: user.first_name || "",
    last_name: user.last_name || "",
    role: user.role || "TECHNICIAN",
    password: "",
  };

  error.value = "";
  success.value = "";
  showModal.value = true;
}

function closeModal() {
  if (!saving.value) {
    showModal.value = false;
  }
}

async function saveUser() {
  saving.value = true;
  error.value = "";
  success.value = "";

  try {
    if (editingUser.value) {
      const payload = {
        username: form.value.username,
        email: form.value.email,
        first_name: form.value.first_name,
        last_name: form.value.last_name,
        role: form.value.role,
      };

      await api.put(
        `/users/${editingUser.value.id}/`,
        payload
      );

      success.value = "User updated successfully.";
    } else {
      const payload = {
        username: form.value.username,
        email: form.value.email,
        first_name: form.value.first_name,
        last_name: form.value.last_name,
        role: form.value.role,
        password: form.value.password,
      };

      await api.post("/users/", payload);

      success.value = "User created successfully.";
    }

    showModal.value = false;
    await fetchUsers();
  } catch (err) {
    console.error("Failed to save user:", err);

    const data = err.response?.data;

    if (data && typeof data === "object") {
      const messages = Object.entries(data)
        .map(([field, message]) => `${field}: ${message}`)
        .join(" | ");

      error.value = messages || "Unable to save user.";
    } else {
      error.value = "Unable to save user.";
    }
  } finally {
    saving.value = false;
  }
}

async function deleteUser(user) {
  const confirmed = window.confirm(
    `Are you sure you want to delete "${user.username}"?`
  );

  if (!confirmed) {
    return;
  }

  error.value = "";
  success.value = "";

  try {
    await api.delete(`/users/${user.id}/`);

    success.value = "User deleted successfully.";

    await fetchUsers();
  } catch (err) {
    console.error("Failed to delete user:", err);
    error.value = "Unable to delete user.";
  }
}

onMounted(() => {
  fetchUsers();
});
</script>

<template>
  <div class="users-page">

    <BackToDashboard />

    <div class="page-header">
      <div>
        <span class="eyebrow">USER MANAGEMENT</span>

        <h1>Users</h1>

        <p>
          Manage EnterpriseOps users, roles and access.
        </p>
      </div>

      <button
        class="add-button"
        type="button"
        @click="openCreateModal"
      >
        + Add User
      </button>
    </div>

    <div v-if="success" class="alert success">
      {{ success }}
    </div>

    <div v-if="error" class="alert error">
      {{ error }}
    </div>

    <section class="users-card">

      <div class="card-header">
        <div>
          <h2>System Users</h2>
          <p>
            {{ users.length }} user{{ users.length === 1 ? "" : "s" }}
            registered.
          </p>
        </div>

        <button
          class="refresh-button"
          type="button"
          @click="fetchUsers"
        >
          Refresh
        </button>
      </div>

      <div v-if="loading" class="loading">
        Loading users...
      </div>

      <div v-else-if="users.length === 0" class="empty">
        <div class="empty-icon">👤</div>

        <h3>No users found</h3>

        <p>
          Create your first EnterpriseOps user.
        </p>

        <button
          class="add-button"
          type="button"
          @click="openCreateModal"
        >
          + Add User
        </button>
      </div>

      <div v-else class="table-wrapper">

        <table>
          <thead>
            <tr>
              <th>User</th>
              <th>Email</th>
              <th>Role</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="user in users"
              :key="user.id"
            >
              <td>
                <div class="user-cell">
                  <div class="avatar">
                    {{
                      (
                        user.first_name ||
                        user.username ||
                        "U"
                      )
                        .charAt(0)
                        .toUpperCase()
                    }}
                  </div>

                  <div>
                    <strong>
                      {{
                        [user.first_name, user.last_name]
                          .filter(Boolean)
                          .join(" ") ||
                        user.username
                      }}
                    </strong>

                    <span>
                      @{{ user.username }}
                    </span>
                  </div>
                </div>
              </td>

              <td>
                {{ user.email || "—" }}
              </td>

              <td>
                <span
                  class="role-badge"
                  :class="user.role?.toLowerCase()"
                >
                  {{ user.role }}
                </span>
              </td>

              <td>
                <div class="actions">

                  <button
                    class="edit-button"
                    type="button"
                    @click="openEditModal(user)"
                  >
                    Edit
                  </button>

                  <button
                    class="delete-button"
                    type="button"
                    @click="deleteUser(user)"
                  >
                    Delete
                  </button>

                </div>
              </td>
            </tr>
          </tbody>
        </table>

      </div>

    </section>

    <!-- Create / Edit Modal -->
    <div
      v-if="showModal"
      class="modal-overlay"
      @click.self="closeModal"
    >
      <div class="modal">

        <div class="modal-header">
          <div>
            <span class="eyebrow">
              {{ editingUser ? "EDIT USER" : "NEW USER" }}
            </span>

            <h2>
              {{ editingUser ? "Edit User" : "Add User" }}
            </h2>
          </div>

          <button
            class="close-button"
            type="button"
            @click="closeModal"
          >
            ×
          </button>
        </div>

        <form @submit.prevent="saveUser">

          <div class="form-grid">

            <div class="form-group">
              <label>Username</label>

              <input
                v-model="form.username"
                type="text"
                required
                placeholder="Username"
              />
            </div>

            <div class="form-group">
              <label>Email</label>

              <input
                v-model="form.email"
                type="email"
                required
                placeholder="user@example.com"
              />
            </div>

            <div class="form-group">
              <label>First Name</label>

              <input
                v-model="form.first_name"
                type="text"
                placeholder="First name"
              />
            </div>

            <div class="form-group">
              <label>Last Name</label>

              <input
                v-model="form.last_name"
                type="text"
                placeholder="Last name"
              />
            </div>

            <div class="form-group">
              <label>Role</label>

              <select v-model="form.role">
                <option
                  v-for="role in roles"
                  :key="role"
                  :value="role"
                >
                  {{ role }}
                </option>
              </select>
            </div>

            <div
              v-if="!editingUser"
              class="form-group"
            >
              <label>Password</label>

              <input
                v-model="form.password"
                type="password"
                required
                placeholder="Temporary password"
              />
            </div>

          </div>

          <div class="modal-actions">

            <button
              type="button"
              class="cancel-button"
              :disabled="saving"
              @click="closeModal"
            >
              Cancel
            </button>

            <button
              type="submit"
              class="save-button"
              :disabled="saving"
            >
              {{ saving ? "Saving..." : "Save User" }}
            </button>

          </div>

        </form>

      </div>
    </div>

  </div>
</template>

<style scoped>
.users-page {
  min-height: 100vh;
  padding: 30px;
  background: var(--bg-primary);
  color: var(--text-primary);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 20px;
  margin-bottom: 25px;
}

.eyebrow {
  display: block;
  margin-bottom: 7px;
  color: var(--primary);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.2px;
}

.page-header h1 {
  margin: 0;
  font-size: 30px;
  font-weight: 800;
}

.page-header p {
  margin: 6px 0 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.add-button,
.save-button {
  border: none;
  border-radius: 8px;
  padding: 11px 16px;
  background: var(--primary);
  color: white;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.add-button:hover,
.save-button:hover {
  opacity: 0.9;
}

.users-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
}

.card-header h2 {
  margin: 0;
  font-size: 17px;
}

.card-header p {
  margin: 5px 0 0;
  color: var(--text-secondary);
  font-size: 12px;
}

.refresh-button {
  border: 1px solid var(--border-color);
  border-radius: 7px;
  padding: 8px 12px;
  background: var(--bg-tertiary);
  color: var(--text-primary);
  cursor: pointer;
  font-weight: 600;
}

.alert {
  padding: 12px 15px;
  margin-bottom: 15px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
}

.alert.success {
  background: #dcfce7;
  color: #166534;
}

.alert.error {
  background: #fee2e2;
  color: #991b1b;
}

.loading,
.empty {
  padding: 60px 20px;
  text-align: center;
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 40px;
  margin-bottom: 10px;
}

.empty h3 {
  margin: 0 0 6px;
  color: var(--text-primary);
}

.empty p {
  margin: 0 0 18px;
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
  padding: 16px 20px;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
  font-size: 13px;
}

th {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 11px;
}

.user-cell strong,
.user-cell span {
  display: block;
}

.user-cell strong {
  font-size: 13px;
}

.user-cell span {
  margin-top: 3px;
  color: var(--text-secondary);
  font-size: 11px;
}

.avatar {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  font-weight: 700;
}

.role-badge {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 800;
}

.role-badge.admin {
  background: #dbeafe;
  color: #1d4ed8;
}

.role-badge.manager {
  background: #ede9fe;
  color: #6d28d9;
}

.role-badge.supervisor {
  background: #fef3c7;
  color: #92400e;
}

.role-badge.technician {
  background: #dcfce7;
  color: #166534;
}

.actions {
  display: flex;
  gap: 7px;
}

.edit-button,
.delete-button {
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 11px;
  font-weight: 700;
}

.edit-button {
  border: 1px solid var(--border-color);
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.delete-button {
  border: 1px solid #fecaca;
  background: #fff1f2;
  color: #dc2626;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: rgba(0, 0, 0, 0.55);
}

.modal {
  width: min(650px, 100%);
  max-height: 90vh;
  overflow-y: auto;
  background: var(--bg-secondary);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: 14px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 22px;
  border-bottom: 1px solid var(--border-color);
}

.modal-header h2 {
  margin: 0;
  font-size: 20px;
}

.close-button {
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 27px;
  cursor: pointer;
}

form {
  padding: 22px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.form-group label {
  font-size: 12px;
  font-weight: 700;
}

.form-group input,
.form-group select {
  width: 100%;
  box-sizing: border-box;
  padding: 11px 12px;
  border: 1px solid var(--border-color);
  border-radius: 7px;
  background: var(--bg-tertiary);
  color: var(--text-primary);
  outline: none;
}

.form-group input:focus,
.form-group select:focus {
  border-color: var(--primary);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 25px;
}

.cancel-button {
  padding: 10px 15px;
  border: 1px solid var(--border-color);
  border-radius: 7px;
  background: var(--bg-tertiary);
  color: var(--text-primary);
  cursor: pointer;
  font-weight: 600;
}

@media (max-width: 700px) {
  .users-page {
    padding: 20px 15px;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .actions {
    flex-direction: column;
  }
}
</style>
