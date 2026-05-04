# Quick Start Guide

Get the Qatar Foundation Admin Portal Backend up and running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- pip installed
- Git installed

## Installation (5 Steps)

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment

```bash
# Copy example environment file
cp .env.example .env

# The default settings work for development!
# No need to edit .env for local testing
```

### 5. Initialize Database & Run

```bash
# Initialize the database
python init_db.py

# Start the server
python run.py
```

**That's it!** The API is now running at `http://localhost:5000`

## Verify Installation

### Check Health Endpoint

Open your browser or use curl:

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{"status": "healthy"}
```

### Test Registration

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test Admin",
    "email": "admin@test.com",
    "password": "password123"
  }'
```

Expected response (201 Created):
```json
{
  "message": "Registration successful",
  "admin": {
    "id": 1,
    "full_name": "Test Admin",
    "email": "admin@test.com",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

### Test Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@test.com",
    "password": "password123"
  }'
```

Expected response (200 OK):
```json
{
  "message": "Login successful",
  "admin": {
    "id": 1,
    "full_name": "Test Admin",
    "email": "admin@test.com"
  }
}
```

## Run Tests

```bash
# Install test dependencies (if not already installed)
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage report
pytest --cov=. --cov-report=html
```

## API Endpoints Summary

### Authentication
- `POST /api/auth/register` - Register new admin
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout (requires auth)
- `POST /api/auth/password-reset/request` - Request password reset
- `POST /api/auth/password-reset/confirm` - Confirm password reset

### Opportunities (All require authentication)
- `POST /api/opportunities` - Create opportunity
- `GET /api/opportunities` - Get all opportunities
- `GET /api/opportunities/:id` - Get specific opportunity
- `PUT /api/opportunities/:id` - Update opportunity
- `DELETE /api/opportunities/:id` - Delete opportunity

### System
- `GET /health` - Health check

## Common Issues

### Port Already in Use

If port 5000 is already in use, set a different port in `.env`:

```
FLASK_PORT=8000
```

### Import Errors

Make sure your virtual environment is activated:

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Database Errors

Reset the database:

```bash
# Delete the database file
rm dev.db  # On Windows: del dev.db

# Reinitialize
python init_db.py
```

## Next Steps

1. **Read the full README.md** for detailed API documentation
2. **Test with Postman** - Import the API endpoints and test them
3. **Integrate with Frontend** - Update the frontend to point to `http://localhost:5000`
4. **Explore the Code** - Check out the well-organized project structure

## Project Structure

```
backend/
├── app.py              # Main application
├── config.py           # Configuration
├── run.py              # Run script
├── init_db.py          # Database initialization
├── models/             # Database models
├── routes/             # API endpoints
├── services/           # Business logic
├── utils/              # Utilities
└── tests/              # Test files
```

## Need Help?

- Check the full **README.md** for detailed documentation
- Review the **API endpoint examples** in README.md
- Run tests to see working examples: `pytest -v`

Happy coding! 🚀
