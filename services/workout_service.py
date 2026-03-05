from services.firebase_service import FirebaseService
from models.workout_model import Workout
from datetime import datetime, timedelta

class WorkoutService:
    """Service for workout-related business logic"""
    
    def __init__(self):
        self.firebase = FirebaseService()
    
    def log_workout(self, user_id, name, workout_type, exercises):
        """Log a new workout and check for PRs"""
        workout = Workout(user_id, name, workout_type, exercises)
        
        if not workout.is_valid():
            return None, "Invalid workout data"
        
        # Save to Firebase
        workout_id = self.firebase.save_workout(user_id, workout.to_dict())
        
        # Check for PRs and save them
        new_prs = self._check_and_save_prs(user_id, exercises)
        
        return {
            'id': workout_id,
            'workout': workout.to_dict(),
            'new_prs': new_prs
        }, None
    
    def _check_and_save_prs(self, user_id, exercises):
        """Check if any exercises set new PRs and save them"""
        prs = self.firebase.get_prs(user_id)
        new_prs = []
        
        for exercise in exercises:
            exercise_name = exercise['name']
            weight = float(exercise['weight'])
            
            current_pr = prs.get(exercise_name, 0)
            
            if weight > current_pr:
                self.firebase.save_pr(user_id, exercise_name, weight)
                new_prs.append({
                    'exercise': exercise_name,
                    'weight': weight,
                    'previous': current_pr
                })
        
        return new_prs
    
    def get_streak(self, user_id):
        """Calculate current workout streak"""
        workouts = self.firebase.get_user_workouts(user_id)
        
        if not workouts:
            return 0
        
        streak = 0
        today = datetime.now().date()
        current_date = today
        
        for workout in workouts:
            workout_date = datetime.fromisoformat(workout['date']).date()
            
            if workout_date == current_date:
                streak += 1
                current_date = current_date - timedelta(days=1)
            elif workout_date < current_date:
                break
        
        return streak
    
    def detect_plateau(self, user_id, exercise_name=None):
        """Detect if user is on a plateau - no improvement in last 6 sessions"""
        workouts = self.firebase.get_user_workouts(user_id, limit=20)
        
        if len(workouts) < 6:
            return None, "Not enough workout history"
        
        # Find exercises matching the name or get all
        matching_workouts = []
        
        for workout in workouts:
            for exercise in workout.get('exercises', []):
                if exercise_name is None or exercise['name'].lower() == exercise_name.lower():
                    matching_workouts.append({
                        'date': workout['date'],
                        'weight': float(exercise['weight']),
                        'exercise': exercise['name']
                    })
        
        if len(matching_workouts) < 6:
            return None, "Not enough data for this exercise"
        
        # Compare last 3 vs previous 3
        last_3 = matching_workouts[:3]
        prev_3 = matching_workouts[3:6]
        
        last_3_avg = sum(w['weight'] for w in last_3) / 3
        prev_3_avg = sum(w['weight'] for w in prev_3) / 3
        
        improvement = last_3_avg - prev_3_avg
        
        return {
            'is_plateau': improvement <= 0,
            'last_3_avg': round(last_3_avg, 1),
            'prev_3_avg': round(prev_3_avg, 1),
            'improvement': round(improvement, 1),
            'improvement_percent': round((improvement / prev_3_avg * 100), 1) if prev_3_avg > 0 else 0
        }, None
    
    def get_progressive_overload(self, user_id, exercise_name=None):
        """Get volume progression data"""
        workouts = self.firebase.get_user_workouts(user_id, limit=20)
        
        if len(workouts) < 2:
            return None, "Need at least 2 workouts"
        
        progression = []
        
        for workout in workouts:
            total_exercise_volume = 0
            
            for exercise in workout.get('exercises', []):
                if exercise_name is None or exercise['name'].lower() == exercise_name.lower():
                    sets = int(exercise['sets'])
                    reps = int(exercise['reps'])
                    weight = float(exercise['weight'])
                    volume = sets * reps * weight
                    total_exercise_volume += volume
            
            if total_exercise_volume > 0:
                progression.append({
                    'date': workout['date'],
                    'volume': total_exercise_volume
                })
        
        if len(progression) < 2:
            return None, "Not enough workout data"
        
        progression.reverse()
        
        last_volume = progression[-1]['volume'] if progression else 0
        prev_volume = progression[-2]['volume'] if len(progression) > 1 else 0
        
        difference = last_volume - prev_volume
        percent_change = (difference / prev_volume * 100) if prev_volume > 0 else 0
        
        return {
            'last_volume': last_volume,
            'previous_volume': prev_volume,
            'difference': difference,
            'percent_change': round(percent_change, 1),
            'progression': progression
        }, None
    
    def get_workout_stats(self, user_id):
        """Get comprehensive workout statistics"""
        workouts = self.firebase.get_user_workouts(user_id)
        
        if not workouts:
            return {
                'total_workouts': 0,
                'total_volume': 0,
                'avg_exercises_per_workout': 0,
                'avg_volume_per_workout': 0,
                'streak': 0,
                'prs': {}
            }
        
        total_volume = sum(w.get('volume', 0) for w in workouts)
        total_exercises = sum(len(w.get('exercises', [])) for w in workouts)
        prs = self.firebase.get_prs(user_id)
        streak = self.get_streak(user_id)
        
        return {
            'total_workouts': len(workouts),
            'total_volume': int(total_volume),
            'avg_exercises_per_workout': round(total_exercises / len(workouts), 1) if workouts else 0,
            'avg_volume_per_workout': round(total_volume / len(workouts), 1) if workouts else 0,
            'streak': streak,
            'prs': prs
        }
