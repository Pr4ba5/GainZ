from flask import Blueprint, request, jsonify
from firebase_admin import auth
from services.firebase_service import FirebaseService
from utils.validators import validate_email, validate_password

auth_bp = Blueprint('auth', __name__)
firebase_service = FirebaseService()

@auth_bp.route('/verify-token', methods=['POST'])
def verify_token():
    """Verify Firebase ID token"""
    token = None
    
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]  # "Bearer <token>"
        except IndexError:
            return jsonify({"error": "Invalid authorization header"}), 401
    
    if not token:
        data = request.get_json() or {}
        token = data.get('token')
    
    if not token:
        return jsonify({"error": "No token provided"}), 400
    
    try:
        # Verify the Firebase token
        decoded_token = auth.verify_id_token(token)
        user_id = decoded_token['uid']
        email = decoded_token.get('email', '')
        
        # Create user profile if it doesn't exist
        if not firebase_service.user_exists(user_id):
            firebase_service.create_user_profile(user_id, email)
        
        return jsonify({
            "valid": True,
            "userId": user_id,
            "email": email
        }), 200
    except auth.InvalidIdTokenError:
        return jsonify({"error": "Invalid token"}), 401
    except auth.ExpiredIdTokenError:
        return jsonify({"error": "Token expired"}), 401
    except Exception as e:
        return jsonify({"error": f"Token verification failed: {str(e)}"}), 401

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user with Firebase Auth"""
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    email = data.get('email', '').strip()
    password = data.get('password', '')
    name = data.get('name', '').strip()
    
    # Validate inputs
    if not email or not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    if not password or not validate_password(password):
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    
    try:
        # Create user in Firebase Auth
        user = auth.create_user(email=email, password=password)
        
        # Create user profile in Firestore
        firebase_service.create_user_profile(user.uid, email, name)
        
        return jsonify({
            "success": True,
            "userId": user.uid,
            "email": user.email,
            "message": "User registered successfully"
        }), 201
    except auth.EmailAlreadyExistsError:
        return jsonify({"error": "Email already registered"}), 400
    except auth.InvalidEmailError:
        return jsonify({"error": "Invalid email format"}), 400
    except auth.WeakPasswordError:
        return jsonify({"error": "Password is too weak"}), 400
    except Exception as e:
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Endpoint to handle login (frontend handles actual Firebase Auth)"""
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    email = data.get('email', '').strip()
    
    # Validate email
    if not email or not validate_email(email):
        return jsonify({"error": "Invalid email format"}), 400
    
    try:
        # Get user by email
        user = auth.get_user_by_email(email)
        
        # Check if user profile exists, create if not
        if not firebase_service.user_exists(user.uid):
            firebase_service.create_user_profile(user.uid, email)
        
        return jsonify({
            "success": True,
            "userId": user.uid,
            "email": user.email,
            "message": "Login credentials verified"
        }), 200
    except auth.UserNotFoundError:
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": f"Login verification failed: {str(e)}"}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint (frontend handles token cleanup)"""
    return jsonify({
        "success": True,
        "message": "Logged out successfully"
    }), 200
