
import { defineStore } from "pinia";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    accessToken: localStorage.getItem("access_token") || null,
    refreshToken: localStorage.getItem("refresh_token") || null,
    user: JSON.parse(localStorage.getItem("user") || "null"),
  }),

  getters: {
    isAuthenticated: (state) => Boolean(state.accessToken),
  },

  actions: {
    setAuth(data) {
      this.accessToken = data.access || null;
      this.refreshToken = data.refresh || null;
      this.user = data.user || null;

      if (data.access) {
        localStorage.setItem("access_token", data.access);
      } else {
        localStorage.removeItem("access_token");
      }

      if (data.refresh) {
        localStorage.setItem("refresh_token", data.refresh);
      } else {
        localStorage.removeItem("refresh_token");
      }

      if (data.user) {
        localStorage.setItem("user", JSON.stringify(data.user));
      } else {
        localStorage.removeItem("user");
      }
    },

    setTokens(access, refresh = null) {
      this.accessToken = access;
      this.refreshToken = refresh;

      if (access) {
        localStorage.setItem("access_token", access);
      } else {
        localStorage.removeItem("access_token");
      }

      if (refresh) {
        localStorage.setItem("refresh_token", refresh);
      } else {
        localStorage.removeItem("refresh_token");
      }
    },

    logout() {
      this.accessToken = null;
      this.refreshToken = null;
      this.user = null;

      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("user");
    },
  },
});
