// Split Planner Module
const SplitModule = {
  splitDays: ['Rest', 'Rest', 'Rest', 'Rest', 'Rest', 'Rest', 'Rest'],
  dayNames: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
  splitTypes: ['Push', 'Pull', 'Legs', 'Rest'],

  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing split planner");

    this.setupEventListeners();
    await this.loadSplit();
  },

  setupEventListeners() {
    // Template buttons
    document.getElementById('ppl-template')?.addEventListener('click', () => this.loadTemplate(['Push', 'Pull', 'Legs', 'Rest', 'Push', 'Pull', 'Legs']));
    document.getElementById('upper-lower-template')?.addEventListener('click', () => this.loadTemplate(['Upper', 'Lower', 'Upper', 'Lower', 'Upper', 'Lower', 'Rest']));
    document.getElementById('bro-split-template')?.addEventListener('click', () => this.loadTemplate(['Chest', 'Back', 'Shoulders', 'Arms', 'Legs', 'Rest', 'Rest']));
    document.getElementById('full-body-template')?.addEventListener('click', () => this.loadTemplate(['Full Body', 'Rest', 'Full Body', 'Rest', 'Full Body', 'Rest', 'Rest']));

    // Save split button
    document.getElementById('save-split-btn')?.addEventListener('click', () => this.saveSplit());
  },

  async loadSplit() {
    try {
      const response = await profileAPI.getSplit();
      this.splitDays = response.split?.days || this.splitDays;
      this.renderSplit();
    } catch (error) {
      console.error("[v0] Error loading split:", error);
      this.renderSplit();
    }
  },

  renderSplit() {
    const container = document.getElementById('split-grid');
    if (!container) return;

    container.innerHTML = '';

    this.dayNames.forEach((day, index) => {
      const dayCard = document.createElement('div');
      dayCard.className = 'card';
      dayCard.style.padding = '16px';
      dayCard.style.textAlign = 'center';
      dayCard.style.cursor = 'pointer';
      dayCard.style.transition = 'all 0.3s ease';

      const dayName = document.createElement('div');
      dayName.style.fontSize = '12px';
      dayName.style.color = 'var(--text-secondary)';
      dayName.style.textTransform = 'uppercase';
      dayName.style.marginBottom = '12px';
      dayName.textContent = day;

      const splitType = document.createElement('div');
      splitType.style.fontFamily = "'Bebas Neue', cursive";
      splitType.style.fontSize = '20px';
      splitType.style.letterSpacing = '1px';
      splitType.style.color = 'var(--accent-green)';
      splitType.textContent = this.splitDays[index];

      dayCard.appendChild(dayName);
      dayCard.appendChild(splitType);

      dayCard.addEventListener('click', () => this.cycleSplitDay(index));
      dayCard.addEventListener('mouseenter', () => {
        dayCard.style.borderColor = 'var(--accent-blue)';
        dayCard.style.transform = 'translateY(-2px)';
      });
      dayCard.addEventListener('mouseleave', () => {
        dayCard.style.borderColor = 'var(--border-color)';
        dayCard.style.transform = 'translateY(0)';
      });

      container.appendChild(dayCard);
    });
  },

  cycleSplitDay(index) {
    const currentType = this.splitDays[index];
    const currentIndex = this.splitTypes.indexOf(currentType);
    const nextIndex = (currentIndex + 1) % this.splitTypes.length;
    this.splitDays[index] = this.splitTypes[nextIndex];
    this.renderSplit();
  },

  loadTemplate(template) {
    this.splitDays = template;
    this.renderSplit();
    Utils.showToast('Template loaded! Click save to confirm.', 'success');
  },

  async saveSplit() {
    const btn = document.getElementById('save-split-btn');
    if (btn) Utils.showLoading(btn);

    try {
      await profileAPI.saveSplit({ days: this.splitDays });
      Utils.showToast('Split saved successfully!', 'success');
    } catch (error) {
      Utils.showToast('Error saving split: ' + error.message, 'error');
    } finally {
      if (btn) Utils.hideLoading(btn);
    }
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    SplitModule.init();
  });
});
