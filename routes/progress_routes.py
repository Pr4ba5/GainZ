from flask import Blueprint, request, jsonify
from utils.auth_middleware import require_auth, get_user_id
from services.firebase_service import FirebaseService
from services.workout_service import WorkoutService

progress_bp = Blueprint('progress', __name__)
firebase_service = FirebaseService()
workout_service = WorkoutService()

@progress_bp.route('/progress', methods=['GET'])
@require_auth
def get_progress():
    """Get comprehensive progress data including PRs and volume history"""
    user_id = get_user_id()
    
    try:
        prs = firebase_service.get_prs(user_id)
        stats = workout_service.get_workout_stats(user_id)
        
        return jsonify({
            "success": True,
            "prs": prs,
            "stats": stats
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch progress: {str(e)}"}), 500

@progress_bp.route('/progress/prs', methods=['GET'])
@require_auth
def get_prs():
    """Get all personal records"""
    user_id = get_user_id()
    
    try:
        prs = firebase_service.get_prs(user_id)
        
        pr_list = [
            {
                "exercise": exercise,
                "weight": weight
            }
            for exercise, weight in prs.items()
        ]
        
        return jsonify({
            "success": True,
            "count": len(pr_list),
            "prs": pr_list
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch PRs: {str(e)}"}), 500

@progress_bp.route('/progress/pr/<exercise_name>', methods=['GET'])
@require_auth
def get_pr(exercise_name):
    """Get PR for a specific exercise"""
    user_id = get_user_id()
    
    try:
        pr = firebase_service.get_pr_for_exercise(user_id, exercise_name)
        
        return jsonify({
            "success": True,
            "exercise": exercise_name,
            "pr": pr
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch PR: {str(e)}"}), 500

@progress_bp.route('/progress/volume-history', methods=['GET'])
@require_auth
def get_volume_history():
    """Get volume progression over time"""
    user_id = get_user_id()
    exercise_name = request.args.get('exercise', default=None)
    
    try:
        result, error = workout_service.get_progressive_overload(user_id, exercise_name)
        
        if error:
            return jsonify({"success": False, "message": error}), 400
        
        return jsonify({
            "success": True,
            "data": result
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch volume history: {str(e)}"}), 500

@progress_bp.route('/progress/plateau/<exercise_name>', methods=['GET'])
@require_auth
def check_plateau(exercise_name):
    """Check if user is on a plateau for an exercise"""
    user_id = get_user_id()
    
    try:
        result, error = workout_service.detect_plateau(user_id, exercise_name)
        
        if error:
            return jsonify({"success": False, "message": error}), 400
        
        return jsonify({
            "success": True,
            "plateau_data": result
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to check plateau: {str(e)}"}), 500

@progress_bp.route('/progress/progressive-overload', methods=['GET'])
@require_auth
def get_progressive_overload():
    """Get progressive overload data"""
    user_id = get_user_id()
    exercise_name = request.args.get('exercise', default=None)
    
    try:
        result, error = workout_service.get_progressive_overload(user_id, exercise_name)
        
        if error:
            return jsonify({"success": False, "message": error}), 400
        
        return jsonify({
            "success": True,
            "overload_data": result
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch progressive overload data: {str(e)}"}), 500

@progress_bp.route('/progress/stats', methods=['GET'])
@require_auth
def get_stats():
    """Get comprehensive statistics"""
    user_id = get_user_id()
    
    try:
        stats = workout_service.get_workout_stats(user_id)
        
        return jsonify({
            "success": True,
            "stats": stats
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch stats: {str(e)}"}), 500

@progress_bp.route('/progress/volume-by-type', methods=['GET'])
@require_auth
def get_volume_by_type():
    """Get volume breakdown by workout type"""
    user_id = get_user_id()
    
    try:
        workouts = firebase_service.get_user_workouts(user_id)
        
        volume_by_type = {}
        count_by_type = {}
        
        for workout in workouts:
            workout_type = workout.get('type', 'Custom')
            volume = workout.get('volume', 0)
            
            if workout_type not in volume_by_type:
                volume_by_type[workout_type] = 0
                count_by_type[workout_type] = 0
            
            volume_by_type[workout_type] += volume
            count_by_type[workout_type] += 1
        
        breakdown = [
            {
                "type": wtype,
                "volume": volume,
                "count": count_by_type[wtype]
            }
            for wtype, volume in volume_by_type.items()
        ]
        
        return jsonify({
            "success": True,
            "breakdown": breakdown
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch volume breakdown: {str(e)}"}), 500
