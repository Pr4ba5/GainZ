// History Module
const HistoryModule = {
  allWorkouts: [],

  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing history");

    await this.loadWorkouts();
  },

  async loadWorkouts() {
    try {
      const response = await workoutAPI.getAll();
      this.allWorkouts = response.workouts || [];
      this.renderWorkouts();
    } catch (error) {
      console.error("[v0] Error loading workouts:", error);
      this.renderError();
    }
  },

  renderWorkouts() {
    const container = document.getElementById('workouts-list');
    if (!container) return;

    if (this.allWorkouts.length === 0) {
      container.innerHTML = '<div class="empty-state"><p>No workouts logged yet. Start training!</p></div>';
      return;
    }

    container.innerHTML = '';

    this.allWorkouts.forEach(workout => {
      const workoutCard = document.createElement('div');
      workoutCard.className = 'card';

      const headerDiv = document.createElement('div');
      headerDiv.style.display = 'flex';
      headerDiv.style.justifyContent = 'space-between';
      headerDiv.style.alignItems = 'start';
      headerDiv.style.marginBottom = '16px';

      const titleDiv = document.createElement('div');
      const title = document.createElement('h3');
      title.textContent = workout.name;
      title.style.marginBottom = '4px';

      const metadata = document.createElement('div');
      metadata.style.fontSize = '12px';
      metadata.style.color = 'var(--text-secondary)';
      metadata.innerHTML = `
        <span>${Utils.formatDate(workout.date)}</span>
        <span style="margin-left: 12px;">${workout.exercises?.length || 0} exercises</span>
      `;

      titleDiv.appendChild(title);
      titleDiv.appendChild(metadata);

      const badge = document.createElement('div');
      badge.className = 'badge';
      badge.textContent = workout.type;

      headerDiv.appendChild(titleDiv);
      headerDiv.appendChild(badge);

      const statsDiv = document.createElement('div');
      statsDiv.style.display = 'grid';
      statsDiv.style.gridTemplateColumns = 'repeat(2, 1fr)';
      statsDiv.style.gap = '12px';
      statsDiv.style.marginBottom = '16px';

      const volumeStat = document.createElement('div');
      volumeStat.style.padding = '12px';
      volumeStat.style.background = 'var(--bg-primary)';
      volumeStat.style.borderRadius = '2px';
      volumeStat.innerHTML = `
        <div style="color: var(--text-secondary); font-size: 11px; text-transform: uppercase;">Total Volume</div>
        <div style="font-size: 18px; font-family: 'Bebas Neue'; color: var(--accent-green); margin-top: 4px;">
          ${Utils.formatNumber(workout.volume || 0)}
        </div>
      `;

      const avgVolume = workout.volume / (workout.exercises?.length || 1);
      const avgStat = document.createElement('div');
      avgStat.style.padding = '12px';
      avgStat.style.background = 'var(--bg-primary)';
      avgStat.style.borderRadius = '2px';
      avgStat.innerHTML = `
        <div style="color: var(--text-secondary); font-size: 11px; text-transform: uppercase;">Avg/Exercise</div>
        <div style="font-size: 18px; font-family: 'Bebas Neue'; color: var(--accent-blue); margin-top: 4px;">
          ${Utils.formatNumber(avgVolume)}
        </div>
      `;

      statsDiv.appendChild(volumeStat);
      statsDiv.appendChild(avgStat);

      const exercisesDiv = document.createElement('div');
      exercisesDiv.style.borderTop = '1px solid var(--border-color)';
      exercisesDiv.style.paddingTop = '12px';
      exercisesDiv.innerHTML = '<div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; margin-bottom: 12px;">Exercises</div>';

      const exercisesList = document.createElement('div');
      exercisesList.style.display = 'grid';
      exercisesList.style.gap = '8px';

      (workout.exercises || []).forEach(exercise => {
        const exerciseItem = document.createElement('div');
        exerciseItem.style.display = 'flex';
        exerciseItem.style.justifyContent = 'space-between';
        exerciseItem.style.fontSize = '13px';
        exerciseItem.style.padding = '8px';
        exerciseItem.style.background = 'var(--bg-primary)';
        exerciseItem.style.borderRadius = '2px';

        const exerciseName = document.createElement('span');
        exerciseName.textContent = exercise.name;

        const exerciseStats = document.createElement('span');
        exerciseStats.style.color = 'var(--text-secondary)';
        exerciseStats.textContent = `${exercise.sets}×${exercise.reps} @ ${exercise.weight}lbs`;

        exerciseItem.appendChild(exerciseName);
        exerciseItem.appendChild(exerciseStats);
        exercisesList.appendChild(exerciseItem);
      });

      exercisesDiv.appendChild(exercisesList);

      const actionsDiv = document.createElement('div');
      actionsDiv.style.display = 'flex';
      actionsDiv.style.gap = '8px';
      actionsDiv.style.marginTop = '16px';
      actionsDiv.style.borderTop = '1px solid var(--border-color)';
      actionsDiv.style.paddingTop = '12px';

      const deleteBtn = document.createElement('button');
      deleteBtn.textContent = 'Delete';
      deleteBtn.className = 'btn-danger btn-small';
      deleteBtn.style.flex = '1';
      deleteBtn.addEventListener('click', () => this.deleteWorkout(workout.id));

      actionsDiv.appendChild(deleteBtn);

      workoutCard.appendChild(headerDiv);
      workoutCard.appendChild(statsDiv);
      workoutCard.appendChild(exercisesDiv);
      workoutCard.appendChild(actionsDiv);

      container.appendChild(workoutCard);
    });
  },

  async deleteWorkout(workoutId) {
    if (!confirm('Are you sure you want to delete this workout?')) return;

    try {
      await workoutAPI.delete(workoutId);
      Utils.showToast('Workout deleted', 'success');
      this.allWorkouts = this.allWorkouts.filter(w => w.id !== workoutId);
      this.renderWorkouts();
    } catch (error) {
      Utils.showToast('Error deleting workout: ' + error.message, 'error');
    }
  },

  renderError() {
    const container = document.getElementById('workouts-list');
    if (container) {
      container.innerHTML = '<div class="alert alert-danger">Error loading workouts. Please try again.</div>';
    }
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    HistoryModule.init();
  });
});

// Auto-refresh every 30 seconds
setInterval(() => {
  if (window.currentUser) {
    HistoryModule.loadWorkouts();
  }
}, 30000);
