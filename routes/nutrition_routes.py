from flask import Blueprint, request, jsonify
from utils.auth_middleware import require_auth, get_user_id
from services.nutrition_service import NutritionService
from utils.validators import validate_nutrition_data

nutrition_bp = Blueprint('nutrition', __name__)
nutrition_service = NutritionService()

@nutrition_bp.route('/nutrition/calculate', methods=['POST'])
@require_auth
def calculate_macros():
    """Calculate macros based on user input"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Validate nutrition data
    is_valid, message = validate_nutrition_data(data)
    if not is_valid:
        return jsonify({"error": message}), 400
    
    try:
        weight = data.get('weight')
        height = data.get('height')
        age = data.get('age')
        gender = data.get('gender')
        activity_level = data.get('activity_level')
        goal = data.get('goal')
        
        recommendations = nutrition_service.get_macro_recommendations(
            weight, height, age, gender, activity_level, goal
        )
        
        return jsonify({
            "success": True,
            "recommendations": recommendations
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to calculate macros: {str(e)}"}), 500

@nutrition_bp.route('/nutrition/bmi', methods=['POST'])
@require_auth
def calculate_bmi():
    """Calculate BMI"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        weight = float(data.get('weight', 0))
        height = float(data.get('height', 0))
        
        if weight <= 0 or height <= 0:
            return jsonify({"error": "Weight and height must be positive"}), 400
        
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        
        # Determine category
        if bmi < 18.5:
            category = 'Underweight'
        elif bmi < 25:
            category = 'Normal weight'
        elif bmi < 30:
            category = 'Overweight'
        else:
            category = 'Obese'
        
        # Calculate ideal weight
        min_weight = 18.5 * (height_m ** 2)
        max_weight = 24.9 * (height_m ** 2)
        
        return jsonify({
            "success": True,
            "bmi": round(bmi, 1),
            "category": category,
            "ideal_weight_min": round(min_weight, 1),
            "ideal_weight_max": round(max_weight, 1)
        }), 200
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid weight or height"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to calculate BMI: {str(e)}"}), 500

@nutrition_bp.route('/nutrition/tdee', methods=['POST'])
@require_auth
def calculate_tdee():
    """Calculate TDEE (Total Daily Energy Expenditure)"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        weight = float(data.get('weight', 0))
        height = float(data.get('height', 0))
        age = int(data.get('age', 0))
        gender = data.get('gender', 'male').lower()
        activity_level = data.get('activity_level', 'moderate').lower()
        
        if weight <= 0 or height <= 0 or age <= 0:
            return jsonify({"error": "Invalid input values"}), 400
        
        if gender not in ['male', 'female']:
            return jsonify({"error": "Gender must be male or female"}), 400
        
        # Calculate BMR
        if gender == 'male':
            bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
        else:
            bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
        
        # Activity multipliers
        multipliers = {
            'sedentary': 1.2,
            'light': 1.375,
            'moderate': 1.55,
            'very_active': 1.725,
            'extremely_active': 1.9
        }
        
        multiplier = multipliers.get(activity_level, 1.55)
        tdee = bmr * multiplier
        
        return jsonify({
            "success": True,
            "bmr": round(bmr, 0),
            "tdee": round(tdee, 0),
            "activity_level": activity_level
        }), 200
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid input values"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to calculate TDEE: {str(e)}"}), 500

@nutrition_bp.route('/nutrition/calorie-adjustment', methods=['POST'])
@require_auth
def adjust_calories():
    """Calculate calorie adjustment when goal changes"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        current_goal = data.get('current_goal', 'maintain')
        new_goal = data.get('new_goal', 'maintain')
        tdee = float(data.get('tdee', 2000))
        
        adjustment = nutrition_service.get_calorie_adjustment(current_goal, new_goal, tdee)
        
        return jsonify({
            "success": True,
            "adjustment": adjustment
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to calculate adjustment: {str(e)}"}), 500

@nutrition_bp.route('/nutrition/meal-breakdown', methods=['POST'])
@require_auth
def get_meal_breakdown():
    """Get meal frequency breakdown"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        daily_calories = int(data.get('daily_calories', 2000))
        meals_per_day = int(data.get('meals_per_day', 3))
        
        if daily_calories <= 0 or meals_per_day <= 0:
            return jsonify({"error": "Invalid values"}), 400
        
        breakdown = nutrition_service.get_meal_frequency_breakdown(daily_calories, meals_per_day)
        
        return jsonify({
            "success": True,
            "breakdown": breakdown
        }), 200
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid input values"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to calculate breakdown: {str(e)}"}), 500

@nutrition_bp.route('/nutrition/weight-projection', methods=['POST'])
@require_auth
def project_weight_change():
    """Project weight change based on goal"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        goal = data.get('goal', 'maintain')
        weeks = int(data.get('weeks', 4))
        
        projection = nutrition_service.estimate_weight_change(goal, weeks)
        
        return jsonify({
            "success": True,
            "projection": projection
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to project weight change: {str(e)}"}), 500
