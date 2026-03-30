<template>
  <div class="auth-page">
    <div class="auth-left">
      <div class="auth-brand">
        <span class="brand-icon">🎓</span>
        <span>PlacementPortal</span>
      </div>
      <h2>Join the Portal</h2>
      <p>Create your account as a student or company and start your placement journey.</p>
      <div class="role-info">
        <div class="role-block student-block">
          <span class="r-icon">🎓</span>
          <div>
            <strong>Students</strong>
            <p>Instant access after registration</p>
          </div>
        </div>
        <div class="role-block company-block">
          <span class="r-icon">🏢</span>
          <div>
            <strong>Companies</strong>
            <p>Access after admin approval</p>
          </div>
        </div>
      </div>
    </div>

    <div class="auth-right">
      <div class="auth-card">
        <h1>Create Account</h1>
        <p class="auth-sub">Fill in your details below</p>

        <form @submit.prevent="registration">
          <div class="form-row">
            <div class="form-group">
              <label>Full Name *</label>
              <input v-model="user.name" placeholder="John Doe" required />
            </div>
            <div class="form-group">
              <label>Contact Number *</label>
              <input v-model="user.contact" placeholder="9876543210" required />
            </div>
          </div>

          <div class="form-group">
            <label>Email Address *</label>
            <input v-model="user.email_address" type="email" placeholder="your@email.com" required />
          </div>

          <div class="form-group">
            <label>Password *</label>
            <input v-model="user.password" type="password" placeholder="Min 6 characters" required />
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Gender *</label>
              <select v-model="user.gender" required>
                <option value="">Select</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
              </select>
            </div>
            <div class="form-group">
              <label>Register As *</label>
              <select v-model="user.system_user_role" required>
                <option value="">Select Role</option>
                <option value="student">Student</option>
                <option value="company">Company</option>
              </select>
            </div>
          </div>

          <div v-if="user.system_user_role === 'company'" class="approval-notice">
            ⏳ Company accounts require admin approval before login
          </div>

          <div v-if="msg" :class="['msg-box', msgColor === 'green' ? 'success-box' : 'error-box']">
            {{ msg }}
          </div>

          <button type="submit" :disabled="loading" class="submit-btn">
            <span v-if="loading" class="btn-spinner"></span>
            {{ loading ? "Registering..." : "Create Account" }}
          </button>
        </form>

        <p class="auth-footer">
          Already have an account?
          <router-link to="/login">Login here</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Registration",
  data() {
    return {
      user: {
        name: "", email_address: "", password: "",
        contact: "", gender: "", system_user_role: ""
      },
      msg: "",
      msgColor: "red",
      loading: false
    };
  },
  methods: {
    async registration() {
      if (!this.user.name || !this.user.email_address || !this.user.password ||
          !this.user.contact || !this.user.gender || !this.user.system_user_role) {
        this.msg = "Please fill all required fields";
        this.msgColor = "red";
        return;
      }

      this.loading = true;
      this.msg = "";

      try {
        const res = await axios.post("http://127.0.0.1:5001/registration", this.user);
        this.msg = res.data.message;
        this.msgColor = "green";

        this.user = { name: "", email_address: "", password: "", contact: "", gender: "", system_user_role: "" };

        setTimeout(() => this.$router.push("/login"), 1500);
      } catch (err) {
        this.msg = err.response?.data?.message || "Registration failed";
        this.msgColor = "red";
      } finally {
        this.loading = false;
      }
    }
  },
  mounted() {
    const role = this.$route.query.role;
    if (role === "student" || role === "company") {
      this.user.system_user_role = role;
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
  flex: 0.8;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: white;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  gap: 20px;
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

.auth-left h2 { font-size: 32px; font-weight: 800; margin-top: 40px; }
.auth-left p { color: #94a3b8; font-size: 14px; line-height: 1.65; }

.role-info { margin-top: auto; display: flex; flex-direction: column; gap: 12px; }

.role-block {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
}

.student-block { background: rgba(59,130,246,0.12); }
.company-block { background: rgba(139,92,246,0.12); }

.r-icon { font-size: 24px; }
.role-block strong { display: block; font-size: 14px; color: white; margin-bottom: 4px; }
.role-block p { font-size: 12px; color: #94a3b8; margin: 0; }

.auth-right {
  flex: 1.2;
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
  max-width: 520px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.08);
  border: 1px solid #e2e8f0;
}

.auth-card h1 { font-size: 26px; font-weight: 800; color: #0f172a; margin-bottom: 6px; }
.auth-sub { color: #64748b; font-size: 14px; margin-bottom: 28px; }

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group { margin-bottom: 18px; }

.form-group label {
  display: block;
  font-size: 12px;
  font-weight: 700;
  color: #374151;
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 11px 14px;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  color: #1e293b;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  background: #f8fafc;
  -webkit-appearance: none;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59,130,246,0.12);
  background: white;
}

.approval-notice {
  background: #fffbeb;
  border: 1px solid #fbbf24;
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 13px;
  color: #92400e;
  margin-bottom: 16px;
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
}

.submit-btn:hover:not(:disabled) { background: #2563eb; }
.submit-btn:disabled { opacity: 0.65; cursor: not-allowed; }

.btn-spinner {
  width: 16px; height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.auth-footer {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: #64748b;
}
.auth-footer a { color: #3b82f6; font-weight: 600; text-decoration: none; }
.auth-footer a:hover { text-decoration: underline; }

@media (max-width: 768px) {
  .auth-left { display: none; }
  .auth-right { padding: 20px 16px; }
  .auth-card { padding: 28px 20px; }
  .form-row { grid-template-columns: 1fr; }
}
</style>