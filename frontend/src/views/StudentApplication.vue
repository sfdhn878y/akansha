<template>
  <div class="student-app-page">
    <!-- Loading -->
    <div v-if="loading" class="loading-overlay">
      <div class="spinner"></div>
    </div>

    <!-- HEADER -->
    <header class="header">
      <div class="header-left">
        <div class="back-btn" @click="$router.back()">←</div>
        <div>
          <p class="page-label">Application Detail</p>
          <h1>{{ data.drive_name || 'Application' }}</h1>
        </div>
      </div>
      <div class="header-right">
        <span :class="['status-pill', getStatusClass(data.status)]">{{ data.status }}</span>
        <button @click="$router.push('/student-dashboard')" class="btn btn-outline">
          ← Dashboard
        </button>
      </div>
    </header>

    <!-- CONTENT -->
    <div class="content" v-if="!loading">

      <!-- Application Info Card -->
      <div class="detail-card">
        <div class="card-top">
          <div class="app-icon">📋</div>
          <div>
            <h2>{{ data.drive_name }}</h2>
            <p class="company-name">{{ data.company_name }}</p>
          </div>
        </div>

        <div class="info-grid">
          <div class="info-block">
            <span class="info-label">Your Name</span>
            <span class="info-val">{{ data.student_name }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Email</span>
            <span class="info-val">{{ data.student_email }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Department</span>
            <span class="info-val">{{ data.department || 'Not set' }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">CGPA</span>
            <span class="info-val">{{ data.cgpa || 'Not provided' }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Applied On</span>
            <span class="info-val">{{ data.apply_date }}</span>
          </div>
          <div class="info-block">
            <span class="info-label">Current Status</span>
            <span :class="['status-pill', getStatusClass(data.status)]">{{ data.status }}</span>
          </div>
        </div>

        <div class="full-block">
          <span class="info-label">Skills</span>
          <p class="desc-box">{{ data.skills || 'No skills mentioned in profile' }}</p>
        </div>

        <div class="resume-row" v-if="data.resume">
          <a :href="data.resume" target="_blank" class="btn btn-resume">📄 View Resume</a>
        </div>
        <div v-else class="no-resume">No resume uploaded in your profile</div>
      </div>

      <!-- Status Timeline -->
      <div class="status-card">
        <h3>Application Status</h3>
        <div class="timeline">
          <div
            v-for="step in statusSteps"
            :key="step.key"
            :class="['timeline-step', getStepState(step.key)]"
          >
            <div class="step-dot">{{ step.icon }}</div>
            <div class="step-info">
              <span class="step-label">{{ step.label }}</span>
              <span class="step-desc">{{ step.desc }}</span>
            </div>
          </div>
        </div>
      </div>

    </div>

  </div>
</template>

<script>
import api from "@/services/api";

export default {
  name: "StudentApplication",
  data() {
    return {
      loading: false,
      data: {},
      statusSteps: [
        { key: "Applied",     icon: "📝", label: "Applied",     desc: "Your application was submitted" },
        { key: "Shortlisted", icon: "✅", label: "Shortlisted", desc: "You have been shortlisted!" },
        { key: "Waitlisted",  icon: "⏳", label: "Waitlisted",  desc: "You are on the waitlist" },
        { key: "Rejected",    icon: "❌", label: "Rejected",    desc: "Application was not selected" },
      ],
    };
  },
  async mounted() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || role !== "student") {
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
        const res = await api.get(`/admin/application/${appId}`);
        this.data = res.data;
      } catch (e) {
        console.error("Error loading application:", e);
      } finally {
        this.loading = false;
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

    getStepState(stepKey) {
      const s = this.data.status;
      if (!s) return "";
      if (s === "Rejected") return stepKey === "Rejected" ? "step-rejected" : "step-done";
      if (s === stepKey) return "step-active";
      const order = ["Applied", "Shortlisted", "Waitlisted"];
      if (order.indexOf(stepKey) < order.indexOf(s)) return "step-done";
      return "";
    },
  },
};
</script>

<style scoped>
* { box-sizing: border-box; margin: 0; padding: 0; }

.student-app-page {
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
  white-space: nowrap;
}
.pill-approved { background: #052e16; color: #86efac; }
.pill-pending { background: #422006; color: #fde68a; }
.pill-rejected { background: #450a0a; color: #fca5a5; }
.pill-waitlisted { background: #1e3a5f; color: #93c5fd; }

.content {
  padding: 28px 40px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 760px;
}

.detail-card, .status-card {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 16px;
  padding: 24px;
}

.card-top {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 22px;
  padding-bottom: 18px;
  border-bottom: 1px solid #334155;
}

.app-icon {
  width: 50px; height: 50px;
  background: rgba(59,130,246,0.1);
  border: 1px solid rgba(59,130,246,0.3);
  border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; flex-shrink: 0;
}

.card-top h2 { font-size: 18px; font-weight: 700; color: #e2e8f0; }
.company-name { font-size: 13px; color: #64748b; margin-top: 4px; }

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

.full-block { margin-top: 4px; margin-bottom: 18px; }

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

.resume-row { margin-top: 4px; }
.no-resume { font-size: 13px; color: #475569; font-style: italic; }

/* STATUS CARD */
.status-card h3 { font-size: 15px; font-weight: 700; margin-bottom: 20px; color: #e2e8f0; }

.timeline { display: flex; flex-direction: column; gap: 0; }

.timeline-step {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid #1e293b;
  opacity: 0.35;
  transition: opacity 0.2s;
}
.timeline-step:last-child { border-bottom: none; }
.timeline-step.step-done { opacity: 0.6; }
.timeline-step.step-active { opacity: 1; }
.timeline-step.step-rejected { opacity: 1; }

.step-dot {
  width: 36px; height: 36px;
  border-radius: 50%;
  background: #334155;
  display: flex; align-items: center; justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.step-active .step-dot { background: rgba(59,130,246,0.2); border: 2px solid #3b82f6; }
.step-rejected .step-dot { background: rgba(220,38,38,0.15); border: 2px solid #dc2626; }

.step-info { display: flex; flex-direction: column; gap: 2px; }
.step-label { font-size: 14px; font-weight: 700; color: #e2e8f0; }
.step-desc { font-size: 12px; color: #64748b; }

/* BUTTONS */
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

@media (max-width: 768px) {
  .header, .content { padding-left: 20px; padding-right: 20px; }
  .info-grid { grid-template-columns: 1fr; }
}
</style>