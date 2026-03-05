// Utility functions
const Utils = {
  // Format date to readable string
  formatDate(date) {
    if (typeof date === 'string') {
      date = new Date(date);
    }
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  },

  // Format time
  formatTime(date) {
    if (typeof date === 'string') {
      date = new Date(date);
    }
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    });
  },

  // Format datetime
  formatDateTime(date) {
    return `${this.formatDate(date)} ${this.formatTime(date)}`;
  },

  // Format large numbers with commas
  formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  },

  // Format weight/volume numbers
  formatWeight(num, decimals = 1) {
    return parseFloat(num).toFixed(decimals);
  },

  // Calculate days since date
  daysSince(date) {
    if (typeof date === 'string') {
      date = new Date(date);
    }
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    return days;
  },

  // Calculate percentage
  calculatePercentage(current, total) {
    if (total === 0) return 0;
    return Math.round((current / total) * 100);
  },

  // Get progress bar color based on percentage
  getProgressColor(percentage) {
    if (percentage >= 100) return '#ff3cac';
    if (percentage >= 75) return '#c8ff00';
    if (percentage >= 50) return '#00d4ff';
    return '#666';
  },

  // Validate email
  validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  },

  // Validate password
  validatePassword(password) {
    return password.length >= 6;
  },

  // Show toast notification
  showToast(message, type = 'success', duration = 3000) {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
      toast.remove();
    }, duration);
  },

  // Show loading state
  showLoading(button) {
    button.disabled = true;
    button.dataset.originalText = button.textContent;
    button.textContent = 'Loading...';
  },

  // Hide loading state
  hideLoading(button) {
    button.disabled = false;
    button.textContent = button.dataset.originalText;
  },

  // Create confetti animation
  createConfetti() {
    const colors = ['#c8ff00', '#ff3cac', '#00d4ff'];
    for (let i = 0; i < 30; i++) {
      const confetti = document.createElement('div');
      confetti.className = 'confetti';
      confetti.style.left = Math.random() * 100 + '%';
      confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
      confetti.style.animation = `confetti-fall ${2 + Math.random() * 1}s ease-out forwards`;
      document.body.appendChild(confetti);

      setTimeout(() => confetti.remove(), 3000);
    }
  },

  // Debounce function
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Throttle function
  throttle(func, limit) {
    let inThrottle;
    return function(...args) {
      if (!inThrottle) {
        func.apply(this, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    };
  },

  // Deep clone object
  deepClone(obj) {
    return JSON.parse(JSON.stringify(obj));
  },

  // Check if object is empty
  isEmpty(obj) {
    return Object.keys(obj).length === 0;
  },

  // Get URL parameter
  getUrlParam(param) {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get(param);
  },

  // Redirect to page
  redirect(path) {
    window.location.href = path;
  },

  // Check if user is authenticated
  isAuthenticated() {
    return !!AuthModule.getCurrentUser();
  },

  // Require authentication
  requireAuth() {
    // Handled asynchronously by firebase-init.js auth guard listener
    return true;
  },

  // Get readable time format (e.g., "2 hours ago")
  getRelativeTime(date) {
    if (typeof date === 'string') {
      date = new Date(date);
    }
    const now = new Date();
    const seconds = Math.floor((now - date) / 1000);

    if (seconds < 60) return `${seconds}s ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes}m ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours}h ago`;
    const days = Math.floor(hours / 24);
    if (days < 7) return `${days}d ago`;
    return this.formatDate(date);
  },

  // Capitalize string
  capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
  },

  // Calculate age from birthdate
  calculateAge(birthDate) {
    const today = new Date();
    let age = today.getFullYear() - birthDate.getFullYear();
    const monthDiff = today.getMonth() - birthDate.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
      age--;
    }
    return age;
  },

  // Load sidebar and inject it dynamically, initializing JS logic
  loadSidebar(containerId = 'sidebar-container') {
    fetch('../components/sidebar.html')
      .then(response => response.text())
      .then(html => {
        document.getElementById(containerId).innerHTML = html;
        this.initializeSidebarLogic();
      })
      .catch(err => console.error("Error loading sidebar:", err));
  },

  // Initialize all sidebar interactions
  initializeSidebarLogic() {
    // 1. Set active nav item
    const currentPage = window.location.pathname.split('/').pop().replace('.html', '');
    document.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
      const page = link.dataset.page;
      if (page === currentPage) {
        link.classList.add('active');
      } else {
        link.classList.remove('active');
      }
    });

    // 2. Sidebar toggle for mobile
    const sidebar = document.getElementById('sidebar');
    const toggle = document.getElementById('sidebar-toggle');

    if (toggle) {
      // Remove any previously attached listeners by cloning or just directly assigning
      toggle.addEventListener('click', (e) => {
        e.stopPropagation();
        sidebar.classList.toggle('active');
        document.body.classList.toggle('sidebar-open');
      });
    }

    // 3. Close sidebar when clicking outside
    document.addEventListener('click', (e) => {
      if (sidebar && sidebar.classList.contains('active') && !sidebar.contains(e.target) && !toggle?.contains(e.target)) {
        sidebar.classList.remove('active');
        document.body.classList.remove('sidebar-open');
      }
    });

    // 4. Load and display current user info
    const nameEl = document.getElementById('sidebar-user-name');
    const emailEl = document.getElementById('sidebar-user-email');

    if (window.firebase && firebase.auth) {
      firebase.auth().onAuthStateChanged((user) => {
        if (user && nameEl && emailEl) {
          nameEl.textContent = user.displayName || user.email.split('@')[0];
          emailEl.textContent = user.email;
        }
      });
    }

    // 5. Logout
    const logoutBtn = document.getElementById('logout-btn-sidebar');
    if (logoutBtn) {
      // Remove old listeners to avoid duplicates if re-initialized
      const newLogoutBtn = logoutBtn.cloneNode(true);
      logoutBtn.parentNode.replaceChild(newLogoutBtn, logoutBtn);
      
      newLogoutBtn.addEventListener('click', async () => {
        await window.logout();
      });
    }
  }
};

// Global logout function for onclick handlers
window.logout = async function() {
  if (typeof AuthModule !== 'undefined') {
    const result = await AuthModule.logout();
    if (result.success) {
      window.location.href = '../index.html';
    }
  } else {
    // Fallback if AuthModule isn't loaded
    try {
      await firebase.auth().signOut();
      window.location.href = '../index.html';
    } catch(e) {
      console.error("Logout failed:", e);
    }
  }
};

// Export utils
window.Utils = Utils;
