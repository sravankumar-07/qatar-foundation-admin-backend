import re
from datetime import datetime

class Validators:
    """Input validation utilities"""
    
    VALID_CATEGORIES = ['Technology', 'Business', 'Design', 'Marketing', 'Data Science', 'Other']
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        if not email or not Validators.EMAIL_REGEX.match(email):
            return False, "Invalid email format"
        return True, None
    
    @staticmethod
    def validate_password(password):
        """Validate password meets security requirements"""
        if not password or len(password) < 8:
            return False, "Password must be at least 8 characters"
        return True, None
    
    @staticmethod
    def validate_category(category):
        """Validate opportunity category"""
        if category not in Validators.VALID_CATEGORIES:
            return False, f"Category must be one of: {', '.join(Validators.VALID_CATEGORIES)}"
        return True, None
    
    @staticmethod
    def validate_max_applicants(max_applicants):
        """Validate max applicants is positive integer"""
        try:
            value = int(max_applicants)
            if value <= 0:
                return False, "Max applicants must be a positive integer"
            return True, None
        except (ValueError, TypeError):
            return False, "Max applicants must be a valid integer"
    
    @staticmethod
    def validate_date(date_string):
        """Validate date format (YYYY-MM-DD)"""
        try:
            datetime.fromisoformat(date_string)
            return True, None
        except (ValueError, TypeError):
            return False, "Invalid date format. Use YYYY-MM-DD"
    
    @staticmethod
    def validate_opportunity_data(data):
        """Validate complete opportunity data"""
        required_fields = ['name', 'duration', 'start_date', 'description', 
                          'skills', 'category', 'max_applicants']
        
        # Check required fields
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"Missing required field: {field}"
        
        # Validate category
        valid, error = Validators.validate_category(data['category'])
        if not valid:
            return False, error
        
        # Validate max applicants
        valid, error = Validators.validate_max_applicants(data['max_applicants'])
        if not valid:
            return False, error
        
        # Validate date
        valid, error = Validators.validate_date(data['start_date'])
        if not valid:
            return False, error
        
        # Validate string lengths
        if len(data['name']) > 200:
            return False, "Name must not exceed 200 characters"
        if len(data['duration']) > 100:
            return False, "Duration must not exceed 100 characters"
        if len(data['skills']) > 500:
            return False, "Skills must not exceed 500 characters"
        
        return True, None
