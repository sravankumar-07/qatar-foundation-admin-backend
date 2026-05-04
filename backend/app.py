import os
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Configure CORS
    frontend_url = os.environ.get('FRONTEND_URL', '*')
    CORS(app, 
         origins=[frontend_url] if frontend_url != '*' else '*',
         supports_credentials=True,
         allow_headers=['Content-Type'],
         methods=['GET', 'POST', 'PUT', 'DELETE'])
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.opportunities import opportunities_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(opportunities_bp, url_prefix='/api/opportunities')
    
    # Register error handlers
    register_error_handlers(app)
    
    # Add security headers
    @app.after_request
    def set_security_headers(response):
        for header, value in app.config['SECURITY_HEADERS'].items():
            response.headers[header] = value
        return response
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        try:
            # Check database connection
            db.session.execute(db.text('SELECT 1'))
            return jsonify({'status': 'healthy'}), 200
        except Exception as e:
            return jsonify({'status': 'unhealthy', 'error': str(e)}), 500
    
    # User loader for Flask-Login
    from models.admin import Admin
    
    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))
    
    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({'error': 'Authentication required', 'status': 401}), 401
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

def register_error_handlers(app):
    """Register error handlers for consistent error responses"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': str(error), 'status': 400}), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'error': 'Authentication required', 'status': 401}), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({'error': str(error), 'status': 403}), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found', 'status': 404}), 404
    
    @app.errorhandler(409)
    def conflict(error):
        return jsonify({'error': str(error), 'status': 409}), 409
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        app.logger.error(f'Server Error: {error}')
        return jsonify({'error': 'Internal server error', 'status': 500}), 500

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000)
