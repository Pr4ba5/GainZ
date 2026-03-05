// Profile Module
const ProfileModule = {
  currentProfile: null,
  currentBodyStats: null,

  async init() {
    if (!Utils.requireAuth()) return;
    console.log("Initializing profile");

    this.setupEventListeners();
    await this.loadProfile();
    await this.loadBodyStats();
  },

  setupEventListeners() {
    document.getElementById('save-profile-btn')?.addEventListener('click', () => this.saveProfile());
    document.getElementById('save-body-stats-btn')?.addEventListener('click', () => this.saveBodyStats());
    document.getElementById('profile-logout-btn')?.addEventListener('click', () => this.logout());
  },

  async loadProfile() {
    try {
      const response = await profileAPI.get();
      this.currentProfile = response.profile || {};

      document.getElementById('profile-name').value = this.currentProfile.name || '';
      document.getElementById('profile-goal').value = this.currentProfile.goal || 'maintain';
    } catch (error) {
      console.error("[v0] Error loading profile:", error);
    }
  },

  async loadBodyStats() {
    try {
      const response = await profileAPI.getBodyStats();
      this.currentBodyStats = response.body_stats || {};

      // Populate form
      document.getElementById('body-weight').value = this.currentBodyStats.weight || '';
      document.getElementById('body-height').value = this.currentBodyStats.height || '';
      document.getElementById('body-chest').value = this.currentBodyStats.chest || '';
      document.getElementById('body-waist').value = this.currentBodyStats.waist || '';
      document.getElementById('body-arm').value = this.currentBodyStats.arm || '';
      document.getElementById('body-bf').value = this.currentBodyStats.bf || '';
      document.getElementById('body-hip').value = this.currentBodyStats.hip || '';
      document.getElementById('body-thigh').value = this.currentBodyStats.thigh || '';

      // Calculate and display BMI
      this.updateBMI();
    } catch (error) {
      console.error("[v0] Error loading body stats:", error);
    }
  },

  updateBMI() {
    const weight = parseFloat(document.getElementById('body-weight').value) || 0;
    const height = parseFloat(document.getElementById('body-height').value) || 0;

    if (weight > 0 && height > 0) {
      const heightM = height / 100;
      const bmi = weight / (heightM * heightM);

      let category = 'N/A';
      if (bmi < 18.5) category = 'Underweight';
      else if (bmi < 25) category = 'Normal';
      else if (bmi < 30) category = 'Overweight';
      else category = 'Obese';

      document.getElementById('bmi-value').textContent = bmi.toFixed(1);
      document.getElementById('bmi-category').textContent = category;
    }
  },

  async saveProfile() {
    const btn = document.getElementById('save-profile-btn');
    if (btn) Utils.showLoading(btn);

    try {
      const name = document.getElementById('profile-name').value;
      const goal = document.getElementById('profile-goal').value;

      await profileAPI.update({ name, goal });
      
      // Keep Firebase Auth profile synced so the UI (like sidebar) updates immediately
      if (window.AuthModule) {
        await window.AuthModule.updateProfile(name);
        
        // Update sidebar locally without reload
        const sidebarName = document.getElementById('sidebar-user-name');
        if (sidebarName) sidebarName.textContent = name;
      }

      Utils.showToast('Profile updated successfully!', 'success');
      await this.loadProfile();
    } catch (error) {
      Utils.showToast('Error saving profile: ' + error.message, 'error');
    } finally {
      if (btn) Utils.hideLoading(btn);
    }
  },

  async saveBodyStats() {
    const btn = document.getElementById('save-body-stats-btn');
    if (btn) Utils.showLoading(btn);

    try {
      const stats = {
        weight: parseFloat(document.getElementById('body-weight').value) || 0,
        height: parseFloat(document.getElementById('body-height').value) || 0,
        chest: parseFloat(document.getElementById('body-chest').value) || 0,
        waist: parseFloat(document.getElementById('body-waist').value) || 0,
        arm: parseFloat(document.getElementById('body-arm').value) || 0,
        bf: parseFloat(document.getElementById('body-bf').value) || 0,
        hip: parseFloat(document.getElementById('body-hip').value) || 0,
        thigh: parseFloat(document.getElementById('body-thigh').value) || 0
      };

      await profileAPI.saveBodyStats(stats);
      Utils.showToast('Body stats saved successfully!', 'success');
      this.currentBodyStats = stats;
    } catch (error) {
      Utils.showToast('Error saving body stats: ' + error.message, 'error');
    } finally {
      if (btn) Utils.hideLoading(btn);
    }
  },

  async logout() {
    try {
      await AuthModule.logout();
      Utils.showToast('Logged out successfully!', 'success');
      setTimeout(() => {
        Utils.redirect('../index.html');
      }, 1000);
    } catch (error) {
      Utils.showToast('Error logging out: ' + error.message, 'error');
    }
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    ProfileModule.init();

    // Update BMI in real-time
    const weightInput = document.getElementById('body-weight');
    const heightInput = document.getElementById('body-height');

    if (weightInput) weightInput.addEventListener('input', () => ProfileModule.updateBMI());
    if (heightInput) heightInput.addEventListener('input', () => ProfileModule.updateBMI());
  });
});
