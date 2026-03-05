const { JSDOM } = require('jsdom');
const fs = require('fs');
const path = require('path');

const htmlPath = path.join(__dirname, 'frontend', 'pages', 'logger.html');
const html = fs.readFileSync(htmlPath, 'utf8');

const dom = new JSDOM(html, { runScripts: "dangerously" });
const window = dom.window;
global.window = window;
global.document = window.document;

// Mock Firebase
window.firebaseAuth = {
  currentUser: { uid: '123' },
  onAuthStateChanged: cb => cb({ uid: '123' }),
  currentUser: { getIdToken: () => Promise.resolve('token') }
};
window.firebase = { auth: () => window.firebaseAuth };
window.Utils = { requireAuth: () => true, showToast: console.log };

// Load scripts
const loadScript = (src) => {
  const code = fs.readFileSync(path.join(__dirname, 'frontend', 'js', src.replace('../js/', '')), 'utf8');
  window.eval(code);
};

loadScript('../js/utils.js');
// loadScript('../js/api.js'); // Skip this to avoid the error breaking our test
window.workoutAPI = { create: () => Promise.resolve() };
loadScript('../js/logger.js');

// Initialize
window.whenAuthenticated = (cb) => cb({ uid: '123' });
window.document.dispatchEvent(new window.Event('DOMContentLoaded'));
// Manually init to bypass setTimeout if any
if (window.LoggerModule) {
  window.LoggerModule.init();
}

console.log('Timer display before:', document.getElementById('timer-display').textContent);

// Click preset 1
const preset1 = document.querySelector('[data-preset="1"]');
console.log('Clicking preset 1...');
preset1.click();
console.log('Timer display after preset:', document.getElementById('timer-display').textContent);

// Click start
const startBtn = document.getElementById('timer-start');
console.log('Clicking start...');
startBtn.click();
console.log('Timer display after start:', document.getElementById('timer-display').textContent);
console.log('Timer interval set:', !!window.LoggerModule.timerInterval);

setTimeout(() => {
  console.log('Timer display after 1.5s:', document.getElementById('timer-display').textContent);
  process.exit(0);
}, 1500);
