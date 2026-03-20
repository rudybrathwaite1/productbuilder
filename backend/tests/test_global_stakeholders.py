"""
Test Global Stakeholder Directory Feature
- Admin CRUD for global stakeholders
- Import global stakeholders into products
- Non-admin access control
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestGlobalStakeholderDirectory:
    """Tests for Admin Global Stakeholder CRUD and Import functionality"""

    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "admin",
            "password": "Password123!"
        })
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        return response.json()["token"]

    @pytest.fixture(scope="class")
    def non_admin_token(self):
        """Get non-admin (product manager) authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "amcewen",
            "password": "Password123!"
        })
        assert response.status_code == 200, f"Non-admin login failed: {response.text}"
        return response.json()["token"]

    @pytest.fixture(scope="class")
    def admin_headers(self, admin_token):
        """Return headers with admin auth token"""
        return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}

    @pytest.fixture(scope="class")
    def non_admin_headers(self, non_admin_token):
        """Return headers with non-admin auth token"""
        return {"Authorization": f"Bearer {non_admin_token}", "Content-Type": "application/json"}

    # ---- GET /api/admin/stakeholders ----
    
    def test_get_global_stakeholders_admin(self, admin_headers):
        """Admin can GET global stakeholders"""
        response = requests.get(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"[PASS] GET /api/admin/stakeholders returned {len(data)} stakeholders")

    def test_get_global_stakeholders_non_admin_forbidden(self, non_admin_headers):
        """Non-admin cannot GET global stakeholders"""
        response = requests.get(f"{BASE_URL}/api/admin/stakeholders", headers=non_admin_headers)
        assert response.status_code == 403, f"Expected 403, got {response.status_code}"
        print("[PASS] Non-admin GET /api/admin/stakeholders returns 403")

    def test_get_global_stakeholders_unauthenticated(self):
        """Unauthenticated request returns 403 or 401"""
        response = requests.get(f"{BASE_URL}/api/admin/stakeholders")
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print(f"[PASS] Unauthenticated GET /api/admin/stakeholders returns {response.status_code}")

    # ---- POST /api/admin/stakeholders ----

    def test_create_business_stakeholder(self, admin_headers):
        """Admin can create a business stakeholder"""
        payload = {
            "name": f"TEST_Business_{uuid.uuid4().hex[:6]}",
            "position": "Director",
            "type": "business",
            "email": "test_business@example.com"
        }
        response = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["position"] == payload["position"]
        assert data["type"] == "business"
        assert data["email"] == payload["email"]
        assert "id" in data
        print(f"[PASS] Created business stakeholder: {data['name']}")
        return data["id"]

    def test_create_it_stakeholder(self, admin_headers):
        """Admin can create an IT stakeholder"""
        payload = {
            "name": f"TEST_IT_{uuid.uuid4().hex[:6]}",
            "position": "DevOps Engineer",
            "type": "it",
            "email": "test_it@example.com"
        }
        response = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == payload["name"]
        assert data["type"] == "it"
        print(f"[PASS] Created IT stakeholder: {data['name']}")
        return data["id"]

    def test_create_stakeholder_non_admin_forbidden(self, non_admin_headers):
        """Non-admin cannot create global stakeholder"""
        payload = {"name": "Should Fail", "type": "business"}
        response = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=non_admin_headers, json=payload)
        assert response.status_code == 403
        print("[PASS] Non-admin POST /api/admin/stakeholders returns 403")

    # ---- PATCH /api/admin/stakeholders/{id} ----

    def test_update_global_stakeholder(self, admin_headers):
        """Admin can update a global stakeholder"""
        # First create a stakeholder
        create_payload = {"name": f"TEST_Update_{uuid.uuid4().hex[:6]}", "type": "business"}
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json=create_payload)
        assert create_resp.status_code == 200
        sid = create_resp.json()["id"]

        # Update it
        update_payload = {"name": "TEST_Updated_Name", "position": "Updated Position", "type": "it", "email": "updated@example.com"}
        update_resp = requests.patch(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=admin_headers, json=update_payload)
        assert update_resp.status_code == 200
        updated = update_resp.json()
        assert updated["name"] == "TEST_Updated_Name"
        assert updated["position"] == "Updated Position"
        assert updated["type"] == "it"
        assert updated["email"] == "updated@example.com"
        print(f"[PASS] Updated global stakeholder {sid}")

        # Cleanup
        requests.delete(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=admin_headers)

    def test_update_stakeholder_not_found(self, admin_headers):
        """Update non-existent stakeholder returns 404"""
        response = requests.patch(f"{BASE_URL}/api/admin/stakeholders/nonexistent-id", headers=admin_headers, json={"name": "Test"})
        assert response.status_code == 404
        print("[PASS] PATCH non-existent stakeholder returns 404")

    def test_update_stakeholder_non_admin_forbidden(self, admin_headers, non_admin_headers):
        """Non-admin cannot update global stakeholder"""
        # Create one as admin first
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json={"name": f"TEST_Forbid_{uuid.uuid4().hex[:6]}", "type": "business"})
        sid = create_resp.json()["id"]

        # Try to update as non-admin
        response = requests.patch(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=non_admin_headers, json={"name": "Hacked"})
        assert response.status_code == 403
        print("[PASS] Non-admin PATCH /api/admin/stakeholders returns 403")

        # Cleanup
        requests.delete(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=admin_headers)

    # ---- DELETE /api/admin/stakeholders/{id} ----

    def test_delete_global_stakeholder(self, admin_headers):
        """Admin can delete a global stakeholder"""
        # Create one
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json={"name": f"TEST_Delete_{uuid.uuid4().hex[:6]}", "type": "business"})
        sid = create_resp.json()["id"]

        # Delete it
        delete_resp = requests.delete(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=admin_headers)
        assert delete_resp.status_code == 200
        assert delete_resp.json()["status"] == "deleted"

        # Verify it's gone
        get_resp = requests.get(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers)
        stakeholders = get_resp.json()
        assert not any(s["id"] == sid for s in stakeholders)
        print(f"[PASS] Deleted global stakeholder {sid}")

    def test_delete_stakeholder_not_found(self, admin_headers):
        """Delete non-existent stakeholder returns 404"""
        response = requests.delete(f"{BASE_URL}/api/admin/stakeholders/nonexistent-id", headers=admin_headers)
        assert response.status_code == 404
        print("[PASS] DELETE non-existent stakeholder returns 404")

    def test_delete_stakeholder_non_admin_forbidden(self, admin_headers, non_admin_headers):
        """Non-admin cannot delete global stakeholder"""
        # Create one as admin
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json={"name": f"TEST_NoDelete_{uuid.uuid4().hex[:6]}", "type": "it"})
        sid = create_resp.json()["id"]

        # Try to delete as non-admin
        response = requests.delete(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=non_admin_headers)
        assert response.status_code == 403
        print("[PASS] Non-admin DELETE /api/admin/stakeholders returns 403")

        # Cleanup as admin
        requests.delete(f"{BASE_URL}/api/admin/stakeholders/{sid}", headers=admin_headers)


class TestImportGlobalStakeholders:
    """Tests for importing global stakeholders into a product"""

    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": "admin",
            "password": "Password123!"
        })
        return response.json()["token"]

    @pytest.fixture(scope="class")
    def admin_headers(self, admin_token):
        return {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}

    @pytest.fixture(scope="class")
    def test_product_id(self, admin_headers):
        """Get or create a test product for import testing"""
        # First check existing products
        resp = requests.get(f"{BASE_URL}/api/admin/products", headers=admin_headers)
        products = resp.json()
        if products:
            return products[0]["id"]
        # Create one if none exist
        create_resp = requests.post(f"{BASE_URL}/api/admin/products", headers=admin_headers, json={"name": "Test Product", "description": "For import testing"})
        return create_resp.json()["id"]

    def test_import_global_stakeholders(self, admin_headers, test_product_id):
        """Import global stakeholders into a product"""
        # Create a unique global stakeholder
        unique_name = f"TEST_Import_{uuid.uuid4().hex[:8]}"
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json={
            "name": unique_name,
            "position": "Analyst",
            "type": "business",
            "email": "import@example.com"
        })
        assert create_resp.status_code == 200
        gs_id = create_resp.json()["id"]

        # Import into product
        import_resp = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "product_id": test_product_id,
            "stakeholder_ids": [gs_id]
        })
        assert import_resp.status_code == 200
        data = import_resp.json()
        assert data["imported"] == 1
        assert len(data["stakeholders"]) == 1
        assert data["stakeholders"][0]["name"] == unique_name
        print(f"[PASS] Imported {unique_name} into product {test_product_id}")

        # Cleanup: delete the global stakeholder (product stakeholder will remain)
        requests.delete(f"{BASE_URL}/api/admin/stakeholders/{gs_id}", headers=admin_headers)

    def test_import_duplicate_skipped(self, admin_headers, test_product_id):
        """Importing an already-existing name is skipped (no duplicates)"""
        unique_name = f"TEST_NoDupe_{uuid.uuid4().hex[:8]}"
        
        # Create global stakeholder
        create_resp = requests.post(f"{BASE_URL}/api/admin/stakeholders", headers=admin_headers, json={
            "name": unique_name, "type": "business"
        })
        gs_id = create_resp.json()["id"]

        # Import once
        import_resp1 = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "product_id": test_product_id,
            "stakeholder_ids": [gs_id]
        })
        assert import_resp1.json()["imported"] == 1

        # Import again - should be skipped
        import_resp2 = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "product_id": test_product_id,
            "stakeholder_ids": [gs_id]
        })
        assert import_resp2.status_code == 200
        assert import_resp2.json()["imported"] == 0, "Duplicate should be skipped"
        print(f"[PASS] Duplicate import skipped for {unique_name}")

        # Cleanup
        requests.delete(f"{BASE_URL}/api/admin/stakeholders/{gs_id}", headers=admin_headers)

    def test_import_missing_product_id(self, admin_headers):
        """Import without product_id returns 400"""
        response = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "stakeholder_ids": ["some-id"]
        })
        assert response.status_code == 400
        print("[PASS] Import without product_id returns 400")

    def test_import_missing_stakeholder_ids(self, admin_headers, test_product_id):
        """Import without stakeholder_ids returns 400"""
        response = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "product_id": test_product_id
        })
        assert response.status_code == 400
        print("[PASS] Import without stakeholder_ids returns 400")

    def test_import_nonexistent_stakeholder(self, admin_headers, test_product_id):
        """Importing non-existent stakeholder ID is silently skipped"""
        response = requests.post(f"{BASE_URL}/api/stakeholders/import-global", headers=admin_headers, json={
            "product_id": test_product_id,
            "stakeholder_ids": ["nonexistent-stakeholder-id-12345"]
        })
        assert response.status_code == 200
        assert response.json()["imported"] == 0
        print("[PASS] Import non-existent stakeholder returns 0 imported")


class TestCleanup:
    """Cleanup any test data created during tests"""

    def test_cleanup_test_stakeholders(self):
        """Delete TEST_ prefixed global stakeholders"""
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={"username": "admin", "password": "Password123!"})
        token = login_resp.json()["token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Get all global stakeholders
        get_resp = requests.get(f"{BASE_URL}/api/admin/stakeholders", headers=headers)
        stakeholders = get_resp.json()
        
        # Delete TEST_ prefixed ones
        deleted = 0
        for s in stakeholders:
            if s["name"].startswith("TEST_"):
                requests.delete(f"{BASE_URL}/api/admin/stakeholders/{s['id']}", headers=headers)
                deleted += 1
        
        print(f"[CLEANUP] Deleted {deleted} TEST_ prefixed global stakeholders")
        assert True
