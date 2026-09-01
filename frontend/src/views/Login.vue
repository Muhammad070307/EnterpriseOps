<template>
  <div class="login-page">

    <!-- =====================================================
         BRAND PANEL
    ====================================================== -->
    <aside class="brand-panel">

      <div class="brand-content">

        <!-- BRAND -->
        <div class="brand">
          <div class="brand-logo">
            EO
          </div>

          <div class="brand-text">
            <h1>EnterpriseOps</h1>
            <p>Enterprise Operations Management</p>
          </div>
        </div>

        <!-- HERO MESSAGE -->
        <div class="brand-hero">

          <span class="brand-eyebrow">
            OPERATIONS PLATFORM
          </span>

          <h2>
            Manage your operations
            <span>with confidence.</span>
          </h2>

          <p>
            EnterpriseOps gives your organization one centralized
            platform to manage people, equipment, inventory,
            work orders, incidents, and operational performance.
          </p>

        </div>

        <!-- FEATURES -->
        <div class="feature-list">

          <div class="feature-item">
            <div class="feature-icon">
              ✓
            </div>

            <div>
              <strong>Centralized Management</strong>
              <span>
                Keep your operational data organized in one place.
              </span>
            </div>
          </div>

          <div class="feature-item">
            <div class="feature-icon">
              ✓
            </div>

            <div>
              <strong>Real-time Visibility</strong>
              <span>
                Monitor operational activities and performance.
              </span>
            </div>
          </div>

          <div class="feature-item">
            <div class="feature-icon">
              ✓
            </div>

            <div>
              <strong>Role-based Security</strong>
              <span>
                Every user gets access based on their responsibility.
              </span>
            </div>
          </div>

        </div>

      </div>

      <!-- COPYRIGHT -->
      <div class="brand-footer">
        <span>
          © 2026 EnterpriseOps
        </span>

        <span>
          Secure Operations Management
        </span>
      </div>

    </aside>


    <!-- =====================================================
         LOGIN PANEL
    ====================================================== -->
    <main class="login-panel">

      <div class="login-container">

        <!-- MOBILE BRAND -->
        <div class="mobile-brand">

          <div class="brand-logo">
            EO
          </div>

          <div>
            <h1>EnterpriseOps</h1>
            <p>Operations Management</p>
          </div>

        </div>


        <!-- LOGIN HEADER -->
        <div class="login-header">

          <span class="login-eyebrow">
            WELCOME BACK
          </span>

          <h2>
            Sign in to your account
          </h2>

          <p>
            Enter your credentials below to access your
            EnterpriseOps workspace.
          </p>

        </div>


        <!-- LOGIN FORM -->
        <form
          class="login-form"
          @submit.prevent="handleLogin"
        >

          <!-- USERNAME -->
          <div class="form-group">

            <label for="username">
              Username
            </label>

            <div class="input-wrapper">

              <span class="input-icon">
                👤
              </span>

              <input
                id="username"
                v-model="username"
                type="text"
                placeholder="Enter your username"
                autocomplete="username"
                required
                :disabled="loading"
              />

            </div>

          </div>


          <!-- PASSWORD -->
          <div class="form-group">

            <div class="label-row">

              <label for="password">
                Password
              </label>

              <router-link
                to="/forgot-password"
                class="forgot-password"
              >
                Forgot Password?
              </router-link>

            </div>

            <div class="input-wrapper">

              <span class="input-icon">
                🔒
              </span>

              <input
                id="password"
                v-model="password"
                :type="
                  showPassword
                    ? 'text'
                    : 'password'
                "
                placeholder="Enter your password"
                autocomplete="current-password"
                required
                :disabled="loading"
              />

              <button
                type="button"
                class="password-toggle"
                :disabled="loading"
                :aria-label="
                  showPassword
                    ? 'Hide password'
                    : 'Show password'
                "
                @click="
                  showPassword = !showPassword
                "
              >
                {{ showPassword ? "Hide" : "Show" }}
              </button>

            </div>

          </div>


          <!-- ERROR -->
          <div
            v-if="error"
            class="error-message"
            role="alert"
          >

            <div class="error-icon">
              !
            </div>

            <div>
              <strong>
                Sign in unsuccessful
              </strong>

              <p>
                {{ error }}
              </p>
            </div>

          </div>


          <!-- LOGIN BUTTON -->
          <button
            type="submit"
            class="login-button"
            :disabled="loading"
          >

            <span
              v-if="loading"
              class="spinner"
            ></span>

            <span>
              {{
                loading
                  ? "Signing in..."
                  : "Sign In"
              }}
            </span>

          </button>

        </form>


        <!-- SECURITY -->
        <div class="security-notice">

          <span class="security-icon">
            🔐
          </span>

          <div>
            <strong>
              Secure authentication
            </strong>

            <p>
              Your credentials are protected using
              encrypted authentication.
            </p>
          </div>

        </div>


        <!-- FOOTER -->
        <div class="login-footer">

          <span>
            EnterpriseOps
          </span>

          <span>
            •
          </span>

          <span>
            Enterprise Operations Management
          </span>

        </div>

      </div>

    </main>

  </div>
</template>


<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";

import api from "../api/axios";
import { useAuthStore } from "../stores/auth";


/* =========================================================
   ROUTER / AUTH
========================================================= */

const router = useRouter();
const authStore = useAuthStore();


/* =========================================================
   FORM STATE
========================================================= */

const username = ref("");
const password = ref("");

const loading = ref(false);
const error = ref("");

const showPassword = ref(false);


/* =========================================================
   LOGIN
========================================================= */

async function handleLogin() {

  if (loading.value) {
    return;
  }

  error.value = "";
  loading.value = true;

  try {

    const response = await api.post(
      "/auth/login/",
      {
        username: username.value.trim(),
        password: password.value,
      }
    );

    const data = response.data;


    /* -------------------------------------------------------
       TOKEN VALIDATION
    ------------------------------------------------------- */

    if (!data.access) {

      error.value =
        "Login failed. No access token was returned.";

      return;
    }


    /* -------------------------------------------------------
       SAVE AUTHENTICATION
    ------------------------------------------------------- */

    authStore.setAuth({
      access: data.access,
      refresh: data.refresh || null,
      user: data.user || null,
    });


    /* -------------------------------------------------------
       ROLE-BASED DASHBOARD
    ------------------------------------------------------- */

    const role = data.user?.role;

    const dashboardRoutes = {

      ADMIN:
        "/admin-dashboard",

      MANAGER:
        "/manager-dashboard",

      SUPERVISOR:
        "/supervisor-dashboard",

      TECHNICIAN:
        "/technician-dashboard",

    };


    const destination =
      dashboardRoutes[role] || "/login";


    await router.push(destination);

  } catch (err) {

    console.error(
      "Login error:",
      err
    );


    if (
      err.response?.status === 401
    ) {

      error.value =
        "Invalid username or password.";

    } else if (
      err.response?.data?.detail
    ) {

      error.value =
        err.response.data.detail;

    } else if (
      err.response?.data?.message
    ) {

      error.value =
        err.response.data.message;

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

/* =========================================================
   PAGE
========================================================= */

.login-page {

  min-height: 100vh;

  display: grid;

  grid-template-columns:
    minmax(420px, 46%)
    1fr;

  background:
    #f8fafc;

}


/* =========================================================
   BRAND PANEL
========================================================= */

.brand-panel {

  display: flex;

  flex-direction: column;

  justify-content: space-between;

  padding:
    48px
    55px;

  color: white;

  background:
    linear-gradient(
      145deg,
      #0f172a 0%,
      #172554 48%,
      #1e3a8a 100%
    );

  position: relative;

  overflow: hidden;

}


/* DECORATIVE BACKGROUND */

.brand-panel::before {

  content: "";

  position: absolute;

  width: 420px;
  height: 420px;

  border-radius: 50%;

  top: -170px;
  right: -170px;

  background:
    rgba(59, 130, 246, 0.12);

}


.brand-panel::after {

  content: "";

  position: absolute;

  width: 300px;
  height: 300px;

  border-radius: 50%;

  bottom: -150px;
  left: -120px;

  background:
    rgba(37, 99, 235, 0.12);

}


.brand-content,
.brand-footer {

  position: relative;

  z-index: 1;

}


/* =========================================================
   BRAND
========================================================= */

.brand {

  display: flex;

  align-items: center;

  gap: 13px;

}


.brand-logo {

  width: 48px;
  height: 48px;

  display: flex;

  align-items: center;
  justify-content: center;

  flex-shrink: 0;

  border-radius: 11px;

  background:
    #2563eb;

  color: white;

  font-size: 16px;

  font-weight: 800;

  letter-spacing: -0.5px;

  box-shadow:
    0 8px 20px
    rgba(37, 99, 235, 0.3);

}


.brand-text h1 {

  margin: 0;

  font-size: 20px;

  font-weight: 750;

  letter-spacing: -0.3px;

}


.brand-text p {

  margin: 3px 0 0;

  color:
    #cbd5e1;

  font-size: 11px;

}


/* =========================================================
   BRAND HERO
========================================================= */

.brand-hero {

  max-width: 530px;

  margin-top: 125px;

}


.brand-eyebrow {

  display: inline-block;

  margin-bottom: 16px;

  color:
    #93c5fd;

  font-size: 10px;

  font-weight: 800;

  letter-spacing: 1.5px;

}


.brand-hero h2 {

  margin: 0;

  font-size: 42px;

  line-height: 1.13;

  letter-spacing: -1.4px;

}


.brand-hero h2 span {

  display: block;

  color:
    #93c5fd;

}


.brand-hero p {

  max-width: 500px;

  margin:
    22px 0 0;

  color:
    #cbd5e1;

  font-size: 14px;

  line-height: 1.8;

}


/* =========================================================
   FEATURES
========================================================= */

.feature-list {

  display: flex;

  flex-direction: column;

  gap: 19px;

  margin-top: 38px;

}


.feature-item {

  display: flex;

  align-items: flex-start;

  gap: 12px;

}


.feature-icon {

  width: 25px;
  height: 25px;

  display: flex;

  align-items: center;
  justify-content: center;

  flex-shrink: 0;

  border-radius: 50%;

  background:
    rgba(37, 99, 235, 0.4);

  color:
    #bfdbfe;

  font-size: 12px;

  font-weight: 800;

}


.feature-item strong {

  display: block;

  margin-bottom: 3px;

  color: white;

  font-size: 12px;

}


.feature-item span {

  display: block;

  color:
    #94a3b8;

  font-size: 11px;

  line-height: 1.5;

}


/* =========================================================
   BRAND FOOTER
========================================================= */

.brand-footer {

  display: flex;

  justify-content: space-between;

  gap: 15px;

  color:
    #64748b;

  font-size: 10px;

}


/* =========================================================
   LOGIN PANEL
========================================================= */

.login-panel {

  display: flex;

  align-items: center;

  justify-content: center;

  padding:
    50px;

  background:
    #ffffff;

}


.login-container {

  width: 100%;

  max-width: 430px;

}


/* =========================================================
   MOBILE BRAND
========================================================= */

.mobile-brand {

  display: none;

}


/* =========================================================
   LOGIN HEADER
========================================================= */

.login-header {

  margin-bottom: 32px;

}


.login-eyebrow {

  color:
    #2563eb;

  font-size: 10px;

  font-weight: 800;

  letter-spacing: 1.5px;

}


.login-header h2 {

  margin:
    10px 0 9px;

  color:
    #0f172a;

  font-size: 31px;

  line-height: 1.2;

  letter-spacing: -0.9px;

}


.login-header p {

  margin: 0;

  color:
    #64748b;

  font-size: 13px;

  line-height: 1.7;

}


/* =========================================================
   FORM
========================================================= */

.login-form {

  width: 100%;

}


.form-group {

  margin-bottom: 20px;

}


.form-group label {

  display: block;

  margin-bottom: 8px;

  color:
    #334155;

  font-size: 12px;

  font-weight: 700;

}


.label-row {

  display: flex;

  align-items: center;

  justify-content: space-between;

  margin-bottom: 8px;

}


.label-row label {

  margin-bottom: 0;

}


/* =========================================================
   INPUT
========================================================= */

.input-wrapper {

  position: relative;

}


.input-icon {

  position: absolute;

  left: 14px;

  top: 50%;

  transform:
    translateY(-50%);

  font-size: 14px;

  opacity: 0.65;

  pointer-events: none;

}


.input-wrapper input {

  width: 100%;

  height: 50px;

  box-sizing: border-box;

  padding:
    0 14px 0 42px;

  border:
    1px solid #dbe1e8;

  border-radius: 9px;

  outline: none;

  background:
    #ffffff;

  color:
    #0f172a;

  font-size: 13px;

  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease,
    background-color 0.2s ease;

}


.input-wrapper input:hover {

  border-color:
    #cbd5e1;

}


.input-wrapper input:focus {

  border-color:
    #2563eb;

  box-shadow:
    0 0 0 3px
    rgba(37, 99, 235, 0.10);

}


.input-wrapper input:disabled {

  background:
    #f8fafc;

  cursor:
    not-allowed;

}


.input-wrapper input::placeholder {

  color:
    #a1aab8;

}


/* =========================================================
   PASSWORD
========================================================= */

.password-toggle {

  position: absolute;

  right: 12px;

  top: 50%;

  transform:
    translateY(-50%);

  padding: 4px 5px;

  border: none;

  background:
    transparent;

  color:
    #2563eb;

  font-size: 11px;

  font-weight: 700;

  cursor: pointer;

}


.password-toggle:hover {

  color:
    #1d4ed8;

}


.password-toggle:disabled {

  opacity: 0.5;

  cursor:
    not-allowed;

}


.forgot-password {

  color:
    #2563eb;

  font-size: 12px;

  font-weight: 700;

  text-decoration: none;

}


.forgot-password:hover {

  text-decoration: underline;

}


/* =========================================================
   ERROR
========================================================= */

.error-message {

  display: flex;

  align-items: flex-start;

  gap: 10px;

  margin:
    2px 0 18px;

  padding:
    12px 13px;

  border:
    1px solid #fecaca;

  border-radius: 9px;

  background:
    #fef2f2;

}


.error-icon {

  width: 21px;
  height: 21px;

  display: flex;

  align-items: center;
  justify-content: center;

  flex-shrink: 0;

  border-radius: 50%;

  background:
    #fee2e2;

  color:
    #b91c1c;

  font-size: 12px;

  font-weight: 800;

}


.error-message strong {

  display: block;

  color:
    #991b1b;

  font-size: 11px;

}


.error-message p {

  margin:
    3px 0 0;

  color:
    #b91c1c;

  font-size: 11px;

  line-height: 1.5;

}


/* =========================================================
   LOGIN BUTTON
========================================================= */

.login-button {

  width: 100%;

  height: 50px;

  display: flex;

  align-items: center;

  justify-content: center;

  gap: 9px;

  border: none;

  border-radius: 9px;

  background:
    #2563eb;

  color:
    white;

  font-size: 13px;

  font-weight: 750;

  cursor: pointer;

  box-shadow:
    0 5px 15px
    rgba(37, 99, 235, 0.18);

  transition:
    background-color 0.2s ease,
    transform 0.2s ease,
    box-shadow 0.2s ease;

}


.login-button:hover:not(:disabled) {

  background:
    #1d4ed8;

  transform:
    translateY(-1px);

  box-shadow:
    0 7px 18px
    rgba(37, 99, 235, 0.24);

}


.login-button:active:not(:disabled) {

  transform:
    translateY(0);

}


.login-button:disabled {

  opacity:
    0.7;

  cursor:
    not-allowed;

}


/* =========================================================
   SPINNER
========================================================= */

.spinner {

  width: 14px;
  height: 14px;

  border:
    2px solid
    rgba(255, 255, 255, 0.35);

  border-top-color:
    white;

  border-radius: 50%;

  animation:
    spin 0.7s linear infinite;

}


@keyframes spin {

  to {

    transform:
      rotate(360deg);

  }

}


/* =========================================================
   SECURITY NOTICE
========================================================= */

.security-notice {

  display: flex;

  align-items: flex-start;

  gap: 10px;

  margin-top: 24px;

  padding:
    13px 14px;

  border:
    1px solid #e2e8f0;

  border-radius: 9px;

  background:
    #f8fafc;

}


.security-icon {

  font-size: 15px;

}


.security-notice strong {

  display: block;

  color:
    #334155;

  font-size: 10px;

}


.security-notice p {

  margin:
    3px 0 0;

  color:
    #94a3b8;

  font-size: 10px;

  line-height: 1.5;

}


/* =========================================================
   LOGIN FOOTER
========================================================= */

.login-footer {

  display: flex;

  justify-content: center;

  gap: 7px;

  margin-top: 25px;

  color:
    #94a3b8;

  font-size: 9px;

  text-align: center;

}


/* =========================================================
   RESPONSIVE
========================================================= */

@media (max-width: 1000px) {

  .login-page {

    grid-template-columns:
      minmax(360px, 42%)
      1fr;

  }

  .brand-panel {

    padding:
      40px;

  }

  .brand-hero {

    margin-top:
      90px;

  }

  .brand-hero h2 {

    font-size:
      35px;

  }

}


@media (max-width: 800px) {

  .login-page {

    display:
      block;

    min-height:
      100vh;

  }


  .brand-panel {

    display:
      none;

  }


  .login-panel {

    min-height:
      100vh;

    box-sizing:
      border-box;

    padding:
      30px 20px;

  }


  .mobile-brand {

    display:
      flex;

    align-items:
      center;

    gap:
      11px;

    margin-bottom:
      55px;

  }


  .mobile-brand .brand-logo {

    width:
      42px;

    height:
      42px;

    border-radius:
      10px;

    font-size:
      14px;

  }


  .mobile-brand h1 {

    margin:
      0;

    color:
      #0f172a;

    font-size:
      18px;

  }


  .mobile-brand p {

    margin:
      3px 0 0;

    color:
      #64748b;

    font-size:
      10px;

  }


  .login-header h2 {

    font-size:
      27px;

  }

}


@media (max-width: 420px) {

  .login-panel {

    padding:
      24px 17px;

  }


  .mobile-brand {

    margin-bottom:
      42px;

  }


  .login-header {

    margin-bottom:
      27px;

  }


  .login-header h2 {

    font-size:
      24px;

  }


  .login-footer {

    flex-direction:
      column;

    gap:
      3px;

  }

}

</style>