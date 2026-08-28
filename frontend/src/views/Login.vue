
<template>
  <div class="login-page">

    <!-- Left Side -->
    <div class="login-brand">
      <div>
        <div class="brand-logo">EO</div>

        <h1>EnterpriseOps</h1>

        <p class="brand-subtitle">
          Enterprise Operations Management
        </p>

        <div class="brand-message">
          <h2>Manage your operations with confidence.</h2>

          <p>
            A centralized platform for managing employees,
            inventory, equipment, work orders, incidents,
            and operational reports.
          </p>
        </div>

        <div class="features">
          <div class="feature">
            <span>✓</span>
            <p>Centralized operations management</p>
          </div>

          <div class="feature">
            <span>✓</span>
            <p>Real-time operational visibility</p>
          </div>

          <div class="feature">
            <span>✓</span>
            <p>Secure role-based access</p>
          </div>
        </div>
      </div>

      <p class="copyright">
        © 2026 EnterpriseOps. All rights reserved.
      </p>
    </div>

    <!-- Right Side -->
    <div class="login-area">
      <div class="login-container">

        <!-- Mobile Logo -->
        <div class="mobile-brand">
          <div class="brand-logo">EO</div>

          <div>
            <h1>EnterpriseOps</h1>
            <p>Operations Management</p>
          </div>
        </div>

        <div class="login-header">
          <span>WELCOME BACK</span>

          <h2>Sign in to your account</h2>

          <p>
            Enter your credentials to access the EnterpriseOps
            dashboard.
          </p>
        </div>

        <form @submit.prevent="handleLogin">

          <!-- Username -->
          <div class="form-group">
            <label for="username">
              Username
            </label>

            <input
              id="username"
              v-model="username"
              type="text"
              placeholder="Enter your username"
              autocomplete="username"
              required
            />
          </div>

          <!-- Password -->
          <div class="form-group">
            <label for="password">
              Password
            </label>

            <div class="password-field">
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Enter your password"
                autocomplete="current-password"
                required
              />

              <button
                type="button"
                class="show-password"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? "Hide" : "Show" }}
              </button>
            </div>
          </div>

          <!-- Error -->
          <div
            v-if="error"
            class="error-message"
          >
            {{ error }}
          </div>

          <!-- Submit -->
          <button
            type="submit"
            class="login-button"
            :disabled="loading"
          >
            <span v-if="!loading">
              Sign In
            </span>

            <span v-else>
              Signing in...
            </span>
          </button>
        </form>

        <div class="security-message">
          <span>🔒</span>

          <p>
            Your connection is secured with encrypted authentication.
          </p>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import api from "../api/axios";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const username = ref("");
const password = ref("");

const loading = ref(false);
const error = ref("");

const showPassword = ref(false);

async function handleLogin() {
  if (loading.value) {
    return;
  }

  error.value = "";
  loading.value = true;

  try {
    const response = await api.post("/auth/login/", {
      username: username.value.trim(),
      password: password.value,
    });

    const data = response.data;

    if (!data.access) {
      error.value = "Login failed. No access token was returned.";
      return;
    }

    authStore.setAuth({
    access: data.access,
    refresh: data.refresh || null,
    user: data.user || null,
   });
    await router.push("/dashboard");

  } catch (err) {
    console.error("Login error:", err);

    if (err.response?.status === 401) {
      error.value = "Invalid username or password.";
    } else if (err.response?.data?.detail) {
      error.value = err.response.data.detail;
    } else {
      error.value =
        "Unable to connect to the server. Please try again.";
    }

  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 48% 52%;
  background: #f8fafc;
}

/* LEFT SIDE */

.login-brand {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 55px;
  color: white;
  background: linear-gradient(
    145deg,
    #0f172a,
    #172554,
    #1e3a8a
  );
}

.brand-logo {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  background: #2563eb;
  color: white;
  font-size: 17px;
  font-weight: 800;
}

.login-brand h1 {
  margin: 20px 0 4px;
  font-size: 28px;
}

.brand-subtitle {
  margin: 0;
  color: #cbd5e1;
  font-size: 14px;
}

.brand-message {
  margin-top: 100px;
  max-width: 520px;
}

.brand-message h2 {
  margin: 0;
  font-size: 40px;
  line-height: 1.15;
}

.brand-message p {
  margin-top: 20px;
  color: #cbd5e1;
  font-size: 15px;
  line-height: 1.7;
}

.features {
  margin-top: 35px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.feature {
  display: flex;
  align-items: center;
  gap: 12px;
}

.feature span {
  width: 23px;
  height: 23px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: rgba(37, 99, 235, 0.4);
  color: #bfdbfe;
  font-weight: bold;
}

.feature p {
  margin: 0;
  color: #e2e8f0;
  font-size: 14px;
}

.copyright {
  margin: 0;
  color: #94a3b8;
  font-size: 12px;
}

/* RIGHT SIDE */

.login-area {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  background: white;
}

.login-container {
  width: 100%;
  max-width: 430px;
}

.mobile-brand {
  display: none;
}

.login-header {
  margin-bottom: 32px;
}

.login-header span {
  color: #2563eb;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.3px;
}

.login-header h2 {
  margin: 12px 0 8px;
  color: #0f172a;
  font-size: 31px;
  letter-spacing: -0.8px;
}

.login-header p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
  line-height: 1.6;
}

/* FORM */

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #334155;
  font-size: 13px;
  font-weight: 650;
}

.form-group input {
  width: 100%;
  height: 50px;
  padding: 0 14px;
  border: 1px solid #dbe1e8;
  border-radius: 8px;
  outline: none;
  background: white;
  color: #0f172a;
  font-size: 14px;
  transition: 0.2s;
}

.form-group input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.form-group input::placeholder {
  color: #a1aab8;
}

.password-field {
  position: relative;
}

.password-field input {
  padding-right: 70px;
}

.show-password {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  border: none;
  background: transparent;
  color: #2563eb;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

/* ERROR */

.error-message {
  margin-bottom: 18px;
  padding: 12px 14px;
  border: 1px solid #fecaca;
  border-radius: 8px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 13px;
}

/* BUTTON */

.login-button {
  width: 100%;
  height: 50px;
  border: none;
  border-radius: 8px;
  background: #2563eb;
  color: white;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: 0.2s;
}

.login-button:hover:not(:disabled) {
  background: #1d4ed8;
}

.login-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* SECURITY */

.security-message {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  margin-top: 25px;
  color: #94a3b8;
  font-size: 11px;
  text-align: center;
}

.security-message p {
  margin: 0;
}

/* MOBILE */

@media (max-width: 800px) {
  .login-page {
    display: block;
  }

  .login-brand {
    display: none;
  }

  .login-area {
    min-height: 100vh;
    padding: 30px 20px;
  }

  .mobile-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 55px;
  }

  .mobile-brand .brand-logo {
    width: 42px;
    height: 42px;
  }

  .mobile-brand h1 {
    margin: 0;
    color: #0f172a;
    font-size: 19px;
  }

  .mobile-brand p {
    margin: 3px 0 0;
    color: #64748b;
    font-size: 11px;
  }

  .login-header h2 {
    font-size: 27px;
  }
}

@media (max-width: 420px) {
  .login-area {
    padding: 22px 18px;
  }

  .mobile-brand {
    margin-bottom: 40px;
  }

  .login-header h2 {
    font-size: 25px;
  }
}
</style>
