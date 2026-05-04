# Qatar Foundation Admin Portal - Backend

A secure Flask REST API backend for the Qatar Foundation Admin Portal, providing authentication and opportunity management services.

## Features

- **Authentication System**
  - Admin registration with email validation
  - Secure login with session management
  - "Remember Me" functionality
  - Password reset with time-limited tokens
  - Password hashing using PBKDF2-SHA256

- **Opportunity Management**
  - Create, read, update, and delete opportunities
  - Admin-specific data isolation
  - Ownership verification for all operations
  - Comprehensive input validation

- **Security**
  - Session-based authentication with Flask-Login
  - CORS configuration for frontend integration
  - Security headers (X-Content-Type-Options, X-Frame-Options, etc.)
  - Generic error messages to prevent user enumeration
  - SQL injection prevention via SQLAlchemy ORM

## Technology Stack

- **Framework**: Flask 3.0
- **ORM**: SQLAlchemy 2.x with Flask-SQLAlchemy
- **Authentication**: Flask-Login
- **Database**: SQLite (development) / PostgreSQL (production)
- **Password Hashing**: Werkzeug (PBKDF2-SHA256)
- **CORS**: Flask-CORS

## Project Structure

```
backend/
├── app.py                      # Application factory and configuration
├── config.py                   # Configuration classes (dev, prod)
├── init_db.py                  # Database initialization script
├── requirements.txt            # Python dependencies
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
└── utils/
    ├── __init__.py
    ├── validators.py          # Input validation functions
    └── decorators.py          # Custom decorators
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/Neerajvs32/Test1.git
   cd Test1/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env and set your configuration
   # At minimum, change SECRET_KEY for production
   ```

5. **Initialize the database**
   ```bash
   python init_db.py
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

   The API will be available at `http://localhost:5000`

## API Endpoints

### Authentication Endpoints

#### Register Admin
- **POST** `/api/auth/register`
- **Body**:
  ```json
  {
    "full_name": "John Doe",
    "email": "john@example.com",
    "password": "password123"
  }
  ```
- **Response** (201):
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

#### Login
- **POST** `/api/auth/login`
- **Body**:
  ```json
  {
    "email": "john@example.com",
    "password": "password123",
    "remember_me": false
  }
  ```
- **Response** (200):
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

#### Logout
- **POST** `/api/auth/logout`
- **Authentication**: Required
- **Response** (200):
  ```json
  {
    "message": "Logout successful"
  }
  ```

#### Request Password Reset
- **POST** `/api/auth/password-reset/request`
- **Body**:
  ```json
  {
    "email": "john@example.com"
  }
  ```
- **Response** (200):
  ```json
  {
    "message": "If the email exists, a reset token has been generated",
    "token": "reset_token_string"
  }
  ```

#### Confirm Password Reset
- **POST** `/api/auth/password-reset/confirm`
- **Body**:
  ```json
  {
    "token": "reset_token_string",
    "new_password": "newpassword123"
  }
  ```
- **Response** (200):
  ```json
  {
    "message": "Password reset successful"
  }
  ```

### Opportunity Endpoints

#### Create Opportunity
- **POST** `/api/opportunities`
- **Authentication**: Required
- **Body**:
  ```json
  {
    "name": "Web Developer Volunteer",
    "duration": "3 months",
    "start_date": "2024-02-01",
    "description": "Help build educational websites",
    "skills": "HTML, CSS, JavaScript",
    "category": "Technology",
    "future_opportunities": true,
    "max_applicants": 5
  }
  ```
- **Response** (201):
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

#### Get All Opportunities
- **GET** `/api/opportunities`
- **Authentication**: Required
- **Response** (200):
  ```json
  {
    "opportunities": [
      {
        "id": 1,
        "name": "Web Developer Volunteer",
        "duration": "3 months",
        ...
      }
    ]
  }
  ```

#### Get Opportunity by ID
- **GET** `/api/opportunities/:id`
- **Authentication**: Required
- **Response** (200):
  ```json
  {
    "opportunity": {
      "id": 1,
      "name": "Web Developer Volunteer",
      ...
    }
  }
  ```

#### Update Opportunity
- **PUT** `/api/opportunities/:id`
- **Authentication**: Required
- **Body**: Same as create (all fields optional for partial update)
- **Response** (200):
  ```json
  {
    "message": "Opportunity updated successfully",
    "opportunity": {
      "id": 1,
      "name": "Updated Name",
      ...
    }
  }
  ```

#### Delete Opportunity
- **DELETE** `/api/opportunities/:id`
- **Authentication**: Required
- **Response** (200):
  ```json
  {
    "message": "Opportunity deleted successfully"
  }
  ```

### Health Check
- **GET** `/health`
- **Response** (200):
  ```json
  {
    "status": "healthy"
  }
  ```

## Error Responses

All error responses follow this format:

```json
{
  "error": "Error message describing what went wrong",
  "status": 400
}
```

### HTTP Status Codes

- **200 OK**: Successful GET, PUT, DELETE
- **201 Created**: Successful POST (resource created)
- **400 Bad Request**: Invalid input data
- **401 Unauthorized**: Authentication required or invalid credentials
- **403 Forbidden**: Insufficient permissions
- **404 Not Found**: Resource not found
- **409 Conflict**: Duplicate email during registration
- **500 Internal Server Error**: Server-side error

## Configuration

### Environment Variables

- `FLASK_ENV`: Environment mode (`development` or `production`)
- `SECRET_KEY`: Secret key for session management (change in production!)
- `DATABASE_URL`: Database connection string
- `FRONTEND_URL`: Frontend URL for CORS configuration

### Database Configuration

**Development (SQLite)**:
```
DATABASE_URL=sqlite:///dev.db
```

**Production (PostgreSQL)**:
```
DATABASE_URL=postgresql://username:password@host:port/database
```

## Security Considerations

1. **Password Security**
   - Passwords are hashed using PBKDF2-SHA256
   - Minimum 8 characters required
   - Never stored in plain text

2. **Session Security**
   - HttpOnly cookies prevent XSS attacks
   - Secure flag for HTTPS-only transmission (production)
   - SameSite=Lax prevents CSRF attacks
   - 30-minute default timeout

3. **Data Isolation**
   - Admins can only access their own opportunities
   - Ownership verification on all operations
   - Foreign key constraints enforce data integrity

4. **Input Validation**
   - Email format validation
   - Category enum validation
   - String length limits
   - SQL injection prevention via ORM

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov hypothesis

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html
```

### Database Migrations

To reset the database:

```bash
# Delete the database file
rm dev.db

# Reinitialize
python init_db.py
```

## Deployment

### Production Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure PostgreSQL `DATABASE_URL`
- [ ] Set `SESSION_COOKIE_SECURE=True`
- [ ] Configure proper `FRONTEND_URL`
- [ ] Set up HTTPS/SSL
- [ ] Configure firewall rules
- [ ] Set up database backups
- [ ] Configure logging and monitoring

### Deployment Options

1. **Traditional Server** (Gunicorn + Nginx)
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Docker**
   ```dockerfile
   FROM python:3.10-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
   ```

3. **Cloud Platforms**
   - Heroku
   - AWS Elastic Beanstalk
   - Google Cloud Run
   - Azure App Service

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

2. **Database Errors**
   - Check DATABASE_URL is correct
   - Reinitialize database: `python init_db.py`

3. **CORS Errors**
   - Verify FRONTEND_URL matches your frontend domain
   - Check CORS configuration in app.py

4. **Authentication Errors**
   - Clear browser cookies
   - Check SECRET_KEY is set
   - Verify session configuration

## License

This project is part of the Qatar Foundation internship program.

## Support

For questions or issues, please contact the development team or create an issue in the repository.
