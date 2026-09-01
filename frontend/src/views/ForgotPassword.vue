<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api from "../api/axios";

const router = useRouter();

const email = ref("");
const loading = ref(false);
const successMessage = ref("");
const errorMessage = ref("");

const submitForgotPassword = async () => {
  successMessage.value = "";
  errorMessage.value = "";

  if (!email.value.trim()) {
    errorMessage.value = "Please enter your email address.";
    return;
  }

  loading.value = true;

  try {
    const response = await api.post("/auth/forgot-password/", {
      email: email.value.trim(),
    });

    successMessage.value =
      response.data.detail ||
      "If an account exists with this email, a password reset link has been sent.";

    email.value = "";
  } catch (error) {
    errorMessage.value =
      error.response?.data?.detail ||
      "Unable to process your request. Please try again.";
  } finally {
    loading.value = false;
  }
};

const goToLogin = () => {
  router.push("/login");
};
</script>

<template>
  <div class="forgot-password-page">
    <div class="forgot-password-card">
      <div class="header">
        <h1>Forgot Password?</h1>

        <p>
          Enter the email address associated with your EnterpriseOps account
          and we'll send you a password reset link.
        </p>
      </div>

      <form @submit.prevent="submitForgotPassword">
        <div class="form-group">
          <label for="email">Email Address</label>

          <input
            id="email"
            v-model="email"
            type="email"
            placeholder="Enter your email"
            autocomplete="email"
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
          {{ loading ? "Sending..." : "Send Reset Link" }}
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
.forgot-password-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: #f4f7fb;
}

.forgot-password-card {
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