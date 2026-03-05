from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
from config.settings import Config
from routes.auth_routes import auth_bp
from routes.workout_routes import workout_bp
from routes.progress_routes import progress_bp
from routes.nutrition_routes import nutrition_bp
from routes.profile_routes import profile_bp

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(workout_bp, url_prefix='/api')
app.register_blueprint(progress_bp, url_prefix='/api')
app.register_blueprint(nutrition_bp, url_prefix='/api')
app.register_blueprint(profile_bp, url_prefix='/api')

@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        response = app.make_default_options_response()
        response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
        return response

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=os.getenv('FLASK_DEBUG', True), port=port, host='0.0.0.0')
