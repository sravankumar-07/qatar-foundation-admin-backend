# Requirements Document

## Introduction

This document specifies the requirements for the Qatar Foundation Admin Portal Backend System. The system provides a REST API backend for an existing admin UI, enabling administrators to manage their accounts and create/manage volunteer opportunities. The backend uses Python Flask with SQLite or PostgreSQL for data persistence.

## Glossary

- **Admin**: A registered user who can create and manage volunteer opportunities
- **Backend_System**: The Flask-based REST API server that handles authentication and opportunity management
- **Database**: The persistent storage system (SQLite or PostgreSQL) for admin and opportunity data
- **Session**: An authenticated state maintained between the Backend_System and a client
- **Opportunity**: A volunteer position with details like name, duration, skills, and category
- **Password_Hash**: A cryptographically hashed representation of a password
- **Reset_Token**: A time-limited token used for password reset functionality
- **API_Endpoint**: A REST API route that accepts HTTP requests and returns JSON responses

## Requirements

### Requirement 1: Admin Registration

**User Story:** As a new administrator, I want to create an account with my full name, email, and password, so that I can access the admin portal.

#### Acceptance Criteria

1. WHEN a registration request is received with valid full name, email, and password, THE Backend_System SHALL create a new Admin record with a Password_Hash
2. WHEN a registration request is received with an email that already exists, THE Backend_System SHALL return an error response
3. THE Backend_System SHALL validate that the email follows a valid email format
4. THE Backend_System SHALL validate that the password meets minimum security requirements
5. THE Backend_System SHALL store passwords as Password_Hash values and never store plain text passwords
6. WHEN an Admin record is successfully created, THE Backend_System SHALL return a success response with the Admin identifier

### Requirement 2: Admin Authentication

**User Story:** As a registered administrator, I want to log in with my email and password, so that I can access my opportunities.

#### Acceptance Criteria

1. WHEN a login request is received with valid email and password credentials, THE Backend_System SHALL create a Session for the Admin
2. WHEN a login request is received with invalid credentials, THE Backend_System SHALL return a generic error message without revealing which credential was incorrect
3. WHERE the "Remember Me" option is selected, THE Backend_System SHALL extend the Session duration beyond the default timeout
4. THE Backend_System SHALL verify passwords by comparing against the stored Password_Hash
5. WHEN a Session is created, THE Backend_System SHALL return a session identifier to the client
6. THE Backend_System SHALL maintain Session state across multiple API requests

### Requirement 3: Password Reset

**User Story:** As an administrator who forgot my password, I want to reset it using my email, so that I can regain access to my account.

#### Acceptance Criteria

1. WHEN a password reset request is received with a valid email, THE Backend_System SHALL generate a Reset_Token with a 1-hour expiration
2. WHEN a password reset request is received with an email that does not exist, THE Backend_System SHALL return a generic success message without revealing whether the email exists
3. THE Backend_System SHALL associate the Reset_Token with the Admin account
4. WHEN a password reset confirmation is received with a valid Reset_Token and new password, THE Backend_System SHALL update the Admin Password_Hash
5. WHEN a password reset confirmation is received with an expired Reset_Token, THE Backend_System SHALL return an error response
6. WHEN a Reset_Token is successfully used, THE Backend_System SHALL invalidate the token to prevent reuse

### Requirement 4: Opportunity Creation

**User Story:** As an administrator, I want to create new volunteer opportunities with detailed information, so that volunteers can apply to them.

#### Acceptance Criteria

1. WHEN an authenticated Admin creates an Opportunity with valid data, THE Backend_System SHALL store the Opportunity with a reference to the Admin identifier
2. THE Backend_System SHALL require the following fields for Opportunity creation: name, duration, start date, description, skills, category, future opportunities flag, and max applicants
3. THE Backend_System SHALL validate that the category is one of: Technology, Business, Design, Marketing, Data Science, or Other
4. THE Backend_System SHALL validate that max applicants is a positive integer
5. THE Backend_System SHALL validate that the start date is in a valid date format
6. WHEN an Opportunity is successfully created, THE Backend_System SHALL return the Opportunity identifier and full details

### Requirement 5: Opportunity Retrieval

**User Story:** As an administrator, I want to view all my created opportunities, so that I can manage them effectively.

#### Acceptance Criteria

1. WHEN an authenticated Admin requests their opportunities, THE Backend_System SHALL return only Opportunity records associated with that Admin identifier
2. THE Backend_System SHALL return Opportunity records in a structured JSON format
3. THE Backend_System SHALL include all Opportunity fields in the response: name, duration, start date, description, skills, category, future opportunities, and max applicants
4. WHEN an Admin has no opportunities, THE Backend_System SHALL return an empty list
5. THE Backend_System SHALL persist Opportunity data across Session terminations

### Requirement 6: Opportunity Detail Retrieval

**User Story:** As an administrator, I want to view the complete details of a specific opportunity, so that I can review its information.

#### Acceptance Criteria

1. WHEN an authenticated Admin requests an Opportunity by identifier, THE Backend_System SHALL verify the Opportunity belongs to that Admin
2. WHEN an Admin requests an Opportunity that belongs to a different Admin, THE Backend_System SHALL return an authorization error
3. WHEN an Admin requests an Opportunity that does not exist, THE Backend_System SHALL return a not found error
4. WHEN an Admin requests their own Opportunity, THE Backend_System SHALL return all Opportunity fields

### Requirement 7: Opportunity Modification

**User Story:** As an administrator, I want to edit existing opportunities, so that I can update information as needed.

#### Acceptance Criteria

1. WHEN an authenticated Admin updates an Opportunity with valid data, THE Backend_System SHALL verify the Opportunity belongs to that Admin
2. WHEN an Admin attempts to update an Opportunity belonging to a different Admin, THE Backend_System SHALL return an authorization error
3. THE Backend_System SHALL validate all updated fields using the same rules as Opportunity creation
4. THE Backend_System SHALL allow partial updates where only specified fields are modified
5. WHEN an Opportunity is successfully updated, THE Backend_System SHALL return the updated Opportunity details
6. THE Backend_System SHALL persist Opportunity modifications to the Database

### Requirement 8: Opportunity Deletion

**User Story:** As an administrator, I want to delete opportunities that are no longer needed, so that I can keep my opportunity list current.

#### Acceptance Criteria

1. WHEN an authenticated Admin deletes an Opportunity, THE Backend_System SHALL verify the Opportunity belongs to that Admin
2. WHEN an Admin attempts to delete an Opportunity belonging to a different Admin, THE Backend_System SHALL return an authorization error
3. WHEN an Opportunity is successfully deleted, THE Backend_System SHALL remove the Opportunity record from the Database
4. WHEN an Admin attempts to delete a non-existent Opportunity, THE Backend_System SHALL return a not found error
5. WHEN an Opportunity is successfully deleted, THE Backend_System SHALL return a success confirmation

### Requirement 9: Session Management

**User Story:** As an administrator, I want my login session to be maintained securely, so that I don't have to re-authenticate for every action.

#### Acceptance Criteria

1. WHEN an API_Endpoint requires authentication, THE Backend_System SHALL verify a valid Session exists
2. WHEN a request is made without a valid Session, THE Backend_System SHALL return an authentication error
3. THE Backend_System SHALL associate each Session with a specific Admin identifier
4. WHILE a Session is active, THE Backend_System SHALL allow access to authenticated API_Endpoints
5. THE Backend_System SHALL provide a logout mechanism that terminates the Session

### Requirement 10: API Response Format

**User Story:** As a frontend developer, I want consistent JSON responses from all API endpoints, so that I can reliably parse and display data.

#### Acceptance Criteria

1. THE Backend_System SHALL return all API responses in JSON format
2. WHEN an API operation succeeds, THE Backend_System SHALL return an HTTP 200 or 201 status code with response data
3. WHEN an API operation fails due to client error, THE Backend_System SHALL return an HTTP 4xx status code with an error message
4. WHEN an API operation fails due to server error, THE Backend_System SHALL return an HTTP 5xx status code with an error message
5. THE Backend_System SHALL include appropriate HTTP headers for JSON content type

### Requirement 11: Database Schema

**User Story:** As a system administrator, I want a well-structured database schema, so that data is organized and relationships are maintained.

#### Acceptance Criteria

1. THE Database SHALL contain an Admin table with fields: identifier, full name, email, Password_Hash
2. THE Database SHALL contain an Opportunity table with fields: identifier, name, duration, start date, description, skills, category, future opportunities flag, max applicants, and Admin identifier
3. THE Database SHALL enforce a foreign key relationship between Opportunity Admin identifier and Admin identifier
4. THE Database SHALL enforce unique constraints on Admin email addresses
5. THE Database SHALL use auto-incrementing identifiers for Admin and Opportunity records

### Requirement 12: Security and Data Protection

**User Story:** As a system administrator, I want the backend to follow security best practices, so that user data is protected.

#### Acceptance Criteria

1. THE Backend_System SHALL hash all passwords using a cryptographically secure algorithm before storage
2. THE Backend_System SHALL use generic error messages for authentication failures to prevent user enumeration
3. THE Backend_System SHALL validate all input data to prevent injection attacks
4. THE Backend_System SHALL verify ownership before allowing Opportunity modifications or deletions
5. THE Backend_System SHALL expire Reset_Token values after 1 hour to limit exposure window
6. THE Backend_System SHALL use secure session management to prevent session hijacking
