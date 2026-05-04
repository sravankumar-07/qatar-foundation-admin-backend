from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required
from services.auth_service import AuthService
from utils.validators import Validators

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new admin account"""
    try:
        data = request.get_json()
        
        # Extract fields
        full_name = data.get('full_name', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validate required fields
        if not full_name or not email or not password:
            return jsonify({'error': 'All fields are required', 'status': 400}), 400
        
        # Validate email format
        valid, error = Validators.validate_email(email)
        if not valid:
            return jsonify({'error': error, 'status': 400}), 400
        
        # Validate password strength
        valid, error = Validators.validate_password(password)
        if not valid:
            return jsonify({'error': error, 'status': 400}), 400
        
        # Register admin
        admin, error = AuthService.register_admin(full_name, email, password)
        
        if error:
            return jsonify({'error': error, 'status': 409}), 409
        
        return jsonify({
            'message': 'Registration successful',
            'admin': admin.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate admin and create session"""
    try:
        data = request.get_json()
        
        # Extract fields
        email = data.get('email', '').strip()
        password = data.get('password', '')
        remember_me = data.get('remember_me', False)
        
        # Validate required fields
        if not email or not password:
            return jsonify({'error': 'Email and password are required', 'status': 400}), 400
        
        # Authenticate admin
        admin, error = AuthService.authenticate_admin(email, password)
        
        if error:
            return jsonify({'error': error, 'status': 401}), 401
        
        # Create session
        login_user(admin, remember=remember_me)
        
        return jsonify({
            'message': 'Login successful',
            'admin': admin.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Terminate admin session"""
    try:
        logout_user()
        return jsonify({'message': 'Logout successful'}), 200
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@auth_bp.route('/password-reset/request', methods=['POST'])
def request_password_reset():
    """Request password reset token"""
    try:
        data = request.get_json()
        
        # Extract email
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'error': 'Email is required', 'status': 400}), 400
        
        # Request password reset
        token, error = AuthService.request_password_reset(email)
        
        # Always return success message (prevent email enumeration)
        response = {
            'message': 'If the email exists, a reset token has been generated'
        }
        
        # In development, include token in response
        # In production, this should be sent via email
        if token:
            response['token'] = token
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500

@auth_bp.route('/password-reset/confirm', methods=['POST'])
def confirm_password_reset():
    """Reset password using token"""
    try:
        data = request.get_json()
        
        # Extract fields
        token = data.get('token', '').strip()
        new_password = data.get('new_password', '')
        
        # Validate required fields
        if not token or not new_password:
            return jsonify({'error': 'Token and new password are required', 'status': 400}), 400
        
        # Validate new password strength
        valid, error = Validators.validate_password(new_password)
        if not valid:
            return jsonify({'error': error, 'status': 400}), 400
        
        # Reset password
        success, error = AuthService.reset_password(token, new_password)
        
        if not success:
            return jsonify({'error': error, 'status': 400}), 400
        
        return jsonify({'message': 'Password reset successful'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 500}), 500
