from datetime import datetime

class User:
    """User model for profile data"""
    
    def __init__(self, user_id, email, name=None, goal='maintain'):
        self.user_id = user_id
        self.email = email
        self.name = name or email.split('@')[0]
        self.goal = goal
        self.joined = datetime.now()
        self.body_stats = {
            'weight': 0,
            'height': 0,
            'chest': 0,
            'waist': 0,
            'arm': 0,
            'bf': 0,
            'hip': 0,
            'thigh': 0
        }
    
    def to_dict(self):
        """Convert user to dictionary for Firestore"""
        return {
            'email': self.email,
            'name': self.name,
            'goal': self.goal,
            'joined': self.joined
        }
    
    def update_profile(self, name=None, goal=None):
        """Update user profile"""
        if name:
            self.name = name
        if goal:
            self.goal = goal
    
    def update_body_stats(self, stats):
        """Update body measurements"""
        for key, value in stats.items():
            if key in self.body_stats and value is not None:
                self.body_stats[key] = float(value)
    
    def calculate_bmi(self):
        """Calculate BMI from body stats"""
        if self.body_stats['weight'] <= 0 or self.body_stats['height'] <= 0:
            return None
        
        height_m = self.body_stats['height'] / 100
        bmi = self.body_stats['weight'] / (height_m ** 2)
        return round(bmi, 1)
    
    def get_bmi_category(self):
        """Get BMI category"""
        bmi = self.calculate_bmi()
        if bmi is None:
            return None
        
        if bmi < 18.5:
            return 'Underweight'
        elif bmi < 25:
            return 'Normal weight'
        elif bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'
    
    def calculate_ideal_weight(self):
        """Calculate ideal weight range based on height"""
        if self.body_stats['height'] <= 0:
            return None
        
        height_m = self.body_stats['height'] / 100
        min_weight = 18.5 * (height_m ** 2)
        max_weight = 24.9 * (height_m ** 2)
        return round(min_weight, 1), round(max_weight, 1)
