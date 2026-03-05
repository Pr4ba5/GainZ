from datetime import datetime
from utils.validators import calculate_total_volume

class Workout:
    """Workout model for logging exercises"""
    
    VALID_TYPES = ['Push', 'Pull', 'Legs', 'Custom']
    
    def __init__(self, user_id, name, workout_type, exercises=None, date=None):
        self.user_id = user_id
        self.name = name
        self.workout_type = workout_type if workout_type in self.VALID_TYPES else 'Custom'
        self.exercises = exercises or []
        self.date = date or datetime.now().isoformat()
        self.volume = self._calculate_volume()
        self.id = None
    
    def _calculate_volume(self):
        """Calculate total volume of workout"""
        return calculate_total_volume(self.exercises)
    
    def add_exercise(self, name, sets, reps, weight):
        """Add an exercise to the workout"""
        exercise = {
            'name': name,
            'sets': int(sets),
            'reps': int(reps),
            'weight': float(weight)
        }
        self.exercises.append(exercise)
        self.volume = self._calculate_volume()
        return exercise
    
    def remove_exercise(self, index):
        """Remove an exercise by index"""
        if 0 <= index < len(self.exercises):
            self.exercises.pop(index)
            self.volume = self._calculate_volume()
            return True
        return False
    
    def update_exercise(self, index, name=None, sets=None, reps=None, weight=None):
        """Update an exercise at given index"""
        if 0 <= index < len(self.exercises):
            if name:
                self.exercises[index]['name'] = name
            if sets:
                self.exercises[index]['sets'] = int(sets)
            if reps:
                self.exercises[index]['reps'] = int(reps)
            if weight:
                self.exercises[index]['weight'] = float(weight)
            self.volume = self._calculate_volume()
            return True
        return False
    
    def to_dict(self):
        """Convert workout to dictionary for Firestore"""
        return {
            'userId': self.user_id,
            'name': self.name,
            'type': self.workout_type,
            'date': self.date,
            'exercises': self.exercises,
            'volume': self.volume
        }
    
    def get_exercise_count(self):
        """Get number of exercises"""
        return len(self.exercises)
    
    def get_duration_estimate(self):
        """Estimate workout duration in minutes (avg 3 min per exercise)"""
        return max(15, self.get_exercise_count() * 3)
    
    def is_valid(self):
        """Check if workout is valid for saving"""
        return (
            len(self.name.strip()) > 0 and
            self.workout_type in self.VALID_TYPES and
            len(self.exercises) > 0
        )
