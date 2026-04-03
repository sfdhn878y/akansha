<template>
  <div class="review-page">
    <!-- Loading -->
    <div v-if="loading" class="loading-overlay">
      <div class="spinner"></div>
    </div>

    <!-- HEADER -->
    <header class="header">
      <div class="header-left">
        <div class="back-btn" @click="$router.back()">←</div>
        <div>
          <p class="page-label">Review Application</p>
          <h1>{{ data.student_name || 'Student Application' }}</h1>
        </div>
      </div>
      <div class="header-right">
        <span :class="['status-pill', getStatusClass(data.status)]">{{ data.status }}</span>
        <button @click="$router.back()" class="btn btn-outline">← Back</button>
      </div>
    </header>

    <!-- CONTENT -->
    <div class="content" v-if="!loading">

      <!-- Student Info Card -->
      <div class="detail-card">
        <div class="card-header-row">
          <div class="student-avatar">
            {{ data.student_name ? data.student_name[0].toUpperCase() : 'S' }}
          </div>
          <div>
            <h2 class="student-name">{{ data.student_name }}</h2>
            <p class="student-email">{{ data.student_email }}</p>
            <p class="student-dept">{{ data.department || 'Department not set' }}</p>
          </div>
        </div>

        <div class="info-grid">
          <div class="info-block">
            <span class="info-label">Drive Applied</span>
            <span class="info-val">{{ data.drive_name }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Company</span>
            <span class="info-val">{{ data.company_name }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">CGPA</span>
            <span class="info-val">{{ data.cgpa || 'Not provided' }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Applied On</span>
            <span class="info-val">{{ data.apply_date }}</span>
          </div>
        </div>

        <div class="full-block">
          <span class="info-label">Skills</span>
          <p class="desc-box">{{ data.skills || 'No skills mentioned' }}</p>
        </div>
      </div>

      <!-- Action Card -->
      <div class="action-card">
        <h3>Update Application Status</h3>
        <div class="action-row">
          <button
            @click="updateStatus('Shortlisted')"
            :disabled="saving || data.status === 'Shortlisted'"
            class="action-btn btn-shortlist"
          >
            ✅ Shortlist
          </button>
          <button
            @click="updateStatus('Waitlisted')"
            :disabled="saving || data.status === 'Waitlisted'"
            class="action-btn btn-waitlist"
          >
            ⏳ Waitlist
          </button>
          <button
            @click="updateStatus('Rejected')"
            :disabled="saving || data.status === 'Rejected'"
            class="action-btn btn-reject"
          >
            ❌ Reject
          </button>
        </div>
        <div v-if="saveMsg" :class="['msg-box', saveMsgType]">{{ saveMsg }}</div>

        <div class="resume-row" v-if="data.resume">
          <a :href="data.resume" target="_blank" class="btn btn-resume">
            📄 View Resume
          </a>
        </div>
        <div v-else class="no-resume">No resume uploaded</div>
      </div>

    </div>

    <!-- Toast -->
    <div v-if="toast" class="toast">{{ toast }}</div>
  </div>
</template>

<script>
import api from "@/services/api";

export default {
  name: "ReviewApplication",
  data() {
    return {
      loading: false,
      saving: false,
      data: {},
      saveMsg: "",
      saveMsgType: "success-box",
      toast: "",
    };
  },
  async mounted() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || (role !== "company" && role !== "admin")) {
      this.$router.push("/login");
      return;
    }
    await this.loadApplication();
  },
  methods: {
    async loadApplication() {
      this.loading = true;
      const appId = this.$route.params.appId;
      try {
        // Works for both admin and company routes
        const role = localStorage.getItem("role");
        const endpoint = role === "admin"
          ? `/admin/application/${appId}`
          : `/admin/application/${appId}`; // company can also view via admin endpoint if authorized
        const res = await api.get(endpoint);
        this.data = res.data;
      } catch (e) {
        this.showToast(e.response?.data?.msg || "Could not load application");
      } finally {
        this.loading = false;
      }
    },

    async updateStatus(newStatus) {
      if (!confirm(`Are you sure you want to ${newStatus.toLowerCase()} this application?`)) return;
      this.saving = true;
      this.saveMsg = "";
      const appId = this.$route.params.appId;
      try {
        await api.post(`/company/application/${appId}/status`, { status: newStatus });
        this.data.status = newStatus;
        this.saveMsg = `Status updated to "${newStatus}" successfully!`;
        this.saveMsgType = "success-box";
        this.showToast(`Application ${newStatus.toLowerCase()} successfully!`);
      } catch (e) {
        this.saveMsg = e.response?.data?.msg || "Error updating status";
        this.saveMsgType = "error-box";
      } finally {
        this.saving = false;
      }
    },

    getStatusClass(status) {
      if (!status) return "";
      const s = status.toLowerCase();
      if (s === "shortlisted") return "pill-approved";
      if (s === "rejected") return "pill-rejected";
      if (s === "waitlisted") return "pill-waitlisted";
      return "pill-pending";
    },

    showToast(msg) {
      this.toast = msg;
      setTimeout(() => { this.toast = ""; }, 3000);
    },
  },
};
</script>

<style scoped>
* { box-sizing: border-box; margin: 0; padding: 0; }

.review-page {
  min-height: 100vh;
  background: #0f172a;
  font-family: 'Inter', -apple-system, sans-serif;
  color: white;
  padding-bottom: 40px;
}

.loading-overlay {
  position: fixed; inset: 0;
  background: rgba(15,23,42,0.7);
  display: flex; align-items: center; justify-content: center;
  z-index: 9999;
}
.spinner {
  width: 40px; height: 40px;
  border: 4px solid rgba(255,255,255,0.15);
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.header {
  background: #1e293b;
  border-bottom: 1px solid #334155;
  padding: 18px 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.header-left { display: flex; align-items: center; gap: 14px; }

.back-btn {
  width: 38px; height: 38px;
  background: #334155;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 18px; cursor: pointer;
  transition: background 0.2s;
}
.back-btn:hover { background: #475569; }

.page-label { font-size: 11px; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }
h1 { font-size: 20px; font-weight: 700; }

.header-right { display: flex; align-items: center; gap: 12px; }

/* STATUS PILLS */
.status-pill {
  padding: 4px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
}
.pill-approved { background: #052e16; color: #86efac; }
.pill-pending { background: #422006; color: #fde68a; }
.pill-rejected { background: #450a0a; color: #fca5a5; }
.pill-waitlisted { background: #1e3a5f; color: #93c5fd; }

/* CONTENT */
.content {
  padding: 28px 40px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 760px;
}

.detail-card, .action-card {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 16px;
  padding: 24px;
}

.card-header-row {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #334155;
}

.student-avatar {
  width: 56px; height: 56px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  font-size: 24px; font-weight: 700;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.student-name { font-size: 20px; font-weight: 700; color: #e2e8f0; }
.student-email { font-size: 13px; color: #64748b; margin-top: 2px; }
.student-dept { font-size: 13px; color: #94a3b8; margin-top: 2px; }

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 18px;
}

.info-block { display: flex; flex-direction: column; gap: 4px; }

.info-label {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #64748b;
}

.info-val {
  font-size: 14px;
  font-weight: 600;
  color: #e2e8f0;
}

.full-block { margin-top: 4px; }

.desc-box {
  margin-top: 6px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 8px;
  padding: 12px 14px;
  font-size: 13px;
  color: #94a3b8;
  line-height: 1.65;
}

/* ACTION CARD */
.action-card h3 { font-size: 15px; font-weight: 700; color: #e2e8f0; margin-bottom: 16px; }

.action-row { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }

.action-btn {
  padding: 10px 22px;
  border: none;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}
.action-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.btn-shortlist { background: #052e16; color: #86efac; border: 1px solid #166534; }
.btn-shortlist:hover:not(:disabled) { background: #16a34a; color: white; }
.btn-waitlist { background: #1e3a5f; color: #93c5fd; border: 1px solid #1d4ed8; }
.btn-waitlist:hover:not(:disabled) { background: #1d4ed8; color: white; }
.btn-reject { background: #450a0a; color: #fca5a5; border: 1px solid #991b1b; }
.btn-reject:hover:not(:disabled) { background: #dc2626; color: white; }

.msg-box {
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 14px;
}
.success-box { background: #052e16; color: #86efac; border: 1px solid #166534; }
.error-box { background: #450a0a; color: #fca5a5; border: 1px solid #991b1b; }

.resume-row { margin-top: 4px; }

.no-resume { font-size: 13px; color: #475569; font-style: italic; margin-top: 4px; }

.btn {
  padding: 9px 18px;
  border-radius: 8px;
  border: none;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  text-decoration: none;
  display: inline-flex; align-items: center; gap: 6px;
  white-space: nowrap;
}
.btn-outline { background: transparent; border: 1px solid #60a5fa; color: #60a5fa; }
.btn-outline:hover { background: rgba(96,165,250,0.1); }
.btn-resume { background: #1d4ed8; color: white; }
.btn-resume:hover { background: #2563eb; }

/* TOAST */
.toast {
  position: fixed;
  bottom: 28px; left: 50%;
  transform: translateX(-50%);
  background: #1e293b;
  border: 1px solid #334155;
  color: #e2e8f0;
  padding: 12px 24px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 500;
  z-index: 9000;
  box-shadow: 0 4px 20px rgba(0,0,0,0.4);
}

@media (max-width: 768px) {
  .header, .content { padding-left: 20px; padding-right: 20px; }
  .info-grid { grid-template-columns: 1fr; }
  .action-row { flex-direction: column; }
  .action-btn { width: 100%; }
}
</style>