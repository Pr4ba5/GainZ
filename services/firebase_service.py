from config.firebase_config import get_firestore
from datetime import datetime

class FirebaseService:
    """Service for all Firebase Firestore operations"""
    
    def __init__(self):
        self.db = get_firestore()
    
    # User Profile Operations
    
    def create_user_profile(self, user_id, email, name=None):
        """Create new user profile in Firestore"""
        profile_data = {
            'email': email,
            'name': name or email.split('@')[0],
            'goal': 'maintain',
            'joined': datetime.now()
        }
        self.db.collection('users').document(user_id).collection('profile').document('data').set(profile_data)
        
        # Initialize empty body stats
        self.save_body_stats(user_id, {
            'weight': 0, 'height': 0, 'chest': 0, 'waist': 0, 
            'arm': 0, 'bf': 0, 'hip': 0, 'thigh': 0
        })
        return profile_data
    
    def get_user_profile(self, user_id):
        """Get user profile"""
        doc = self.db.collection('users').document(user_id).collection('profile').document('data').get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    def update_user_profile(self, user_id, data):
        """Update user profile"""
        self.db.collection('users').document(user_id).collection('profile').document('data').set(data, merge=True)
        return data
    
    def save_body_stats(self, user_id, stats):
        """Save body measurements"""
        self.db.collection('users').document(user_id).collection('bodyStats').document('data').set(stats)
        return stats
    
    def get_body_stats(self, user_id):
        """Get user body stats"""
        doc = self.db.collection('users').document(user_id).collection('bodyStats').document('data').get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    # Workout Operations
    
    def save_workout(self, user_id, workout_data):
        """Save a new workout"""
        doc_ref = self.db.collection('workouts').add({
            'userId': user_id,
            'name': workout_data['name'],
            'type': workout_data['type'],
            'date': workout_data['date'],
            'exercises': workout_data['exercises'],
            'volume': workout_data['volume'],
            'createdAt': datetime.now()
        })
        return doc_ref[1].id
    
    def get_user_workouts(self, user_id, limit=100):
        """Get all workouts for a user, sorted by date"""
        docs = self.db.collection('workouts').where('userId', '==', user_id).order_by('date', direction=True).limit(limit).stream()
        
        workouts = []
        for doc in docs:
            workout = doc.to_dict()
            workout['id'] = doc.id
            workouts.append(workout)
        
        return workouts
    
    def get_workout(self, workout_id):
        """Get a specific workout"""
        doc = self.db.collection('workouts').document(workout_id).get()
        if doc.exists:
            workout = doc.to_dict()
            workout['id'] = doc.id
            return workout
        return None
    
    def delete_workout(self, workout_id):
        """Delete a workout"""
        self.db.collection('workouts').document(workout_id).delete()
        return True
    
    def update_workout(self, workout_id, data):
        """Update a workout"""
        self.db.collection('workouts').document(workout_id).update(data)
        return True
    
    # PR (Personal Record) Operations
    
    def save_pr(self, user_id, exercise_name, weight):
        """Save or update a personal record"""
        prs_ref = self.db.collection('prs').document(user_id)
        prs_ref.set({exercise_name: weight}, merge=True)
    
    def get_prs(self, user_id):
        """Get all personal records for user"""
        doc = self.db.collection('prs').document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return {}
    
    def get_pr_for_exercise(self, user_id, exercise_name):
        """Get PR for specific exercise"""
        prs = self.get_prs(user_id)
        return prs.get(exercise_name, None)
    
    # Split Operations
    
    def save_split(self, user_id, split_data):
        """Save weekly split plan"""
        self.db.collection('splits').document(user_id).set({
            'days': split_data,
            'savedAt': datetime.now()
        })
        return split_data
    
    def get_split(self, user_id):
        """Get weekly split plan"""
        doc = self.db.collection('splits').document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return {'days': ['Rest', 'Rest', 'Rest', 'Rest', 'Rest', 'Rest', 'Rest']}
    
    # Utility Operations
    
    def user_exists(self, user_id):
        """Check if user exists"""
        doc = self.db.collection('users').document(user_id).get()
        return doc.exists
    
    def get_user_stats(self, user_id):
        """Get comprehensive user statistics"""
        workouts = self.get_user_workouts(user_id)
        
        total_workouts = len(workouts)
        this_week_count = 0
        total_volume = 0
        
        for workout in workouts:
            total_volume += workout.get('volume', 0)
            # Count workouts from this week (simplified)
        
        prs = self.get_prs(user_id)
        pr_count = len(prs)
        
        return {
            'total_workouts': total_workouts,
            'this_week': this_week_count,
            'total_volume': int(total_volume),
            'pr_count': pr_count,
            'recent_workouts': workouts[:5]
        }
