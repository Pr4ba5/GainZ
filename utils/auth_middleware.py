from functools import wraps
from flask import request, jsonify
import firebase_admin
from firebase_admin import auth

def require_auth(f):
    """Decorator to verify Firebase token in Authorization header"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # "Bearer <token>"
            except IndexError:
                return jsonify({"error": "Invalid authorization header"}), 401
        
        if not token:
            return jsonify({"error": "Missing authorization token"}), 401
        
        try:
            # Verify the Firebase token
            decoded_token = auth.verify_id_token(token)
            user_id = decoded_token['uid']
            request.user_id = user_id
            request.user_email = decoded_token.get('email', '')
            return f(*args, **kwargs)
        except auth.InvalidIdTokenError:
            return jsonify({"error": "Invalid token"}), 401
        except auth.ExpiredIdTokenError:
            return jsonify({"error": "Token expired"}), 401
        except Exception as e:
            return jsonify({"error": f"Authentication failed: {str(e)}"}), 401
    
    return decorated_function

def get_user_id():
    """Get user ID from request context"""
    return getattr(request, 'user_id', None)

def get_user_email():
    """Get user email from request context"""
    return getattr(request, 'user_email', None)
