"""
Integration tests for opportunity endpoints
"""
import pytest
from models.opportunity import Opportunity

@pytest.fixture
def authenticated_client(client, admin):
    """Create an authenticated test client"""
    client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    return client

def test_create_opportunity_success(authenticated_client):
    """Test successful opportunity creation"""
    response = authenticated_client.post('/api/opportunities', json={
        'name': 'Web Developer Volunteer',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Help build educational websites',
        'skills': 'HTML, CSS, JavaScript',
        'category': 'Technology',
        'future_opportunities': True,
        'max_applicants': 5
    })
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['message'] == 'Opportunity created successfully'
    assert data['opportunity']['name'] == 'Web Developer Volunteer'
    assert data['opportunity']['category'] == 'Technology'

def test_create_opportunity_missing_fields(authenticated_client):
    """Test opportunity creation with missing required fields"""
    response = authenticated_client.post('/api/opportunities', json={
        'name': 'Incomplete Opportunity'
        # Missing other required fields
    })
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'required' in data['error'].lower()

def test_create_opportunity_invalid_category(authenticated_client):
    """Test opportunity creation with invalid category"""
    response = authenticated_client.post('/api/opportunities', json={
        'name': 'Test Opportunity',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Test description',
        'skills': 'Test skills',
        'category': 'InvalidCategory',
        'max_applicants': 5
    })
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'category' in data['error'].lower()

def test_get_opportunities_empty(authenticated_client):
    """Test getting opportunities when none exist"""
    response = authenticated_client.get('/api/opportunities')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['opportunities'] == []

def test_get_opportunities_with_data(authenticated_client, app):
    """Test getting opportunities after creating some"""
    # Create opportunity
    authenticated_client.post('/api/opportunities', json={
        'name': 'Test Opportunity',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Test description',
        'skills': 'Test skills',
        'category': 'Technology',
        'max_applicants': 5
    })
    
    # Get opportunities
    response = authenticated_client.get('/api/opportunities')
    
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['opportunities']) == 1
    assert data['opportunities'][0]['name'] == 'Test Opportunity'

def test_get_opportunity_by_id(authenticated_client):
    """Test getting specific opportunity by ID"""
    # Create opportunity
    create_response = authenticated_client.post('/api/opportunities', json={
        'name': 'Test Opportunity',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Test description',
        'skills': 'Test skills',
        'category': 'Technology',
        'max_applicants': 5
    })
    opportunity_id = create_response.get_json()['opportunity']['id']
    
    # Get by ID
    response = authenticated_client.get(f'/api/opportunities/{opportunity_id}')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['opportunity']['id'] == opportunity_id
    assert data['opportunity']['name'] == 'Test Opportunity'

def test_get_nonexistent_opportunity(authenticated_client):
    """Test getting opportunity that doesn't exist"""
    response = authenticated_client.get('/api/opportunities/999')
    
    assert response.status_code == 404
    data = response.get_json()
    assert 'not found' in data['error'].lower()

def test_update_opportunity(authenticated_client):
    """Test updating an opportunity"""
    # Create opportunity
    create_response = authenticated_client.post('/api/opportunities', json={
        'name': 'Original Name',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Original description',
        'skills': 'Original skills',
        'category': 'Technology',
        'max_applicants': 5
    })
    opportunity_id = create_response.get_json()['opportunity']['id']
    
    # Update opportunity
    response = authenticated_client.put(f'/api/opportunities/{opportunity_id}', json={
        'name': 'Updated Name',
        'max_applicants': 10
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['opportunity']['name'] == 'Updated Name'
    assert data['opportunity']['max_applicants'] == 10

def test_delete_opportunity(authenticated_client):
    """Test deleting an opportunity"""
    # Create opportunity
    create_response = authenticated_client.post('/api/opportunities', json={
        'name': 'To Be Deleted',
        'duration': '3 months',
        'start_date': '2024-02-01',
        'description': 'Test description',
        'skills': 'Test skills',
        'category': 'Technology',
        'max_applicants': 5
    })
    opportunity_id = create_response.get_json()['opportunity']['id']
    
    # Delete opportunity
    response = authenticated_client.delete(f'/api/opportunities/{opportunity_id}')
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'deleted' in data['message'].lower()
    
    # Verify it's gone
    get_response = authenticated_client.get(f'/api/opportunities/{opportunity_id}')
    assert get_response.status_code == 404

def test_unauthorized_access(client):
    """Test accessing opportunities without authentication"""
    response = client.get('/api/opportunities')
    
    assert response.status_code == 401
    data = response.get_json()
    assert 'authentication' in data['error'].lower()
