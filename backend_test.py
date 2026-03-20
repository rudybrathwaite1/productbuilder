import requests
import sys
from datetime import datetime

class ProductBuilderAPITester:
    def __init__(self, base_url="https://fb27f3b4-bd57-498e-8de0-d102c5773493.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_user_id = None
        self.created_product_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, description=""):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        if description:
            print(f"   📝 {description}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"   ✅ PASS - Status: {response.status_code}")
                try:
                    return success, response.json() if response.text else {}
                except:
                    return success, {}
            else:
                print(f"   ❌ FAIL - Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   📄 Response: {response.text}")
                except:
                    pass

            return success, response.json() if response.text else {}

        except Exception as e:
            print(f"   ❌ ERROR - {str(e)}")
            return False, {}

    def test_admin_login(self):
        """Test login with admin credentials"""
        print("\n" + "="*60)
        print("🚀 AUTHENTICATION TESTS")
        print("="*60)
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "/api/auth/login",
            200,
            data={"username": "admin", "password": "Password123!"},
            description="Login with admin/Password123! credentials"
        )
        
        if success and 'token' in response:
            self.token = response['token']
            print(f"   🔑 Token received: {self.token[:20]}...")
            return True
        return False

    def test_auth_me(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "/api/auth/me",
            200,
            description="Verify JWT token and get user info"
        )
        return success, response

    def test_admin_users_endpoints(self):
        """Test admin user management endpoints"""
        print("\n" + "="*60)
        print("👥 ADMIN USER MANAGEMENT TESTS")
        print("="*60)
        
        # Get all users
        success, users_data = self.run_test(
            "Get All Users",
            "GET",
            "/api/admin/users",
            200,
            description="Fetch all users in the system"
        )
        
        if not success:
            return False
        
        print(f"   📊 Found {len(users_data)} existing users")
        
        # Create a test user
        test_user_data = {
            "username": f"test_user_{datetime.now().strftime('%H%M%S')}",
            "password": "TestPass123!",
            "name": "Test User",
            "email": "test@example.com",
            "role": "team_member_business"
        }
        
        success, create_response = self.run_test(
            "Create New User",
            "POST",
            "/api/admin/users",
            200,
            data=test_user_data,
            description="Create a new user via admin endpoint"
        )
        
        if success and 'id' in create_response:
            self.created_user_id = create_response['id']
            print(f"   👤 Created user with ID: {self.created_user_id}")
            
            # Update the user
            update_success, _ = self.run_test(
                "Update User",
                "PATCH",
                f"/api/admin/users/{self.created_user_id}",
                200,
                data={"name": "Updated Test User"},
                description="Update user information"
            )
            return update_success
        
        return success

    def test_admin_products_endpoints(self):
        """Test admin product management endpoints"""
        print("\n" + "="*60)
        print("📦 ADMIN PRODUCT MANAGEMENT TESTS")
        print("="*60)
        
        # Get all products
        success, products_data = self.run_test(
            "Get All Products",
            "GET",
            "/api/admin/products",
            200,
            description="Fetch all products in the system"
        )
        
        if not success:
            return False
        
        print(f"   📊 Found {len(products_data)} existing products")
        
        # Create a test product
        test_product_data = {
            "name": f"Test Product {datetime.now().strftime('%H%M%S')}",
            "description": "This is a test product created during API testing"
        }
        
        success, create_response = self.run_test(
            "Create New Product",
            "POST",
            "/api/admin/products",
            200,
            data=test_product_data,
            description="Create a new product via admin endpoint"
        )
        
        if success and 'id' in create_response:
            self.created_product_id = create_response['id']
            print(f"   📦 Created product with ID: {self.created_product_id}")
            
            # Update the product
            update_success, _ = self.run_test(
                "Update Product",
                "PATCH",
                f"/api/admin/products/{self.created_product_id}",
                200,
                data={"description": "Updated test product description"},
                description="Update product information"
            )
            return update_success
        
        return success

    def test_user_product_assignment(self):
        """Test user-product assignment endpoints"""
        print("\n" + "="*60)
        print("🔗 USER-PRODUCT ASSIGNMENT TESTS") 
        print("="*60)
        
        if not self.created_user_id or not self.created_product_id:
            print("   ⚠️  SKIP - No test user or product available for assignment")
            return True
        
        # Assign user to product
        success, _ = self.run_test(
            "Assign User to Product",
            "POST",
            f"/api/admin/products/{self.created_product_id}/users",
            200,
            data={"user_id": self.created_user_id},
            description=f"Assign user {self.created_user_id} to product {self.created_product_id}"
        )
        
        if not success:
            return False
        
        # Get product users
        success, users_data = self.run_test(
            "Get Product Users",
            "GET",
            f"/api/admin/products/{self.created_product_id}/users",
            200,
            description="Get all users assigned to the product"
        )
        
        if success:
            print(f"   👥 Product has {len(users_data)} assigned users")
        
        return success

    def test_my_products_endpoint(self):
        """Test my-products endpoint for regular users"""
        print("\n" + "="*60)
        print("👤 USER PRODUCTS ACCESS TESTS")
        print("="*60)
        
        success, products_data = self.run_test(
            "Get My Products",
            "GET",
            "/api/my-products",
            200,
            description="Get products accessible to current user (admin sees all)"
        )
        
        if success:
            print(f"   📦 User has access to {len(products_data)} products")
            for product in products_data[:3]:  # Show first 3
                print(f"   - {product.get('name', 'Unknown')}")
        
        return success

    def test_additional_endpoints(self):
        """Test additional endpoints for completeness"""
        print("\n" + "="*60)
        print("📋 ADDITIONAL ENDPOINT TESTS")
        print("="*60)
        
        # Test dashboard endpoint
        dashboard_success, _ = self.run_test(
            "Dashboard Stats",
            "GET", 
            "/api/dashboard",
            200,
            description="Get dashboard statistics"
        )
        
        # Test stakeholders endpoint
        stakeholders_success, _ = self.run_test(
            "Get Stakeholders",
            "GET",
            "/api/stakeholders",
            200,
            description="Get all stakeholders"
        )
        
        return dashboard_success and stakeholders_success

    def cleanup_test_data(self):
        """Clean up test data created during testing"""
        print("\n" + "="*60)
        print("🧹 CLEANUP TEST DATA")
        print("="*60)
        
        cleanup_success = True
        
        if self.created_user_id:
            success, _ = self.run_test(
                "Delete Test User",
                "DELETE",
                f"/api/admin/users/{self.created_user_id}",
                200,
                description="Remove test user created during testing"
            )
            cleanup_success &= success
        
        if self.created_product_id:
            success, _ = self.run_test(
                "Delete Test Product", 
                "DELETE",
                f"/api/admin/products/{self.created_product_id}",
                200,
                description="Remove test product created during testing"
            )
            cleanup_success &= success
        
        return cleanup_success

def main():
    print("🎯 Product Builder Multi-Product System API Test Suite")
    print("="*70)
    
    tester = ProductBuilderAPITester()
    
    # Run test sequence
    try:
        # 1. Authentication Tests
        if not tester.test_admin_login():
            print("❌ LOGIN FAILED - Cannot continue testing")
            return 1
        
        # Verify token works
        auth_success, user_data = tester.test_auth_me()
        if auth_success:
            print(f"   👤 Logged in as: {user_data.get('name', 'Unknown')} ({user_data.get('role', 'Unknown')})")
        
        # 2. Admin User Management Tests
        users_test_passed = tester.test_admin_users_endpoints()
        
        # 3. Admin Product Management Tests  
        products_test_passed = tester.test_admin_products_endpoints()
        
        # 4. User-Product Assignment Tests
        assignment_test_passed = tester.test_user_product_assignment()
        
        # 5. My Products Endpoint Test
        my_products_test_passed = tester.test_my_products_endpoint()
        
        # 6. Additional Endpoints
        additional_test_passed = tester.test_additional_endpoints()
        
        # 7. Cleanup
        cleanup_passed = tester.cleanup_test_data()
        
        # Print final results
        print("\n" + "="*70)
        print("🏁 FINAL TEST RESULTS")
        print("="*70)
        print(f"   📊 Tests Run: {tester.tests_run}")
        print(f"   ✅ Tests Passed: {tester.tests_passed}")
        print(f"   ❌ Tests Failed: {tester.tests_run - tester.tests_passed}")
        print(f"   📈 Success Rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
        
        test_categories = [
            ("Authentication", auth_success),
            ("User Management", users_test_passed), 
            ("Product Management", products_test_passed),
            ("User-Product Assignment", assignment_test_passed),
            ("My Products Access", my_products_test_passed),
            ("Additional Endpoints", additional_test_passed),
            ("Cleanup", cleanup_passed)
        ]
        
        print(f"\n   📋 Test Categories:")
        for category, passed in test_categories:
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"   - {category}: {status}")
        
        return 0 if tester.tests_passed == tester.tests_run else 1
        
    except KeyboardInterrupt:
        print("\n⚠️  Testing interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error during testing: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())