import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import Employees from '../views/Employees.vue'
import Inventory from '../views/Inventory.vue'
import Incidents from '../views/Incidents.vue'
import WorkOrders from '../views/WorkOrders.vue'
import Reports from '../views/Reports.vue'

const router = createRouter({
    history: createWebHistory(),

    routes: [
        {
            path: '/',
            redirect: '/dashboard',
        },

        {
            path: '/login',
            name: 'Login',
            component: Login,
        },

        {
            path: '/dashboard',
            name: 'Dashboard',
            component: Dashboard,
        },

        {
            path: '/employees',
            name: 'Employees',
            component: Employees,
        },

        {
            path: '/inventory',
            name: 'Inventory',
            component: Inventory,
        },

        {
            path: '/equipment',
            name: 'Equipment',
            component: () => import('../views/Equipment.vue'),
        },

        {
            path: '/incidents',
            name: 'Incidents',
            component: Incidents,
        },

        {
            path: '/work-orders',
            name: 'WorkOrders',
            component: WorkOrders,
        },
        
        {
            path: '/reports',
            name: 'Reports',
            component: Reports,
        },
    ],
})

export default router