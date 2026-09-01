
<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const role = computed(() => {
  return authStore.user?.role || "";
});

const isAdmin = computed(() => role.value === "ADMIN");

const canManageEmployees = computed(() => {
  return [
    "ADMIN",
    "MANAGER",
    "SUPERVISOR",
  ].includes(role.value);
});

const dashboardPath = computed(() => {
  switch (role.value) {
    case "ADMIN":
      return "/admin-dashboard";

    case "MANAGER":
      return "/manager-dashboard";

    case "SUPERVISOR":
      return "/supervisor-dashboard";

    case "TECHNICIAN":
      return "/technician-dashboard";

    default:
      return "/dashboard";
  }
});

const logout = () => {
  authStore.logout();
  router.push("/login");
};
</script>

<template>
  <aside class="sidebar">

    <!-- Brand -->
    <div class="logo">

      <div class="logo-icon">
        EO
      </div>

      <div class="logo-text">
        <h2>EnterpriseOps</h2>
        <span>Operations Management</span>
      </div>

    </div>

    <!-- Navigation -->
    <nav class="navigation">

      <router-link
        :to="dashboardPath"
        class="nav-item"
      >
        <span class="nav-icon">▦</span>
        <span>Dashboard</span>
      </router-link>

      <!-- ADMIN -->
      <template v-if="isAdmin">

        <router-link
          to="/users"
          class="nav-item"
        >
          <span class="nav-icon">♙</span>
          <span>User Management</span>
        </router-link>

      </template>

      <!-- Employees -->
      <router-link
        v-if="canManageEmployees"
        to="/employees"
        class="nav-item"
      >
        <span class="nav-icon">♙</span>
        <span>Employees</span>
      </router-link>

      <!-- Inventory -->
      <router-link
        to="/inventory"
        class="nav-item"
      >
        <span class="nav-icon">▣</span>
        <span>Inventory</span>
      </router-link>

      <!-- Equipment -->
      <router-link
        to="/equipment"
        class="nav-item"
      >
        <span class="nav-icon">⚙</span>
        <span>Equipment</span>
      </router-link>

      <!-- Work Orders -->
      <router-link
        to="/work-orders"
        class="nav-item"
      >
        <span class="nav-icon">⚒</span>
        <span>Work Orders</span>
      </router-link>

      <!-- Incidents -->
      <router-link
        to="/incidents"
        class="nav-item"
      >
        <span class="nav-icon">!</span>
        <span>Incidents</span>
      </router-link>

      <!-- Reports -->
      <router-link
        to="/reports"
        class="nav-item"
      >
        <span class="nav-icon">▥</span>
        <span>Reports</span>
      </router-link>

    </nav>

    <!-- Bottom -->
    <div class="sidebar-bottom">

      <div class="role-display">
        <span class="role-label">
          CURRENT ROLE
        </span>

        <strong>
          {{ role }}
        </strong>
      </div>

      <button
        class="logout-button"
        type="button"
        @click="logout"
      >
        <span>↪</span>
        Logout
      </button>

    </div>

  </aside>
</template>

<style scoped>
.sidebar {
  width: 250px;
  min-height: 100vh;

  background: var(--sidebar-bg);
  color: white;

  display: flex;
  flex-direction: column;

  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;

  z-index: 100;

  border-right: 1px solid var(--sidebar-border);

  transition:
    background-color 0.25s ease,
    border-color 0.25s ease;
}

.logo {
  min-height: 80px;

  display: flex;
  align-items: center;

  gap: 12px;

  padding: 18px 20px;

  border-bottom: 1px solid var(--sidebar-border);
}

.logo-icon {
  width: 42px;
  height: 42px;

  flex-shrink: 0;

  border-radius: 10px;

  background: var(--primary);

  display: flex;
  align-items: center;
  justify-content: center;

  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.5px;
}

.logo-text h2 {
  margin: 0;

  font-size: 16px;
  font-weight: 700;
}

.logo-text span {
  display: block;

  margin-top: 3px;

  color: #94a3b8;

  font-size: 10px;
}

.navigation {
  padding: 18px 12px;

  display: flex;
  flex-direction: column;

  gap: 5px;

  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;

  gap: 12px;

  padding: 11px 14px;

  color: var(--sidebar-text);

  text-decoration: none;

  border-radius: 8px;

  font-size: 13px;
  font-weight: 500;

  transition: 0.2s;
}

.nav-item:hover {
  background: #1f2937;
  color: white;
}

.nav-item.router-link-active {
  background: var(--primary);
  color: white;
  font-weight: 650;
}

.nav-icon {
  width: 20px;

  display: flex;
  justify-content: center;

  font-size: 16px;
  font-weight: 700;
}

.sidebar-bottom {
  margin-top: auto;

  padding: 14px 12px;

  border-top: 1px solid var(--sidebar-border);
}

.role-display {
  padding: 10px 14px;
  margin-bottom: 8px;
}

.role-label {
  display: block;

  color: #64748b;

  font-size: 9px;
  font-weight: 700;

  letter-spacing: 1px;
}

.role-display strong {
  display: block;

  margin-top: 3px;

  color: #cbd5e1;

  font-size: 11px;
}

.logout-button {
  width: 100%;

  display: flex;
  align-items: center;

  gap: 12px;

  padding: 11px 14px;

  border: none;
  border-radius: 8px;

  background: transparent;

  color: var(--sidebar-text);

  text-align: left;

  cursor: pointer;

  font-size: 13px;

  transition: 0.2s;
}

.logout-button:hover {
  background: #1f2937;
  color: white;
}

@media (max-width: 700px) {
  .sidebar {
    width: 220px;

    transform: translateX(-100%);

    transition: transform 0.25s ease;
  }
}
</style>
