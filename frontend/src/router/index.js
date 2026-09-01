
import { createRouter, createWebHistory } from "vue-router";

import Login from "../views/Login.vue";
import Dashboard from "../views/Dashboard.vue";
import AdminDashboard from "../views/dashboards/AdminDashboard.vue";
import ManagerDashboard from "../views/dashboards/ManagerDashboard.vue";
import SupervisorDashboard from "../views/dashboards/SupervisorDashboard.vue";
import TechnicianDashboard from '../views/dashboards/TechnicianDashboard.vue'
import Users from "../views/Users.vue";
import Employees from "../views/Employees.vue";
import Inventory from "../views/Inventory.vue";
import Incidents from "../views/Incidents.vue";
import WorkOrders from "../views/WorkOrders.vue";
import Reports from "../views/Reports.vue";
import ForgotPassword from "../views/ForgotPassword.vue";
import ResetPassword from "../views/ResetPassword.vue";

const router = createRouter({
  history: createWebHistory(),

  routes: [
    {
      path: "/",
      redirect: "/dashboard",
    },

    {
      path: "/login",
      name: "Login",
      component: Login,
    },

    {
      path: "/dashboard",
      name: "Dashboard",
      component: Dashboard,
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: "/admin-dashboard",
      name: "AdminDashboard",
      component: AdminDashboard,
      meta: {
        requiresAuth: true,
        roles: ["ADMIN"],
      },
    },

    {
      path: "/manager-dashboard",
      name: "ManagerDashboard",
      component: ManagerDashboard,
      meta: {
        requiresAuth: true,
        roles: ["MANAGER"],
      },
    },

    {
      path: "/supervisor-dashboard",
      name: "SupervisorDashboard",
      component: SupervisorDashboard,
      meta: {
        requiresAuth: true,
        roles: ["SUPERVISOR"],
      },
    },

    {
    path: '/technician-dashboard',
    name: 'TechnicianDashboard',
    component: TechnicianDashboard,
    meta: {
    requiresAuth: true,
    roles: ['TECHNICIAN'],
  },
  },

    {
      path: "/users",
      name: "Users",
      component: Users,
      meta: {
        requiresAuth: true,
        roles: ["ADMIN"],
      },
    },

    {
      path: "/employees",
      name: "Employees",
      component: Employees,
      meta: {
        requiresAuth: true,
        roles: ["ADMIN", "MANAGER", "SUPERVISOR"],
      },
    },

    {
      path: "/inventory",
      name: "Inventory",
      component: Inventory,
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: "/equipment",
      name: "Equipment",
      component: () => import("../views/Equipment.vue"),
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: "/incidents",
      name: "Incidents",
      component: Incidents,
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: "/work-orders",
      name: "WorkOrders",
      component: WorkOrders,
      meta: {
        requiresAuth: true,
      },
    },

    {
      path: "/forgot-password",
      name: "ForgotPassword",
      component: ForgotPassword,
    },

    {
      path: "/reset-password/:uidb64/:token",
      name: "ResetPassword",
      component: ResetPassword,
    },

    {
      path: "/reports",
      name: "Reports",
      component: Reports,
      meta: {
        requiresAuth: true,
      },
    },
  ],
});

export default router;
