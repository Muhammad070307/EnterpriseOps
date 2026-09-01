
import { defineStore } from "pinia";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    accessToken:
      localStorage.getItem("access_token") || null,

    refreshToken:
      localStorage.getItem("refresh_token") || null,

    user: JSON.parse(
      localStorage.getItem("user") || "null"
    ),
  }),

  getters: {
    // ---------------------------------------------------------
    // AUTHENTICATION
    // ---------------------------------------------------------

    isAuthenticated: (state) =>
      Boolean(state.accessToken),

    // ---------------------------------------------------------
    // CURRENT USER ROLE
    // ---------------------------------------------------------

    role: (state) =>
      state.user?.role || null,

    // ---------------------------------------------------------
    // ROLE CHECKS
    // ---------------------------------------------------------

    isAdmin: (state) =>
      state.user?.role === "ADMIN",

    isManager: (state) =>
      state.user?.role === "MANAGER",

    isSupervisor: (state) =>
      state.user?.role === "SUPERVISOR",

    isTechnician: (state) =>
      state.user?.role === "TECHNICIAN",

    // ---------------------------------------------------------
    // DISPLAY NAME
    // ---------------------------------------------------------

    displayName: (state) => {
      if (!state.user) {
        return "User";
      }

      const fullName = [
        state.user.first_name,
        state.user.last_name,
      ]
        .filter(Boolean)
        .join(" ");

      return (
        fullName ||
        state.user.username ||
        "User"
      );
    },

    // ---------------------------------------------------------
    // ROLE LABEL
    // ---------------------------------------------------------

    roleLabel: (state) => {
      switch (state.user?.role) {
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
    },
  },

  actions: {
    // ---------------------------------------------------------
    // LOGIN / AUTHENTICATION
    // ---------------------------------------------------------

    setAuth(data) {
      this.accessToken = data.access || null;
      this.refreshToken = data.refresh || null;
      this.user = data.user || null;

      if (data.access) {
        localStorage.setItem(
          "access_token",
          data.access
        );
      } else {
        localStorage.removeItem(
          "access_token"
        );
      }

      if (data.refresh) {
        localStorage.setItem(
          "refresh_token",
          data.refresh
        );
      } else {
        localStorage.removeItem(
          "refresh_token"
        );
      }

      if (data.user) {
        localStorage.setItem(
          "user",
          JSON.stringify(data.user)
        );
      } else {
        localStorage.removeItem("user");
      }
    },

    // ---------------------------------------------------------
    // UPDATE TOKENS
    // ---------------------------------------------------------

    setTokens(access, refresh = null) {
      this.accessToken = access || null;

      if (refresh !== null) {
        this.refreshToken = refresh;
      }

      if (access) {
        localStorage.setItem(
          "access_token",
          access
        );
      } else {
        localStorage.removeItem(
          "access_token"
        );
      }

      if (refresh) {
        localStorage.setItem(
          "refresh_token",
          refresh
        );
      }
    },

    // ---------------------------------------------------------
    // UPDATE USER
    // ---------------------------------------------------------

    setUser(user) {
      this.user = user || null;

      if (user) {
        localStorage.setItem(
          "user",
          JSON.stringify(user)
        );
      } else {
        localStorage.removeItem("user");
      }
    },

    // ---------------------------------------------------------
    // ROLE HELPER
    // ---------------------------------------------------------

    hasRole(role) {
      return this.user?.role === role;
    },

    // ---------------------------------------------------------
    // LOGOUT
    // ---------------------------------------------------------

    logout() {
      this.accessToken = null;
      this.refreshToken = null;
      this.user = null;

      localStorage.removeItem(
        "access_token"
      );

      localStorage.removeItem(
        "refresh_token"
      );

      localStorage.removeItem(
        "user"
      );
    },
  },
});
