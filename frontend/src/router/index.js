import { createRouter, createWebHistory } from "vue-router";

import Home from "@/views/Home.vue";
import Login from "@/views/Login.vue";
import Registration from "@/views/Registration.vue";
import AdminDashboard from "@/views/AdminDashboard.vue";
import CompanyDashboard from "@/views/CompanyDashboard.vue";
import CreateJob from "@/views/CreateJob.vue";
import StudentDashboard from "@/views/StudentDashboard.vue";

const routes = [
  { path: "/", name: "Home", component: Home },
  { path: "/login", name: "Login", component: Login },
  { path: "/register", name: "Registration", component: Registration },
  { path: "/admin-dashboard", name: "AdminDashboard", component: AdminDashboard, meta: { role: "admin" } },
  { path: "/company-dashboard", name: "CompanyDashboard", component: CompanyDashboard, meta: { role: "company" } },
  { path: "/create-job", name: "CreateJob", component: CreateJob, meta: { role: "company" } },
  { path: "/student-dashboard", name: "StudentDashboard", component: StudentDashboard, meta: { role: "student" } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Navigation guard
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem("token");
  const role = localStorage.getItem("role");

  if (to.meta.role) {
    if (!token) {
      next("/login");
    } else if (to.meta.role !== role) {
      // Redirect to correct dashboard
      if (role === "admin") next("/admin-dashboard");
      else if (role === "company") next("/company-dashboard");
      else next("/student-dashboard");
    } else {
      next();
    }
  } else {
    next();
  }
});

export default router;