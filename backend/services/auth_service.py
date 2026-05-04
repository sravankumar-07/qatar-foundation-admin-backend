from app import db
from models.admin import Admin

class AuthService:
    """Handles authentication business logic"""
    
    @staticmethod
    def register_admin(full_name, email, password):
        """
        Register a new admin account.
        Returns: (admin, error_message)
        """
        # Check if email already exists
        if Admin.query.filter_by(email=email).first():
            return None, "Email already registered"
        
        # Create new admin
        admin = Admin(full_name=full_name, email=email)
        admin.set_password(password)
        
        db.session.add(admin)
        db.session.commit()
        
        return admin, None
    
    @staticmethod
    def authenticate_admin(email, password):
        """
        Authenticate admin credentials.
        Returns: (admin, error_message)
        """
        admin = Admin.query.filter_by(email=email).first()
        
        if not admin or not admin.check_password(password):
            return None, "Invalid email or password"
        
        return admin, None
    
    @staticmethod
    def request_password_reset(email):
        """
        Generate password reset token for admin.
        Returns: (token, error_message)
        """
        admin = Admin.query.filter_by(email=email).first()
        
        # Always return success to prevent email enumeration
        if not admin:
            return None, None
        
        token = admin.generate_reset_token()
        db.session.commit()
        
        return token, None
    
    @staticmethod
    def reset_password(token, new_password):
        """
        Reset admin password using token.
        Returns: (success, error_message)
        """
        admin = Admin.query.filter_by(reset_token=token).first()
        
        if not admin or not admin.verify_reset_token(token):
            return False, "Invalid or expired reset token"
        
        admin.set_password(new_password)
        admin.invalidate_reset_token()
        db.session.commit()
        
        return True, None
