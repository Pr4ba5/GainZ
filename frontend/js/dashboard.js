// Dashboard Module
const DashboardModule = {
  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing dashboard");

    await this.loadStreak();
    await this.loadStats();
    await this.loadSplit();
    await this.loadChart();
    await this.loadRecentPRs();
  },

  async loadStreak() {
    try {
      const response = await workoutAPI.getStreak();
      const streakElement = document.getElementById('streak-value');
      if (streakElement) {
        streakElement.textContent = response.streak;
      }
    } catch (error) {
      console.error("[v0] Error loading streak:", error);
    }
  },

  async loadStats() {
    try {
      const response = await workoutAPI.getStats();
      const stats = response.stats;

      // Update stat cards
      document.getElementById('total-workouts').textContent = stats.total_workouts;
      document.getElementById('this-week').textContent = stats.this_week || 0;
      document.getElementById('total-volume').textContent = Utils.formatNumber(stats.total_volume);
      document.getElementById('prs').textContent = stats.prs;
    } catch (error) {
      console.error("[v0] Error loading stats:", error);
    }
  },

  async loadSplit() {
    try {
      const response = await profileAPI.getSplit();
      const split = response.split.days || [];
      const splitContainer = document.getElementById('daily-split');

      if (splitContainer) {
        splitContainer.innerHTML = '';
        const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

        days.forEach((day, index) => {
          const splitDay = document.createElement('div');
          splitDay.className = 'card-sm';
          splitDay.style.textAlign = 'center';

          const dayName = document.createElement('div');
          dayName.textContent = day;
          dayName.style.fontSize = '12px';
          dayName.style.color = 'var(--text-secondary)';
          dayName.style.marginBottom = '8px';
          dayName.style.textTransform = 'uppercase';

          const splitType = document.createElement('div');
          splitType.textContent = split[index] || 'Rest';
          splitType.style.fontFamily = "'Bebas Neue', cursive";
          splitType.style.fontSize = '16px';
          splitType.style.letterSpacing = '1px';

          splitDay.appendChild(dayName);
          splitDay.appendChild(splitType);
          splitContainer.appendChild(splitDay);
        });
      }
    } catch (error) {
      console.error("[v0] Error loading split:", error);
    }
  },

  async loadChart() {
    try {
      const response = await progressAPI.getVolumeByType();
      const breakdown = response.breakdown || [];

      const ctx = document.getElementById('volume-chart');
      if (!ctx) return;

      const labels = breakdown.map(b => b.type);
      const data = breakdown.map(b => b.volume);
      const colors = ['#c8ff00', '#ff3cac', '#00d4ff', '#666'];

      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Total Volume',
            data: data,
            backgroundColor: colors.slice(0, labels.length),
            borderColor: 'transparent',
            borderRadius: 2
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          plugins: {
            legend: {
              display: false
            }
          },
          scales: {
            y: {
              beginAtZero: true,
              grid: {
                color: '#222'
              },
              ticks: {
                color: '#aaa'
              }
            },
            x: {
              grid: {
                display: false
              },
              ticks: {
                color: '#aaa'
              }
            }
          }
        }
      });
    } catch (error) {
      console.error("[v0] Error loading chart:", error);
    }
  },

  async loadRecentPRs() {
    try {
      const response = await progressAPI.getPRs();
      const prs = response.prs || [];
      const container = document.getElementById('recent-prs');

      if (!container) return;

      if (prs.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>No PRs yet. Keep pushing!</p></div>';
        return;
      }

      container.innerHTML = '';

      const table = document.createElement('table');
      const headerRow = document.createElement('tr');
      headerRow.innerHTML = `
        <th>Exercise</th>
        <th>Weight</th>
      `;
      table.appendChild(headerRow);

      prs.forEach(pr => {
        const row = document.createElement('tr');
        row.innerHTML = `
          <td>${pr.exercise}</td>
          <td class="text-green">${Utils.formatWeight(pr.weight)} lbs</td>
        `;
        table.appendChild(row);
      });

      container.appendChild(table);
    } catch (error) {
      console.error("[v0] Error loading PRs:", error);
    }
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    DashboardModule.init();
  });
});

// Refresh dashboard every 30 seconds
setInterval(() => {
  if (window.currentUser) {
    DashboardModule.loadStats();
    DashboardModule.loadStreak();
  }
}, 30000);
