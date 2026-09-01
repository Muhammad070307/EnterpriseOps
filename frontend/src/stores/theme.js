
import { defineStore } from "pinia";

export const useThemeStore = defineStore("theme", {
  state: () => ({
    darkMode: localStorage.getItem("theme") === "dark",
  }),

  getters: {
    isDark: (state) => state.darkMode,
  },

  actions: {
    applyTheme() {
      document.documentElement.classList.toggle(
        "dark",
        this.darkMode
      );

      localStorage.setItem(
        "theme",
        this.darkMode ? "dark" : "light"
      );
    },

    toggleTheme() {
      this.darkMode = !this.darkMode;
      this.applyTheme();
    },

    initializeTheme() {
      this.applyTheme();
    },
  },
});
