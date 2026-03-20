"""
Backend API Tests for Product Builder PLM - Modular Architecture
Tests all major endpoints after refactoring from monolithic server.py
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
ADMIN_USER = "admin"
ADMIN_PASS = "Password123!"
TEAM_USER = "kdube"
TEAM_PASS = "Password123!"

# Known product ID for testing
TEST_PRODUCT_ID = "590d8bc2-5c05-451f-99d2-b001572ea7d2"


class TestAuthEndpoints:
    """Authentication endpoint tests"""
    
    def test_api_root(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["message"] == "Product Builder API"
        print("✓ API root endpoint working")
    
    def test_admin_login_success(self):
        """Test admin login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert data["user"]["username"] == ADMIN_USER
        assert data["user"]["role"] == "admin"
        print(f"✓ Admin login successful, user_id: {data['user']['id']}")
    
    def test_team_member_login_success(self):
        """Test team member login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": TEAM_USER,
            "password": TEAM_PASS
        })
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert data["user"]["username"] == TEAM_USER
        print(f"✓ Team member login successful, role: {data['user']['role']}")
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "invalid_user",
            "password": "wrong_password"
        })
        assert response.status_code == 401
        print("✓ Invalid credentials correctly rejected")
    
    def test_auth_me_endpoint(self):
        """Test /auth/me endpoint with valid token"""
        # First login to get token
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        token = login_resp.json()["token"]
        
        # Test /auth/me
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == ADMIN_USER
        print("✓ /auth/me endpoint working")


class TestAdminEndpoints:
    """Admin management endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_users(self):
        """Test GET /api/admin/users - list all users"""
        response = requests.get(f"{BASE_URL}/api/admin/users", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        # Verify admin user exists
        admin_found = any(u["username"] == "admin" for u in data)
        assert admin_found, "Admin user should be in the list"
        print(f"✓ GET /api/admin/users returned {len(data)} users")
    
    def test_get_products(self):
        """Test GET /api/admin/products - list all products"""
        response = requests.get(f"{BASE_URL}/api/admin/products", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/admin/products returned {len(data)} products")
    
    def test_get_global_stakeholders(self):
        """Test GET /api/admin/stakeholders - list global stakeholders"""
        response = requests.get(f"{BASE_URL}/api/admin/stakeholders", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/admin/stakeholders returned {len(data)} global stakeholders")
    
    def test_admin_endpoints_require_auth(self):
        """Test that admin endpoints require authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/users")
        assert response.status_code in [401, 403]
        print("✓ Admin endpoints correctly require authentication")
    
    def test_admin_endpoints_require_admin_role(self):
        """Test that admin endpoints require admin role"""
        # Login as team member
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": TEAM_USER,
            "password": TEAM_PASS
        })
        team_token = login_resp.json()["token"]
        
        response = requests.get(f"{BASE_URL}/api/admin/users", headers={
            "Authorization": f"Bearer {team_token}"
        })
        assert response.status_code == 403
        print("✓ Admin endpoints correctly require admin role")


class TestRequirementsEndpoints:
    """Requirements CRUD endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_requirements_with_product_id(self):
        """Test GET /api/requirements with product_id filter"""
        response = requests.get(
            f"{BASE_URL}/api/requirements",
            params={"product_id": TEST_PRODUCT_ID},
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Verify we get 15 items for CAS Enhancements product
        assert len(data) >= 10, f"Expected at least 10 requirements, got {len(data)}"
        print(f"✓ GET /api/requirements?product_id={TEST_PRODUCT_ID} returned {len(data)} items")
        
        # Verify all items belong to the correct product
        for req in data:
            assert req.get("product_id") == TEST_PRODUCT_ID
    
    def test_get_requirements_without_filter(self):
        """Test GET /api/requirements without filter"""
        response = requests.get(f"{BASE_URL}/api/requirements", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/requirements (all) returned {len(data)} items")


class TestUATEndpoints:
    """UAT CRUD endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_uat_items(self):
        """Test GET /api/uat - list UAT items"""
        response = requests.get(f"{BASE_URL}/api/uat", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/uat returned {len(data)} items")
    
    def test_get_uat_with_product_filter(self):
        """Test GET /api/uat with product_id filter"""
        response = requests.get(
            f"{BASE_URL}/api/uat",
            params={"product_id": TEST_PRODUCT_ID},
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/uat?product_id={TEST_PRODUCT_ID} returned {len(data)} items")


class TestMilestonesEndpoints:
    """Milestones endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_milestones(self):
        """Test GET /api/milestones - list milestones"""
        response = requests.get(f"{BASE_URL}/api/milestones", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/milestones returned {len(data)} items")


class TestStakeholdersEndpoints:
    """Stakeholders endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_stakeholders(self):
        """Test GET /api/stakeholders - list stakeholders"""
        response = requests.get(f"{BASE_URL}/api/stakeholders", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/stakeholders returned {len(data)} items")


class TestDashboardEndpoints:
    """Dashboard endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_dashboard(self):
        """Test GET /api/dashboard - get dashboard stats"""
        response = requests.get(f"{BASE_URL}/api/dashboard", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        
        # Verify dashboard structure
        assert "painpoints" in data
        assert "requirements" in data
        assert "uat" in data
        assert "stakeholders" in data
        assert "feedback" in data
        assert "milestones" in data
        assert "gonogo" in data
        
        # Verify nested structure
        assert "total" in data["painpoints"]
        assert "completed" in data["painpoints"]
        assert "total" in data["requirements"]
        assert "completed" in data["requirements"]
        
        print(f"✓ GET /api/dashboard returned valid stats")
        print(f"  - Requirements: {data['requirements']['completed']}/{data['requirements']['total']}")
        print(f"  - UAT: {data['uat']['completed']}/{data['uat']['total']}")
        print(f"  - Milestones: {data['milestones']['completed']}/{data['milestones']['total']}")
    
    def test_get_dashboard_with_product_filter(self):
        """Test GET /api/dashboard with product_id filter"""
        response = requests.get(
            f"{BASE_URL}/api/dashboard",
            params={"product_id": TEST_PRODUCT_ID},
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "requirements" in data
        print(f"✓ GET /api/dashboard?product_id={TEST_PRODUCT_ID} returned valid stats")


class TestCalendarEndpoints:
    """Calendar endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_my_calendar(self):
        """Test GET /api/my-calendar - get tasks for logged-in user"""
        response = requests.get(f"{BASE_URL}/api/my-calendar", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        
        # Verify task structure if any tasks exist
        if len(data) > 0:
            task = data[0]
            assert "id" in task
            assert "type" in task
            assert "title" in task
            assert "due_date" in task
            assert "product_name" in task
        
        print(f"✓ GET /api/my-calendar returned {len(data)} tasks")
    
    def test_my_calendar_requires_auth(self):
        """Test that /api/my-calendar requires authentication"""
        response = requests.get(f"{BASE_URL}/api/my-calendar")
        assert response.status_code in [401, 403]
        print("✓ /api/my-calendar correctly requires authentication")


class TestNotificationsEndpoints:
    """Notifications endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get admin token for authenticated requests"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        self.admin_token = login_resp.json()["token"]
        self.headers = {"Authorization": f"Bearer {self.admin_token}"}
    
    def test_get_notifications(self):
        """Test GET /api/notifications - get user notifications"""
        response = requests.get(f"{BASE_URL}/api/notifications", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/notifications returned {len(data)} notifications")
    
    def test_get_unread_count(self):
        """Test GET /api/notifications/unread-count"""
        response = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=self.headers)
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        print(f"✓ GET /api/notifications/unread-count returned count: {data['count']}")
    
    def test_notifications_require_auth(self):
        """Test that notifications endpoints require authentication"""
        response = requests.get(f"{BASE_URL}/api/notifications")
        assert response.status_code in [401, 403]
        print("✓ /api/notifications correctly requires authentication")


class TestMyProductsEndpoint:
    """My Products endpoint tests"""
    
    def test_my_products_admin(self):
        """Test GET /api/my-products for admin user"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": ADMIN_USER,
            "password": ADMIN_PASS
        })
        token = login_resp.json()["token"]
        
        response = requests.get(f"{BASE_URL}/api/my-products", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/my-products (admin) returned {len(data)} products")
    
    def test_my_products_team_member(self):
        """Test GET /api/my-products for team member"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": TEAM_USER,
            "password": TEAM_PASS
        })
        token = login_resp.json()["token"]
        
        response = requests.get(f"{BASE_URL}/api/my-products", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET /api/my-products (team member) returned {len(data)} products")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
