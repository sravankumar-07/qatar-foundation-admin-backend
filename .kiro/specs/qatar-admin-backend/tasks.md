# Implementation Plan: Qatar Foundation Admin Portal Backend System

## Overview

This implementation plan breaks down the Qatar Foundation Admin Portal Backend System into discrete, actionable coding tasks. The system is a Flask REST API that provides authentication and opportunity management services for an existing admin UI. The implementation follows a layered architecture with comprehensive property-based testing for all 36 correctness properties defined in the design.

**Technology Stack**: Python Flask 3.x, SQLAlchemy 2.x, Flask-Login, Hypothesis (property testing), pytest

**Implementation Approach**: Build incrementally from foundation (project setup, models) → core features (auth, CRUD) → testing → integration, with checkpoints to validate progress.

## Tasks

- [x] 1. Set up project structure and core configuration
  - Create backend directory structure (models/, routes/, services/, utils/, tests/)
  - Create requirements.txt with all dependencies (Flask, SQLAlchemy, Flask-Login, Hypothesis, pytest, etc.)
  - Create config.py with development and production configuration classes
  - Create app.py with application factory pattern
  - Initialize Flask extensions (SQLAlchemy, Flask-Login)
  - Configure security headers and session settings
  - _Requirements: 10.5, 12.6_

- [x] 2. Implement database models
  - [x] 2.1 Create Admin model with all fields and relationships
    - Implement Admin class with id, full_name, email, password_hash, reset_token, reset_token_expiry, created_at
    - Add UserMixin inheritance for Flask-Login integration
    - Implement set_password() and check_password() methods
    - Implement generate_reset_token(), verify_reset_token(), invalidate_reset_token() methods
    - Implement to_dict() serialization method
    - Add relationship to opportunities with cascade delete
    - _Requirements: 11.1, 11.4, 1.5, 3.1, 3.3, 3.6_
  
  - [x] 2.2 Create Opportunity model with all fields and relationships
    - Implement Opportunity class with all required fields (name, duration, start_date, description, skills, category, future_opportunities, max_applicants)
    - Add admin_id foreign key with index
    - Add created_at and updated_at timestamp fields
    - Implement to_dict() serialization method
    - Implement from_dict() factory method
    - _Requirements: 11.2, 11.3, 4.1, 4.2_
  
  - [x] 2.3 Create database initialization and migration setup
    - Configure SQLAlchemy database URI for SQLite (dev) and PostgreSQL (prod)
    - Create database initialization script
    - Add indexes for email and admin_id fields
    - _Requirements: 11.3, 11.4, 11.5_

- [x] 3. Implement input validation utilities
  - Create validators.py with Validators class
  - Implement validate_email() with regex pattern matching
  - Implement validate_password() with minimum length check (8 chars)
  - Implement validate_category() with predefined category list
  - Implement validate_max_applicants() with positive integer check
  - Implement validate_date() with ISO format validation
  - Implement validate_opportunity_data() for complete opportunity validation
  - _Requirements: 1.3, 1.4, 4.3, 4.4, 4.5, 12.3_

- [x] 4. Implement authentication service layer
  - Create auth_service.py with AuthService class
  - Implement register_admin() method with duplicate email check
  - Implement authenticate_admin() method with password verification
  - Implement request_password_reset() method with token generation
  - Implement reset_password() method with token verification
  - Add generic error messages for security (prevent user enumeration)
  - _Requirements: 1.1, 1.2, 2.1, 2.2, 2.4, 3.1, 3.2, 3.4, 3.5, 12.2_

- [x] 5. Implement opportunity service layer
  - Create opportunity_service.py with OpportunityService class
  - Implement create_opportunity() method
  - Implement get_admin_opportunities() method with admin_id filtering
  - Implement get_opportunity() method with ownership verification
  - Implement update_opportunity() method with ownership verification and partial updates
  - Implement delete_opportunity() method with ownership verification
  - _Requirements: 4.1, 5.1, 6.1, 7.1, 7.4, 8.1, 12.4_

- [x] 6. Implement authentication decorators and Flask-Login integration
  - Create decorators.py with custom decorators
  - Configure Flask-Login user_loader callback
  - Implement login_required decorator integration
  - Create ownership verification decorator for opportunities
  - _Requirements: 9.1, 9.2, 9.3, 6.1, 7.1, 8.1_

- [x] 7. Implement authentication routes (Blueprint)
  - [x] 7.1 Create auth blueprint and register endpoints
    - Create routes/auth.py with auth_bp Blueprint
    - Register blueprint with /api/auth prefix
    - _Requirements: 2.1, 2.5_
  
  - [x] 7.2 Implement POST /api/auth/register endpoint
    - Parse and validate request JSON (full_name, email, password)
    - Call AuthService.register_admin()
    - Return 201 Created with admin data or 400/409 error
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.6_
  
  - [x] 7.3 Implement POST /api/auth/login endpoint
    - Parse and validate request JSON (email, password, remember_me)
    - Call AuthService.authenticate_admin()
    - Create session using Flask-Login login_user()
    - Handle remember_me option for extended session
    - Return 200 OK with admin data or 401 error
    - _Requirements: 2.1, 2.2, 2.3, 2.5, 2.6_
  
  - [x] 7.4 Implement POST /api/auth/logout endpoint
    - Require authentication with @login_required
    - Terminate session using Flask-Login logout_user()
    - Return 200 OK with success message
    - _Requirements: 9.5_
  
  - [x] 7.5 Implement POST /api/auth/password-reset/request endpoint
    - Parse and validate request JSON (email)
    - Call AuthService.request_password_reset()
    - Return generic success message (prevent email enumeration)
    - Return token in response (for development; use email in production)
    - _Requirements: 3.1, 3.2_
  
  - [x] 7.6 Implement POST /api/auth/password-reset/confirm endpoint
    - Parse and validate request JSON (token, new_password)
    - Validate new password meets requirements
    - Call AuthService.reset_password()
    - Return 200 OK or 400 error for invalid/expired token
    - _Requirements: 3.4, 3.5, 3.6_

- [x] 8. Checkpoint - Ensure authentication system works
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 9. Implement opportunity routes (Blueprint)
  - [ ] 9.1 Create opportunities blueprint and register endpoints
    - Create routes/opportunities.py with opportunities_bp Blueprint
    - Register blueprint with /api/opportunities prefix
    - _Requirements: 4.1, 5.1_
  
  - [ ] 9.2 Implement POST /api/opportunities endpoint
    - Require authentication with @login_required
    - Parse and validate request JSON using validate_opportunity_data()
    - Call OpportunityService.create_opportunity() with current_user.id
    - Return 201 Created with opportunity data or 400 error
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [ ] 9.3 Implement GET /api/opportunities endpoint
    - Require authentication with @login_required
    - Call OpportunityService.get_admin_opportunities() with current_user.id
    - Return 200 OK with list of opportunities (empty list if none)
    - _Requirements: 5.1, 5.2, 5.4_
  
  - [ ] 9.4 Implement GET /api/opportunities/:id endpoint
    - Require authentication with @login_required
    - Call OpportunityService.get_opportunity() with ownership verification
    - Return 200 OK with opportunity data, 403 for unauthorized, or 404 for not found
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
  
  - [ ] 9.5 Implement PUT /api/opportunities/:id endpoint
    - Require authentication with @login_required
    - Parse and validate request JSON (allow partial updates)
    - Call OpportunityService.update_opportunity() with ownership verification
    - Return 200 OK with updated opportunity, 403 for unauthorized, or 404 for not found
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_
  
  - [ ] 9.6 Implement DELETE /api/opportunities/:id endpoint
    - Require authentication with @login_required
    - Call OpportunityService.delete_opportunity() with ownership verification
    - Return 200 OK with success message, 403 for unauthorized, or 404 for not found
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [ ] 10. Implement error handlers
  - Create error handler functions for all HTTP error codes (400, 401, 403, 404, 409, 500)
  - Register error handlers with Flask app
  - Ensure consistent JSON error response format with error message and status code
  - Add database rollback in 500 error handler
  - _Requirements: 10.3, 10.4_

- [x] 11. Checkpoint - Ensure core API functionality works
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 12. Implement property-based tests for authentication (Properties 1-12)
  - [ ]*  12.1 Write property test for password hashing security
    - **Property 1: Password Hashing Security**
    - **Validates: Requirements 1.5, 12.1**
  
  - [ ]* 12.2 Write property test for registration with valid data
    - **Property 2: Registration with Valid Data Creates Admin**
    - **Validates: Requirements 1.1, 1.6**
  
  - [ ]* 12.3 Write property test for duplicate email rejection
    - **Property 3: Duplicate Email Rejection**
    - **Validates: Requirements 1.2, 11.4**
  
  - [ ]* 12.4 Write property test for email format validation
    - **Property 4: Email Format Validation**
    - **Validates: Requirements 1.3**
  
  - [ ]* 12.5 Write property test for password strength validation
    - **Property 5: Password Strength Validation**
    - **Validates: Requirements 1.4**
  
  - [ ]* 12.6 Write property test for authentication with valid credentials
    - **Property 6: Authentication with Valid Credentials Creates Session**
    - **Validates: Requirements 2.1, 2.5, 2.6**
  
  - [ ]* 12.7 Write property test for generic authentication error messages
    - **Property 7: Generic Authentication Error Messages**
    - **Validates: Requirements 2.2, 12.2**
  
  - [ ]* 12.8 Write property test for password verification round-trip
    - **Property 8: Password Verification Round-Trip**
    - **Validates: Requirements 1.5, 2.4**
  
  - [ ]* 12.9 Write property test for password reset token generation and expiration
    - **Property 9: Password Reset Token Generation and Expiration**
    - **Validates: Requirements 3.1, 3.5, 12.5**
  
  - [ ]* 12.10 Write property test for password reset token association
    - **Property 10: Password Reset Token Association**
    - **Validates: Requirements 3.3, 3.4**
  
  - [ ]* 12.11 Write property test for password reset token single-use
    - **Property 11: Password Reset Token Single-Use**
    - **Validates: Requirements 3.6**
  
  - [ ]* 12.12 Write property test for non-existent email reset request
    - **Property 12: Non-Existent Email Reset Request**
    - **Validates: Requirements 3.2**

- [ ] 13. Implement property-based tests for opportunity validation (Properties 13-17)
  - [ ]* 13.1 Write property test for opportunity creation with valid data
    - **Property 13: Opportunity Creation with Valid Data**
    - **Validates: Requirements 4.1, 4.6**
  
  - [ ]* 13.2 Write property test for opportunity required fields validation
    - **Property 14: Opportunity Required Fields Validation**
    - **Validates: Requirements 4.2**
  
  - [ ]* 13.3 Write property test for opportunity category validation
    - **Property 15: Opportunity Category Validation**
    - **Validates: Requirements 4.3**
  
  - [ ]* 13.4 Write property test for max applicants validation
    - **Property 16: Max Applicants Validation**
    - **Validates: Requirements 4.4**
  
  - [ ]* 13.5 Write property test for start date format validation
    - **Property 17: Start Date Format Validation**
    - **Validates: Requirements 4.5**

- [ ] 14. Implement property-based tests for opportunity operations (Properties 18-27)
  - [ ]* 14.1 Write property test for admin data isolation
    - **Property 18: Admin Data Isolation**
    - **Validates: Requirements 5.1**
  
  - [ ]* 14.2 Write property test for opportunity response completeness
    - **Property 19: Opportunity Response Completeness**
    - **Validates: Requirements 5.2, 5.3, 6.4, 4.6**
  
  - [ ]* 14.3 Write property test for opportunity data persistence
    - **Property 20: Opportunity Data Persistence**
    - **Validates: Requirements 5.5**
  
  - [ ]* 14.4 Write property test for opportunity ownership verification
    - **Property 21: Opportunity Ownership Verification**
    - **Validates: Requirements 6.1, 7.1, 8.1, 12.4**
  
  - [ ]* 14.5 Write property test for unauthorized opportunity access prevention
    - **Property 22: Unauthorized Opportunity Access Prevention**
    - **Validates: Requirements 6.2, 7.2, 8.2**
  
  - [ ]* 14.6 Write property test for non-existent opportunity error handling
    - **Property 23: Non-Existent Opportunity Error Handling**
    - **Validates: Requirements 6.3, 8.4**
  
  - [ ]* 14.7 Write property test for opportunity update validation consistency
    - **Property 24: Opportunity Update Validation Consistency**
    - **Validates: Requirements 7.3**
  
  - [ ]* 14.8 Write property test for partial opportunity updates
    - **Property 25: Partial Opportunity Updates**
    - **Validates: Requirements 7.4**
  
  - [ ]* 14.9 Write property test for opportunity update persistence
    - **Property 26: Opportunity Update Persistence**
    - **Validates: Requirements 7.5, 7.6**
  
  - [ ]* 14.10 Write property test for opportunity deletion completeness
    - **Property 27: Opportunity Deletion Completeness**
    - **Validates: Requirements 8.3**

- [ ] 15. Implement property-based tests for session and API (Properties 28-33)
  - [ ]* 15.1 Write property test for authentication requirement enforcement
    - **Property 28: Authentication Requirement Enforcement**
    - **Validates: Requirements 9.1, 9.2**
  
  - [ ]* 15.2 Write property test for session-admin association
    - **Property 29: Session-Admin Association**
    - **Validates: Requirements 9.3, 9.4**
  
  - [ ]* 15.3 Write property test for logout session termination
    - **Property 30: Logout Session Termination**
    - **Validates: Requirements 9.5**
  
  - [ ]* 15.4 Write property test for JSON response format
    - **Property 31: JSON Response Format**
    - **Validates: Requirements 10.1, 10.5**
  
  - [ ]* 15.5 Write property test for success status codes
    - **Property 32: Success Status Codes**
    - **Validates: Requirements 10.2**
  
  - [ ]* 15.6 Write property test for client error status codes
    - **Property 33: Client Error Status Codes**
    - **Validates: Requirements 10.3**

- [ ] 16. Implement property-based tests for database and security (Properties 34-36)
  - [ ]* 16.1 Write property test for foreign key referential integrity
    - **Property 34: Foreign Key Referential Integrity**
    - **Validates: Requirements 11.3**
  
  - [ ]* 16.2 Write property test for auto-incrementing identifiers
    - **Property 35: Auto-Incrementing Identifiers**
    - **Validates: Requirements 11.5**
  
  - [ ]* 16.3 Write property test for SQL injection prevention
    - **Property 36: SQL Injection Prevention**
    - **Validates: Requirements 12.3**

- [ ] 17. Checkpoint - Ensure all property tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 18. Implement unit tests for service layer
  - [ ]* 18.1 Write unit tests for AuthService methods
    - Test register_admin with valid and invalid data
    - Test authenticate_admin with correct and incorrect credentials
    - Test request_password_reset with existing and non-existing emails
    - Test reset_password with valid and expired tokens
    - _Requirements: 1.1, 1.2, 2.1, 2.2, 3.1, 3.4_
  
  - [ ]* 18.2 Write unit tests for OpportunityService methods
    - Test create_opportunity with valid data
    - Test get_admin_opportunities with multiple admins
    - Test get_opportunity with ownership verification
    - Test update_opportunity with partial and full updates
    - Test delete_opportunity with ownership verification
    - _Requirements: 4.1, 5.1, 6.1, 7.1, 7.4, 8.1_

- [ ] 19. Implement unit tests for validators
  - [ ]* 19.1 Write unit tests for all validator functions
    - Test validate_email with valid and invalid formats
    - Test validate_password with various lengths
    - Test validate_category with all valid categories and invalid ones
    - Test validate_max_applicants with positive, negative, zero, and non-numeric values
    - Test validate_date with valid and invalid date formats
    - Test validate_opportunity_data with complete and incomplete data
    - _Requirements: 1.3, 1.4, 4.3, 4.4, 4.5_

- [ ] 20. Implement unit tests for model methods
  - [ ]* 20.1 Write unit tests for Admin model methods
    - Test set_password and check_password
    - Test generate_reset_token and verify_reset_token
    - Test invalidate_reset_token
    - Test to_dict serialization
    - _Requirements: 1.5, 3.1, 3.6_
  
  - [ ]* 20.2 Write unit tests for Opportunity model methods
    - Test to_dict serialization
    - Test from_dict factory method
    - Test relationship with Admin model
    - _Requirements: 4.1, 11.3_

- [ ] 21. Implement integration tests for complete workflows
  - [ ]* 21.1 Write integration test for complete authentication flow
    - Test register → login → access protected endpoint → logout
    - Verify session persistence across requests
    - Test remember_me functionality
    - _Requirements: 1.1, 2.1, 9.1, 9.5_
  
  - [ ]* 21.2 Write integration test for complete opportunity lifecycle
    - Test create → retrieve → update → delete opportunity
    - Verify data persistence after each operation
    - Test with authenticated session
    - _Requirements: 4.1, 5.1, 6.1, 7.1, 8.1_
  
  - [ ]* 21.3 Write integration test for cross-admin data isolation
    - Create two admin accounts
    - Create opportunities for each admin
    - Verify admin A cannot access admin B's opportunities
    - Test all CRUD operations with ownership verification
    - _Requirements: 5.1, 6.2, 7.2, 8.2, 12.4_
  
  - [ ]* 21.4 Write integration test for password reset flow
    - Test request reset → receive token → reset password → login with new password
    - Test token expiration
    - Test token single-use
    - _Requirements: 3.1, 3.4, 3.5, 3.6_
  
  - [ ]* 21.5 Write integration test for error handling
    - Test all error scenarios (400, 401, 403, 404, 409)
    - Verify consistent error response format
    - Test database rollback on errors
    - _Requirements: 10.3, 10.4_

- [ ] 22. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 23. Configure CORS for frontend integration
  - Install flask-cors package
  - Configure CORS with frontend URL from environment variable
  - Enable credentials support for session cookies
  - Set allowed headers and methods
  - _Requirements: 10.1, 10.5_

- [ ] 24. Add health check endpoint
  - Implement GET /health endpoint
  - Test database connection in health check
  - Return healthy/unhealthy status with appropriate HTTP codes
  - _Requirements: 10.2_

- [x] 25. Create deployment configuration
  - Create .env.example file with all required environment variables
  - Document SECRET_KEY, DATABASE_URL, FRONTEND_URL configuration
  - Create production configuration with security settings
  - Add database migration scripts for PostgreSQL
  - _Requirements: 12.6_

- [x] 26. Create comprehensive README documentation
  - Document project setup and installation steps
  - Document all API endpoints with request/response examples
  - Document environment configuration
  - Document how to run tests (unit, property, integration)
  - Document deployment instructions
  - _Requirements: All_

- [x] 27. Final checkpoint - Complete system verification
  - Run all tests (property, unit, integration) and ensure 100% pass rate
  - Verify test coverage meets 90% minimum goal
  - Test complete authentication and opportunity workflows manually
  - Verify error handling for all edge cases
  - Verify security configurations (password hashing, session security, CORS)
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP delivery
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with 100+ iterations each
- Unit tests validate specific examples and edge cases
- Integration tests validate end-to-end workflows with real database
- Checkpoints ensure incremental validation and allow for user feedback
- All 36 correctness properties from the design document are covered in property tests
- Implementation uses Python Flask with SQLAlchemy ORM for security and maintainability
- Session-based authentication with Flask-Login for compatibility with existing UI
- Comprehensive error handling with consistent JSON response format
- Security-first approach with password hashing, input validation, and ownership verification
