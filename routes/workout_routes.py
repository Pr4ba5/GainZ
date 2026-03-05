from flask import Blueprint, request, jsonify
from utils.auth_middleware import require_auth, get_user_id
from services.firebase_service import FirebaseService
from services.workout_service import WorkoutService
from utils.validators import validate_workout_data

workout_bp = Blueprint('workouts', __name__)
firebase_service = FirebaseService()
workout_service = WorkoutService()

@workout_bp.route('/workouts', methods=['GET'])
@require_auth
def get_workouts():
    """Get all workouts for the authenticated user"""
    user_id = get_user_id()
    
    try:
        limit = request.args.get('limit', default=100, type=int)
        workouts = firebase_service.get_user_workouts(user_id, limit=limit)
        
        return jsonify({
            "success": True,
            "count": len(workouts),
            "workouts": workouts
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch workouts: {str(e)}"}), 500

@workout_bp.route('/workouts', methods=['POST'])
@require_auth
def create_workout():
    """Create and save a new workout"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Validate workout data
    is_valid, message = validate_workout_data(data)
    if not is_valid:
        return jsonify({"error": message}), 400
    
    try:
        # Prepare workout data
        workout_data = {
            'name': data.get('name'),
            'type': data.get('type', 'Custom'),
            'exercises': data.get('exercises', []),
            'date': data.get('date')
        }
        
        result, error = workout_service.log_workout(user_id, workout_data['name'], workout_data['type'], workout_data['exercises'])
        
        if error:
            return jsonify({"error": error}), 400
        
        return jsonify({
            "success": True,
            "workoutId": result['id'],
            "newPRs": result['new_prs'],
            "message": "Workout saved successfully"
        }), 201
    except Exception as e:
        return jsonify({"error": f"Failed to save workout: {str(e)}"}), 500

@workout_bp.route('/workouts/<workout_id>', methods=['GET'])
@require_auth
def get_workout(workout_id):
    """Get a specific workout"""
    user_id = get_user_id()
    
    try:
        workout = firebase_service.get_workout(workout_id)
        
        if not workout or workout.get('userId') != user_id:
            return jsonify({"error": "Workout not found"}), 404
        
        return jsonify({
            "success": True,
            "workout": workout
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch workout: {str(e)}"}), 500

@workout_bp.route('/workouts/<workout_id>', methods=['DELETE'])
@require_auth
def delete_workout(workout_id):
    """Delete a workout"""
    user_id = get_user_id()
    
    try:
        workout = firebase_service.get_workout(workout_id)
        
        if not workout or workout.get('userId') != user_id:
            return jsonify({"error": "Workout not found"}), 404
        
        firebase_service.delete_workout(workout_id)
        
        return jsonify({
            "success": True,
            "message": "Workout deleted successfully"
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to delete workout: {str(e)}"}), 500

@workout_bp.route('/workouts/<workout_id>', methods=['PUT'])
@require_auth
def update_workout(workout_id):
    """Update a workout"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        workout = firebase_service.get_workout(workout_id)
        
        if not workout or workout.get('userId') != user_id:
            return jsonify({"error": "Workout not found"}), 404
        
        update_data = {}
        if 'name' in data:
            update_data['name'] = data['name']
        if 'type' in data:
            update_data['type'] = data['type']
        if 'exercises' in data:
            update_data['exercises'] = data['exercises']
        
        firebase_service.update_workout(workout_id, update_data)
        
        return jsonify({
            "success": True,
            "message": "Workout updated successfully"
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to update workout: {str(e)}"}), 500

@workout_bp.route('/workouts/stats/overview', methods=['GET'])
@require_auth
def get_workout_stats():
    """Get workout statistics for user"""
    user_id = get_user_id()
    
    try:
        stats = workout_service.get_workout_stats(user_id)
        
        return jsonify({
            "success": True,
            "stats": stats
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch stats: {str(e)}"}), 500

@workout_bp.route('/workouts/streak', methods=['GET'])
@require_auth
def get_streak():
    """Get current workout streak"""
    user_id = get_user_id()
    
    try:
        streak = workout_service.get_streak(user_id)
        
        return jsonify({
            "success": True,
            "streak": streak
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch streak: {str(e)}"}), 500
