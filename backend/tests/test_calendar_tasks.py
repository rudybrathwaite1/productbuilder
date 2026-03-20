"""
Test Calendar and Task Assignment System
- Calendar endpoints (my-calendar, master-calendar)
- Requirements with assigned_to array and due_date
- UAT items with assigned_to array and due_date
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_CREDS = {"username": "admin", "password": "Password123!"}
PM_CREDS = {"username": "amcewen", "password": "Password123!"}
TEAM_MEMBER_CREDS = {"username": "kdube", "password": "Password123!"}

# Existing test product ID
TEST_PRODUCT_ID = "590d8bc2-5c05-451f-99d2-b001572ea7d2"

@pytest.fixture(scope="module")
def admin_token():
    """Get admin authentication token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json=ADMIN_CREDS)
    if response.status_code == 200:
        return response.json().get("token")  # API returns 'token' not 'access_token'
    pytest.skip(f"Admin authentication failed: {response.status_code} - {response.text}")

@pytest.fixture(scope="module")
def admin_headers(admin_token):
    """Headers with admin auth"""
    return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}

@pytest.fixture(scope="module")
def pm_token():
    """Get product manager authentication token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json=PM_CREDS)
    if response.status_code == 200:
        return response.json().get("token")  # API returns 'token' not 'access_token'
    return None  # PM may not exist

@pytest.fixture(scope="module")
def pm_headers(pm_token):
    """Headers with PM auth"""
    if pm_token:
        return {"Authorization": f"Bearer {pm_token}", "Content-Type": "application/json"}
    return None


class TestHealthCheck:
    """Health check and basic connectivity"""
    
    def test_api_reachable(self):
        """Test API is up and running via login endpoint"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json=ADMIN_CREDS)
        assert response.status_code == 200, f"API not reachable: {response.status_code}"
        data = response.json()
        assert "token" in data, "Login response missing token"
        print("API reachable and login works")


class TestCalendarEndpoints:
    """Test calendar endpoints: /api/my-calendar and /api/master-calendar"""
    
    def test_my_calendar_authenticated(self, admin_headers):
        """GET /api/my-calendar - returns tasks for logged in user"""
        response = requests.get(f"{BASE_URL}/api/my-calendar", headers=admin_headers)
        assert response.status_code == 200, f"My calendar failed: {response.status_code} - {response.text}"
        data = response.json()
        assert isinstance(data, list), "Expected list of tasks"
        print(f"My calendar returned {len(data)} tasks")
        # Verify task structure if there are any
        if len(data) > 0:
            task = data[0]
            assert "id" in task
            assert "type" in task
            assert "title" in task
            assert "due_date" in task
            assert "status" in task
            assert "assigned_to" in task
            assert "product_name" in task
            print(f"Task structure valid: {task.get('title')}")
    
    def test_my_calendar_unauthenticated(self):
        """GET /api/my-calendar without auth should fail"""
        response = requests.get(f"{BASE_URL}/api/my-calendar")
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("My calendar correctly requires authentication")
    
    def test_master_calendar_admin_access(self, admin_headers):
        """GET /api/master-calendar - admin can access all tasks"""
        response = requests.get(f"{BASE_URL}/api/master-calendar", headers=admin_headers)
        assert response.status_code == 200, f"Master calendar failed: {response.status_code} - {response.text}"
        data = response.json()
        assert isinstance(data, list), "Expected list of tasks"
        print(f"Master calendar returned {len(data)} tasks")
        # Verify task structure
        if len(data) > 0:
            task = data[0]
            assert "id" in task
            assert "type" in task
            assert "product_name" in task
    
    def test_master_calendar_with_product_filter(self, admin_headers):
        """GET /api/master-calendar with product_id filter"""
        response = requests.get(
            f"{BASE_URL}/api/master-calendar", 
            headers=admin_headers,
            params={"product_id": TEST_PRODUCT_ID}
        )
        assert response.status_code == 200, f"Filtered master calendar failed: {response.status_code}"
        data = response.json()
        # All tasks should be from the specified product
        for task in data:
            assert task.get("product_id") == TEST_PRODUCT_ID, f"Task from wrong product: {task.get('product_id')}"
        print(f"Product filter returned {len(data)} tasks")
    
    def test_master_calendar_non_admin_forbidden(self, pm_headers):
        """GET /api/master-calendar - non-admin should get 403"""
        if pm_headers is None:
            pytest.skip("PM user not available")
        response = requests.get(f"{BASE_URL}/api/master-calendar", headers=pm_headers)
        assert response.status_code == 403, f"Expected 403 for non-admin, got {response.status_code}"
        print("Master calendar correctly forbidden for non-admin")


class TestRequirementsWithAssigneeAndDueDate:
    """Test Requirements CRUD with assigned_to array and due_date"""
    
    @pytest.fixture(autouse=True)
    def setup(self, admin_headers):
        """Store headers for use in tests"""
        self.headers = admin_headers
        self.created_ids = []
    
    def test_create_requirement_with_assignees_and_duedate(self):
        """POST /api/requirements with assigned_to array and due_date"""
        test_req = {
            "title": f"TEST_REQ_Calendar_{uuid.uuid4().hex[:8]}",
            "description": "Testing assignment and due date",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": ["John Doe", "Jane Smith"],
            "due_date": "2026-02-15"
        }
        response = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=self.headers)
        assert response.status_code in [200, 201], f"Create failed: {response.status_code} - {response.text}"
        
        data = response.json()
        assert data.get("title") == test_req["title"]
        assert data.get("assigned_to") == ["John Doe", "Jane Smith"], f"assigned_to mismatch: {data.get('assigned_to')}"
        assert data.get("due_date") == "2026-02-15", f"due_date mismatch: {data.get('due_date')}"
        
        self.created_ids.append(data.get("id"))
        print(f"Created requirement with assignees and due date: {data.get('id')}")
        return data.get("id")
    
    def test_update_requirement_assignees_and_duedate(self):
        """PATCH /api/requirements/{id} with assigned_to and due_date update"""
        # First create a requirement
        create_req = {
            "title": f"TEST_REQ_Update_{uuid.uuid4().hex[:8]}",
            "description": "Will be updated",
            "priority": "P2",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": ["Initial Person"],
            "due_date": "2026-01-10"
        }
        create_resp = requests.post(f"{BASE_URL}/api/requirements", json=create_req, headers=self.headers)
        assert create_resp.status_code in [200, 201]
        req_id = create_resp.json().get("id")
        
        # Update with new assignees and date
        update_data = {
            "assigned_to": ["Updated Person 1", "Updated Person 2", "Updated Person 3"],
            "due_date": "2026-03-20"
        }
        update_resp = requests.patch(f"{BASE_URL}/api/requirements/{req_id}", json=update_data, headers=self.headers)
        assert update_resp.status_code == 200, f"Update failed: {update_resp.status_code} - {update_resp.text}"
        
        updated = update_resp.json()
        assert updated.get("assigned_to") == update_data["assigned_to"], f"Update assigned_to mismatch: {updated.get('assigned_to')}"
        assert updated.get("due_date") == update_data["due_date"], f"Update due_date mismatch: {updated.get('due_date')}"
        
        # Verify persistence with GET
        get_resp = requests.get(f"{BASE_URL}/api/requirements", headers=self.headers, params={"product_id": TEST_PRODUCT_ID})
        assert get_resp.status_code == 200
        reqs = get_resp.json()
        found = next((r for r in reqs if r.get("id") == req_id), None)
        assert found is not None, "Requirement not found after update"
        assert found.get("assigned_to") == update_data["assigned_to"]
        assert found.get("due_date") == update_data["due_date"]
        
        print(f"Updated requirement assignees and due date verified: {req_id}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=self.headers)
    
    def test_get_requirements_includes_assignees_and_duedate(self):
        """GET /api/requirements returns assigned_to and due_date fields"""
        response = requests.get(
            f"{BASE_URL}/api/requirements", 
            headers=self.headers, 
            params={"product_id": TEST_PRODUCT_ID}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Check schema includes the fields
        if len(data) > 0:
            req = data[0]
            assert "assigned_to" in req or req.get("assigned_to") is not None, "assigned_to field missing"
            # due_date may be empty string but should be present
            assert "due_date" in req, "due_date field missing from response"
            print(f"Requirements include assigned_to and due_date fields")


class TestUATWithAssigneeAndDueDate:
    """Test UAT CRUD with assigned_to array and due_date"""
    
    @pytest.fixture(autouse=True)
    def setup(self, admin_headers):
        """Store headers for use in tests"""
        self.headers = admin_headers
    
    def test_create_uat_with_assignees_and_duedate(self):
        """POST /api/uat with assigned_to array and due_date"""
        test_uat = {
            "title": f"TEST_UAT_Calendar_{uuid.uuid4().hex[:8]}",
            "what_testing": "Testing multi-assignee feature",
            "how_to_test": "Assign multiple people and set due date",
            "expected_result": "Should save correctly",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": ["Tester One", "Tester Two"],
            "due_date": "2026-02-20"
        }
        response = requests.post(f"{BASE_URL}/api/uat", json=test_uat, headers=self.headers)
        assert response.status_code in [200, 201], f"Create UAT failed: {response.status_code} - {response.text}"
        
        data = response.json()
        assert data.get("title") == test_uat["title"]
        assert data.get("assigned_to") == test_uat["assigned_to"], f"UAT assigned_to mismatch: {data.get('assigned_to')}"
        assert data.get("due_date") == test_uat["due_date"], f"UAT due_date mismatch: {data.get('due_date')}"
        
        print(f"Created UAT with assignees and due date: {data.get('id')}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/uat/{data.get('id')}", headers=self.headers)
    
    def test_update_uat_assignees_and_duedate(self):
        """PATCH /api/uat/{id} with assigned_to and due_date update"""
        # Create UAT first
        create_uat = {
            "title": f"TEST_UAT_Update_{uuid.uuid4().hex[:8]}",
            "priority": "P2",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": ["Initial Tester"],
            "due_date": "2026-01-15"
        }
        create_resp = requests.post(f"{BASE_URL}/api/uat", json=create_uat, headers=self.headers)
        assert create_resp.status_code in [200, 201]
        uat_id = create_resp.json().get("id")
        
        # Update
        update_data = {
            "assigned_to": ["New Tester 1", "New Tester 2"],
            "due_date": "2026-04-01"
        }
        update_resp = requests.patch(f"{BASE_URL}/api/uat/{uat_id}", json=update_data, headers=self.headers)
        assert update_resp.status_code == 200, f"Update UAT failed: {update_resp.status_code} - {update_resp.text}"
        
        updated = update_resp.json()
        assert updated.get("assigned_to") == update_data["assigned_to"]
        assert updated.get("due_date") == update_data["due_date"]
        
        print(f"Updated UAT assignees and due date verified: {uat_id}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/uat/{uat_id}", headers=self.headers)


class TestCalendarTasksIntegration:
    """Test that created tasks appear in calendar"""
    
    def test_requirement_appears_in_calendar(self, admin_headers):
        """Created requirement with due_date should appear in my-calendar"""
        # Create requirement with due date
        test_req = {
            "title": f"TEST_CAL_REQ_{uuid.uuid4().hex[:8]}",
            "description": "Should appear in calendar",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": [],  # Unassigned shows for everyone
            "due_date": "2026-03-15"
        }
        create_resp = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=admin_headers)
        assert create_resp.status_code in [200, 201]
        req_id = create_resp.json().get("id")
        
        # Check my-calendar
        cal_resp = requests.get(f"{BASE_URL}/api/my-calendar", headers=admin_headers)
        assert cal_resp.status_code == 200
        tasks = cal_resp.json()
        
        # Find our requirement
        found = next((t for t in tasks if t.get("id") == req_id), None)
        assert found is not None, f"Requirement {req_id} not found in my-calendar"
        assert found.get("type") == "requirement"
        assert found.get("due_date") == "2026-03-15"
        
        print(f"Requirement appears in calendar: {req_id}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)


class TestStakeholdersForAssignee:
    """Test stakeholders endpoint for multi-select dropdown"""
    
    def test_get_stakeholders_for_product(self, admin_headers):
        """GET /api/stakeholders with product_id returns stakeholders for multi-select"""
        response = requests.get(
            f"{BASE_URL}/api/stakeholders", 
            headers=admin_headers,
            params={"product_id": TEST_PRODUCT_ID}
        )
        assert response.status_code == 200, f"Get stakeholders failed: {response.status_code}"
        data = response.json()
        assert isinstance(data, list)
        print(f"Found {len(data)} stakeholders for product")
        if len(data) > 0:
            stakeholder = data[0]
            assert "id" in stakeholder
            assert "name" in stakeholder
            print(f"Stakeholder sample: {stakeholder.get('name')}")


# Cleanup fixture for test data
@pytest.fixture(scope="module", autouse=True)
def cleanup_test_data(admin_headers):
    """Cleanup TEST_ prefixed data after all tests"""
    yield
    # After tests, clean up any remaining test data
    try:
        reqs = requests.get(f"{BASE_URL}/api/requirements", headers=admin_headers, params={"product_id": TEST_PRODUCT_ID})
        if reqs.status_code == 200:
            for r in reqs.json():
                if r.get("title", "").startswith("TEST_"):
                    requests.delete(f"{BASE_URL}/api/requirements/{r['id']}", headers=admin_headers)
        
        uats = requests.get(f"{BASE_URL}/api/uat", headers=admin_headers, params={"product_id": TEST_PRODUCT_ID})
        if uats.status_code == 200:
            for u in uats.json():
                if u.get("title", "").startswith("TEST_"):
                    requests.delete(f"{BASE_URL}/api/uat/{u['id']}", headers=admin_headers)
    except Exception as e:
        print(f"Cleanup error: {e}")
