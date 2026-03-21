"""
Test Profile Settings API endpoints:
- PATCH /api/auth/profile - Update user profile (name, email)
- POST /api/auth/change-password - Change user password
- GET /api/auth/preferences - Get user preferences
- PUT /api/auth/preferences - Update user preferences
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestProfileSettings:
    """Profile Settings endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixtures"""
        self.admin_creds = {"username": "admin", "password": "Password123!"}
        self.test_user_creds = {"username": "kdube", "password": "Password123!"}
        
    def get_auth_token(self, username, password):
        """Helper to get auth token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "username": username,
            "password": password
        })
        if response.status_code == 200:
            return response.json().get("token")
        return None
    
    # ==================== Profile Update Tests ====================
    
    def test_update_profile_name(self):
        """Test updating user profile name"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Get current user info
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        original_name = response.json().get("name")
        
        # Update name
        new_name = "TEST_Updated Name"
        response = requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"name": new_name},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Failed to update profile: {response.text}"
        data = response.json()
        assert data["name"] == new_name, f"Name not updated: {data}"
        
        # Verify via GET /auth/me
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        assert response.json()["name"] == new_name
        
        # Restore original name
        requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"name": original_name},
            headers={"Authorization": f"Bearer {token}"}
        )
        print("✓ Profile name update test passed")
    
    def test_update_profile_email(self):
        """Test updating user profile email"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Get current user info
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        original_email = response.json().get("email")
        
        # Update email
        new_email = "test_updated@example.com"
        response = requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"email": new_email},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Failed to update email: {response.text}"
        data = response.json()
        assert data["email"] == new_email, f"Email not updated: {data}"
        
        # Verify via GET /auth/me
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        assert response.json()["email"] == new_email
        
        # Restore original email
        requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"email": original_email or ""},
            headers={"Authorization": f"Bearer {token}"}
        )
        print("✓ Profile email update test passed")
    
    def test_update_profile_both_fields(self):
        """Test updating both name and email"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Get current user info
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        original_data = response.json()
        
        # Update both fields
        response = requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"name": "TEST_Both Fields", "email": "test_both@example.com"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "TEST_Both Fields"
        assert data["email"] == "test_both@example.com"
        
        # Restore original
        requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"name": original_data.get("name", ""), "email": original_data.get("email", "")},
            headers={"Authorization": f"Bearer {token}"}
        )
        print("✓ Profile both fields update test passed")
    
    def test_update_profile_empty_body(self):
        """Test updating profile with empty body returns 400"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        response = requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400, f"Expected 400 for empty body, got {response.status_code}"
        print("✓ Profile empty body validation test passed")
    
    def test_update_profile_requires_auth(self):
        """Test that profile update requires authentication"""
        response = requests.patch(f"{BASE_URL}/api/auth/profile", 
            json={"name": "Unauthorized"}
        )
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("✓ Profile auth requirement test passed")
    
    # ==================== Password Change Tests ====================
    
    def test_change_password_success(self):
        """Test successful password change"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Change password
        response = requests.post(f"{BASE_URL}/api/auth/change-password", 
            json={
                "current_password": "Password123!",
                "new_password": "NewPassword456!"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Failed to change password: {response.text}"
        data = response.json()
        assert data.get("status") == "success" or "success" in str(data).lower()
        
        # Verify new password works
        new_token = self.get_auth_token("kdube", "NewPassword456!")
        assert new_token is not None, "Failed to login with new password"
        
        # Restore original password
        response = requests.post(f"{BASE_URL}/api/auth/change-password", 
            json={
                "current_password": "NewPassword456!",
                "new_password": "Password123!"
            },
            headers={"Authorization": f"Bearer {new_token}"}
        )
        assert response.status_code == 200, "Failed to restore original password"
        print("✓ Password change success test passed")
    
    def test_change_password_wrong_current(self):
        """Test password change with wrong current password"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        response = requests.post(f"{BASE_URL}/api/auth/change-password", 
            json={
                "current_password": "WrongPassword!",
                "new_password": "NewPassword456!"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400, f"Expected 400 for wrong password, got {response.status_code}"
        print("✓ Password wrong current test passed")
    
    def test_change_password_too_short(self):
        """Test password change with too short new password"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        response = requests.post(f"{BASE_URL}/api/auth/change-password", 
            json={
                "current_password": "Password123!",
                "new_password": "12345"  # Less than 6 characters
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400, f"Expected 400 for short password, got {response.status_code}"
        print("✓ Password too short validation test passed")
    
    def test_change_password_requires_auth(self):
        """Test that password change requires authentication"""
        response = requests.post(f"{BASE_URL}/api/auth/change-password", 
            json={
                "current_password": "Password123!",
                "new_password": "NewPassword456!"
            }
        )
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("✓ Password change auth requirement test passed")
    
    # ==================== Preferences Tests ====================
    
    def test_get_preferences_default(self):
        """Test getting user preferences (returns defaults if none set)"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        response = requests.get(f"{BASE_URL}/api/auth/preferences", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200, f"Failed to get preferences: {response.text}"
        data = response.json()
        
        # Check default structure
        assert "theme" in data, "Missing theme field"
        assert "notifications_enabled" in data, "Missing notifications_enabled field"
        assert "email_notifications" in data, "Missing email_notifications field"
        assert "compact_view" in data, "Missing compact_view field"
        print("✓ Get preferences default test passed")
    
    def test_update_preferences_theme(self):
        """Test updating theme preference"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Update to dark theme
        response = requests.put(f"{BASE_URL}/api/auth/preferences", 
            json={
                "theme": "dark",
                "notifications_enabled": True,
                "email_notifications": True,
                "compact_view": False
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200, f"Failed to update preferences: {response.text}"
        data = response.json()
        assert data["theme"] == "dark"
        
        # Verify via GET
        response = requests.get(f"{BASE_URL}/api/auth/preferences", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        assert response.json()["theme"] == "dark"
        
        # Restore to light
        requests.put(f"{BASE_URL}/api/auth/preferences", 
            json={
                "theme": "light",
                "notifications_enabled": True,
                "email_notifications": True,
                "compact_view": False
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        print("✓ Update preferences theme test passed")
    
    def test_update_preferences_notifications(self):
        """Test updating notification preferences"""
        token = self.get_auth_token("kdube", "Password123!")
        assert token is not None, "Failed to get auth token"
        
        # Disable notifications
        response = requests.put(f"{BASE_URL}/api/auth/preferences", 
            json={
                "theme": "light",
                "notifications_enabled": False,
                "email_notifications": False,
                "compact_view": True
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["notifications_enabled"] == False
        assert data["email_notifications"] == False
        assert data["compact_view"] == True
        
        # Verify via GET
        response = requests.get(f"{BASE_URL}/api/auth/preferences", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        prefs = response.json()
        assert prefs["notifications_enabled"] == False
        assert prefs["email_notifications"] == False
        assert prefs["compact_view"] == True
        
        # Restore defaults
        requests.put(f"{BASE_URL}/api/auth/preferences", 
            json={
                "theme": "light",
                "notifications_enabled": True,
                "email_notifications": True,
                "compact_view": False
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        print("✓ Update preferences notifications test passed")
    
    def test_preferences_requires_auth(self):
        """Test that preferences endpoints require authentication"""
        # GET
        response = requests.get(f"{BASE_URL}/api/auth/preferences")
        assert response.status_code in [401, 403], f"GET Expected 401/403, got {response.status_code}"
        
        # PUT
        response = requests.put(f"{BASE_URL}/api/auth/preferences", json={
            "theme": "dark",
            "notifications_enabled": True,
            "email_notifications": True,
            "compact_view": False
        })
        assert response.status_code in [401, 403], f"PUT Expected 401/403, got {response.status_code}"
        print("✓ Preferences auth requirement test passed")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
