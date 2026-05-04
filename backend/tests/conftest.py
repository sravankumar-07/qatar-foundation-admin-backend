"""
Pytest configuration and fixtures
"""
import pytest
from app import create_app, db
from models.admin import Admin
from models.opportunity import Opportunity

@pytest.fixture
def app():
    """Create and configure a test app instance"""
    app = create_app('development')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()

@pytest.fixture
def runner(app):
    """Create a test CLI runner"""
    return app.test_cli_runner()

@pytest.fixture
def admin(app):
    """Create a test admin user"""
    with app.app_context():
        admin = Admin(
            full_name='Test Admin',
            email='test@example.com'
        )
        admin.set_password('password123')
        db.session.add(admin)
        db.session.commit()
        return admin
