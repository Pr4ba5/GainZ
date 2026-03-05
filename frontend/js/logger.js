// Workout Logger Module
const LoggerModule = {
  exercises: [],
  timerInterval: null,
  timerSeconds: 0,

  async init() {
    if (!Utils.requireAuth()) return;
    console.log("[v0] Initializing logger");

    this.setupEventListeners();
  },

  setupEventListeners() {
    // Workout type template buttons
    document.querySelectorAll('[data-template]').forEach(btn => {
      btn.addEventListener('click', (e) => this.loadTemplate(e.target.dataset.template));
    });

    // Add exercise button
    const addBtn = document.getElementById('add-exercise-btn');
    if (addBtn) {
      addBtn.addEventListener('click', () => this.addExerciseRow());
    }

    // Save workout button
    const saveBtn = document.getElementById('save-workout-btn');
    if (saveBtn) {
      saveBtn.addEventListener('click', () => this.saveWorkout());
    }

    // Rest timer buttons
    const startBtn = document.getElementById('timer-start');
    const pauseBtn = document.getElementById('timer-pause');
    const resetBtn = document.getElementById('timer-reset');

    if (startBtn) startBtn.addEventListener('click', () => this.startTimer());
    if (pauseBtn) pauseBtn.addEventListener('click', () => this.pauseTimer());
    if (resetBtn) resetBtn.addEventListener('click', () => this.resetTimer());

    // Preset buttons
    document.querySelectorAll('[data-preset]').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const preset = parseFloat(e.target.dataset.preset);
        this.pauseTimer();       // stop any running timer
        this.setTimerMinutes(preset);  // set countdown time and update display
      });
    });

    // Initial exercise row
    this.addExerciseRow();
  },

  loadTemplate(type) {
    // Templates with common exercises
    const templates = {
      'Push': ['Bench Press', 'Incline Dumbbell Press', 'Chest Flies', 'Overhead Press'],
      'Pull': ['Barbell Rows', 'Pull-ups', 'Lat Pulldowns', 'Barbell Curls'],
      'Legs': ['Squats', 'Leg Press', 'Leg Curls', 'Calf Raises'],
      'Custom': []
    };

    const exercises = templates[type] || [];
    this.exercises = [];

    const container = document.getElementById('exercises-container');
    if (!container) return;

    container.innerHTML = '';
    exercises.forEach(ex => {
      this.addExerciseRow(ex);
    });

    // Highlight active template
    document.querySelectorAll('[data-template]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.template === type);
    });
  },

  addExerciseRow(exerciseName = '') {
    const container = document.getElementById('exercises-container');
    if (!container) return;

    const index = this.exercises.length;
    const row = document.createElement('div');
    row.className = 'exercise-row';
    row.style.display = 'grid';
    row.style.gridTemplateColumns = '2fr 1fr 1fr 1fr auto';
    row.style.gap = '12px';
    row.style.marginBottom = '12px';
    row.style.padding = '12px';
    row.style.background = 'var(--bg-secondary)';
    row.style.border = '1px solid var(--border-color)';
    row.style.borderRadius = '2px';

    row.innerHTML = `
      <input type="text" class="exercise-name" placeholder="Exercise name" value="${exerciseName}">
      <input type="number" class="exercise-sets" placeholder="Sets" min="1" value="3">
      <input type="number" class="exercise-reps" placeholder="Reps" min="1" value="8">
      <input type="number" class="exercise-weight" placeholder="Weight (lbs)" min="0" step="0.5" value="0">
      <button type="button" class="btn-danger btn-small remove-exercise-btn">✕</button>
    `;

    const removeBtn = row.querySelector('.remove-exercise-btn');
    removeBtn.addEventListener('click', () => {
      this.removeExerciseRow(index);
    });

    container.appendChild(row);
    this.exercises.push({
      name: exerciseName,
      sets: 3,
      reps: 8,
      weight: 0
    });
  },

  removeExerciseRow(index) {
    const rows = document.querySelectorAll('.exercise-row');
    if (rows[index]) {
      rows[index].remove();
      this.exercises.splice(index, 1);
    }
  },

  startTimer() {
    if (this.timerInterval) return;
    
    // If user hits start without selecting a preset, default to 1 minute
    if (this.timerSeconds <= 0) {
      this.setTimerMinutes(1);
    }

    const startBtn = document.getElementById('timer-start');
    if (startBtn) startBtn.disabled = true;

    this.timerInterval = setInterval(() => {
      if (this.timerSeconds > 0) {
        this.timerSeconds--;
        this.updateTimerDisplay();
        if (this.timerSeconds === 0) {
          // Timer finished — beep and reset
          this.playTimerBeep();
          clearInterval(this.timerInterval);
          this.timerInterval = null;
          if (startBtn) startBtn.disabled = false;
        }
      }
    }, 1000);
  },

  pauseTimer() {
    clearInterval(this.timerInterval);
    this.timerInterval = null;

    const startBtn = document.getElementById('timer-start');
    if (startBtn) startBtn.disabled = false;
  },

  resetTimer() {
    this.pauseTimer();
    this.timerSeconds = 0;
    this.updateTimerDisplay();
  },

  setTimerMinutes(minutes) {
    this.timerSeconds = minutes * 60;
    this.updateTimerDisplay();
  },

  updateTimerDisplay() {
    const minutes = Math.floor(this.timerSeconds / 60);
    const seconds = this.timerSeconds % 60;
    const display = document.getElementById('timer-display');

    if (display) {
      display.textContent = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }

    // Beep when timer reaches 0 (handled in startTimer now)
    // This method just updates the display
  },

  playTimerBeep() {
    // Use Web Audio API for beep
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();

    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);

    oscillator.frequency.value = 800;
    oscillator.type = 'sine';

    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
  },

  async saveWorkout() {
    const nameInput = document.getElementById('workout-name');
    const typeInput = document.getElementById('workout-type');

    if (!nameInput || !typeInput) return;

    const name = nameInput.value.trim();
    const type = typeInput.value;

    if (!name) {
      Utils.showToast('Please enter a workout name', 'error');
      return;
    }

    // Collect exercise data
    const exercises = [];
    document.querySelectorAll('.exercise-row').forEach(row => {
      const name = row.querySelector('.exercise-name').value;
      const sets = row.querySelector('.exercise-sets').value;
      const reps = row.querySelector('.exercise-reps').value;
      const weight = row.querySelector('.exercise-weight').value;

      if (name && sets && reps && weight) {
        exercises.push({ name, sets: parseInt(sets), reps: parseInt(reps), weight: parseFloat(weight) });
      }
    });

    if (exercises.length === 0) {
      Utils.showToast('Please add at least one exercise', 'error');
      return;
    }

    const volume = exercises.reduce((sum, ex) => sum + (ex.sets * ex.reps * ex.weight), 0);

    const saveBtn = document.getElementById('save-workout-btn');
    if (saveBtn) Utils.showLoading(saveBtn);

    try {
      await workoutAPI.create({
        name,
        type,
        exercises,
        volume,
        date: new Date().toISOString()
      });

      Utils.showToast('Workout saved successfully!', 'success');

      // Reset form
      nameInput.value = '';
      const container = document.getElementById('exercises-container');
      if (container) container.innerHTML = '';
      this.exercises = [];
      this.addExerciseRow();
    } catch (error) {
      Utils.showToast('Error saving workout: ' + error.message, 'error');
    } finally {
      if (saveBtn) Utils.hideLoading(saveBtn);
    }
  },

  celebratePR(prs) {
    // Confetti animation
    Utils.createConfetti();

    // Show alert
    const message = prs.map(pr => `New PR: ${pr.exercise} - ${pr.weight} lbs!`).join(' | ');
    Utils.showToast(message, 'success', 5000);
  }
};

// Initialize when user is authenticated (waits for Firebase auth to resolve)
document.addEventListener('DOMContentLoaded', () => {
  whenAuthenticated(() => {
    LoggerModule.init();
  });
});
