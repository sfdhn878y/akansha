<template>
  <div class="auth-page">
    <div class="auth-left">
      <div class="auth-brand">
        <span class="brand-icon">🎓</span>
        <span>PlacementPortal</span>
      </div>
      <h2>Welcome Back!</h2>
      <p>Login to access your dashboard and manage placements.</p>
      <div class="auth-illustration">
        <div class="ill-card" v-for="item in cards" :key="item.text">
          <span>{{ item.icon }}</span>
          <span>{{ item.text }}</span>
        </div>
      </div>
    </div>

    <div class="auth-right">
      <div class="auth-card">
        <h1>Login</h1>
        <p class="auth-sub">Enter your credentials to continue</p>

        <form @submit.prevent="loginUser">
          <div class="form-group">
            <label>Email Address</label>
            <input v-model="user.email_address" type="email" placeholder="your@email.com" required />
          </div>

          <div class="form-group">
            <label>Password</label>
            <input v-model="user.password" type="password" placeholder="••••••••" required />
          </div>

          <div v-if="errorMsg" class="msg-box error-box">⚠️ {{ errorMsg }}</div>
          <div v-if="successMsg" class="msg-box success-box">✅ {{ successMsg }}</div>

          <button type="submit" :disabled="loading" class="submit-btn">
            <span v-if="loading" class="btn-spinner"></span>
            {{ loading ? "Logging in..." : "Login" }}
          </button>
        </form>

        <p class="auth-footer">
          Don't have an account?
          <router-link to="/register">Register here</router-link>
        </p>

        <div class="demo-creds">
          <p class="demo-title">Demo Credentials</p>
          <div class="demo-item" @click="fillAdmin">
            <span>👤 Admin</span>
            <span class="demo-info">11d@gmail.com / admin</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Login",
  data() {
    return {
      user: { email_address: "", password: "" },
      errorMsg: "",
      successMsg: "",
      loading: false,
      cards: [
        { icon: "🎯", text: "Apply to top drives" },
        { icon: "🏢", text: "Manage company drives" },
        { icon: "📊", text: "Admin oversight" },
      ]
    };
  },
  methods: {
    fillAdmin() {
      this.user.email_address = "11d@gmail.com";
      this.user.password = "admin";
    },
    async loginUser() {
      this.errorMsg = "";
      this.successMsg = "";
      this.loading = true;

      try {
        const res = await axios.post("http://127.0.0.1:5001/login", this.user);
        this.successMsg = "Login successful! Redirecting...";

        localStorage.setItem("token", res.data.token);
        localStorage.setItem("role", res.data.role);
        localStorage.setItem("userId", res.data.user_id);
        localStorage.setItem("userName", res.data.name);

        setTimeout(() => {
          const role = res.data.role;
          if (role === "admin") this.$router.push({ name: "AdminDashboard" });
          else if (role === "company") this.$router.push({ name: "CompanyDashboard" });
          else this.$router.push({ name: "StudentDashboard" });
        }, 800);
      } catch (err) {
        this.errorMsg = err.response?.data?.msg || "Server not responding. Check backend.";
      } finally {
        this.loading = false;
      }
    }
  },
  mounted() {
    // If already logged in, redirect
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (token && role) {
      if (role === "admin") this.$router.push("/admin-dashboard");
      else if (role === "company") this.$router.push("/company-dashboard");
      else this.$router.push("/student-dashboard");
    }
  }
};
</script>

<style scoped>
* { box-sizing: border-box; }

.auth-page {
  min-height: 100vh;
  display: flex;
  font-family: 'Inter', -apple-system, sans-serif;
}

.auth-left {
  flex: 1;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: white;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.auth-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 700;
  color: #60a5fa;
}

.brand-icon { font-size: 28px; }

.auth-left h2 {
  font-size: 36px;
  font-weight: 800;
  margin-top: 40px;
  line-height: 1.2;
}

.auth-left p {
  color: #94a3b8;
  font-size: 15px;
  line-height: 1.65;
}

.auth-illustration {
  margin-top: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ill-card {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.10);
  border-radius: 12px;
  padding: 14px 18px;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #cbd5e1;
}

.auth-right {
  flex: 1;
  background: #f8fafc;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 30px;
}

.auth-card {
  background: white;
  border-radius: 20px;
  padding: 44px 40px;
  width: 100%;
  max-width: 440px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.08);
  border: 1px solid #e2e8f0;
}

.auth-card h1 {
  font-size: 28px;
  font-weight: 800;
  color: #0f172a;
  margin-bottom: 8px;
}

.auth-sub {
  color: #64748b;
  font-size: 14px;
  margin-bottom: 32px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 7px;
}

.form-group input {
  width: 100%;
  padding: 12px 14px;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  color: #1e293b;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  background: #f8fafc;
}

.form-group input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59,130,246,0.12);
  background: white;
}

.msg-box {
  padding: 12px 16px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 16px;
}

.error-box { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }
.success-box { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }

.submit-btn {
  width: 100%;
  padding: 13px;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 8px;
}

.submit-btn:hover:not(:disabled) { background: #2563eb; }
.submit-btn:disabled { opacity: 0.65; cursor: not-allowed; }

.btn-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.auth-footer {
  text-align: center;
  margin-top: 24px;
  font-size: 14px;
  color: #64748b;
}

.auth-footer a {
  color: #3b82f6;
  font-weight: 600;
  text-decoration: none;
}
.auth-footer a:hover { text-decoration: underline; }

.demo-creds {
  margin-top: 24px;
  border-top: 1px solid #e2e8f0;
  padding-top: 20px;
}

.demo-title {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #94a3b8;
  margin-bottom: 10px;
}

.demo-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.15s;
  font-size: 13px;
  font-weight: 500;
  color: #1e293b;
}

.demo-item:hover { border-color: #3b82f6; background: #eff6ff; }
.demo-info { font-size: 11px; color: #64748b; font-family: monospace; }

@media (max-width: 768px) {
  .auth-left { display: none; }
  .auth-right { padding: 24px 16px; }
  .auth-card { padding: 30px 24px; }
}
</style>