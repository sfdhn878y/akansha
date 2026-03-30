<template>
  <div class="create-job-page">
    <div class="page-header">
      <button @click="$router.push('/company-dashboard')" class="back-btn">← Back to Dashboard</button>
      <h1>Create a Drive</h1>
      <p>Post a new placement drive. It will be visible to students after admin approval.</p>
    </div>

    <div class="form-card">
      <div class="form-grid">
        <div class="form-group">
          <label>Drive Name *</label>
          <input v-model="job.title" placeholder="e.g. SDE Internship 2025" />
        </div>

        <div class="form-group">
          <label>Job Type *</label>
          <select v-model="job.job_type">
            <option value="">Select type</option>
            <option value="Full Time">Full Time</option>
            <option value="Internship">Internship</option>
            <option value="Part Time">Part Time</option>
            <option value="Contract">Contract</option>
          </select>
        </div>

        <div class="form-group">
          <label>Salary / Stipend *</label>
          <input v-model="job.salary" placeholder="e.g. 6 LPA or ₹15,000/month" />
        </div>

        <div class="form-group">
          <label>Application Deadline *</label>
          <input type="date" v-model="job.deadline" :min="today" />
        </div>

        <div class="form-group full-width">
          <label>Skills Required</label>
          <input v-model="job.skills_req" placeholder="e.g. Python, React, SQL, Communication" />
        </div>

        <div class="form-group full-width">
          <label>Job Description *</label>
          <textarea v-model="job.desc" placeholder="Describe the role, responsibilities, and what the candidate will be doing..."></textarea>
        </div>

        <div class="form-group full-width">
          <label>Eligibility Criteria</label>
          <textarea v-model="job.eligibility" placeholder="e.g. 7+ CGPA, CSE/IT/ECE branch, No active backlogs..."></textarea>
        </div>
      </div>

      <div v-if="error" class="msg-box error-box">⚠️ {{ error }}</div>
      <div v-if="success" class="msg-box success-box">✅ {{ success }}</div>

      <div class="form-actions">
        <button @click="$router.push('/company-dashboard')" class="btn btn-secondary">Cancel</button>
        <button @click="save" :disabled="loading" class="btn btn-primary">
          <span v-if="loading" class="btn-spinner"></span>
          {{ loading ? "Posting..." : "Post Drive" }}
        </button>
      </div>

      <div class="info-note">
        ℹ️ After posting, the drive will be reviewed by admin before becoming visible to students.
      </div>
    </div>
  </div>
</template>

<script>
import api from "@/services/api";

export default {
  name: "CreateJob",
  data() {
    return {
      job: { title: "", job_type: "", desc: "", skills_req: "", salary: "", eligibility: "", deadline: "" },
      loading: false,
      error: "",
      success: "",
      today: new Date().toISOString().split("T")[0],
    };
  },
  mounted() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || role !== "company") { this.$router.push("/login"); return; }
  },
  methods: {
    async save() {
      if (!this.job.title || !this.job.job_type || !this.job.deadline) {
        this.error = "Drive Name, Job Type and Deadline are required.";
        return;
      }
      if (!this.job.desc) {
        this.error = "Job Description is required.";
        return;
      }
      if (!this.job.salary) {
        this.error = "Salary/Stipend is required.";
        return;
      }

      this.loading = true;
      this.error = "";
      this.success = "";

      try {
        await api.post("/create_job", this.job);
        this.success = "Drive posted successfully! Waiting for admin approval.";
        this.job = { title: "", job_type: "", desc: "", skills_req: "", salary: "", eligibility: "", deadline: "" };
        setTimeout(() => this.$router.push("/company-dashboard"), 1500);
      } catch (e) {
        this.error = e.response?.data?.msg || "Could not post drive. Try again.";
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>

<style scoped>
* { box-sizing: border-box; margin: 0; padding: 0; }

.create-job-page {
  min-height: 100vh;
  background: #0f172a;
  color: white;
  font-family: 'Inter', -apple-system, sans-serif;
  padding: 0 0 60px;
}

.page-header {
  background: #1e293b;
  border-bottom: 1px solid #334155;
  padding: 20px 40px;
}

.back-btn {
  background: none;
  border: none;
  color: #60a5fa;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  margin-bottom: 12px;
  transition: color 0.15s;
}
.back-btn:hover { color: #93c5fd; }

.page-header h1 { font-size: 22px; font-weight: 700; margin-bottom: 6px; }
.page-header p { font-size: 13px; color: #64748b; }

.form-card {
  margin: 30px 40px;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 18px;
  padding: 32px;
  max-width: 760px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 24px;
}

.form-group { display: flex; flex-direction: column; gap: 7px; }
.full-width { grid-column: 1 / -1; }

.form-group label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #94a3b8;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 11px 14px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 9px;
  color: white;
  font-size: 14px;
  font-family: inherit;
  outline: none;
  transition: border-color 0.2s;
  -webkit-appearance: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus { border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59,130,246,0.12); }

.form-group textarea { resize: vertical; min-height: 100px; line-height: 1.6; }

.form-group input[type="date"]::-webkit-calendar-picker-indicator { filter: invert(1); cursor: pointer; }

.msg-box {
  padding: 12px 16px;
  border-radius: 9px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 16px;
}
.error-box { background: #450a0a; color: #fca5a5; border: 1px solid #991b1b; }
.success-box { background: #052e16; color: #86efac; border: 1px solid #166534; }

.form-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.btn {
  padding: 11px 24px;
  border-radius: 9px;
  border: none;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  display: flex; align-items: center; gap: 8px;
}

.btn-primary { background: #2563eb; color: white; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-secondary { background: #334155; color: #cbd5e1; }
.btn-secondary:hover { background: #475569; }

.btn-spinner {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.info-note {
  font-size: 12px;
  color: #475569;
  background: #0f172a;
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid #334155;
}

@media (max-width: 640px) {
  .form-card { margin: 20px 16px; padding: 20px; }
  .form-grid { grid-template-columns: 1fr; }
  .page-header { padding: 16px 20px; }
}
</style>