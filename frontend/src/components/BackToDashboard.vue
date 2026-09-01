
<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const role = computed(() => authStore.user?.role);

function goToDashboard() {
  switch (role.value) {
    case "ADMIN":
      router.push("/admin-dashboard");
      break;

    case "MANAGER":
      router.push("/manager-dashboard");
      break;

    case "SUPERVISOR":
      router.push("/supervisor-dashboard");
      break;

    case "TECHNICIAN":
      router.push("/technician-dashboard");
      break;

    default:
      router.push("/dashboard");
  }
}
</script>

<template>
  <div class="back-container">
    <button
      type="button"
      class="back-button"
      @click="goToDashboard"
    >
      <span class="arrow">&larr;</span>
      <span>Back to Dashboard</span>
    </button>
  </div>
</template>

<style scoped>
.back-container {
  margin-bottom: 20px;
}

.back-button {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 10px 16px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition:
    background-color 0.2s ease,
    border-color 0.2s ease,
    transform 0.2s ease;
}

.back-button:hover {
  border-color: var(--primary);
  color: var(--primary);
  transform: translateX(-2px);
}

.arrow {
  font-size: 18px;
  line-height: 1;
}
</style>
