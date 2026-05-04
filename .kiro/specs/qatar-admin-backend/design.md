# Design Document: Qatar Foundation Admin Portal Backend System

## Overview

The Qatar Foundation Admin Portal Backend System is a REST API built with Python Flask that provides authentication and opportunity management services for an existing admin UI. The system enables administrators to register, authenticate, and manage volunteer opportunities through a JSON-based API.

### System Architecture

The backend follows a layered architecture pattern:

```
┌─────────────────────────────────────┐
│     Existing Admin UI (Client)     │
└──────────────┬──────────────────────┘
               │ HTTP/JSON
┌──────────────▼──────────────────────┐
│         Flask Application           │
│  ┌───────────────────────────────┐  │
│  │   Routes Layer (Blueprints)   │  │
│  └──────────────┬────────────────┘  │
│  ┌──────────────▼────────────────┐  │
│  │   Business Logic Layer        │  │
│  │  (Auth, Validation, Ownership)│  │
│  └──────────────┬────────────────┘  │
│  ┌──────────────▼────────────────┐  │
│  │   Data Access Layer (Models)  │  │
│  └──────────────┬────────────────┘  │
└─────────────────┼───────────────────┘
                  │ SQLAlchemy ORM
┌─────────────────▼───────────────────┐
│   Database (SQLite/PostgreSQL)     │
└─────────────────────────────────────┘
```

### Technology Stack

- **Framework**: Flask 3.x
- **ORM**: Flask-SQLAlchemy (SQLAlchemy 2.x)
- **Authentication**: Flask-Login for session management
- **Password Hashing**: Werkzeug security utilities (PBKDF2)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Validation**: Custom validators with Flask request parsing
- **Session Storage**: Flask server-side sessions with secure cookies

### Key Design Decisions

1. **Session-based Authentication**: Using Flask-Login instead of JWT because the existing UI expects traditional session cookies and the "Remember Me" feature aligns with session-based auth patterns ([source](https://reintech.io/blog/implementing-user-authentication-in-flask)).

2. **Werkzeug Password Hashing**: Using Werkzeug's `generate_password_hash` and `check_password_hash` with PBKDF2 algorithm, which provides strong security with good performance for this use case ([source](https://www.restack.io/flask-security-best-practices-answer)).

3. **Blueprint Organization**: Organizing routes into blueprints (auth, opportunities) for modularity and maintainability ([source](https://simi.studio/en/posts/flask-best-practices/)).

4. **Ownership Verification**: Implementing middleware-style decorators to verify opportunity ownership before modification operations.

## Architecture

### Application Structure

```
backend/
├── app.py                      # Application factory and configuration
├── config.py                   # Configuration classes (dev, prod)
├── models/
│   ├── __init__.py
│   ├── admin.py               # Admin model
│   └── opportunity.py         # Opportunity model
├── routes/
│   ├── __init__.py
│   ├── auth.py                # Authentication routes
│   └── opportunities.py       # Opportunity CRUD routes
├── services/
│   ├── __init__.py
│   ├── auth_service.py        # Authentication business logic
│   └── opportunity_service.py # Opportunity business logic
├── utils/
│   ├── __init__.py
│   ├── validators.py          # Input validation functions
│   └── decorators.py          # Custom decorators (auth, ownership)
└── requirements.txt           # Python dependencies
```

### Application Factory Pattern

The application uses the factory pattern for flexibility and testability:

```python
def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(opportunities_bp, url_prefix='/api/opportunities')
    
    return app
```

### Request/Response Flow

1. **Client Request** → Flask receives HTTP request with JSON body
2. **Route Matching** → Flask routes to appropriate blueprint handler
3. **Authentication Check** → Decorator verifies session validity
4. **Input Validation** → Validators check request data format and constraints
5. **Business Logic** → Service layer processes the request
6. **Database Operation** → SQLAlchemy ORM executes database queries
7. **Response Formation** → JSON response with appropriate HTTP status code
8. **Client Response** → Flask returns JSON to client

## Components and Interfaces

### Database Models

#### Admin Model

```python
class Admin(db.Model, UserMixin):
    """
    Represents an administrator user in the system.
    Inherits from UserMixin for Flask-Login integration.
    """
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to opportunities
    opportunities = db.relationship('Opportunity', backref='admin', 
                                   lazy='dynamic', cascade='all, delete-orphan')
    
    # Password reset token fields
    reset_token = db.Column(db.String(100), unique=True, nullable=True)
    reset_token_expiry = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        """Hash and store password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def generate_reset_token(self):
        """Generate a password reset token valid for 1 hour"""
        self.reset_token = secrets.token_urlsafe(32)
        self.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)
        return self.reset_token
    
    def verify_reset_token(self, token):
        """Check if reset token is valid and not expired"""
        return (self.reset_token == token and 
                self.reset_token_expiry and 
                datetime.utcnow() < self.reset_token_expiry)
    
    def invalidate_reset_token(self):
        """Clear reset token after use"""
        self.reset_token = None
        self.reset_token_expiry = None
    
    def to_dict(self):
        """Serialize admin data (excluding sensitive fields)"""
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }
```

#### Opportunity Model

```python
class Opportunity(db.Model):
    """
    Represents a volunteer opportunity created by an admin.
    """
    __tablename__ = 'opportunities'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    skills = db.Column(db.String(500), nullable=False)  # Comma-separated or JSON
    category = db.Column(db.String(50), nullable=False)
    future_opportunities = db.Column(db.Boolean, default=False)
    max_applicants = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign key to admin
    admin_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False, index=True)
    
    def to_dict(self):
        """Serialize opportunity data"""
        return {
            'id': self.id,
            'name': self.name,
            'duration': self.duration,
            'start_date': self.start_date.isoformat(),
            'description': self.description,
            'skills': self.skills,
            'category': self.category,
            'future_opportunities': self.future_opportunities,
            'max_applicants': self.max_applicants,
            'admin_id': self.admin_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @staticmethod
    def from_dict(data):
        """Create opportunity instance from dictionary"""
        return Opportunity(
            name=data.get('name'),
            duration=data.get('duration'),
            start_date=datetime.fromisoformat(data.get('start_date')),
            description=data.get('description'),
            skills=data.get('skills'),
            category=data.get('category'),
            future_opportunities=data.get('future_opportunities', False),
            max_applicants=data.get('max_applicants')
        )
```

### API Endpoints

#### Authentication Endpoints

**POST /api/auth/register**
- **Purpose**: Register a new admin account
- **Authentication**: None required
- **Request Body**:
  ```json
  {
    "full_name": "string (required, 1-100 chars)",
    "email": "string (required, valid email format)",
    "password": "string (required, min 8 chars)"
  }
  ```
- **Success Response** (201 Created):
  ```json
  {
    "message": "Registration successful",
    "admin": {
      "id": 1,
      "full_name": "John Doe",
      "email": "john@example.com",
      "created_at": "2024-01-15T10:30:00"
    }
  }
  ```
- **Error Responses**:
  - 400 Bad Request: Invalid input data or validation failure
  - 409 Conflict: Email already registered

**POST /api/auth/login**
- **Purpose**: Authenticate admin and create session
- **Authentication**: None required
- **Request Body**:
  ```json
  {
    "email": "string (required)",
    "password": "string (required)",
    "remember_me": "boolean (optional, default: false)"
  }
  ```
- **Success Response** (200 OK):
  ```json
  {
    "message": "Login successful",
    "admin": {
      "id": 1,
      "full_name": "John Doe",
      "email": "john@example.com"
    }
  }
  ```
- **Error Responses**:
  - 401 Unauthorized: Invalid credentials (generic message)

**POST /api/auth/logout**
- **Purpose**: Terminate admin session
- **Authentication**: Required (valid session)
- **Request Body**: None
- **Success Response** (200 OK):
  ```json
  {
    "message": "Logout successful"
  }
  ```

**POST /api/auth/password-reset/request**
- **Purpose**: Request password reset token
- **Authentication**: None required
- **Request Body**:
  ```json
  {
    "email": "string (required)"
  }
  ```
- **Success Response** (200 OK):
  ```json
  {
    "message": "If the email exists, a reset token has been generated",
    "token": "reset_token_string"
  }
  ```
  *Note: In production, token should be sent via email, not returned in response*

**POST /api/auth/password-reset/confirm**
- **Purpose**: Reset password using token
- **Authentication**: None required
- **Request Body**:
  ```json
  {
    "token": "string (required)",
    "new_password": "string (required, min 8 chars)"
  }
  ```
- **Success Response** (200 OK):
  ```json
  {
    "message": "Password reset successful"
  }
  ```
- **Error Responses**:
  - 400 Bad Request: Invalid or expired token

#### Opportunity Endpoints

**POST /api/opportunities**
- **Purpose**: Create a new opportunity
- **Authentication**: Required (valid session)
- **Request Body**:
  ```json
  {
    "name": "string (required, max 200 chars)",
    "duration": "string (required, max 100 chars)",
    "start_date": "string (required, ISO date format YYYY-MM-DD)",
    "description": "string (required)",
    "skills": "string (required, max 500 chars)",
    "category": "string (required, one of: Technology, Business, Design, Marketing, Data Science, Other)",
    "future_opportunities": "boolean (optional, default: false)",
    "max_applicants": "integer (required, positive)"
  }
  ```
- **Success Response** (201 Created):
  ```json
  {
    "message": "Opportunity created successfully",
    "opportunity": {
      "id": 1,
      "name": "Web Developer Volunteer",
      "duration": "3 months",
      "start_date": "2024-02-01",
      "description": "Help build educational websites",
      "skills": "HTML, CSS, JavaScript",
      "category": "Technology",
      "future_opportunities": true,
      "max_applicants": 5,
      "admin_id": 1,
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    }
  }
  ```
- **Error Responses**:
  - 400 Bad Request: Invalid input data or validation failure
  - 401 Unauthorized: No valid session

**GET /api/opportunities**
- **Purpose**: Retrieve all opportunities for authenticated admin
- **Authentication**: Required (valid session)
- **Request Body**: None
- **Success Response** (200 OK):
  ```json
  {
    "opportunities": [
      {
        "id": 1,
        "name": "Web Developer Volunteer",
        "duration": "3 months",
        "start_date": "2024-02-01",
        "description": "Help build educational websites",
        "skills": "HTML, CSS, JavaScript",
        "category": "Technology",
        "future_opportunities": true,
        "max_applicants": 5,
        "admin_id": 1,
        "created_at": "2024-01-15T10:30:00",
        "updated_at": "2024-01-15T10:30:00"
      }
    ]
  }
  ```
- **Error Responses**:
  - 401 Unauthorized: No valid session

**GET /api/opportunities/:id**
- **Purpose**: Retrieve specific opportunity details
- **Authentication**: Required (valid session)
- **Request Body**: None
- **Success Response** (200 OK):
  ```json
  {
    "opportunity": {
      "id": 1,
      "name": "Web Developer Volunteer",
      "duration": "3 months",
      "start_date": "2024-02-01",
      "description": "Help build educational websites",
      "skills": "HTML, CSS, JavaScript",
      "category": "Technology",
      "future_opportunities": true,
      "max_applicants": 5,
      "admin_id": 1,
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    }
  }
  ```
- **Error Responses**:
  - 401 Unauthorized: No valid session
  - 403 Forbidden: Opportunity belongs to different admin
  - 404 Not Found: Opportunity does not exist

**PUT /api/opportunities/:id**
- **Purpose**: Update existing opportunity
- **Authentication**: Required (valid session)
- **Request Body**: Same as POST /api/opportunities (all fields optional for partial update)
- **Success Response** (200 OK):
  ```json
  {
    "message": "Opportunity updated successfully",
    "opportunity": {
      "id": 1,
      "name": "Senior Web Developer Volunteer",
      "duration": "6 months",
      "start_date": "2024-03-01",
      "description": "Updated description",
      "skills": "HTML, CSS, JavaScript, React",
      "category": "Technology",
      "future_opportunities": true,
      "max_applicants": 10,
      "admin_id": 1,
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-20T14:45:00"
    }
  }
  ```
- **Error Responses**:
  - 400 Bad Request: Invalid input data or validation failure
  - 401 Unauthorized: No valid session
  - 403 Forbidden: Opportunity belongs to different admin
  - 404 Not Found: Opportunity does not exist

**DELETE /api/opportunities/:id**
- **Purpose**: Delete an opportunity
- **Authentication**: Required (valid session)
- **Request Body**: None
- **Success Response** (200 OK):
  ```json
  {
    "message": "Opportunity deleted successfully"
  }
  ```
- **Error Responses**:
  - 401 Unauthorized: No valid session
  - 403 Forbidden: Opportunity belongs to different admin
  - 404 Not Found: Opportunity does not exist

### Service Layer

#### Authentication Service

```python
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
```

#### Opportunity Service

```python
class OpportunityService:
    """Handles opportunity business logic"""
    
    @staticmethod
    def create_opportunity(admin_id, data):
        """
        Create a new opportunity for an admin.
        Returns: (opportunity, error_message)
        """
        opportunity = Opportunity.from_dict(data)
        opportunity.admin_id = admin_id
        
        db.session.add(opportunity)
        db.session.commit()
        
        return opportunity, None
    
    @staticmethod
    def get_admin_opportunities(admin_id):
        """
        Retrieve all opportunities for an admin.
        Returns: list of opportunities
        """
        return Opportunity.query.filter_by(admin_id=admin_id).all()
    
    @staticmethod
    def get_opportunity(opportunity_id, admin_id):
        """
        Retrieve a specific opportunity with ownership verification.
        Returns: (opportunity, error_message)
        """
        opportunity = Opportunity.query.get(opportunity_id)
        
        if not opportunity:
            return None, "Opportunity not found"
        
        if opportunity.admin_id != admin_id:
            return None, "Unauthorized access to opportunity"
        
        return opportunity, None
    
    @staticmethod
    def update_opportunity(opportunity_id, admin_id, data):
        """
        Update an opportunity with ownership verification.
        Returns: (opportunity, error_message)
        """
        opportunity, error = OpportunityService.get_opportunity(opportunity_id, admin_id)
        
        if error:
            return None, error
        
        # Update fields
        for key, value in data.items():
            if hasattr(opportunity, key):
                if key == 'start_date':
                    value = datetime.fromisoformat(value)
                setattr(opportunity, key, value)
        
        db.session.commit()
        
        return opportunity, None
    
    @staticmethod
    def delete_opportunity(opportunity_id, admin_id):
        """
        Delete an opportunity with ownership verification.
        Returns: (success, error_message)
        """
        opportunity, error = OpportunityService.get_opportunity(opportunity_id, admin_id)
        
        if error:
            return False, error
        
        db.session.delete(opportunity)
        db.session.commit()
        
        return True, None
```

### Validation Layer

```python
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
```

## Data Models

### Database Schema

```sql
-- Admins table
CREATE TABLE admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    reset_token VARCHAR(100) UNIQUE,
    reset_token_expiry DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_admin_email (email)
);

-- Opportunities table
CREATE TABLE opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    duration VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    description TEXT NOT NULL,
    skills VARCHAR(500) NOT NULL,
    category VARCHAR(50) NOT NULL,
    future_opportunities BOOLEAN DEFAULT 0,
    max_applicants INTEGER NOT NULL,
    admin_id INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES admins(id) ON DELETE CASCADE,
    INDEX idx_opportunity_admin (admin_id)
);
```

### Entity Relationships

```mermaid
erDiagram
    ADMIN ||--o{ OPPORTUNITY : creates
    ADMIN {
        int id PK
        string full_name
        string email UK
        string password_hash
        string reset_token UK
        datetime reset_token_expiry
        datetime created_at
    }
    OPPORTUNITY {
        int id PK
        string name
        string duration
        date start_date
        text description
        string skills
        string category
        boolean future_opportunities
        int max_applicants
        int admin_id FK
        datetime created_at
        datetime updated_at
    }
```

### Data Constraints

1. **Admin Table**:
   - Email must be unique across all admins
   - Password hash must never be null
   - Email must follow valid email format
   - Reset token must be unique when present

2. **Opportunity Table**:
   - Admin ID must reference valid admin (foreign key constraint)
   - Category must be one of the predefined values
   - Max applicants must be positive integer
   - Start date must be valid date format
   - All text fields have maximum length constraints

3. **Cascade Behavior**:
   - When an admin is deleted, all their opportunities are deleted (CASCADE)

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Before defining the correctness properties, I need to analyze the acceptance criteria to determine which are suitable for property-based testing.


### Property Reflection

After analyzing all acceptance criteria, I've identified the following redundancies:

**Redundant Properties to Consolidate:**
1. Properties 1.5 and 12.1 both test password hashing - combine into single property
2. Properties 2.2 and 12.2 both test generic error messages - combine into single property
3. Properties 3.1 and 12.5 both test token expiration - combine into single property
4. Properties 1.2 and 11.4 both test unique email constraint - combine into single property
5. Properties 6.1, 7.1, 8.1, and 12.4 all test ownership verification - combine into comprehensive property
6. Properties 6.2, 7.2, 8.2 all test unauthorized access - combine into comprehensive property
7. Properties 5.3, 6.4, 4.6 all test response completeness - combine into single property
8. Properties 10.1 and 10.5 both test JSON response format - combine into single property

**Properties to Keep Separate:**
- Authentication flow properties (login, session, logout) test different aspects
- CRUD operation properties test different operations and should remain separate
- Validation properties test different validation rules and should remain separate

### Property 1: Password Hashing Security

*For any* password provided during registration or password reset, the system SHALL store only a cryptographically hashed version and never store the plain text password.

**Validates: Requirements 1.5, 12.1**

### Property 2: Registration with Valid Data Creates Admin

*For any* valid combination of full name, email, and password, the registration endpoint SHALL create a new Admin record with a unique identifier and return the admin details.

**Validates: Requirements 1.1, 1.6**

### Property 3: Duplicate Email Rejection

*For any* email address that already exists in the system, attempting to register with that email SHALL fail with a conflict error.

**Validates: Requirements 1.2, 11.4**

### Property 4: Email Format Validation

*For any* string that does not match valid email format (missing @, invalid domain, etc.), the registration endpoint SHALL reject it with a validation error.

**Validates: Requirements 1.3**

### Property 5: Password Strength Validation

*For any* password shorter than 8 characters, the registration and password reset endpoints SHALL reject it with a validation error.

**Validates: Requirements 1.4**

### Property 6: Authentication with Valid Credentials Creates Session

*For any* registered admin, providing correct email and password credentials SHALL create a valid session that can be used for subsequent authenticated requests.

**Validates: Requirements 2.1, 2.5, 2.6**

### Property 7: Generic Authentication Error Messages

*For any* invalid login attempt (wrong email, wrong password, or non-existent user), the system SHALL return a generic error message that does not reveal which credential was incorrect.

**Validates: Requirements 2.2, 12.2**

### Property 8: Password Verification Round-Trip

*For any* password, hashing it and then verifying the original password against the hash SHALL succeed, while verifying any different password SHALL fail.

**Validates: Requirements 2.4**

### Property 9: Password Reset Token Generation and Expiration

*For any* registered admin email, requesting a password reset SHALL generate a unique token with a 1-hour expiration time, and attempting to use the token after expiration SHALL fail.

**Validates: Requirements 3.1, 3.5, 12.5**

### Property 10: Password Reset Token Association

*For any* generated reset token, it SHALL be associated with the correct admin account and successfully reset only that admin's password.

**Validates: Requirements 3.3, 3.4**

### Property 11: Password Reset Token Single-Use

*For any* reset token, after successfully using it to reset a password, attempting to reuse the same token SHALL fail with an invalid token error.

**Validates: Requirements 3.6**

### Property 12: Non-Existent Email Reset Request

*For any* email address that does not exist in the system, requesting a password reset SHALL return a generic success message without revealing whether the email exists.

**Validates: Requirements 3.2**

### Property 13: Opportunity Creation with Valid Data

*For any* authenticated admin and valid opportunity data (all required fields with correct formats), creating an opportunity SHALL store it with the admin's identifier and return the complete opportunity details including a unique ID.

**Validates: Requirements 4.1, 4.6**

### Property 14: Opportunity Required Fields Validation

*For any* opportunity creation or update request missing one or more required fields (name, duration, start_date, description, skills, category, max_applicants), the system SHALL reject it with a validation error.

**Validates: Requirements 4.2**

### Property 15: Opportunity Category Validation

*For any* category value that is not one of the predefined valid categories (Technology, Business, Design, Marketing, Data Science, Other), the system SHALL reject the opportunity creation or update with a validation error.

**Validates: Requirements 4.3**

### Property 16: Max Applicants Validation

*For any* max_applicants value that is not a positive integer (negative, zero, non-integer, or non-numeric), the system SHALL reject the opportunity creation or update with a validation error.

**Validates: Requirements 4.4**

### Property 17: Start Date Format Validation

*For any* start_date value that is not in valid ISO date format (YYYY-MM-DD), the system SHALL reject the opportunity creation or update with a validation error.

**Validates: Requirements 4.5**

### Property 18: Admin Data Isolation

*For any* authenticated admin, retrieving opportunities SHALL return only the opportunities created by that admin and SHALL NOT include opportunities created by other admins.

**Validates: Requirements 5.1**

### Property 19: Opportunity Response Completeness

*For any* opportunity retrieval (single or list), the response SHALL include all required fields: id, name, duration, start_date, description, skills, category, future_opportunities, max_applicants, admin_id, created_at, and updated_at.

**Validates: Requirements 5.2, 5.3, 6.4, 4.6**

### Property 20: Opportunity Data Persistence

*For any* created opportunity, the data SHALL persist across session terminations and be retrievable in subsequent sessions by the owning admin.

**Validates: Requirements 5.5**

### Property 21: Opportunity Ownership Verification

*For any* opportunity modification operation (retrieve, update, delete), the system SHALL verify that the opportunity belongs to the authenticated admin before allowing the operation.

**Validates: Requirements 6.1, 7.1, 8.1, 12.4**

### Property 22: Unauthorized Opportunity Access Prevention

*For any* opportunity owned by admin A, when admin B attempts to retrieve, update, or delete it, the system SHALL return an authorization error (403 Forbidden).

**Validates: Requirements 6.2, 7.2, 8.2**

### Property 23: Non-Existent Opportunity Error Handling

*For any* non-existent opportunity identifier, retrieval, update, or delete operations SHALL return a not found error (404).

**Validates: Requirements 6.3, 8.4**

### Property 24: Opportunity Update Validation Consistency

*For any* opportunity update with invalid data, the system SHALL apply the same validation rules as opportunity creation and reject invalid updates.

**Validates: Requirements 7.3**

### Property 25: Partial Opportunity Updates

*For any* opportunity update specifying only a subset of fields, the system SHALL update only the specified fields and leave all other fields unchanged.

**Validates: Requirements 7.4**

### Property 26: Opportunity Update Persistence

*For any* opportunity update, the changes SHALL persist to the database and be reflected when the opportunity is subsequently retrieved.

**Validates: Requirements 7.5, 7.6**

### Property 27: Opportunity Deletion Completeness

*For any* opportunity, after successful deletion by the owning admin, the opportunity SHALL no longer exist in the database and subsequent retrieval attempts SHALL fail with a not found error.

**Validates: Requirements 8.3**

### Property 28: Authentication Requirement Enforcement

*For any* protected API endpoint (opportunities CRUD, logout), requests without a valid session SHALL be rejected with an authentication error (401 Unauthorized).

**Validates: Requirements 9.1, 9.2**

### Property 29: Session-Admin Association

*For any* active session, it SHALL be associated with exactly one admin identifier, and all operations performed using that session SHALL be attributed to that admin.

**Validates: Requirements 9.3, 9.4**

### Property 30: Logout Session Termination

*For any* active session, calling the logout endpoint SHALL terminate the session, and subsequent requests using that session SHALL fail with an authentication error.

**Validates: Requirements 9.5**

### Property 31: JSON Response Format

*For any* API endpoint response, the Content-Type header SHALL be "application/json" and the response body SHALL be valid JSON.

**Validates: Requirements 10.1, 10.5**

### Property 32: Success Status Codes

*For any* successful API operation, the response SHALL have an HTTP status code of 200 (OK) for retrievals/updates/deletes or 201 (Created) for resource creation.

**Validates: Requirements 10.2**

### Property 33: Client Error Status Codes

*For any* API operation that fails due to client error (invalid input, authentication failure, authorization failure, resource not found), the response SHALL have an appropriate HTTP 4xx status code (400, 401, 403, or 404) with an error message.

**Validates: Requirements 10.3**

### Property 34: Foreign Key Referential Integrity

*For any* attempt to create an opportunity with an admin_id that does not reference a valid admin, the database SHALL reject the operation with a foreign key constraint error.

**Validates: Requirements 11.3**

### Property 35: Auto-Incrementing Identifiers

*For any* sequence of admin or opportunity creations, each record SHALL receive a unique, auto-incrementing integer identifier.

**Validates: Requirements 11.5**

### Property 36: SQL Injection Prevention

*For any* input containing SQL injection patterns (quotes, semicolons, SQL keywords), the system SHALL safely handle the input without executing unintended SQL commands.

**Validates: Requirements 12.3**

## Error Handling

### Error Response Format

All error responses follow a consistent JSON structure:

```json
{
  "error": "Error message describing what went wrong",
  "status": 400
}
```

### Error Categories

#### 1. Validation Errors (400 Bad Request)

Returned when client input fails validation:
- Missing required fields
- Invalid data formats (email, date, etc.)
- Values outside acceptable ranges
- Invalid enum values (category)

**Example**:
```json
{
  "error": "Invalid email format",
  "status": 400
}
```

#### 2. Authentication Errors (401 Unauthorized)

Returned when authentication is required but not provided or invalid:
- No session cookie present
- Expired session
- Invalid credentials during login

**Example**:
```json
{
  "error": "Authentication required",
  "status": 401
}
```

**Security Note**: Login failures use generic messages:
```json
{
  "error": "Invalid email or password",
  "status": 401
}
```

#### 3. Authorization Errors (403 Forbidden)

Returned when authenticated user lacks permission:
- Attempting to access another admin's opportunity
- Attempting to modify another admin's opportunity
- Attempting to delete another admin's opportunity

**Example**:
```json
{
  "error": "Unauthorized access to opportunity",
  "status": 403
}
```

#### 4. Not Found Errors (404 Not Found)

Returned when requested resource does not exist:
- Non-existent opportunity ID
- Invalid route

**Example**:
```json
{
  "error": "Opportunity not found",
  "status": 404
}
```

#### 5. Conflict Errors (409 Conflict)

Returned when operation conflicts with existing data:
- Duplicate email during registration

**Example**:
```json
{
  "error": "Email already registered",
  "status": 409
}
```

#### 6. Server Errors (500 Internal Server Error)

Returned when unexpected server-side errors occur:
- Database connection failures
- Unhandled exceptions

**Example**:
```json
{
  "error": "Internal server error",
  "status": 500
}
```

### Error Handling Strategy

1. **Input Validation**: Validate all inputs before processing using the Validators utility class
2. **Database Errors**: Catch SQLAlchemy exceptions and return appropriate error responses
3. **Authentication Errors**: Use Flask-Login's `@login_required` decorator and custom error handlers
4. **Ownership Verification**: Implement custom decorator to verify ownership before operations
5. **Logging**: Log all errors with appropriate severity levels for debugging
6. **Generic Messages**: Use generic error messages for security-sensitive operations (login, password reset)

### Error Handler Implementation

```python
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
```

## Testing Strategy

### Testing Approach

The Qatar Foundation Admin Portal Backend will use a **dual testing approach** combining property-based testing and example-based unit testing:

1. **Property-Based Tests**: Verify universal properties across many generated inputs (minimum 100 iterations per property)
2. **Unit Tests**: Verify specific examples, edge cases, and integration points
3. **Integration Tests**: Verify end-to-end API workflows with real database

### Property-Based Testing

**Library**: [Hypothesis](https://hypothesis.readthedocs.io/) for Python

**Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with reference to design property
- Tag format: `# Feature: qatar-admin-backend, Property {number}: {property_text}`

**Test Organization**:
```
tests/
├── property_tests/
│   ├── test_auth_properties.py          # Properties 1-12
│   ├── test_opportunity_properties.py   # Properties 13-27
│   ├── test_session_properties.py       # Properties 28-30
│   ├── test_api_properties.py           # Properties 31-33
│   └── test_database_properties.py      # Properties 34-36
├── unit_tests/
│   ├── test_auth_service.py
│   ├── test_opportunity_service.py
│   ├── test_validators.py
│   └── test_models.py
└── integration_tests/
    ├── test_auth_flow.py
    └── test_opportunity_flow.py
```

**Example Property Test**:
```python
from hypothesis import given, strategies as st
import hypothesis.strategies as st

# Feature: qatar-admin-backend, Property 2: Registration with Valid Data Creates Admin
@given(
    full_name=st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs',))),
    email=st.emails(),
    password=st.text(min_size=8, max_size=100)
)
@settings(max_examples=100)
def test_registration_creates_admin(full_name, email, password):
    """For any valid combination of full name, email, and password,
    registration should create a new Admin record."""
    
    response = client.post('/api/auth/register', json={
        'full_name': full_name,
        'email': email,
        'password': password
    })
    
    assert response.status_code in [201, 409]  # Created or conflict if email exists
    
    if response.status_code == 201:
        data = response.get_json()
        assert 'admin' in data
        assert 'id' in data['admin']
        assert data['admin']['email'] == email
        assert data['admin']['full_name'] == full_name
        
        # Verify admin exists in database
        admin = Admin.query.filter_by(email=email).first()
        assert admin is not None
        assert admin.password_hash != password  # Password should be hashed
```

### Unit Testing

**Library**: pytest

**Focus Areas**:
1. **Service Layer Logic**: Test business logic in isolation with mocked database
2. **Validation Functions**: Test each validator with specific valid and invalid examples
3. **Model Methods**: Test password hashing, token generation, serialization
4. **Edge Cases**: Empty lists, boundary values, special characters

**Example Unit Test**:
```python
def test_validate_category_valid():
    """Test category validation with valid categories"""
    for category in ['Technology', 'Business', 'Design', 'Marketing', 'Data Science', 'Other']:
        valid, error = Validators.validate_category(category)
        assert valid is True
        assert error is None

def test_validate_category_invalid():
    """Test category validation with invalid categories"""
    invalid_categories = ['tech', 'TECHNOLOGY', 'Science', '', None]
    for category in invalid_categories:
        valid, error = Validators.validate_category(category)
        assert valid is False
        assert error is not None
```

### Integration Testing

**Focus Areas**:
1. **Complete Authentication Flow**: Register → Login → Access Protected Endpoint → Logout
2. **Complete Opportunity Flow**: Create → Retrieve → Update → Delete
3. **Cross-Admin Isolation**: Verify admin A cannot access admin B's data
4. **Session Persistence**: Verify session works across multiple requests
5. **Database Transactions**: Verify rollback on errors

**Example Integration Test**:
```python
def test_complete_opportunity_lifecycle():
    """Test complete opportunity CRUD lifecycle"""
    # Register and login
    register_response = client.post('/api/auth/register', json={
        'full_name': 'Test Admin',
        'email': 'test@example.com',
        'password': 'password123'
    })
    assert register_response.status_code == 201
    
    login_response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    assert login_response.status_code == 200
    
    # Create opportunity
    create_response = client.post('/api/opportunities', json={
        'name': 'Test Opportunity',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Test description',
        'skills': 'Python, Flask',
        'category': 'Technology',
        'future_opportunities': True,
        'max_applicants': 10
    })
    assert create_response.status_code == 201
    opportunity_id = create_response.get_json()['opportunity']['id']
    
    # Retrieve opportunity
    get_response = client.get(f'/api/opportunities/{opportunity_id}')
    assert get_response.status_code == 200
    
    # Update opportunity
    update_response = client.put(f'/api/opportunities/{opportunity_id}', json={
        'name': 'Updated Opportunity'
    })
    assert update_response.status_code == 200
    assert update_response.get_json()['opportunity']['name'] == 'Updated Opportunity'
    
    # Delete opportunity
    delete_response = client.delete(f'/api/opportunities/{opportunity_id}')
    assert delete_response.status_code == 200
    
    # Verify deletion
    get_after_delete = client.get(f'/api/opportunities/{opportunity_id}')
    assert get_after_delete.status_code == 404
```

### Test Coverage Goals

- **Overall Coverage**: Minimum 90%
- **Critical Paths**: 100% (authentication, authorization, data isolation)
- **Property Tests**: All 36 correctness properties implemented
- **Unit Tests**: All validators, service methods, and model methods
- **Integration Tests**: All major user workflows

### Continuous Integration

- Run all tests on every commit
- Property tests run with 100 iterations in CI
- Integration tests use in-memory SQLite database
- Code coverage reports generated and tracked
- Failed tests block merges to main branch

## Security Considerations

### Authentication Security

1. **Password Hashing**: Using Werkzeug's PBKDF2 with salt
   - Algorithm: PBKDF2-SHA256
   - Iterations: 260,000 (Werkzeug default)
   - Salt: Automatically generated per password

2. **Session Security**:
   - HttpOnly cookies to prevent XSS attacks
   - Secure flag for HTTPS-only transmission
   - SameSite=Lax to prevent CSRF
   - Session timeout: 30 minutes (default), extended with Remember Me

3. **Password Reset Security**:
   - Tokens generated using `secrets.token_urlsafe(32)` (256 bits of entropy)
   - 1-hour expiration window
   - Single-use tokens (invalidated after use)
   - Generic responses to prevent email enumeration

### Authorization Security

1. **Ownership Verification**: Every opportunity operation verifies ownership
2. **Data Isolation**: Admins can only access their own opportunities
3. **Session Validation**: All protected endpoints require valid session

### Input Validation Security

1. **SQL Injection Prevention**:
   - Using SQLAlchemy ORM (parameterized queries)
   - No raw SQL queries
   - Input validation before database operations

2. **XSS Prevention**:
   - JSON API (no HTML rendering)
   - Frontend responsible for output encoding
   - No user input reflected in responses without validation

3. **Input Sanitization**:
   - Email format validation
   - String length limits enforced
   - Enum validation for categories
   - Type validation for numeric fields

### CORS Configuration

For production deployment with separate frontend:

```python
from flask_cors import CORS

CORS(app, 
     origins=['https://admin.qatarfoundation.edu.qa'],
     supports_credentials=True,
     allow_headers=['Content-Type'],
     methods=['GET', 'POST', 'PUT', 'DELETE'])
```

### Environment Configuration

Sensitive configuration stored in environment variables:

```python
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///dev.db'
    SESSION_COOKIE_SECURE = True  # HTTPS only
    SESSION_COOKIE_HTTPONLY = True  # No JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
```

### Security Headers

```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

## Deployment Considerations

### Database Migration

For production PostgreSQL deployment:

1. **Migration Tool**: Flask-Migrate (Alembic)
2. **Initial Migration**: Create tables and indexes
3. **Version Control**: Track schema changes in migrations/
4. **Rollback Strategy**: Test rollback procedures

### Environment-Specific Configuration

```python
class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///dev.db'
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_ECHO = False
    SESSION_COOKIE_SECURE = True
```

### Performance Considerations

1. **Database Indexing**:
   - Index on `admins.email` for login queries
   - Index on `opportunities.admin_id` for ownership queries

2. **Query Optimization**:
   - Use `lazy='dynamic'` for opportunity relationship
   - Avoid N+1 queries with proper eager loading

3. **Connection Pooling**: Configure SQLAlchemy pool size for production load

### Monitoring and Logging

1. **Application Logging**:
   - Log all authentication attempts
   - Log authorization failures
   - Log server errors with stack traces

2. **Metrics to Track**:
   - Request rate per endpoint
   - Response times
   - Error rates by type
   - Active sessions count

3. **Health Check Endpoint**:
```python
@app.route('/health')
def health_check():
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        return jsonify({'status': 'healthy'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500
```

## Integration with Existing Frontend

### Frontend Expectations

The existing admin UI expects:

1. **Session-Based Authentication**: Cookies for session management
2. **JSON Responses**: All endpoints return JSON
3. **Standard HTTP Status Codes**: 2xx for success, 4xx for client errors
4. **Consistent Error Format**: `{ "error": "message", "status": code }`

### CORS Configuration

Since frontend and backend may be on different domains:

```python
CORS(app, 
     origins=[os.environ.get('FRONTEND_URL')],
     supports_credentials=True)
```

### API Documentation

For frontend developers, provide:

1. **OpenAPI/Swagger Specification**: Document all endpoints
2. **Example Requests/Responses**: For each endpoint
3. **Error Code Reference**: All possible error responses
4. **Authentication Flow**: Step-by-step guide

### Frontend Integration Checklist

- [ ] Configure CORS with frontend domain
- [ ] Ensure session cookies work cross-domain (if needed)
- [ ] Test all API endpoints with frontend
- [ ] Verify error handling displays correctly
- [ ] Test Remember Me functionality
- [ ] Verify password reset flow
- [ ] Test opportunity CRUD operations
- [ ] Verify data isolation between admins

## Summary

This design document provides a comprehensive technical specification for the Qatar Foundation Admin Portal Backend System. The system uses Flask with SQLAlchemy to provide a secure, well-tested REST API that integrates with the existing admin UI.

**Key Design Highlights**:

1. **Layered Architecture**: Clear separation between routes, business logic, and data access
2. **Security-First**: Password hashing, session management, ownership verification, input validation
3. **Property-Based Testing**: 36 correctness properties ensure comprehensive test coverage
4. **RESTful API**: Standard HTTP methods and status codes for predictable behavior
5. **Data Isolation**: Strict enforcement of admin-specific data access
6. **Error Handling**: Consistent error responses with appropriate status codes
7. **Scalability**: Database indexing and query optimization for performance
8. **Maintainability**: Modular structure with clear responsibilities

The implementation following this design will provide a robust, secure backend that meets all requirements while maintaining high code quality through comprehensive testing.
