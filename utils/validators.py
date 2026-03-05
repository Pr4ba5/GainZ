import re

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength (min 6 chars)"""
    return len(password) >= 6

def validate_workout_data(data):
    """Validate workout data structure"""
    required_fields = ['name', 'type', 'exercises']
    
    if not all(field in data for field in required_fields):
        return False, f"Missing required fields: {required_fields}"
    
    if not isinstance(data['exercises'], list) or len(data['exercises']) == 0:
        return False, "Exercises must be a non-empty list"
    
    for exercise in data['exercises']:
        if not all(k in exercise for k in ['name', 'sets', 'reps', 'weight']):
            return False, "Each exercise must have name, sets, reps, weight"
        
        try:
            int(exercise['sets'])
            int(exercise['reps'])
            float(exercise['weight'])
        except (ValueError, TypeError):
            return False, "Sets, reps, and weight must be valid numbers"
    
    return True, "Valid"

def validate_profile_data(data):
    """Validate profile data"""
    if 'name' in data and not isinstance(data['name'], str):
        return False, "Name must be a string"
    
    if 'goal' in data and data['goal'] not in ['maintain', 'bulk', 'cut', 'aggressive_bulk']:
        return False, "Invalid goal"
    
    return True, "Valid"

def validate_body_stats(data):
    """Validate body measurements"""
    required_fields = ['weight', 'height']
    
    if not all(field in data for field in required_fields):
        return False, f"Missing required fields: {required_fields}"
    
    try:
        float(data['weight'])
        float(data['height'])
        if 'chest' in data:
            float(data['chest'])
        if 'waist' in data:
            float(data['waist'])
        if 'arm' in data:
            float(data['arm'])
        if 'bf' in data:
            float(data['bf'])
        if 'hip' in data:
            float(data['hip'])
        if 'thigh' in data:
            float(data['thigh'])
    except (ValueError, TypeError):
        return False, "All measurements must be valid numbers"
    
    return True, "Valid"

def validate_nutrition_data(data):
    """Validate nutrition calculator inputs"""
    required_fields = ['weight', 'height', 'age', 'gender', 'activity_level', 'goal']
    
    if not all(field in data for field in required_fields):
        return False, f"Missing required fields: {required_fields}"
    
    if data['gender'] not in ['male', 'female']:
        return False, "Gender must be male or female"
    
    if data['activity_level'] not in ['sedentary', 'light', 'moderate', 'very_active', 'extremely_active']:
        return False, "Invalid activity level"
    
    if data['goal'] not in ['maintain', 'bulk', 'cut', 'aggressive_bulk']:
        return False, "Invalid goal"
    
    try:
        float(data['weight'])
        float(data['height'])
        int(data['age'])
    except (ValueError, TypeError):
        return False, "Weight, height, and age must be valid numbers"
    
    return True, "Valid"

def calculate_volume(exercise):
    """Calculate volume for a single exercise: sets * reps * weight"""
    try:
        return int(exercise['sets']) * int(exercise['reps']) * float(exercise['weight'])
    except (ValueError, KeyError):
        return 0

def calculate_total_volume(exercises):
    """Calculate total volume for all exercises in a workout"""
    return sum(calculate_volume(e) for e in exercises if isinstance(e, dict))
