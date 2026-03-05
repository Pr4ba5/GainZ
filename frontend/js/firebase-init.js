// Firebase Web Configuration
const firebaseConfig = {
  apiKey: "AIzaSyD0Ry6wJm1V9bhzh7RfhJxco1wa5eNCP8s",
  authDomain: "gainz-fitness.firebaseapp.com",
  projectId: "gainz-fitness",
  storageBucket: "gainz-fitness.firebasestorage.app",
  messagingSenderId: "462005900436",
  appId: "1:462005900436:web:5ec827c45267f5d6159081"
};

// Initialize Firebase
firebase.initializeApp(firebaseConfig);

// Get references to Auth and Firestore
const auth = firebase.auth();
const db = firebase.firestore();

// Export for use in other modules
window.firebaseAuth = auth;
window.firebaseDb = db;

// Set up auth state listener
auth.onAuthStateChanged((user) => {
  if (user) {
    // User is signed in
    console.log("User authenticated:", user.email);
    window.currentUser = user;
    // Dispatch custom event for other scripts to listen to
    window.dispatchEvent(new CustomEvent('userAuthenticated', { detail: user }));
  } else {
    // User is signed out
    console.log("User not authenticated");
    window.currentUser = null;
    window.dispatchEvent(new CustomEvent('userLoggedOut'));

    // Auth guard: if on a protected page (inside pages/ folder), redirect to login
    const path = window.location.pathname;
    const isProtectedPage = path.includes('/pages/');
    if (isProtectedPage) {
      console.log("[v0] Not authenticated — redirecting to login");
      window.location.href = '../index.html';
    }
  }
});

// Get ID token for API requests
async function getIdToken() {
  if (!window.currentUser) {
    return null;
  }
  try {
    const token = await window.currentUser.getIdToken();
    return token;
  } catch (error) {
    console.error("[v0] Error getting ID token:", error);
    return null;
  }
}

window.getIdToken = getIdToken;

// Helper: run callback only once the user is authenticated.
// Fires immediately if already signed in, otherwise waits for the event.
window.whenAuthenticated = function (callback) {
  if (window.currentUser) {
    callback(window.currentUser);
  } else {
    window.addEventListener('userAuthenticated', (e) => {
      callback(e.detail);
    }, { once: true });
  }
};
