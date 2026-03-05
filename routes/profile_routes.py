from flask import Blueprint, request, jsonify
from utils.auth_middleware import require_auth, get_user_id
from services.firebase_service import FirebaseService
from utils.validators import validate_profile_data, validate_body_stats

profile_bp = Blueprint('profile', __name__)
firebase_service = FirebaseService()

@profile_bp.route('/profile', methods=['GET'])
@require_auth
def get_profile():
    """Get user profile"""
    user_id = get_user_id()
    
    try:
        profile = firebase_service.get_user_profile(user_id)
        
        if not profile:
            return jsonify({"error": "Profile not found"}), 404
        
        return jsonify({
            "success": True,
            "profile": profile
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch profile: {str(e)}"}), 500

@profile_bp.route('/profile', methods=['POST'])
@require_auth
def update_profile():
    """Update user profile"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Validate profile data
    is_valid, message = validate_profile_data(data)
    if not is_valid:
        return jsonify({"error": message}), 400
    
    try:
        update_data = {}
        if 'name' in data:
            update_data['name'] = data['name']
        if 'goal' in data:
            update_data['goal'] = data['goal']
        
        firebase_service.update_user_profile(user_id, update_data)
        
        return jsonify({
            "success": True,
            "message": "Profile updated successfully",
            "profile": update_data
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to update profile: {str(e)}"}), 500

@profile_bp.route('/profile/body-stats', methods=['GET'])
@require_auth
def get_body_stats():
    """Get user body measurements"""
    user_id = get_user_id()
    
    try:
        body_stats = firebase_service.get_body_stats(user_id)
        
        if not body_stats:
            return jsonify({
                "success": True,
                "body_stats": {
                    "weight": 0,
                    "height": 0,
                    "chest": 0,
                    "waist": 0,
                    "arm": 0,
                    "bf": 0,
                    "hip": 0,
                    "thigh": 0
                }
            }), 200
        
        return jsonify({
            "success": True,
            "body_stats": body_stats
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch body stats: {str(e)}"}), 500

@profile_bp.route('/profile/body-stats', methods=['POST'])
@require_auth
def save_body_stats():
    """Save body measurements"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    # Validate body stats
    is_valid, message = validate_body_stats(data)
    if not is_valid:
        return jsonify({"error": message}), 400
    
    try:
        # Ensure all fields are present
        body_stats = {
            'weight': float(data.get('weight', 0)),
            'height': float(data.get('height', 0)),
            'chest': float(data.get('chest', 0)),
            'waist': float(data.get('waist', 0)),
            'arm': float(data.get('arm', 0)),
            'bf': float(data.get('bf', 0)),
            'hip': float(data.get('hip', 0)),
            'thigh': float(data.get('thigh', 0))
        }
        
        firebase_service.save_body_stats(user_id, body_stats)
        
        return jsonify({
            "success": True,
            "message": "Body stats saved successfully",
            "body_stats": body_stats
        }), 200
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid measurement values"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to save body stats: {str(e)}"}), 500

@profile_bp.route('/split', methods=['GET'])
@require_auth
def get_split():
    """Get user's weekly split plan"""
    user_id = get_user_id()
    
    try:
        split = firebase_service.get_split(user_id)
        
        return jsonify({
            "success": True,
            "split": split
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch split: {str(e)}"}), 500

@profile_bp.route('/split', methods=['POST'])
@require_auth
def save_split():
    """Save weekly split plan"""
    user_id = get_user_id()
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    try:
        split_data = data.get('days', [])
        
        if not split_data or len(split_data) != 7:
            return jsonify({"error": "Split must have 7 days"}), 400
        
        firebase_service.save_split(user_id, split_data)
        
        return jsonify({
            "success": True,
            "message": "Split saved successfully",
            "split": {
                "days": split_data
            }
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to save split: {str(e)}"}), 500

@profile_bp.route('/profile/stats', methods=['GET'])
@require_auth
def get_profile_stats():
    """Get comprehensive profile and stats"""
    user_id = get_user_id()
    
    try:
        profile = firebase_service.get_user_profile(user_id)
        body_stats = firebase_service.get_body_stats(user_id)
        user_stats = firebase_service.get_user_stats(user_id)
        
        return jsonify({
            "success": True,
            "profile": profile,
            "body_stats": body_stats,
            "user_stats": user_stats
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to fetch profile stats: {str(e)}"}), 500
