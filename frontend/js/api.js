// Direct Firestore API configuration using compat versions
// db is already declared globally by firebase-init.js

// Helper to get current user ID
const getUserId = () => firebase.auth().currentUser?.uid;

// Workout API calls - Direct Firestore
const workoutAPI = {
  getAll: async () => {
    const userId = getUserId();
    if (!userId) throw new Error("User not authenticated");
    const snapshot = await db.collection('workouts')
      .where('userId', '==', userId)
      .orderBy('date', 'desc')
      .get();
    return { workouts: snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })) };
  },
  
  create: async (workout) => {
    const userId = getUserId();
    if (!userId) throw new Error("User not authenticated");
    const docRef = await db.collection('workouts').add({
      ...workout,
      userId,
      date: workout.date || new Date().toISOString()
    });
    return { id: docRef.id };
  },
  
  get: async (id) => {
    const doc = await db.collection('workouts').doc(id).get();
    if (!doc.exists) throw new Error("Workout not found");
    return { workout: { id: doc.id, ...doc.data() } };
  },
  
  update: async (id, workout) => {
    await db.collection('workouts').doc(id).update(workout);
    return { success: true };
  },
  
  delete: async (id) => {
    await db.collection('workouts').doc(id).delete();
    return { success: true };
  },
  
  getStats: async () => {
    const userId = getUserId();
    const snapshot = await db.collection('workouts')
      .where('userId', '==', userId)
      .get();
    
    const workouts = snapshot.docs.map(doc => doc.data());
    const totalVolume = workouts.reduce((sum, w) => sum + (w.volume || 0), 0);
    const prCount = workouts.reduce((sum, w) => sum + (Array.isArray(w.newPRs) ? w.newPRs.length : 0), 0);
    
    // Calculate workouts this week
    const now = new Date();
    const oneWeekAgo = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
    const thisWeek = workouts.filter(w => new Date(w.date) >= oneWeekAgo).length;

    return { 
      stats: { 
        total_workouts: workouts.length,
        total_volume: totalVolume,
        prs: prCount,
        this_week: thisWeek
      } 
    };
  },
  
  getStreak: async () => {
    const userId = getUserId();
    const snapshot = await db.collection('workouts')
      .where('userId', '==', userId)
      .orderBy('date', 'desc')
      .get();
    
    const dates = snapshot.docs.map(doc => new Date(doc.data().date).toDateString());
    const uniqueDates = [...new Set(dates)];
    
    let streak = 0;
    const today = new Date().toDateString();
    const yesterday = new Date(Date.now() - 86400000).toDateString();
    
    if (uniqueDates.length > 0) {
      if (uniqueDates[0] === today || uniqueDates[0] === yesterday) {
        streak = 1;
        for (let i = 0; i < uniqueDates.length - 1; i++) {
          const d1 = new Date(uniqueDates[i]);
          const d2 = new Date(uniqueDates[i+1]);
          const diff = (d1 - d2) / (1000 * 60 * 60 * 24);
          if (diff <= 1.1) streak++;
          else break;
        }
      }
    }
    return { streak };
  }
};

// Progress API calls - Direct Firestore
const progressAPI = {
  getPRs: async () => {
    const userId = getUserId();
    const doc = await db.collection('prs').doc(userId).get();
    if (!doc.exists) return { prs: [] };
    const data = doc.data();
    return { prs: Object.values(data) };
  },
  
  getVolumeHistory: async () => {
    const userId = getUserId();
    const snapshot = await db.collection('workouts')
      .where('userId', '==', userId)
      .orderBy('date', 'asc')
      .get();
    return { history: snapshot.docs.map(doc => ({ date: doc.data().date, volume: doc.data().volume })) };
  },

  getVolumeByType: async () => {
    const userId = getUserId();
    const snapshot = await db.collection('workouts')
      .where('userId', '==', userId)
      .get();
    
    const workouts = snapshot.docs.map(doc => doc.data());
    const types = {};
    workouts.forEach(w => {
      types[w.type] = (types[w.type] || 0) + (w.volume || 0);
    });
    
    return { 
      breakdown: Object.keys(types).map(type => ({ type, volume: types[type] }))
    };
  }
};

// Profile API calls - Direct Firestore
const profileAPI = {
  get: async () => {
    const userId = getUserId();
    const doc = await db.collection('users').doc(userId).get();
    return { profile: doc.exists ? doc.data() : null };
  },
  
  update: async (profile) => {
    const userId = getUserId();
    await db.collection('users').doc(userId).set(profile, { merge: true });
    return { success: true };
  },
  
  getBodyStats: async () => {
    const userId = getUserId();
    const doc = await db.collection('users').doc(userId).collection('bodyStats').doc('current').get();
    return { body_stats: doc.exists ? doc.data() : {} };
  },
  
  saveBodyStats: async (stats) => {
    const userId = getUserId();
    await db.collection('users').doc(userId).collection('bodyStats').doc('current').set(stats);
    return { success: true };
  },
  
  getSplit: async () => {
    const userId = getUserId();
    const doc = await db.collection('users').doc(userId).collection('split').doc('current').get();
    return { split: doc.exists ? doc.data() : { days: [], types: [] } };
  },
  
  saveSplit: async (split) => {
    const userId = getUserId();
    await db.collection('users').doc(userId).collection('split').doc('current').set(split);
    return { success: true };
  }
};

// Nutrition API calls - Direct Firestore
const nutritionAPI = {
  get: async () => {
    const userId = getUserId();
    const doc = await db.collection('users').doc(userId).get();
    return { nutrition: doc.exists && doc.data().nutrition ? doc.data().nutrition : null };
  },
  
  save: async (data) => {
    const userId = getUserId();
    await db.collection('users').doc(userId).set({ nutrition: data }, { merge: true });
    return { success: true };
  },

  calculateMacros: async (data) => {
    const { weight, height, age, gender, activity_level, goal } = data;
    
    // Calculate BMR (Mifflin-St Jeor)
    let bmr = 0;
    if (gender.toLowerCase() === 'male') {
      bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5;
    } else {
      bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161;
    }
    bmr = Math.round(bmr);
    
    // Calculate TDEE
    const activityMultipliers = {
      'sedentary': 1.2,
      'light': 1.375,
      'moderate': 1.55,
      'very_active': 1.725,
      'extremely_active': 1.9
    };
    const multiplier = activityMultipliers[activity_level.toLowerCase()] || 1.55;
    const tdee = Math.round(bmr * multiplier);
    
    // Goal Calories
    let calories = tdee;
    const g = goal.toLowerCase();
    if (g === 'bulk') calories += 300;
    else if (g === 'cut') calories -= 500;
    else if (g === 'aggressive_bulk') calories += 500;
    
    // Macros
    const macroRatios = {
      'maintain': { protein: 0.30, carbs: 0.45, fats: 0.25 },
      'bulk': { protein: 0.30, carbs: 0.50, fats: 0.20 },
      'cut': { protein: 0.35, carbs: 0.40, fats: 0.25 },
      'aggressive_bulk': { protein: 0.25, carbs: 0.55, fats: 0.20 }
    };
    const ratios = macroRatios[g] || macroRatios['maintain'];
    
    const proteinGrams = Math.round((calories * ratios.protein) / 4);
    const carbsGrams = Math.round((calories * ratios.carbs) / 4);
    const fatsGrams = Math.round((calories * ratios.fats) / 9);
    
    return {
      recommendations: {
        daily_calories: calories,
        daily_protein_g: proteinGrams,
        daily_carbs_g: carbsGrams,
        daily_fats_g: fatsGrams,
        bmr: bmr,
        tdee: tdee,
        goal: goal,
        activity_level: activity_level
      }
    };
  }
};

// Export APIs
window.workoutAPI = workoutAPI;
window.progressAPI = progressAPI;
window.profileAPI = profileAPI;
window.nutritionAPI = nutritionAPI;

