"""
Integration tests for authentication endpoints
"""
import pytest
from models.admin import Admin

def test_register_success(client):
    """Test successful admin registration"""
    response = client.post('/api/auth/register', json={
        'full_name': 'John Doe',
        'email': 'john@example.com',
        'password': 'password123'
    })
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['message'] == 'Registration successful'
    assert data['admin']['email'] == 'john@example.com'
    assert data['admin']['full_name'] == 'John Doe'

def test_register_duplicate_email(client, admin):
    """Test registration with duplicate email"""
    response = client.post('/api/auth/register', json={
        'full_name': 'Another User',
        'email': 'test@example.com',  # Same as fixture admin
        'password': 'password123'
    })
    
    assert response.status_code == 409
    data = response.get_json()
    assert 'already registered' in data['error'].lower()

def test_register_invalid_email(client):
    """Test registration with invalid email format"""
    response = client.post('/api/auth/register', json={
        'full_name': 'John Doe',
        'email': 'invalid-email',
        'password': 'password123'
    })
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'email' in data['error'].lower()

def test_register_short_password(client):
    """Test registration with password too short"""
    response = client.post('/api/auth/register', json={
        'full_name': 'John Doe',
        'email': 'john@example.com',
        'password': 'short'
    })
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'password' in data['error'].lower()
    assert '8' in data['error']

def test_login_success(client, admin):
    """Test successful login"""
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['message'] == 'Login successful'
    assert data['admin']['email'] == 'test@example.com'

def test_login_invalid_credentials(client, admin):
    """Test login with invalid credentials"""
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'wrongpassword'
    })
    
    assert response.status_code == 401
    data = response.get_json()
    assert 'invalid' in data['error'].lower()

def test_login_nonexistent_user(client):
    """Test login with non-existent user"""
    response = client.post('/api/auth/login', json={
        'email': 'nonexistent@example.com',
        'password': 'password123'
    })
    
    assert response.status_code == 401
    data = response.get_json()
    assert 'invalid' in data['error'].lower()

def test_logout(client, admin):
    """Test logout"""
    # Login first
    client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    
    # Logout
    response = client.post('/api/auth/logout')
    assert response.status_code == 200
    data = response.get_json()
    assert 'logout' in data['message'].lower()

def test_password_reset_request(client, admin):
    """Test password reset request"""
    response = client.post('/api/auth/password-reset/request', json={
        'email': 'test@example.com'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'token' in data  # In development, token is returned

def test_password_reset_confirm(client, admin, app):
    """Test password reset confirmation"""
    # Request reset
    with app.app_context():
        admin_obj = Admin.query.filter_by(email='test@example.com').first()
        token = admin_obj.generate_reset_token()
        from app import db
        db.session.commit()
    
    # Confirm reset
    response = client.post('/api/auth/password-reset/confirm', json={
        'token': token,
        'new_password': 'newpassword123'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'success' in data['message'].lower()
    
    # Verify new password works
    login_response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'newpassword123'
    })
    assert login_response.status_code == 200
