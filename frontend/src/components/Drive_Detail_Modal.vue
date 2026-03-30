<template>
  <div v-if="show" class="modal-overlay" @click="handleOverlayClick">
    <div class="modal-content drive-detail-modal">
      
      <!-- Loading -->
      <div v-if="loading" class="modal-loading">
        <div class="spinner"></div>
        <p>Loading from database...</p>
      </div>

      <!-- Content - 100% Dynamic -->
      <template v-else>
        <!-- Header -->
        <div class="modal-header">
          <h2>{{ driveDetails.name || 'Drive Details' }}</h2>
          <button @click="closeModal" class="close-btn">&times;</button>
        </div>
        
        <!-- Body -->
        <div class="modal-body">
          <!-- Company Name -->
          <div class="company-name-section">
            <h3>{{ driveDetails.company_name || 'Company' }}</h3>
          </div>
          
          <!-- Job Details Grid - ALL DYNAMIC -->
          <div class="details-grid">
            <div class="detail-item full-width">
              <label>Job Title</label>
              <p class="job-title">{{ driveDetails.job_title || 'N/A' }}</p>
            </div>
            
            <div class="detail-item full-width">
              <label>Job Description</label>
              <p class="description">{{ driveDetails.description || 'N/A' }}</p>
            </div>
            
            <div class="detail-item">
              <label>Salary</label>
              <p class="salary">₹{{ formatSalary(driveDetails.salary) }}</p>
            </div>
            
            <div class="detail-item">
              <label>Location</label>
              <p>{{ driveDetails.location || 'N/A' }}</p>
            </div>
            
            <div class="detail-item">
              <label>Experience</label>
              <p>{{ driveDetails.experience || 'N/A' }}</p>
            </div>
            
            <div class="detail-item">
              <label>Vacancies</label>
              <p>{{ driveDetails.vacancies || 'N/A' }}</p>
            </div>
            
            <!-- Skills - Dynamic -->
            <div class="detail-item full-width" v-if="driveDetails.skills_required">
              <label>Skills Required</label>
              <div class="skills-container">
                <span v-for="skill in driveDetails.skills_required.split(',')" 
                      :key="skill" class="skill-tag">
                  {{ skill.trim() }}
                </span>
              </div>
            </div>
            
            <!-- Posted Date -->
            <div class="detail-item">
              <label>Posted Date</label>
              <p>{{ formatDate(driveDetails.posted_date) }}</p>
            </div>
          </div>
          
          <!-- Applications Section - ALL DYNAMIC -->
          <div class="student-applications-section">
            <h3>Applications ({{ driveDetails.applications?.length || 0 }})</h3>
            
            <!-- Student Tabs -->
            <div class="student-tabs" v-if="driveDetails.applications?.length > 0">
              <button 
                v-for="app in driveDetails.applications" 
                :key="app.id"
                @click="selectedStudent = app"
                :class="['student-tab', { active: selectedStudent?.id === app.id }]"
              >
                {{ app.student_name }}
              </button>
            </div>
            
            <!-- Selected Student Details -->
            <div v-if="selectedStudent" class="student-details">
              <div class="info-grid">
                <div class="info-row">
                  <span class="label">Name:</span>
                  <span class="value">{{ selectedStudent.student_name }}</span>
                </div>
                <div class="info-row">
                  <span class="label">Department:</span>
                  <span class="value">{{ selectedStudent.department }}</span>
                </div>
                <div class="info-row">
                  <span class="label">Email:</span>
                  <span class="value">{{ selectedStudent.email }}</span>
                </div>
                <div class="info-row">
                  <span class="label">CGPA:</span>
                  <span class="value">{{ selectedStudent.cgpa }}</span>
                </div>
                <div class="info-row">
                  <span class="label">Status:</span>
                  <span :class="['status-badge', selectedStudent.status?.toLowerCase()]">
                    {{ selectedStudent.status }}
                  </span>
                </div>
              </div>
            </div>
            
            <!-- No Applications -->
            <div v-else class="no-applications">
              <p>No applications yet</p>
            </div>
            
            <!-- Buttons -->
            <div class="modal-actions">
              <button @click="viewResume(selectedStudent?.resume)" class="resume-btn">
                View Resume
              </button>
              <button @click="closeModal" class="back-btn">
                Back
              </button>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script>
export default {
  name: "DriveDetailModal",
  
  props: {
    show: {
      type: Boolean,
      default: false
    },
    driveDetails: {
      type: Object,
      default: () => ({})
    }
  },

  data() {
    return {
      loading: false,
      selectedStudent: null
    };
  },

  watch: {
    driveDetails: {
      immediate: true,
      handler(newVal) {
        if (newVal.applications?.length > 0) {
          this.selectedStudent = newVal.applications[0];
        }
      }
    }
  },

  methods: {
    formatSalary(salary) {
      if (!salary) return 'N/A';
      return new Intl.NumberFormat('en-IN').format(salary);
    },

    formatDate(date) {
      if (!date) return 'N/A';
      return new Date(date).toLocaleDateString('en-IN');
    },

    viewResume(resumeUrl) {
      if (resumeUrl) {
        window.open(resumeUrl, '_blank');
      } else {
        alert('Resume not available');
      }
    },

    closeModal() {
      this.$emit('close');
    },

    handleOverlayClick(e) {
      if (e.target.classList.contains('modal-overlay')) {
        this.closeModal();
      }
    }
  }
};
</script>

<style scoped>
/* ===== ALL MODAL STYLES - SIRF CSS ===== */

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(5px);
}

.drive-detail-modal {
  max-width: 700px;
  width: 90%;
  max-height: 85vh;
  overflow-y: auto;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 16px 16px 0 0;
  position: sticky;
  top: 0;
  z-index: 10;
}

.modal-header h2 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: white;
}

.close-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  font-size: 28px;
  cursor: pointer;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: rotate(90deg);
}

.modal-body {
  padding: 25px;
}

.company-name-section {
  background: #f8f9fa;
  padding: 15px 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  text-align: center;
}

.company-name-section h3 {
  margin: 0;
  color: #333;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 1px;
}

.details-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.detail-item {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 10px;
  border-left: 4px solid #667eea;
}

.detail-item.full-width {
  grid-column: span 2;
}

.detail-item label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.detail-item p {
  margin: 0;
  font-size: 16px;
  color: #333;
  font-weight: 500;
}

.job-title {
  font-size: 20px;
  font-weight: 700;
  color: #2563eb;
}

.description {
  line-height: 1.6;
  color: #4b5563;
}

.salary {
  color: #059669;
  font-weight: 700;
  font-size: 20px;
}

.skills-container {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.skill-tag {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.student-applications-section {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  margin-top: 20px;
}

.student-applications-section h3 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 18px;
  font-weight: 600;
  border-bottom: 2px solid #667eea;
  padding-bottom: 8px;
}

.student-tabs {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e5e7eb;
}

.student-tab {
  padding: 8px 16px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 20px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s;
}

.student-tab:hover {
  background: #e5e7eb;
}

.student-tab.active {
  background: #667eea;
  color: white;
  border-color: #667eea;
}

.student-details {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  margin-bottom: 20px;
}

.info-row {
  display: flex;
  flex-direction: column;
}

.info-row .label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
  font-weight: 600;
}

.info-row .value {
  font-size: 15px;
  color: #333;
  font-weight: 500;
}

.status-badge {
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  display: inline-block;
}

.status-badge.applied {
  background: #dbeafe;
  color: #1e40af;
}

.status-badge.shortlisted {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.rejected {
  background: #fee2e2;
  color: #991b1b;
}

.status-badge.selected {
  background: #fef3c7;
  color: #92400e;
}

.modal-actions {
  display: flex;
  gap: 15px;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #e5e7eb;
}

.resume-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.resume-btn:hover:not(:disabled) {
  background: #1d4ed8;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
}

.resume-btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

.back-btn {
  background: #6b7280;
  color: white;
  border: none;
  padding: 10px 24px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.back-btn:hover {
  background: #4b5563;
  transform: translateY(-2px);
}

.modal-loading {
  padding: 60px;
  text-align: center;
}

.modal-loading .spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.no-applications {
  text-align: center;
  padding: 40px;
  background: #f9fafb;
  border-radius: 8px;
  color: #6b7280;
}

@media (max-width: 768px) {
  .details-grid {
    grid-template-columns: 1fr;
  }
  
  .detail-item.full-width {
    grid-column: span 1;
  }
  
  .info-grid {
    grid-template-columns: 1fr;
  }
  
  .modal-header h2 {
    font-size: 20px;
  }
  
  .modal-actions {
    flex-direction: column;
  }
  
  .resume-btn, .back-btn {
    width: 100%;
  }
}
</style>