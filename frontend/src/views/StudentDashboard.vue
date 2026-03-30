<template>
  <div class="student-page">
    <!-- Loading -->
    <div v-if="loadingPage" class="loading-overlay">
      <div class="spinner"></div>
    </div>

    <!-- ============ SCREEN: MAIN DASHBOARD ============ -->
    <div v-if="screen === 'main'">
      <header class="header">
        <div class="header-left">
          <div class="avatar">{{ initials }}</div>
          <div>
            <h1>Welcome, {{ student.studentName || student.name || 'Student' }}</h1>
            <p class="header-sub">{{ student.department || 'Department not set' }}</p>
          </div>
        </div>
        <div class="header-nav">
          <span @click="screen = 'applications'" class="nav-link">Applications</span>
          <span class="sep">|</span>
          <span @click="screen = 'editProfile'" class="nav-link">Edit Profile</span>
          <span class="sep">|</span>
          <span @click="logout" class="nav-link red-link">Logout</span>
        </div>
      </header>

      <div class="main-content">
        <!-- Search -->
        <div class="search-bar-wrap">
          <span class="search-icon">🔍</span>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search companies by name, industry..."
            class="search-input"
          />
          <button v-if="searchQuery" @click="searchQuery = ''" class="clear-btn">✕</button>
        </div>

        <!-- Organizations -->
        <div class="section">
          <h2 class="section-title">Organizations</h2>
          <div v-if="loadingData" class="empty-box">Loading companies...</div>
          <div v-else-if="!filteredCompanies.length" class="empty-box">
            {{ searchQuery ? 'No companies match your search' : 'No companies available right now' }}
          </div>
          <div v-else>
            <div v-for="company in filteredCompanies" :key="company.company_id" class="list-row">
              <div class="row-info">
                <span class="row-name">{{ company.company_name }}</span>
                <span class="row-meta">{{ company.industry }} {{ company.location ? '· ' + company.location : '' }}</span>
              </div>
              <button @click="openCompany(company)" class="btn-action">View Details</button>
            </div>
          </div>
        </div>

        <!-- Applied Drives -->
        <div class="section">
          <h2 class="section-title">Applied Drives</h2>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Sr No.</th>
                  <th>Drive Name</th>
                  <th>Company</th>
                  <th>Date</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="!applications.length">
                  <td colspan="6" class="empty">No applied drives yet. Browse companies above!</td>
                </tr>
                <tr v-for="(app, i) in recentApps" :key="app.app_id">
                  <td class="muted">{{ i + 1 }}.</td>
                  <td class="bold-cell">{{ app.job_title }}</td>
                  <td>{{ app.company_name }}</td>
                  <td class="muted">{{ app.date }}</td>
                  <td>
                    <span :class="['status-pill', getStatusClass(app.status)]">{{ app.status }}</span>
                  </td>
                  <td>
                    <button @click="screen = 'applications'" class="btn-sm">View All</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="applications.length > 3" class="view-more-wrap">
            <button @click="screen = 'applications'" class="btn-link">
              View all {{ applications.length }} applications →
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- ============ SCREEN: COMPANY DETAIL ============ -->
    <div v-if="screen === 'company'">
      <header class="header">
        <div class="header-left">
          <div class="company-logo">{{ selectedCompany.company_name ? selectedCompany.company_name[0] : 'C' }}</div>
          <div>
            <p class="page-label">Company</p>
            <h1>{{ selectedCompany.company_name }}</h1>
          </div>
        </div>
        <div class="header-nav">
          <span @click="screen = 'applications'" class="nav-link">Applications</span>
          <span class="sep">|</span>
          <span @click="screen = 'main'" class="nav-link">← Back</span>
        </div>
      </header>

      <div class="main-content">
        <div class="overview-section">
          <h3 class="section-title">Overview</h3>
          <p class="overview-text">{{ selectedCompany.des || 'No company description available.' }}</p>
          <div class="meta-chips">
            <div v-if="selectedCompany.industry" class="meta-chip">
              <span class="chip-key">Industry</span>
              <span class="chip-val">{{ selectedCompany.industry }}</span>
            </div>
            <div v-if="selectedCompany.location" class="meta-chip">
              <span class="chip-key">Location</span>
              <span class="chip-val">{{ selectedCompany.location }}</span>
            </div>
            <div v-if="selectedCompany.comp_size" class="meta-chip">
              <span class="chip-key">Size</span>
              <span class="chip-val">{{ selectedCompany.comp_size }}</span>
            </div>
            <a v-if="selectedCompany.website" :href="selectedCompany.website" target="_blank" class="meta-chip link-chip">
              <span class="chip-key">Website</span>
              <span class="chip-val blue-val">{{ selectedCompany.website }}</span>
            </a>
          </div>
        </div>

        <h3 class="section-title">Current Drives</h3>
        <div v-if="loadingCompany" class="empty-box">Loading drives...</div>
        <div v-else-if="!companyJobs.length" class="empty-box">No active drives for this company right now</div>
        <div v-else>
          <div v-for="job in companyJobs" :key="job.id" class="list-row">
            <div class="row-info">
              <span class="row-name">{{ job.title }}</span>
              <span class="row-meta">{{ job.job_type }} · {{ job.salary }} · Due: {{ job.deadline }}</span>
            </div>
            <button @click="openDrive(job)" class="btn-action">View Details</button>
          </div>
        </div>

        <button @click="screen = 'main'" class="btn-back-full">← Back to Organizations</button>
      </div>
    </div>

    <!-- ============ SCREEN: DRIVE DETAIL ============ -->
    <div v-if="screen === 'drive'">
      <header class="header">
        <div class="header-left">
          <div>
            <p class="page-label">Drive Detail</p>
            <h1>{{ selectedDrive.title }}</h1>
          </div>
        </div>
        <div class="header-nav">
          <span @click="screen = 'company'" class="nav-link">← Back</span>
        </div>
      </header>

      <div class="main-content">
        <div class="drive-detail-card">
          <div class="drive-detail-body">
            <div class="drive-left">
              <div class="field-block">
                <span class="field-label">Job Title</span>
                <span class="field-val">{{ selectedDrive.title }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Job Type</span>
                <span class="field-val">{{ selectedDrive.job_type || 'N/A' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Salary / Stipend</span>
                <span class="field-val green-val">{{ selectedDrive.salary || 'N/A' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Location</span>
                <span class="field-val">{{ selectedDrive.location || selectedCompany.location || 'N/A' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Application Deadline</span>
                <span class="field-val red-val">{{ selectedDrive.deadline || 'N/A' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Skills Required</span>
                <span class="field-val">{{ selectedDrive.skills_req || 'N/A' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Eligibility</span>
                <span class="field-val">{{ selectedDrive.eligibility || 'Not specified' }}</span>
              </div>
              <div class="field-block">
                <span class="field-label">Job Description</span>
                <p class="field-desc">{{ selectedDrive.desc || 'No description provided.' }}</p>
              </div>
            </div>
            <div class="drive-right">
              <div class="company-card-widget">
                <div class="circles">
                  <div class="circle c-red"></div>
                  <div class="circle c-teal"></div>
                  <div class="circle c-blue"></div>
                </div>
                <p class="company-label">{{ selectedCompany.company_name }}</p>
                <p class="company-meta">{{ selectedCompany.industry }}</p>
                <p class="company-meta">{{ selectedCompany.location }}</p>
              </div>
            </div>
          </div>
          <div class="drive-actions">
            <button
              @click="applyJob"
              :disabled="alreadyApplied || applyLoading"
              :class="['btn-apply', alreadyApplied ? 'btn-applied' : '']"
            >
              <span v-if="applyLoading" class="btn-spinner"></span>
              {{ applyLoading ? 'Applying...' : alreadyApplied ? '✓ Already Applied' : 'Apply Now' }}
            </button>
            <button @click="screen = 'company'" class="btn-back">Go Back</button>
          </div>
        </div>
      </div>
    </div>

    <!-- ============ SCREEN: APPLICATION HISTORY ============ -->
    <div v-if="screen === 'applications'">
      <header class="header">
        <div class="header-left">
          <div class="avatar">{{ initials }}</div>
          <div>
            <h1>Application History</h1>
            <p class="header-sub">{{ student.studentName || student.name }} · {{ student.department || 'N/A' }}</p>
          </div>
        </div>
        <div class="header-nav">
          <span @click="screen = 'main'" class="nav-link">← Dashboard</span>
        </div>
      </header>

      <div class="main-content">
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Drive No.</th>
                <th>Interview</th>
                <th>Job Title</th>
                <th>Company</th>
                <th>Applied On</th>
                <th>Result</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="!applications.length">
                <td colspan="6" class="empty">No application history. Start applying to drives!</td>
              </tr>
              <tr v-for="(app, i) in applications" :key="app.app_id">
                <td class="muted">{{ i + 1 }}.</td>
                <td class="muted">In-person</td>
                <td class="bold-cell">{{ app.job_title }}</td>
                <td>{{ app.company_name }}</td>
                <td class="muted">{{ app.date }}</td>
                <td>
                  <span :class="['status-pill', getStatusClass(app.status)]">{{ app.status }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- ============ SCREEN: EDIT PROFILE ============ -->
    <div v-if="screen === 'editProfile'">
      <header class="header">
        <div class="header-left">
          <div class="avatar">{{ initials }}</div>
          <div>
            <h1>Edit Profile</h1>
            <p class="header-sub">{{ student.studentName || student.name }}</p>
          </div>
        </div>
        <div class="header-nav">
          <span @click="screen = 'main'" class="nav-link">← Dashboard</span>
        </div>
      </header>

      <div class="main-content">
        <div v-if="profileMsg" :class="['profile-msg', profileMsgType]">{{ profileMsg }}</div>

        <div class="profile-grid">
          <div class="profile-form-card">
            <h3 class="form-card-title">📋 Academic Details</h3>
            <div class="form-group">
              <label>Full Name</label>
              <input v-model="editProfile.name" disabled class="disabled-input" />
            </div>
            <div class="form-group">
              <label>Department / Branch</label>
              <input v-model="editProfile.department" placeholder="e.g. Computer Science and Engineering" />
            </div>
            <div class="form-group">
              <label>CGPA</label>
              <input v-model="editProfile.cgpa" type="number" step="0.01" min="0" max="10" placeholder="e.g. 8.5" />
            </div>
            <div class="form-group">
              <label>Education</label>
              <textarea v-model="editProfile.education" placeholder="e.g. B.Tech CSE, XYZ University, 2021-2025"></textarea>
            </div>
          </div>

          <div class="profile-form-card">
            <h3 class="form-card-title">💼 Skills & Resume</h3>
            <div class="form-group">
              <label>Skills (comma-separated)</label>
              <textarea v-model="editProfile.skills" placeholder="e.g. Python, Machine Learning, React, SQL, Communication"></textarea>
            </div>
            <div class="form-group">
              <label>Resume Link (Google Drive / Portfolio)</label>
              <input v-model="editProfile.resume" placeholder="https://drive.google.com/..." />
            </div>
            <div v-if="editProfile.resume" class="resume-preview">
              <span>📎 Resume linked</span>
              <a :href="editProfile.resume" target="_blank" class="resume-link">View Resume →</a>
            </div>
          </div>
        </div>

        <div class="profile-actions">
          <button @click="screen = 'main'" class="btn btn-secondary">Cancel</button>
          <button @click="saveProfile" :disabled="savingProfile" class="btn btn-primary">
            <span v-if="savingProfile" class="btn-spinner"></span>
            {{ savingProfile ? 'Saving...' : 'Save Profile' }}
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import api from "@/services/api";

export default {
  name: "StudentDashboard",
  data() {
    return {
      loadingPage: false,
      loadingData: false,
      loadingCompany: false,
      applyLoading: false,

      screen: "main",
      searchQuery: "",

      student: {},
      companies: [],
      applications: [],

      selectedCompany: {},
      companyJobs: [],
      selectedDrive: {},

      editProfile: { name: "", department: "", cgpa: "", skills: "", education: "", resume: "" },
      profileMsg: "",
      profileMsgType: "success-msg",
      savingProfile: false,
    };
  },

  computed: {
    initials() {
      const name = this.student.studentName || this.student.name || "";
      return name.split(" ").map(n => n[0]).join("").toUpperCase().slice(0, 2);
    },
    filteredCompanies() {
      if (!this.searchQuery.trim()) return this.companies;
      const q = this.searchQuery.toLowerCase();
      return this.companies.filter(c =>
        c.company_name?.toLowerCase().includes(q) ||
        c.industry?.toLowerCase().includes(q) ||
        c.location?.toLowerCase().includes(q)
      );
    },
    recentApps() {
      return this.applications.slice(0, 3);
    },
    alreadyApplied() {
      return this.applications.some(a => a.job_id === this.selectedDrive.id);
    },
  },

  async mounted() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");
    if (!token || role !== "student") { this.$router.push("/login"); return; }
    await this.loadAll();
  },

  methods: {
    async loadAll() {
      this.loadingPage = true;
      try {
        const [profileRes, appsRes] = await Promise.all([
          api.get("/student/profile"),
          api.get("/student/applications"),
        ]);
        this.student = profileRes.data;
        this.editProfile = { ...profileRes.data };
        this.applications = appsRes.data;

        await this.loadCompanies();
      } catch (e) {
        console.error("Load error:", e);
      } finally {
        this.loadingPage = false;
      }
    },

    async loadCompanies() {
      this.loadingData = true;
      try {
        const res = await api.get("/student/companies");
        this.companies = res.data;
      } catch (e) {
        console.error("Companies error:", e);
      } finally {
        this.loadingData = false;
      }
    },

    async openCompany(company) {
      this.selectedCompany = company;
      this.screen = "company";
      this.loadingCompany = true;
      try {
        const res = await api.get(`/student/company/${company.company_id}`);
        this.selectedCompany = { ...company, ...res.data };
        this.companyJobs = res.data.jobs || [];
      } catch (e) {
        this.companyJobs = [];
      } finally {
        this.loadingCompany = false;
      }
    },

    openDrive(job) {
      this.selectedDrive = job;
      this.screen = "drive";
    },

    async applyJob() {
      if (this.alreadyApplied) return;
      this.applyLoading = true;
      try {
        await api.post(`/student/apply/${this.selectedDrive.id}`);
        const appsRes = await api.get("/student/applications");
        this.applications = appsRes.data;
        alert("✅ Applied successfully!");
      } catch (e) {
        alert(e.response?.data?.msg || "Could not apply. Try again.");
      } finally {
        this.applyLoading = false;
      }
    },

    async saveProfile() {
      this.savingProfile = true;
      this.profileMsg = "";
      try {
        await api.put("/student/profile", {
          department: this.editProfile.department,
          cgpa: this.editProfile.cgpa,
          skills: this.editProfile.skills,
          education: this.editProfile.education,
          resume: this.editProfile.resume,
        });
        this.student = { ...this.student, ...this.editProfile };
        this.profileMsg = "Profile updated successfully!";
        this.profileMsgType = "success-msg";
        setTimeout(() => { this.profileMsg = ""; this.screen = "main"; }, 1500);
      } catch (e) {
        this.profileMsg = e.response?.data?.msg || "Error saving profile";
        this.profileMsgType = "error-msg";
      } finally {
        this.savingProfile = false;
      }
    },

    getStatusClass(status) {
      if (!status) return "";
      const s = status.toLowerCase();
      if (s === "shortlisted") return "pill-success";
      if (s === "rejected") return "pill-danger";
      if (s === "waitlisted") return "pill-info";
      return "pill-warning";
    },

    logout() {
      localStorage.clear();
      this.$router.push("/login");
    },
  }
};
</script>

<style scoped>
* { box-sizing: border-box; margin: 0; padding: 0; }

.student-page {
  min-height: 100vh;
  background: #f4f6fb;
  font-family: 'Inter', -apple-system, sans-serif;
  color: #1e293b;
  padding-bottom: 60px;
}

/* LOADING */
.loading-overlay {
  position: fixed; inset: 0;
  background: rgba(244,246,251,0.85);
  display: flex; align-items: center; justify-content: center;
  z-index: 9999;
}
.spinner {
  width: 40px; height: 40px;
  border: 4px solid #e2e8f0;
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* HEADER */
.header {
  background: white;
  border-bottom: 1px solid #e2e8f0;
  padding: 16px 40px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  position: sticky; top: 0; z-index: 10;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}

.header-left { display: flex; align-items: center; gap: 14px; }

.avatar {
  width: 46px; height: 46px;
  background: linear-gradient(135deg, #3b82f6, #8b5cf6);
  color: white; font-size: 18px; font-weight: 800;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.company-logo {
  width: 46px; height: 46px;
  background: linear-gradient(135deg, #0f172a, #334155);
  color: white; font-size: 20px; font-weight: 800;
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.header-left h1 { font-size: 20px; font-weight: 700; color: #0f172a; }
.header-sub { font-size: 13px; color: #64748b; margin-top: 2px; }

.page-label { font-size: 11px; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 2px; }

.header-nav { display: flex; align-items: center; gap: 8px; }

.nav-link {
  font-size: 13px;
  font-weight: 600;
  color: #3b82f6;
  cursor: pointer;
  transition: color 0.15s;
}
.nav-link:hover { color: #1d4ed8; }
.red-link { color: #dc2626; }
.red-link:hover { color: #b91c1c; }
.sep { color: #e2e8f0; font-size: 14px; }

/* MAIN CONTENT */
.main-content { padding: 28px 40px; max-width: 1100px; }

/* SEARCH */
.search-bar-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  background: white;
  border: 1.5px solid #e2e8f0;
  border-radius: 12px;
  padding: 10px 16px;
  margin-bottom: 28px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  transition: border-color 0.2s;
}
.search-bar-wrap:focus-within { border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59,130,246,0.10); }

.search-icon { font-size: 16px; color: #94a3b8; }

.search-input {
  flex: 1; border: none; outline: none; font-size: 14px;
  color: #1e293b; background: transparent;
}
.search-input::placeholder { color: #94a3b8; }

.clear-btn {
  background: #f1f5f9; border: none; border-radius: 6px;
  width: 24px; height: 24px; cursor: pointer; color: #64748b; font-size: 12px;
  transition: all 0.15s;
}
.clear-btn:hover { background: #e2e8f0; }

/* SECTION */
.section { margin-bottom: 36px; }
.section-title { font-size: 14px; font-weight: 700; color: #0f172a; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 14px; }

/* LIST ROW */
.list-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: white;
  border: 1.5px solid #e2e8f0;
  border-radius: 12px;
  padding: 14px 18px;
  margin-bottom: 8px;
  gap: 12px;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.list-row:hover { border-color: #3b82f6; box-shadow: 0 4px 12px rgba(59,130,246,0.08); }

.row-info { display: flex; flex-direction: column; gap: 3px; }
.row-name { font-size: 14px; font-weight: 600; color: #1e293b; }
.row-meta { font-size: 12px; color: #64748b; }

.btn-action {
  padding: 7px 18px;
  background: #eff6ff;
  color: #2563eb;
  border: 1.5px solid #bfdbfe;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
  white-space: nowrap;
}
.btn-action:hover { background: #2563eb; color: white; border-color: #2563eb; }

/* TABLE */
.table-wrap { background: white; border: 1.5px solid #e2e8f0; border-radius: 14px; overflow: hidden; overflow-x: auto; }

.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }

.data-table th {
  background: #1e293b;
  color: #94a3b8;
  padding: 12px 16px;
  text-align: left;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  white-space: nowrap;
}

.data-table td {
  padding: 12px 16px;
  border-bottom: 1px solid #f1f5f9;
  color: #374151;
  vertical-align: middle;
}

.data-table tr:last-child td { border-bottom: none; }
.data-table tr:hover td { background: #f8fafc; }

.muted { color: #94a3b8; }
.bold-cell { font-weight: 600; color: #1e293b; }

.empty { text-align: center; padding: 32px; color: #94a3b8; font-style: italic; }

.empty-box {
  background: white;
  border: 1.5px solid #e2e8f0;
  border-radius: 12px;
  padding: 28px;
  text-align: center;
  color: #94a3b8;
  font-size: 13px;
}

.view-more-wrap { text-align: center; margin-top: 10px; }
.btn-link {
  background: none; border: none; color: #3b82f6; font-size: 13px;
  font-weight: 600; cursor: pointer;
}
.btn-link:hover { text-decoration: underline; }

.btn-sm {
  padding: 5px 12px; background: #eff6ff; color: #2563eb;
  border: 1px solid #bfdbfe; border-radius: 6px; font-size: 11px;
  font-weight: 600; cursor: pointer; transition: all 0.15s;
}
.btn-sm:hover { background: #2563eb; color: white; border-color: #2563eb; }

/* STATUS PILLS */
.status-pill {
  padding: 3px 10px; border-radius: 20px;
  font-size: 11px; font-weight: 700; white-space: nowrap;
}
.pill-success { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.pill-danger { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }
.pill-warning { background: #fffbeb; color: #d97706; border: 1px solid #fde68a; }
.pill-info { background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; }

/* OVERVIEW */
.overview-section { margin-bottom: 28px; }
.overview-text {
  font-size: 14px; color: #374151; line-height: 1.7;
  background: white; border: 1.5px solid #e2e8f0; border-radius: 12px;
  padding: 16px 18px; margin-bottom: 14px;
}

.meta-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }
.meta-chip {
  display: inline-flex; align-items: center; gap: 6px;
  background: white; border: 1.5px solid #e2e8f0;
  padding: 6px 14px; border-radius: 20px;
}
.link-chip { text-decoration: none; cursor: pointer; }
.link-chip:hover { border-color: #3b82f6; }
.chip-key { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: #94a3b8; }
.chip-val { font-size: 12px; font-weight: 600; color: #1e293b; }
.blue-val { color: #3b82f6; }

/* DRIVE DETAIL */
.drive-detail-card {
  background: white;
  border: 1.5px solid #e2e8f0;
  border-radius: 16px;
  padding: 28px;
}

.drive-detail-body {
  display: flex;
  gap: 32px;
  margin-bottom: 24px;
}

.drive-left { flex: 1; display: flex; flex-direction: column; gap: 14px; }

.field-block { display: flex; flex-direction: column; gap: 4px; }
.field-label { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: #94a3b8; }
.field-val { font-size: 14px; font-weight: 600; color: #1e293b; }
.field-desc { font-size: 13px; color: #64748b; line-height: 1.65; background: #f8fafc; padding: 10px 12px; border-radius: 8px; border: 1px solid #e2e8f0; }

.green-val { color: #16a34a; }
.red-val { color: #dc2626; }

.drive-right { flex-shrink: 0; }

.company-card-widget {
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 14px;
  padding: 20px 22px;
  text-align: center;
  width: 180px;
}

.circles { display: flex; justify-content: center; margin-bottom: 10px; }
.circle {
  width: 30px; height: 30px; border-radius: 50%;
  border: 2px solid white; margin-left: -6px;
}
.circle:first-child { margin-left: 0; }
.c-red { background: #ef4444; } .c-teal { background: #0d9488; } .c-blue { background: #3b82f6; }

.company-label { font-size: 11px; font-weight: 700; color: #1e293b; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px; }
.company-meta { font-size: 11px; color: #94a3b8; }

.drive-actions {
  display: flex; align-items: center; gap: 12px;
  padding-top: 20px; border-top: 1.5px solid #f1f5f9;
}

.btn-apply {
  padding: 11px 28px; background: #2563eb; color: white;
  border: none; border-radius: 10px; font-size: 14px; font-weight: 700;
  cursor: pointer; transition: all 0.2s;
  display: flex; align-items: center; gap: 8px;
}
.btn-apply:hover:not(:disabled) { background: #1d4ed8; }
.btn-apply:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-applied { background: #16a34a !important; opacity: 1 !important; cursor: default !important; }

.btn-back {
  padding: 11px 22px; background: #f1f5f9; color: #374151;
  border: 1.5px solid #e2e8f0; border-radius: 10px; font-size: 14px;
  font-weight: 600; cursor: pointer; transition: all 0.2s;
}
.btn-back:hover { background: #e2e8f0; }

.btn-back-full {
  display: inline-block; margin-top: 24px; padding: 10px 20px;
  background: #f1f5f9; color: #374151; border: 1.5px solid #e2e8f0;
  border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer;
  transition: all 0.2s;
}
.btn-back-full:hover { background: #e2e8f0; }

/* EDIT PROFILE */
.profile-msg {
  padding: 12px 16px; border-radius: 10px; font-size: 13px;
  font-weight: 500; margin-bottom: 20px;
}
.success-msg { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.error-msg { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }

.profile-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px; }

.profile-form-card {
  background: white; border: 1.5px solid #e2e8f0;
  border-radius: 14px; padding: 24px;
}

.form-card-title { font-size: 14px; font-weight: 700; color: #0f172a; margin-bottom: 18px; }

.form-group { margin-bottom: 16px; }

.form-group label {
  display: block; font-size: 11px; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.06em;
  color: #94a3b8; margin-bottom: 6px;
}

.form-group input,
.form-group textarea {
  width: 100%; padding: 10px 14px;
  border: 1.5px solid #e2e8f0; border-radius: 9px;
  font-size: 13px; color: #1e293b; outline: none;
  background: #f8fafc; font-family: inherit;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.form-group input:focus,
.form-group textarea:focus {
  border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59,130,246,0.10); background: white;
}
.form-group textarea { resize: vertical; min-height: 80px; }

.disabled-input { background: #f1f5f9 !important; color: #94a3b8 !important; cursor: not-allowed; }

.resume-preview {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 14px; background: #f0fdf4;
  border: 1px solid #bbf7d0; border-radius: 8px;
  font-size: 13px; color: #16a34a;
}
.resume-link { font-size: 12px; font-weight: 600; color: #16a34a; text-decoration: none; }
.resume-link:hover { text-decoration: underline; }

.profile-actions { display: flex; gap: 12px; }

.btn {
  padding: 10px 22px; border-radius: 9px; border: none;
  font-size: 14px; font-weight: 600; cursor: pointer;
  transition: all 0.2s; display: flex; align-items: center; gap: 8px;
}
.btn-primary { background: #2563eb; color: white; }
.btn-primary:hover:not(:disabled) { background: #1d4ed8; }
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.btn-secondary { background: #f1f5f9; color: #374151; border: 1.5px solid #e2e8f0; }
.btn-secondary:hover { background: #e2e8f0; }

.btn-spinner {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%; animation: spin 0.7s linear infinite;
}

@media (max-width: 768px) {
  .main-content { padding: 20px 16px; }
  .header { padding: 14px 16px; }
  .drive-detail-body { flex-direction: column; }
  .drive-right { width: 100%; }
  .company-card-widget { width: 100%; }
  .profile-grid { grid-template-columns: 1fr; }
}
</style>