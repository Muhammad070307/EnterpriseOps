<script setup>
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import api from "../api/axios";

const route = useRoute();
const router = useRouter();

const password = ref("");
const passwordConfirm = ref("");

const loading = ref(false);
const successMessage = ref("");
const errorMessage = ref("");

const uid = computed(() => route.params.uidb64);
const token = computed(() => route.params.token);

const resetPassword = async () => {
  successMessage.value = "";
  errorMessage.value = "";

  if (!password.value || !passwordConfirm.value) {
    errorMessage.value = "Please enter and confirm your new password.";
    return;
  }

  if (password.value.length < 8) {
    errorMessage.value =
      "Password must be at least 8 characters long.";
    return;
  }

  if (password.value !== passwordConfirm.value) {
    errorMessage.value = "Passwords do not match.";
    return;
  }

  if (!uid.value || !token.value) {
    errorMessage.value = "Invalid password reset link.";
    return;
  }

  loading.value = true;

  try {
    const response = await api.post(
      `/auth/reset-password/${uid.value}/${token.value}/`,
      {
        password: password.value,
        password_confirm: passwordConfirm.value,
      }
    );

    successMessage.value =
      response.data.detail ||
      "Your password has been reset successfully.";

    password.value = "";
    passwordConfirm.value = "";

    setTimeout(() => {
      router.push("/login");
    }, 2000);
  } catch (error) {
    errorMessage.value =
      error.response?.data?.detail ||
      "Unable to reset your password. The link may be invalid or expired.";
  } finally {
    loading.value = false;
  }
};

const goToLogin = () => {
  router.push("/login");
};
</script>

<template>
  <div class="reset-password-page">
    <div class="reset-password-card">
      <div class="header">
        <h1>Reset Password</h1>

        <p>
          Enter a new password for your EnterpriseOps account.
        </p>
      </div>

      <form @submit.prevent="resetPassword">
        <div class="form-group">
          <label for="password">New Password</label>

          <input
            id="password"
            v-model="password"
            type="password"
            placeholder="Enter new password"
            autocomplete="new-password"
            :disabled="loading"
          />
        </div>

        <div class="form-group">
          <label for="password-confirm">
            Confirm New Password
          </label>

          <input
            id="password-confirm"
            v-model="passwordConfirm"
            type="password"
            placeholder="Confirm new password"
            autocomplete="new-password"
            :disabled="loading"
          />
        </div>

        <div v-if="errorMessage" class="message error">
          {{ errorMessage }}
        </div>

        <div v-if="successMessage" class="message success">
          {{ successMessage }}
        </div>

        <button type="submit" :disabled="loading">
          {{ loading ? "Resetting..." : "Reset Password" }}
        </button>
      </form>

      <button
        type="button"
        class="back-button"
        @click="goToLogin"
        :disabled="loading"
      >
        ← Back to Login
      </button>
    </div>
  </div>
</template>

<style scoped>
.reset-password-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: #f4f7fb;
}

.reset-password-card {
  width: 100%;
  max-width: 450px;
  padding: 35px;
  background: white;
  border-radius: 14px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
}

.header {
  text-align: center;
  margin-bottom: 28px;
}

.header h1 {
  margin-bottom: 10px;
  font-size: 28px;
}

.header p {
  margin: 0;
  color: #667085;
  line-height: 1.6;
}

.form-group {
  margin-bottom: 18px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
}

.form-group input {
  width: 100%;
  padding: 12px 14px;
  border: 1px solid #d0d5dd;
  border-radius: 8px;
  font-size: 15px;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: #2563eb;
}

button {
  width: 100%;
  padding: 13px;
  border: none;
  border-radius: 8px;
  background: #2563eb;
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.message {
  margin-bottom: 18px;
  padding: 12px;
  border-radius: 8px;
  font-size: 14px;
}

.message.error {
  background: #fef2f2;
  color: #b42318;
}

.message.success {
  background: #ecfdf3;
  color: #027a48;
}

.back-button {
  margin-top: 14px;
  background: transparent;
  color: #2563eb;
}
</style>