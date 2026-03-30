<template>
  <div class="company-page">
    <!-- Loading -->
    <div v-if="loading" class="loading-overlay">
      <div class="spinner"></div>
    </div>

    <!-- HEADER -->
    <header class="header">
      <div class="header-left">
        <div class="company-logo">{{ companyInitial }}</div>
        <div>
          <h1>{{ companyName || 'Welcome' }}</h1>
          <p class="header-sub">{{ companyInfo.industry }} {{ companyInfo.location ? '· ' + companyInfo.location : '' }}</p>
        </div>
      </div>
      <div class="header-right">
        <button @click="goToCreateJob" class="btn btn-primary">+ Create Drive</button>
        <button @click="toggleProfileForm" class="btn btn-outline">
          {{ showForm ? 'Close Profile' : (hasProfile ? 'Edit Profile' : 'Setup Profile') }}
        </button>
        <button @click="logout" class="btn btn-danger">Logout</button>
      </div>
    </header>

    <!-- STATS -->
    <div class="stats-row" v-if="stats">
      <div class="stat-card">
        <span class="stat-num">{{ stats.total_jobs }}</span>
        <span class="stat-label">Total Drives</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ stats.total_applications }}</span>
        <span class="stat-label">Applications</span>
      </div>
      <div class="stat-card">
        <span class="stat-num">{{ stats.shortlisted }}</span>
        <span class="stat-label">Shortlisted</span>
      </div>
    </div>

    <!-- PROFILE FORM -->
    <div v-if="showForm" class="profile-card">
      <h3>{{ hasProfile ? 'Edit Company Profile' : 'Create Company Profile' }}</h3>
      <div class="profile-grid">
        <div class="form-group">
          <label>Company Name *</label>
          <input v-model="profile.company_name" placeholder="e.g. TechCorp Pvt Ltd" />
        </div>
        <div class="form-group">
          <label>Industry *</label>
          <input v-model="profile.industry" placeholder="e.g. Information Technology" />
        </div>
        <div class="form-group">
          <label>Website</label>
          <input v-model="profile.website" placeholder="https://yourcompany.com" />
        </div>
        <div class="form-group">
          <label>Location *</label>
          <input v-model="profile.location" placeholder="e.g. Bangalore, India" />
        </div>
        <div class="form-group">
          <label>Company Size</label>
          <select v-model="profile.comp_size">
            <option value="">Select size</option>
            <option value="1-50">1-50 employees</option>
            <option value="51-200">51-200 employees</option>
            <option value="201-500">201-500 employees</option>
            <option value="500+">500+ employees</option>
          </select>
        </div>
      </div>
      <div class="form-group full-width">
        <label>Company Description</label>
        <textarea v-model="profile.des" placeholder="Describe your company, culture, vision..."></textarea>
      </div>
      <div v-if="profileMsg" :class="['msg-box', profileMsgType]">{{ profileMsg }}</div>
      <button @click="submitProfile" :disabled="profileLoading" class="btn btn-success">
        {{ profileLoading ? 'Saving...' : (hasProfile ? 'Update Profile' : 'Create Profile') }}
      </button>
    </div>

    <!-- CONTENT -->
    <div class="dashboard-content">

      <!-- Upcoming Drives -->
      <div class="section-card">
        <div class="section-header">
          <h2>Upcoming Drives</h2>
          <span class="badge">{{ upcomingDrives.length }}</span>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Sr No.</th>
                <th>Drive Name</th>
                <th>Type</th>
                <th>Salary</th>
                <th>Deadline</th>
                <th>Status</th>
                <th>Applications</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="!upcomingDrives.length">
                <td colspan="8" class="empty">No upcoming drives. Create one!</td>
              </tr>
              <tr v-for="(drive, i) in upcomingDrives" :key="drive.id">
                <td class="muted">{{ i + 1001 }}.</td>
                <td class="bold-cell">{{ drive.title }}</td>
                <td class="muted">{{ drive.job_type }}</td>
                <td class="green-text">{{ drive.salary }}</td>
                <td class="muted">{{ drive.deadline }}</td>
                <td>
                  <span :class="['status-pill', drive.approve ? 'pill-approved' : 'pill-pending']">
                    {{ drive.approve ? 'Approved' : 'Pending Approval' }}
                  </span>
                </td>
                <td>
                  <span class="app-badge">{{ drive.applications_count }}</span>
                </td>
                <td>
                  <div class="btn-row">
                    <button v-if="drive.approve" @click="viewApplications(drive)" class="sm-btn btn-view">
                      View Applications
                    </button>
                    <button @click="completeDrive(drive.id)" class="sm-btn btn-complete">
                      Mark Complete
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Closed Drives -->
      <div class="section-card">
        <div class="section-header">
          <h2>Closed Drives</h2>
          <span class="badge closed-badge">{{ closedDrives.length }}</span>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Sr No.</th>
                <th>Drive Name</th>
                <th>Type</th>
                <th>Salary</th>
                <th>Date</th>
                <th>Total Applications</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="!closedDrives.length">
                <td colspan="6" class="empty">No closed drives yet</td>
              </tr>
              <tr v-for="(drive, i) in closedDrives" :key="drive.id">
                <td class="muted">{{ i + 1011 }}.</td>
                <td class="bold-cell">{{ drive.title }}</td>
                <td class="muted">{{ drive.job_type }}</td>
                <td class="green-text">{{ drive.salary }}</td>
                <td class="muted">{{ drive.created_at }}</td>
                <td><span class="app-badge">{{ drive.applications_count }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>

    <!-- APPLICATIONS MODAL -->
    <div v-if="showAppsModal" class="modal-overlay" @click.self="showAppsModal = false">
      <div class="modal-box large-modal">
        <div class="modal-header">
          <div>
            <h2>Applications — {{ selectedDriveTitle }}</h2>
            <p class="modal-sub">Review and update application statuses</p>
          </div>
          <button @click="showAppsModal = false" class="close-btn">✕</button>
        </div>
        <div class="modal-body">
          <div v-if="!driveApplications.length" class="empty">No applications received yet</div>
          <div v-for="app in driveApplications" :key="app.id" class="app-card">
            <div class="app-avatar">{{ app.student_name[0] }}</div>
            <div class="app-info">
              <div class="app-name">{{ app.student_name }}</div>
              <div class="app-meta">{{ app.department }} {{ app.cgpa ? '· CGPA: ' + app.cgpa : '' }}</div>
              <div class="app-skills">{{ app.skills }}</div>
            </div>
            <div class="app-actions">
              <span :class="['status-pill', getStatusClass(app.status)]">{{ app.status }}</span>
              <select v-model="app.newStatus" class="status-select">
                <option value="">Change Status</option>
                <option value="Shortlisted">Shortlist</option>
                <option value="Waitlisted">Waitlist</option>
                <option value="Rejected">Reject</option>
              </select>
              <button @click="updateStatus(app)" :disabled="!app.newStatus" class="sm-btn btn-save">
                Save
              </button>
              <a v-if="app.resume" :href="app.resume" target="_blank" class="sm-btn btn-resume">
                Resume
              </a>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="showAppsModal = false" class="btn btn-outline">Close</button>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import api from "@/services/api";

export default {
  name: "CompanyDashboard",
  data() {
    return {
      loading: false,
      companyName: "",
      companyInfo: { industry: "", location: "" },
      companyInitial: "C",
      hasProfile: false,
      showForm: false,

      profile: { company_name: "", industry: "", website: "", location: "", comp_size: "", des: "" },
      profileMsg: "",
      profileMsgType: "success-box",
      profileLoading: false,

      stats: null,
      upcomingDrives: [],
      closedDrives: [],

      showAppsModal: false,
      selectedDriveId: null,
      selectedDriveTitle: "",
      driveApplications: [],
    };
  },

  async mounted() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || role !== "company") { this.$router.push("/login"); return; }
    await this.loadAll();
  },

  methods: {
    async loadAll() {
      this.loading = true;
      try {
        const [profileRes, jobsRes, statsRes] = await Promise.all([
          api.get("/company/profile"),
          api.get("/company/jobs"),
          api.get("/company/dashboard_stats"),
        ]);

        const p = profileRes.data;
        this.hasProfile = p.has_profile;
        this.companyName = p.company_name || localStorage.getItem("userName") || "";
        this.companyInitial = this.companyName ? this.companyName[0].toUpperCase() : "C";
        this.companyInfo = { industry: p.industry || "", location: p.location || "" };

        if (p.has_profile) {
          this.profile = { ...this.profile, ...p };
        }

        const all = jobsRes.data.jobs || [];
        if (!this.companyName && jobsRes.data.company_name) {
          this.companyName = jobsRes.data.company_name;
          this.companyInitial = this.companyName[0]?.toUpperCase() || "C";
        }

        this.upcomingDrives = all.filter(j => !j.closed);
        this.closedDrives = all.filter(j => j.closed);
        this.stats = statsRes.data;

      } catch (e) {
        console.error("Load error:", e);
      } finally {
        this.loading = false;
      }
    },

    toggleProfileForm() {
      this.showForm = !this.showForm;
      this.profileMsg = "";
    },

    async submitProfile() {
      if (!this.profile.company_name || !this.profile.industry || !this.profile.location) {
        this.profileMsg = "Company Name, Industry and Location are required";
        this.profileMsgType = "error-box";
        return;
      }
      this.profileLoading = true;
      this.profileMsg = "";
      try {
        await api.post("/company_dashboard/company_profile", this.profile);
        this.profileMsg = this.hasProfile ? "Profile updated!" : "Profile created successfully!";
        this.profileMsgType = "success-box";
        this.hasProfile = true;
        this.companyName = this.profile.company_name;
        this.companyInitial = this.companyName[0].toUpperCase();
        this.companyInfo = { industry: this.profile.industry, location: this.profile.location };
        setTimeout(() => { this.showForm = false; this.profileMsg = ""; }, 1500);
      } catch (e) {
        this.profileMsg = e.response?.data?.msg || e.response?.data?.message || "Error saving profile";
        this.profileMsgType = "error-box";
      } finally {
        this.profileLoading = false;
      }
    },

    goToCreateJob() {
      if (!this.hasProfile) {
        alert("Please create your company profile first before posting a drive.");
        this.showForm = true;
        return;
      }
      this.$router.push("/create-job");
    },

    async completeDrive(driveId) {
      if (!confirm("Mark this drive as complete? It will be moved to Closed Drives.")) return;
      try {
        await api.post(`/company/drive/${driveId}/complete`);
        await this.loadAll();
      } catch (e) { alert(e.response?.data?.msg || "Error"); }
    },

    async viewApplications(drive) {
      this.selectedDriveId = drive.id;
      this.selectedDriveTitle = drive.title;
      this.showAppsModal = true;
      try {
        const res = await api.get(`/company/drive/${drive.id}/applications`);
        this.driveApplications = (res.data.applications || []).map(a => ({ ...a, newStatus: "" }));
      } catch (e) {
        alert("Could not load applications");
        this.showAppsModal = false;
      }
    },

    async updateStatus(app) {
      if (!app.newStatus) return;
      try {
        await api.post(`/company/application/${app.id}/status`, { status: app.newStatus });
        app.status = app.newStatus;
        app.newStatus = "";
      } catch (e) { alert(e.response?.data?.msg || "Error updating status"); }
    },

    getStatusClass(status) {
      if (!status) return "";
      const s = status.toLowerCase();
      if (s === "shortlisted") return "pill-approved";
      if (s === "rejected") return "pill-rejected";
      if (s === "waitlisted") return "pill-waitlisted";
      return "pill-pending";
    },

    logout() {
      localStorage.clear();
      this.$router.push("/login");
    }
  }
};
</script>

<style scoped>
* { box-sizing: border-box; margin: 0; padding: 0; }

.company-page {
  min-height: 100vh;
  background: #0f172a;
  font-family: 'Inter', -apple-system, sans-serif;
  color: white;
  padding-bottom: 40px;
}

/* LOADING */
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

/* HEADER */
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

.company-logo {
  width: 46px; height: 46px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white;
  font-size: 20px;
  font-weight: 800;
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
}

.header-left h1 { font-size: 20px; font-weight: 700; }
.header-sub { font-size: 12px; color: #64748b; margin-top: 2px; }

.header-right { display: flex; align-items: center; gap: 10px; }

/* STATS */
.stats-row {
  display: flex;
  gap: 16px;
  padding: 24px 40px;
}

.stat-card {
  flex: 1;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 14px;
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-num { font-size: 32px; font-weight: 800; color: #60a5fa; }
.stat-label { font-size: 12px; color: #64748b; font-weight: 500; }

/* PROFILE FORM */
.profile-card {
  margin: 0 40px 24px;
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 16px;
  padding: 28px;
}

.profile-card h3 { font-size: 16px; font-weight: 700; margin-bottom: 20px; color: #e2e8f0; }

.profile-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.form-group { display: flex; flex-direction: column; gap: 6px; }
.full-width { grid-column: 1 / -1; }

.form-group label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #64748b;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 14px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 8px;
  color: white;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
  -webkit-appearance: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus { border-color: #3b82f6; }

.form-group textarea { resize: vertical; min-height: 80px; font-family: inherit; }

/* CONTENT */
.dashboard-content {
  padding: 0 40px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.section-card {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 16px;
  overflow: hidden;
}

.section-header {
  padding: 16px 22px;
  border-bottom: 1px solid #334155;
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-header h2 { font-size: 15px; font-weight: 700; color: #e2e8f0; }

.badge {
  background: #3b82f6;
  color: white;
  border-radius: 20px;
  padding: 2px 9px;
  font-size: 11px;
  font-weight: 700;
}

.closed-badge { background: #475569; }

.table-wrap { overflow-x: auto; }

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th {
  background: #0f172a;
  color: #64748b;
  padding: 12px 16px;
  text-align: left;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  white-space: nowrap;
}

.data-table td {
  padding: 13px 16px;
  border-bottom: 1px solid #334155;
  color: #cbd5e1;
  vertical-align: middle;
}

.data-table tr:last-child td { border-bottom: none; }
.data-table tr:hover td { background: rgba(59,130,246,0.04); }

.muted { color: #64748b; }
.bold-cell { font-weight: 600; color: #e2e8f0; }
.green-text { color: #22c55e; font-weight: 600; }

.app-badge {
  background: #1d4ed8;
  color: #bfdbfe;
  border-radius: 20px;
  padding: 2px 10px;
  font-size: 12px;
  font-weight: 700;
}

.empty {
  text-align: center;
  padding: 32px;
  color: #475569;
  font-style: italic;
}

/* STATUS PILLS */
.status-pill {
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
}
.pill-approved { background: #052e16; color: #86efac; }
.pill-pending { background: #422006; color: #fde68a; }
.pill-rejected { background: #450a0a; color: #fca5a5; }
.pill-waitlisted { background: #1e3a5f; color: #93c5fd; }

/* BUTTONS */
.btn {
  padding: 9px 18px;
  border-radius: 8px;
  border: none;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-primary { background: #2563eb; color: white; }
.btn-primary:hover { background: #1d4ed8; }
.btn-outline { background: transparent; border: 1px solid #60a5fa; color: #60a5fa; }
.btn-outline:hover { background: rgba(96,165,250,0.1); }
.btn-danger { background: #dc2626; color: white; }
.btn-danger:hover { background: #b91c1c; }
.btn-success { background: #16a34a; color: white; }
.btn-success:hover { background: #15803d; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-row { display: flex; gap: 6px; }

.sm-btn {
  padding: 5px 11px;
  border: none;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
  white-space: nowrap;
  text-decoration: none;
  display: inline-flex; align-items: center;
}

.btn-view { background: #1e3a5f; color: #93c5fd; }
.btn-view:hover { background: #1d4ed8; color: white; }
.btn-complete { background: #052e16; color: #86efac; }
.btn-complete:hover { background: #16a34a; color: white; }
.btn-save { background: #1d4ed8; color: white; }
.btn-save:hover:not(:disabled) { background: #2563eb; }
.btn-save:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-resume { background: #334155; color: #cbd5e1; }
.btn-resume:hover { background: #475569; }

/* MESSAGES */
.msg-box {
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 14px;
}
.success-box { background: #052e16; color: #86efac; border: 1px solid #166534; }
.error-box { background: #450a0a; color: #fca5a5; border: 1px solid #991b1b; }

/* MODAL */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.65);
  backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  z-index: 1000; padding: 20px;
}

.modal-box {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 20px;
  width: 100%;
  max-width: 520px;
  max-height: 88vh;
  overflow-y: auto;
}

.large-modal { max-width: 680px; }

.modal-header {
  padding: 20px 24px;
  border-bottom: 1px solid #334155;
  display: flex; align-items: center; justify-content: space-between;
}

.modal-header h2 { font-size: 17px; font-weight: 700; color: #e2e8f0; }
.modal-sub { font-size: 12px; color: #64748b; margin-top: 3px; }

.close-btn {
  background: #334155; border: none; border-radius: 8px;
  width: 32px; height: 32px; cursor: pointer; font-size: 14px;
  color: #94a3b8; transition: all 0.15s;
}
.close-btn:hover { background: #475569; color: white; }

.modal-body { padding: 20px 24px; }

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid #334155;
  display: flex; justify-content: flex-end;
}

/* APP CARDS IN MODAL */
.app-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 16px 0;
  border-bottom: 1px solid #334155;
}
.app-card:last-child { border-bottom: none; }

.app-avatar {
  width: 42px; height: 42px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white; font-size: 18px; font-weight: 700;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.app-info { flex: 1; }
.app-name { font-size: 14px; font-weight: 700; color: #e2e8f0; margin-bottom: 2px; }
.app-meta { font-size: 12px; color: #64748b; margin-bottom: 4px; }
.app-skills { font-size: 11px; color: #475569; }

.app-actions { display: flex; flex-direction: column; gap: 6px; align-items: flex-end; }

.status-select {
  padding: 5px 10px;
  background: #0f172a;
  border: 1px solid #334155;
  border-radius: 6px;
  color: #cbd5e1;
  font-size: 12px;
  outline: none;
  cursor: pointer;
}

@media (max-width: 1024px) {
  .header, .stats-row, .dashboard-content { padding-left: 20px; padding-right: 20px; }
  .profile-card { margin: 0 20px 20px; }
}

@media (max-width: 640px) {
  .header { flex-direction: column; align-items: flex-start; }
  .stats-row { flex-wrap: wrap; }
  .profile-grid { grid-template-columns: 1fr; }
  .app-card { flex-direction: column; }
  .app-actions { align-items: flex-start; flex-direction: row; flex-wrap: wrap; }
}
</style>