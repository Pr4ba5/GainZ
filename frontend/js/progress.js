// Progress Module
const ProgressModule = {
  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing progress");

    await this.loadVolumeChart();
    await this.loadFrequencyChart();
    await this.loadProgressiveOverload();
    await this.loadPlateauData();
    await this.loadPRTable();
  },

  async loadVolumeChart() {
    try {
      const response = await progressAPI.getVolumeHistory();
      const history = response.history || [];

      const ctx = document.getElementById('volume-line-chart');
      if (!ctx || history.length === 0) return;

      const labels = history.map(p => Utils.formatDate(p.date));
      const data = history.map(p => p.volume);

      new Chart(ctx, {
        type: 'line',
        data: {
          labels,
          datasets: [{
            label: 'Total Volume',
            data,
            borderColor: '#c8ff00',
            backgroundColor: 'rgba(200, 255, 0, 0.1)',
            borderWidth: 2,
            fill: true,
            tension: 0.4,
            pointBackgroundColor: '#c8ff00',
            pointBorderColor: 'transparent'
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: { display: false }
          },
          scales: {
            y: {
              beginAtZero: true,
              grid: { color: '#222' },
              ticks: { color: '#aaa' }
            },
            x: {
              grid: { display: false },
              ticks: { color: '#aaa' }
            }
          }
        }
      });
    } catch (error) {
      console.error("[v0] Error loading volume chart:", error);
    }
  },

  async loadFrequencyChart() {
    try {
      const response = await workoutAPI.getStats();
      const stats = response.stats || {};

      const ctx = document.getElementById('frequency-doughnut-chart');
      if (!ctx) return;

      const total = stats.total_workouts || 0;
      const thisWeek = stats.this_week || 0;
      const previous = total - thisWeek;

      new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['This Week', 'Previous'],
          datasets: [{
            data: [thisWeek, previous],
            backgroundColor: ['#c8ff00', '#333'],
            borderColor: 'transparent'
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: {
              labels: { color: '#aaa' }
            }
          }
        }
      });
    } catch (error) {
      console.error("[v0] Error loading frequency chart:", error);
    }
  },

  async loadProgressiveOverload() {
    try {
      const response = await progressAPI.getVolumeHistory();
      const history = response.history || [];

      if (history.length < 2) return;

      const last = history[history.length - 1].volume;
      const previous = history[history.length - 2].volume;
      const percentChange = previous > 0 ? ((last - previous) / previous * 100).toFixed(1) : 0;

      const container = document.getElementById('progressive-overload');
      if (!container) return;

      const direction = percentChange > 0 ? '↑' : '↓';
      const color = percentChange > 0 ? '#c8ff00' : '#ff4444';

      container.innerHTML = `
        <div class="card">
          <h3>Progressive Overload</h3>
          <div style="margin-top: 20px;">
            <div style="display: flex; justify-content: space-around; gap: 20px;">
              <div style="text-align: center;">
                <div style="font-size: 24px; color: var(--accent-blue); margin-bottom: 8px;">Previous</div>
                <div style="font-family: 'Bebas Neue'; font-size: 28px;">${Utils.formatNumber(previous)}</div>
              </div>
              <div style="text-align: center;">
                <div style="font-size: 24px; color: var(--accent-green); margin-bottom: 8px;">Last</div>
                <div style="font-family: 'Bebas Neue'; font-size: 28px;">${Utils.formatNumber(last)}</div>
              </div>
            </div>
            <div style="margin-top: 20px; padding: 16px; background: rgba(200, 255, 0, 0.1); border-radius: 2px; text-align: center;">
              <div style="color: var(--text-secondary); margin-bottom: 8px;">Volume Change</div>
              <div style="font-family: 'Bebas Neue'; font-size: 24px; color: ${color};">${direction} ${Math.abs(percentChange)}%</div>
            </div>
          </div>
        </div>
      `;
    } catch (error) {
      console.error("[v0] Error loading progressive overload:", error);
    }
  },

  async loadPlateauData() {
    try {
      const response = await progressAPI.getVolumeHistory();
      const history = response.history || [];

      const container = document.getElementById('plateau-detector');
      if (!container) return;

      if (history.length < 6) {
        container.innerHTML = `
          <div class="alert alert-success">
            <strong>Keep it up!</strong> Log more workouts to see plateau analysis.
          </div>
        `;
        return;
      }

      const last3 = history.slice(-3).reduce((sum, w) => sum + w.volume, 0);
      const prev3 = history.slice(-6, -3).reduce((sum, w) => sum + w.volume, 0);

      if (last3 <= prev3) {
        container.innerHTML = `
          <div class="alert alert-danger">
            <strong>Plateau Detected!</strong>
            <p style="margin-top: 8px;">Total volume for last 3 workouts is lower or equal to the previous 3.</p>
            <p style="margin-top: 12px; color: #aaa; font-size: 12px;">Try adding more volume or changing your routine.</p>
          </div>
        `;
      } else {
        container.innerHTML = `
          <div class="alert alert-success">
            <strong>Keep it up!</strong> No plateaus detected. You're making solid progress.
          </div>
        `;
      }
    } catch (error) {
      console.error("[v0] Error loading plateau data:", error);
    }
  },

  async loadPRTable() {
    try {
      const response = await progressAPI.getPRs();
      const prs = response.prs || [];

      const container = document.getElementById('pr-table');
      if (!container) return;

      if (prs.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>No PRs yet. Start training!</p></div>';
        return;
      }

      const table = document.createElement('table');
      const headerRow = document.createElement('tr');
      headerRow.innerHTML = `
        <th>Exercise</th>
        <th style="text-align: right;">Weight (lbs)</th>
      `;
      table.appendChild(headerRow);

      prs.forEach(pr => {
        const row = document.createElement('tr');
        row.innerHTML = `
          <td>${pr.exercise}</td>
          <td style="text-align: right; color: var(--accent-green); font-family: 'Bebas Neue';">${Utils.formatWeight(pr.weight)}</td>
        `;
        table.appendChild(row);
      });

      container.innerHTML = '';
      container.appendChild(table);
    } catch (error) {
      console.error("[v0] Error loading PR table:", error);
    }
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    ProgressModule.init();
  });
});
