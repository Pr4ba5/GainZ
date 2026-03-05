// Authentication module
const AuthModule = {
  currentUser: null,

    // Register a new user
  async register(email, password, name) {
    try {
      const userCredential = await firebase.auth().createUserWithEmailAndPassword(email, password);
      const user = userCredential.user;
      
      // Set display name
      await user.updateProfile({
        displayName: name || email.split('@')[0]
      });
      
      // Verify with backend
      const token = await user.getIdToken();
      await authAPI.register(email, password, name);
      
      this.currentUser = user;
      // Dispatch authenticated event with user data
      window.dispatchEvent(new CustomEvent('userAuthenticated', { 
        detail: { 
          displayName: user.displayName, 
          email: user.email,
          uid: user.uid
        } 
      }));
      console.log("User registered successfully");
      return { success: true, user };
    } catch (error) {
      console.error("Registration error:", error);
      return { success: false, error: error.message };
    }
  },

    // Login user
  async login(email, password) {
    try {
      const userCredential = await firebase.auth().signInWithEmailAndPassword(email, password);
      const user = userCredential.user;
      
      // Verify with backend
      const token = await user.getIdToken();
      await authAPI.verifyToken(token);
      
      this.currentUser = user;
      // Dispatch authenticated event with user data
      window.dispatchEvent(new CustomEvent('userAuthenticated', { 
        detail: { 
          displayName: user.displayName, 
          email: user.email,
          uid: user.uid
        } 
      }));
      console.log("[v0] User logged in successfully");
      return { success: true, user };
    } catch (error) {
      console.error("[v0] Login error:", error);
      return { success: false, error: error.message };
    }
  },

  // Logout user
  async logout() {
    try {
      await firebase.auth().signOut();
      this.currentUser = null;
      // Dispatch logout event
      window.dispatchEvent(new CustomEvent('userLoggedOut'));
      console.log("[v0] User logged out successfully");
      return { success: true };
    } catch (error) {
      console.error("[v0] Logout error:", error);
      return { success: false, error: error.message };
    }
  },

  // Get current user
  getCurrentUser() {
    return this.currentUser || firebase.auth().currentUser;
  },

  // Check if user is authenticated
  isAuthenticated() {
    return !!this.getCurrentUser();
  },

  // Reset password
  async resetPassword(email) {
    try {
      await firebase.auth().sendPasswordResetEmail(email);
      return { success: true, message: 'Password reset email sent' };
    } catch (error) {
      console.error("Password reset error:", error);
      return { success: false, error: error.message };
    }
  },

  // Update user profile
  async updateProfile(name, email) {
    try {
      const user = this.getCurrentUser();
      if (!user) throw new Error('No user logged in');
      
      const updates = {};
      if (name) updates.displayName = name;
      
      await user.updateProfile(updates);
      
      if (email && email !== user.email) {
        await user.updateEmail(email);
      }
      
      this.currentUser = user;
      return { success: true, user };
    } catch (error) {
      console.error("Profile update error:", error);
      return { success: false, error: error.message };
    }
  }
};

// Export auth module
window.AuthModule = AuthModule;

// Set up listeners
window.addEventListener('userAuthenticated', (e) => {
  AuthModule.currentUser = e.detail;
  console.log("Auth module notified of user authentication");
});

window.addEventListener('userLoggedOut', () => {
  AuthModule.currentUser = null;
  console.log("Auth module notified of logout");
});
