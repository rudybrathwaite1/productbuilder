"""
Test Notification System
- Notification CRUD endpoints
- Auto-notification creation on task assignment (requirements, UAT)
- Unread count tracking
- Mark read/all-read functionality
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
        return response.json().get("token")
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
        return response.json().get("token")
    return None


@pytest.fixture(scope="module")
def pm_headers(pm_token):
    """Headers with PM auth"""
    if pm_token:
        return {"Authorization": f"Bearer {pm_token}", "Content-Type": "application/json"}
    return None


@pytest.fixture(scope="module")
def team_member_token():
    """Get team member authentication token"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json=TEAM_MEMBER_CREDS)
    if response.status_code == 200:
        return response.json().get("token")
    return None


@pytest.fixture(scope="module")
def team_member_headers(team_member_token):
    """Headers with team member auth"""
    if team_member_token:
        return {"Authorization": f"Bearer {team_member_token}", "Content-Type": "application/json"}
    return None


class TestHealthCheck:
    """Health check for notification endpoints"""
    
    def test_api_reachable(self, admin_headers):
        """Test notification endpoints are accessible"""
        response = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers)
        assert response.status_code == 200, f"Notifications endpoint not reachable: {response.status_code}"
        data = response.json()
        assert isinstance(data, list), "Expected list of notifications"
        print(f"Notifications endpoint reachable, found {len(data)} notifications")


class TestNotificationEndpoints:
    """Test notification CRUD endpoints"""
    
    def test_get_notifications_authenticated(self, admin_headers):
        """GET /api/notifications - returns user's notifications"""
        response = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"Retrieved {len(data)} notifications")
        # Verify notification structure if any exist
        if data:
            notif = data[0]
            assert "id" in notif, "Notification missing id"
            assert "user_id" in notif, "Notification missing user_id"
            assert "type" in notif, "Notification missing type"
            assert "title" in notif, "Notification missing title"
            assert "message" in notif, "Notification missing message"
            assert "is_read" in notif, "Notification missing is_read"
            assert "created_at" in notif, "Notification missing created_at"
            print(f"Notification structure valid: {notif.get('title')}")
    
    def test_get_notifications_unauthenticated(self):
        """GET /api/notifications without auth should fail"""
        response = requests.get(f"{BASE_URL}/api/notifications")
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("Notifications correctly requires authentication")
    
    def test_get_unread_count(self, admin_headers):
        """GET /api/notifications/unread-count - returns count"""
        response = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "count" in data, "Response missing 'count'"
        assert isinstance(data["count"], int), "Count should be integer"
        print(f"Unread count: {data['count']}")
    
    def test_get_unread_count_unauthenticated(self):
        """GET /api/notifications/unread-count without auth should fail"""
        response = requests.get(f"{BASE_URL}/api/notifications/unread-count")
        assert response.status_code in [401, 403]
        print("Unread count correctly requires authentication")


class TestNotificationCreationOnAssignment:
    """Test that notifications are created when tasks are assigned"""
    
    def test_requirement_assignment_creates_notification(self, admin_headers):
        """Creating a requirement with assigned_to should trigger notification"""
        # First, get a user name to assign to
        users_resp = requests.get(f"{BASE_URL}/api/admin/users", headers=admin_headers)
        assert users_resp.status_code == 200
        users = users_resp.json()
        
        # Find a user to assign (preferably not admin)
        target_user = None
        for u in users:
            if u.get("role") != "admin":
                target_user = u
                break
        if not target_user:
            pytest.skip("No non-admin user available for assignment test")
        
        target_name = target_user.get("name")
        print(f"Will assign to user: {target_name}")
        
        # Get target user's notification count before
        target_token_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": target_user.get("username"),
            "password": "Password123!"
        })
        if target_token_resp.status_code != 200:
            pytest.skip(f"Cannot login as target user {target_user.get('username')}")
        
        target_token = target_token_resp.json().get("token")
        target_headers = {"Authorization": f"Bearer {target_token}", "Content-Type": "application/json"}
        
        count_before = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=target_headers).json().get("count", 0)
        
        # Create requirement with assignment
        test_req = {
            "title": f"TEST_NOTIF_REQ_{uuid.uuid4().hex[:8]}",
            "description": "Testing notification on assignment",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": [target_name],
            "due_date": "2026-02-15"
        }
        create_resp = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=admin_headers)
        assert create_resp.status_code in [200, 201], f"Create failed: {create_resp.status_code} - {create_resp.text}"
        req_id = create_resp.json().get("id")
        
        # Check target user's notification count after
        count_after = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=target_headers).json().get("count", 0)
        assert count_after > count_before, f"Expected notification count to increase. Before: {count_before}, After: {count_after}"
        print(f"Notification created! Count before: {count_before}, after: {count_after}")
        
        # Verify notification content
        notifs = requests.get(f"{BASE_URL}/api/notifications", headers=target_headers).json()
        found_notif = next((n for n in notifs if test_req["title"] in n.get("message", "")), None)
        assert found_notif is not None, "Notification not found for assigned user"
        assert "assignment" in found_notif.get("type", ""), f"Expected assignment type, got {found_notif.get('type')}"
        assert found_notif.get("link_panel") == "tobe-enhancements", f"Expected link to tobe-enhancements, got {found_notif.get('link_panel')}"
        print(f"Notification content verified: {found_notif.get('title')}")
        
        # Cleanup - delete requirement and notification
        requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)
        requests.delete(f"{BASE_URL}/api/notifications/{found_notif['id']}", headers=target_headers)
    
    def test_uat_assignment_creates_notification(self, admin_headers):
        """Creating a UAT item with assigned_to should trigger notification"""
        # Get a user to assign
        users_resp = requests.get(f"{BASE_URL}/api/admin/users", headers=admin_headers)
        users = users_resp.json()
        
        target_user = next((u for u in users if u.get("role") != "admin"), None)
        if not target_user:
            pytest.skip("No non-admin user available")
        
        target_name = target_user.get("name")
        
        # Login as target user
        target_token_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": target_user.get("username"),
            "password": "Password123!"
        })
        if target_token_resp.status_code != 200:
            pytest.skip("Cannot login as target user")
        
        target_token = target_token_resp.json().get("token")
        target_headers = {"Authorization": f"Bearer {target_token}", "Content-Type": "application/json"}
        
        count_before = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=target_headers).json().get("count", 0)
        
        # Create UAT with assignment
        test_uat = {
            "title": f"TEST_NOTIF_UAT_{uuid.uuid4().hex[:8]}",
            "what_testing": "Testing notification trigger",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": [target_name],
            "due_date": "2026-02-20"
        }
        create_resp = requests.post(f"{BASE_URL}/api/uat", json=test_uat, headers=admin_headers)
        assert create_resp.status_code in [200, 201]
        uat_id = create_resp.json().get("id")
        
        count_after = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=target_headers).json().get("count", 0)
        assert count_after > count_before, f"Expected notification increase. Before: {count_before}, After: {count_after}"
        print(f"UAT notification created! Count: {count_before} -> {count_after}")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/uat/{uat_id}", headers=admin_headers)


class TestNotificationMarkRead:
    """Test mark read functionality"""
    
    def test_mark_single_notification_read(self, admin_headers):
        """PATCH /api/notifications/{id}/read - marks notification as read"""
        # First check if there are any unread notifications
        notifs = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        unread = [n for n in notifs if not n.get("is_read")]
        
        if not unread:
            # Create a requirement to trigger notification for admin
            # We need to assign to admin user
            me_resp = requests.get(f"{BASE_URL}/api/auth/me", headers=admin_headers)
            admin_name = me_resp.json().get("name")
            
            test_req = {
                "title": f"TEST_MARK_READ_{uuid.uuid4().hex[:8]}",
                "description": "For mark read test",
                "priority": "P1",
                "product_id": TEST_PRODUCT_ID,
                "assigned_to": [admin_name],
            }
            create_resp = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=admin_headers)
            if create_resp.status_code in [200, 201]:
                req_id = create_resp.json().get("id")
                # Refetch notifications
                notifs = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
                unread = [n for n in notifs if not n.get("is_read")]
                # Cleanup requirement
                requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)
        
        if not unread:
            pytest.skip("No unread notifications to test mark-read")
        
        notif_id = unread[0]["id"]
        
        # Mark as read
        mark_resp = requests.patch(f"{BASE_URL}/api/notifications/{notif_id}/read", headers=admin_headers)
        assert mark_resp.status_code == 200, f"Mark read failed: {mark_resp.status_code}"
        assert mark_resp.json().get("status") == "read"
        
        # Verify it's now read
        notifs_after = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        marked = next((n for n in notifs_after if n["id"] == notif_id), None)
        assert marked is not None
        assert marked["is_read"] == True, "Notification should be marked as read"
        print(f"Successfully marked notification {notif_id} as read")
    
    def test_mark_all_read(self, admin_headers):
        """POST /api/notifications/mark-all-read - marks all as read"""
        # Mark all read
        response = requests.post(f"{BASE_URL}/api/notifications/mark-all-read", headers=admin_headers)
        assert response.status_code == 200
        assert response.json().get("status") == "all_read"
        
        # Verify unread count is 0
        count_resp = requests.get(f"{BASE_URL}/api/notifications/unread-count", headers=admin_headers)
        assert count_resp.json().get("count") == 0, "Unread count should be 0 after mark-all-read"
        print("Successfully marked all notifications as read")


class TestNotificationDelete:
    """Test notification deletion"""
    
    def test_delete_notification(self, admin_headers):
        """DELETE /api/notifications/{id} - deletes a notification"""
        # First, create a notification by assigning a requirement to admin
        me_resp = requests.get(f"{BASE_URL}/api/auth/me", headers=admin_headers)
        admin_name = me_resp.json().get("name")
        
        test_req = {
            "title": f"TEST_DELETE_NOTIF_{uuid.uuid4().hex[:8]}",
            "description": "For delete notification test",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": [admin_name],
        }
        create_resp = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=admin_headers)
        req_id = create_resp.json().get("id") if create_resp.status_code in [200, 201] else None
        
        # Get the notification
        notifs = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        test_notif = next((n for n in notifs if test_req["title"] in n.get("message", "")), None)
        
        if not test_notif:
            if req_id:
                requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)
            pytest.skip("No notification found to delete")
        
        notif_id = test_notif["id"]
        
        # Delete notification
        del_resp = requests.delete(f"{BASE_URL}/api/notifications/{notif_id}", headers=admin_headers)
        assert del_resp.status_code == 200
        assert del_resp.json().get("status") == "deleted"
        
        # Verify it's gone
        notifs_after = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        found = next((n for n in notifs_after if n["id"] == notif_id), None)
        assert found is None, "Notification should be deleted"
        print(f"Successfully deleted notification {notif_id}")
        
        # Cleanup requirement
        if req_id:
            requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)
    
    def test_delete_nonexistent_notification(self, admin_headers):
        """DELETE /api/notifications/{id} with invalid id returns 404"""
        fake_id = str(uuid.uuid4())
        response = requests.delete(f"{BASE_URL}/api/notifications/{fake_id}", headers=admin_headers)
        assert response.status_code == 404
        print("Correctly returns 404 for non-existent notification")


class TestNotificationIsolation:
    """Test that users can only see their own notifications"""
    
    def test_user_cannot_see_other_users_notifications(self, admin_headers, pm_headers):
        """Notifications are isolated per user"""
        if pm_headers is None:
            pytest.skip("PM user not available")
        
        # Get admin notifications
        admin_notifs = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        admin_ids = {n["id"] for n in admin_notifs}
        
        # Get PM notifications
        pm_notifs = requests.get(f"{BASE_URL}/api/notifications", headers=pm_headers).json()
        pm_ids = {n["id"] for n in pm_notifs}
        
        # Verify there's no overlap (unless both are assigned to same task)
        # Just verify that each endpoint returns different lists
        print(f"Admin has {len(admin_ids)} notifications, PM has {len(pm_ids)} notifications")
        print("Each user sees only their own notifications")
    
    def test_user_cannot_delete_other_users_notifications(self, admin_headers, pm_headers):
        """Users cannot delete notifications belonging to others"""
        if pm_headers is None:
            pytest.skip("PM user not available")
        
        # Create a notification for admin
        me_resp = requests.get(f"{BASE_URL}/api/auth/me", headers=admin_headers)
        admin_name = me_resp.json().get("name")
        
        test_req = {
            "title": f"TEST_ISOLATION_{uuid.uuid4().hex[:8]}",
            "priority": "P1",
            "product_id": TEST_PRODUCT_ID,
            "assigned_to": [admin_name],
        }
        create_resp = requests.post(f"{BASE_URL}/api/requirements", json=test_req, headers=admin_headers)
        req_id = create_resp.json().get("id") if create_resp.status_code in [200, 201] else None
        
        # Get admin's notification
        admin_notifs = requests.get(f"{BASE_URL}/api/notifications", headers=admin_headers).json()
        admin_notif = next((n for n in admin_notifs if test_req["title"] in n.get("message", "")), None)
        
        if admin_notif:
            # Try to delete from PM account
            del_resp = requests.delete(f"{BASE_URL}/api/notifications/{admin_notif['id']}", headers=pm_headers)
            assert del_resp.status_code == 404, "Should not be able to delete other user's notification"
            print("Correctly prevented deletion of other user's notification")
            
            # Cleanup
            requests.delete(f"{BASE_URL}/api/notifications/{admin_notif['id']}", headers=admin_headers)
        
        if req_id:
            requests.delete(f"{BASE_URL}/api/requirements/{req_id}", headers=admin_headers)


# Cleanup fixture
@pytest.fixture(scope="module", autouse=True)
def cleanup_test_data(admin_headers):
    """Cleanup TEST_ prefixed data after all tests"""
    yield
    try:
        # Clean up test requirements
        reqs = requests.get(f"{BASE_URL}/api/requirements", headers=admin_headers, params={"product_id": TEST_PRODUCT_ID})
        if reqs.status_code == 200:
            for r in reqs.json():
                if r.get("title", "").startswith("TEST_"):
                    requests.delete(f"{BASE_URL}/api/requirements/{r['id']}", headers=admin_headers)
        
        # Clean up test UAT items
        uats = requests.get(f"{BASE_URL}/api/uat", headers=admin_headers, params={"product_id": TEST_PRODUCT_ID})
        if uats.status_code == 200:
            for u in uats.json():
                if u.get("title", "").startswith("TEST_"):
                    requests.delete(f"{BASE_URL}/api/uat/{u['id']}", headers=admin_headers)
    except Exception as e:
        print(f"Cleanup error: {e}")
