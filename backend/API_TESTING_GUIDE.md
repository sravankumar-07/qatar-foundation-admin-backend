# API Testing Guide

Quick reference for testing all API endpoints manually.

## Setup

1. Start the server: `python run.py`
2. Server runs at: `http://localhost:5000`

## Test Sequence

### 1. Health Check

```bash
curl http://localhost:5000/health
```

Expected: `{"status": "healthy"}`

---

### 2. Register Admin

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test Admin",
    "email": "admin@test.com",
    "password": "password123"
  }'
```

Expected: 201 Created with admin details

---

### 3. Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "admin@test.com",
    "password": "password123",
    "remember_me": false
  }'
```

Expected: 200 OK with admin details
Note: `-c cookies.txt` saves the session cookie

---

### 4. Create Opportunity

```bash
curl -X POST http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "name": "Web Developer Volunteer",
    "duration": "3 months",
    "start_date": "2024-02-01",
    "description": "Help build educational websites for Qatar Foundation",
    "skills": "HTML, CSS, JavaScript, React",
    "category": "Technology",
    "future_opportunities": true,
    "max_applicants": 5
  }'
```

Expected: 201 Created with opportunity details
Note: `-b cookies.txt` sends the session cookie

---

### 5. Get All Opportunities

```bash
curl -X GET http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -b cookies.txt
```

Expected: 200 OK with array of opportunities

---

### 6. Get Specific Opportunity

```bash
# Replace {id} with actual opportunity ID from previous response
curl -X GET http://localhost:5000/api/opportunities/1 \
  -H "Content-Type: application/json" \
  -b cookies.txt
```

Expected: 200 OK with opportunity details

---

### 7. Update Opportunity

```bash
curl -X PUT http://localhost:5000/api/opportunities/1 \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "name": "Senior Web Developer Volunteer",
    "max_applicants": 10
  }'
```

Expected: 200 OK with updated opportunity

---

### 8. Delete Opportunity

```bash
curl -X DELETE http://localhost:5000/api/opportunities/1 \
  -H "Content-Type: application/json" \
  -b cookies.txt
```

Expected: 200 OK with success message

---

### 9. Request Password Reset

```bash
curl -X POST http://localhost:5000/api/auth/password-reset/request \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@test.com"
  }'
```

Expected: 200 OK with token (in development mode)

---

### 10. Confirm Password Reset

```bash
# Replace {token} with actual token from previous response
curl -X POST http://localhost:5000/api/auth/password-reset/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "token": "{token}",
    "new_password": "newpassword123"
  }'
```

Expected: 200 OK with success message

---

### 11. Logout

```bash
curl -X POST http://localhost:5000/api/auth/logout \
  -H "Content-Type: application/json" \
  -b cookies.txt
```

Expected: 200 OK with logout message

---

## Testing with Postman

### Import Collection

Create a new Postman collection with these requests:

1. **Health Check**
   - Method: GET
   - URL: `http://localhost:5000/health`

2. **Register**
   - Method: POST
   - URL: `http://localhost:5000/api/auth/register`
   - Body (JSON):
     ```json
     {
       "full_name": "Test Admin",
       "email": "admin@test.com",
       "password": "password123"
     }
     ```

3. **Login**
   - Method: POST
   - URL: `http://localhost:5000/api/auth/login`
   - Body (JSON):
     ```json
     {
       "email": "admin@test.com",
       "password": "password123",
       "remember_me": false
     }
     ```

4. **Create Opportunity**
   - Method: POST
   - URL: `http://localhost:5000/api/opportunities`
   - Body (JSON):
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

5. **Get All Opportunities**
   - Method: GET
   - URL: `http://localhost:5000/api/opportunities`

6. **Get Opportunity by ID**
   - Method: GET
   - URL: `http://localhost:5000/api/opportunities/1`

7. **Update Opportunity**
   - Method: PUT
   - URL: `http://localhost:5000/api/opportunities/1`
   - Body (JSON):
     ```json
     {
       "name": "Updated Name",
       "max_applicants": 10
     }
     ```

8. **Delete Opportunity**
   - Method: DELETE
   - URL: `http://localhost:5000/api/opportunities/1`

9. **Logout**
   - Method: POST
   - URL: `http://localhost:5000/api/auth/logout`

### Postman Tips

1. **Enable Cookie Handling**: Postman automatically handles cookies, so session management works seamlessly

2. **Environment Variables**: Create variables for:
   - `base_url`: `http://localhost:5000`
   - `opportunity_id`: Set from create response

3. **Test Scripts**: Add to Login request:
   ```javascript
   pm.test("Status code is 200", function () {
       pm.response.to.have.status(200);
   });
   
   pm.test("Response has admin data", function () {
       var jsonData = pm.response.json();
       pm.expect(jsonData.admin).to.exist;
   });
   ```

## Error Testing

### Test Invalid Email

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test",
    "email": "invalid-email",
    "password": "password123"
  }'
```

Expected: 400 Bad Request

### Test Short Password

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test",
    "email": "test@example.com",
    "password": "short"
  }'
```

Expected: 400 Bad Request

### Test Unauthorized Access

```bash
curl -X GET http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json"
```

Expected: 401 Unauthorized (no session cookie)

### Test Invalid Category

```bash
curl -X POST http://localhost:5000/api/opportunities \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "name": "Test",
    "duration": "3 months",
    "start_date": "2024-02-01",
    "description": "Test",
    "skills": "Test",
    "category": "InvalidCategory",
    "max_applicants": 5
  }'
```

Expected: 400 Bad Request

## Automated Testing

Run the test suite:

```bash
# All tests
pytest

# Verbose output
pytest -v

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_auth.py -v

# Specific test function
pytest tests/test_auth.py::test_register_success -v
```

## Browser Testing

For endpoints that don't require authentication, you can test in the browser:

1. **Health Check**: Open `http://localhost:5000/health` in browser

2. **API Documentation**: The README.md contains full API documentation

## Integration with Frontend

Once the frontend is set up:

1. Update frontend API base URL to `http://localhost:5000`
2. Ensure CORS is configured (already done in backend)
3. Test the complete flow:
   - Register → Login → Create Opportunity → View → Edit → Delete → Logout

## Troubleshooting

### Session Not Persisting

- Make sure you're using `-c cookies.txt` to save cookies
- Use `-b cookies.txt` to send cookies with subsequent requests
- In Postman, cookies are handled automatically

### CORS Errors

- Check `FRONTEND_URL` in `.env` matches your frontend domain
- Default is `*` (allow all) for development

### Database Errors

- Reset database: `rm dev.db && python init_db.py`
- Check database file exists: `ls -la dev.db`

### Port Already in Use

- Change port in `.env`: `FLASK_PORT=8000`
- Or kill the process using port 5000

---

Happy Testing! 🧪
