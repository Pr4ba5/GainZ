// Nutrition Module
const NutritionModule = {
  currentMacros: null,

  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing nutrition");

    this.setupEventListeners();
    await this.loadUserData();
    await this.loadStats();
  },

  setupEventListeners() {
    const calculateBtn = document.getElementById('calculate-macros-btn');
    if (calculateBtn) {
      calculateBtn.addEventListener('click', () => this.calculateMacros());
    }
  },

  async loadUserData() {
    try {
      const response = await profileAPI.getBodyStats();
      const stats = response.body_stats || {};

      if (stats.weight && stats.height) {
        document.getElementById('weight-input').value = stats.weight;
        document.getElementById('height-input').value = stats.height;
      }
    } catch (error) {
      console.error("[v0] Error loading user data:", error);
    }
  },

  async calculateMacros() {
    // Get form inputs
    const weight = parseFloat(document.getElementById('weight-input').value);
    const height = parseFloat(document.getElementById('height-input').value);
    const age = parseInt(document.getElementById('age-input').value);
    const gender = document.getElementById('gender-select').value;
    const activityLevel = document.getElementById('activity-level-select').value;
    const goal = document.getElementById('goal-select').value;

    // Validate inputs
    if (!weight || !height || !age) {
      Utils.showToast('Please fill in all fields', 'error');
      return;
    }

    const btn = document.getElementById('calculate-macros-btn');
    if (btn) Utils.showLoading(btn);

    try {
      const response = await nutritionAPI.calculateMacros({
        weight, height, age, gender, activity_level: activityLevel, goal
      });

      this.currentMacros = response.recommendations;
      this.displayMacros(response.recommendations);
    } catch (error) {
      Utils.showToast('Error calculating macros: ' + error.message, 'error');
    } finally {
      if (btn) Utils.hideLoading(btn);
    }
  },

  async loadStats() {
    try {
      const response = await nutritionAPI.get();
      if (response.nutrition) {
        this.currentStats = response.nutrition;
        this.renderStats();
      }
    } catch (error) {
      console.error("[v0] Error loading nutrition stats:", error);
    }
  },

  async saveStats() {
    try {
      await nutritionAPI.save(this.currentStats);
      Utils.showToast('Nutrition targets saved!', 'success');
    } catch (error) {
      Utils.showToast('Error saving nutrition: ' + error.message, 'error');
    }
  },

  displayMacros(macros) {
    this.currentStats = {
      calories: macros.daily_calories,
      protein: macros.daily_protein_g,
      carbs: macros.daily_carbs_g,
      fats: macros.daily_fats_g,
      goal: macros.goal
    };
    this.renderStats();
    this.saveStats();
  },

  renderStats() {
    const container = document.getElementById('macros-result');
    if (!container || !this.currentStats) return;

    const macros = this.currentStats;
    const total = (macros.protein * 4) + (macros.carbs * 4) + (macros.fats * 9);
    
    const percent = {
      protein: Math.round((macros.protein * 4) / total * 100) || 0,
      carbs: Math.round((macros.carbs * 4) / total * 100) || 0,
      fats: Math.round((macros.fats * 9) / total * 100) || 0
    };

    container.innerHTML = `
      <div class="card">
        <h3>Daily Macros - ${Utils.capitalize(macros.goal || 'Goal')}</h3>
        
        <div style="margin-top: 24px;">
          <div style="text-align: center; margin-bottom: 32px;">
            <div style="font-size: 48px; font-family: 'Bebas Neue'; color: var(--accent-green); letter-spacing: 2px;">
              ${macros.calories}
            </div>
            <div style="color: var(--text-secondary); font-size: 12px; text-transform: uppercase; letter-spacing: 1px;">Calories/Day</div>
          </div>

          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 24px;">
            <div style="text-align: center; padding: 16px; background: rgba(200, 255, 0, 0.1); border-radius: 2px;">
              <div style="font-family: 'Bebas Neue'; font-size: 28px; color: var(--accent-green);">${macros.protein}g</div>
              <div style="color: var(--text-secondary); font-size: 11px; text-transform: uppercase; margin-top: 4px;">Protein (${percent.protein}%)</div>
            </div>
            <div style="text-align: center; padding: 16px; background: rgba(255, 60, 172, 0.1); border-radius: 2px;">
              <div style="font-family: 'Bebas Neue'; font-size: 28px; color: var(--accent-pink);">${macros.carbs}g</div>
              <div style="color: var(--text-secondary); font-size: 11px; text-transform: uppercase; margin-top: 4px;">Carbs (${percent.carbs}%)</div>
            </div>
            <div style="text-align: center; padding: 16px; background: rgba(0, 212, 255, 0.1); border-radius: 2px;">
              <div style="font-family: 'Bebas Neue'; font-size: 28px; color: var(--accent-blue);">${macros.fats}g</div>
              <div style="color: var(--text-secondary); font-size: 11px; text-transform: uppercase; margin-top: 4px;">Fats (${percent.fats}%)</div>
            </div>
          </div>
        </div>
      </div>
    `;
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    NutritionModule.init();
  });
});
