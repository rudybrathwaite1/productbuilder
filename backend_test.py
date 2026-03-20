import requests
import sys
import json
from datetime import datetime

class CASEnhancementsAPITester:
    def __init__(self, base_url="https://fb27f3b4-bd57-498e-8de0-d102c5773493.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_stakeholder_ids = []
        self.created_uat_ids = []
        self.created_gonogo_ids = []

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.base_url}{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   {method} {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json() if response.text else {}
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_dashboard_api(self):
        """Test dashboard metrics endpoint"""
        print("\n=== DASHBOARD API TESTS ===")
        success, data = self.run_test(
            "Dashboard Metrics",
            "GET",
            "/dashboard",
            200
        )
        
        if success:
            # Verify dashboard structure
            required_keys = ['painpoints', 'requirements', 'uat', 'stakeholders', 'feedback', 'mappings', 'gonogo']
            for key in required_keys:
                if key not in data:
                    print(f"❌ Dashboard missing key: {key}")
                    return False
            print("✅ Dashboard structure validated")
            return True
        return False

    def test_stakeholders_crud(self):
        """Test stakeholders CRUD operations"""
        print("\n=== STAKEHOLDERS CRUD TESTS ===")
        
        # GET stakeholders (should start empty or with existing data)
        success, stakeholders = self.run_test("Get Stakeholders", "GET", "/stakeholders", 200)
        if not success:
            return False
        
        # POST - Create stakeholder
        test_stakeholder = {
            "name": "Test Stakeholder",
            "position": "Test Position"
        }
        success, created = self.run_test("Create Stakeholder", "POST", "/stakeholders", 200, test_stakeholder)
        if not success:
            return False
        
        stakeholder_id = created.get('id')
        if not stakeholder_id:
            print("❌ Created stakeholder missing ID")
            return False
        
        self.created_stakeholder_ids.append(stakeholder_id)
        print(f"✅ Created stakeholder with ID: {stakeholder_id}")
        
        # PATCH - Update stakeholder
        update_data = {"position": "Updated Position"}
        success, updated = self.run_test("Update Stakeholder", "PATCH", f"/stakeholders/{stakeholder_id}", 200, update_data)
        if not success:
            return False
        
        if updated.get('position') != "Updated Position":
            print("❌ Stakeholder update failed")
            return False
        
        # DELETE - Remove stakeholder
        success, _ = self.run_test("Delete Stakeholder", "DELETE", f"/stakeholders/{stakeholder_id}", 200)
        if success:
            self.created_stakeholder_ids.remove(stakeholder_id)
        
        return success

    def test_uat_crud(self):
        """Test UAT CRUD operations with status cycling"""
        print("\n=== UAT CRUD TESTS ===")
        
        # GET UAT items
        success, uat_items = self.run_test("Get UAT Items", "GET", "/uat", 200)
        if not success:
            return False
        
        # POST - Create UAT item
        test_uat = {
            "title": "Test UAT Item",
            "description": "Test Description",
            "priority": "P1",
            "assigned_to": "Test User"
        }
        success, created = self.run_test("Create UAT Item", "POST", "/uat", 200, test_uat)
        if not success:
            return False
        
        uat_id = created.get('id')
        if not uat_id:
            print("❌ Created UAT item missing ID")
            return False
        
        self.created_uat_ids.append(uat_id)
        print(f"✅ Created UAT item with ID: {uat_id}")
        
        # Test status cycling: Not Started -> In Progress -> Completed -> Failed
        statuses = ["In Progress", "Completed", "Failed", "Not Started"]
        for status in statuses:
            success, updated = self.run_test(f"Update UAT Status to {status}", "PATCH", f"/uat/{uat_id}", 200, {"status": status})
            if not success:
                return False
            
            if updated.get('status') != status:
                print(f"❌ UAT status not updated to {status}")
                return False
            print(f"✅ UAT status cycling: {status}")
        
        # DELETE - Remove UAT item
        success, _ = self.run_test("Delete UAT Item", "DELETE", f"/uat/{uat_id}", 200)
        if success:
            self.created_uat_ids.remove(uat_id)
        
        return success

    def test_gonogo_voting(self):
        """Test Go/No-Go voting functionality"""
        print("\n=== GO/NO-GO VOTING TESTS ===")
        
        # First create a stakeholder for voting
        test_stakeholder = {
            "name": "Voting Test User",
            "position": "Tester"
        }
        success, stakeholder = self.run_test("Create Stakeholder for Voting", "POST", "/stakeholders", 200, test_stakeholder)
        if not success:
            return False
        
        stakeholder_id = stakeholder.get('id')
        self.created_stakeholder_ids.append(stakeholder_id)
        
        # GET go/no-go votes
        success, votes = self.run_test("Get Go/No-Go Votes", "GET", "/gonogo", 200)
        if not success:
            return False
        
        # POST - Create Go vote
        go_vote = {
            "stakeholder_id": stakeholder_id,
            "stakeholder_name": "Voting Test User",
            "vote": "Go",
            "comment": "Test Go vote"
        }
        success, created_vote = self.run_test("Create Go Vote", "POST", "/gonogo", 200, go_vote)
        if not success:
            return False
        
        vote_id = created_vote.get('id')
        if not vote_id:
            print("❌ Created vote missing ID")
            return False
        
        self.created_gonogo_ids.append(vote_id)
        print(f"✅ Created Go vote with ID: {vote_id}")
        
        # POST - Update vote to No Go (should update existing vote for same stakeholder)
        nogo_vote = {
            "stakeholder_id": stakeholder_id,
            "stakeholder_name": "Voting Test User",
            "vote": "No Go",
            "comment": "Updated to No Go"
        }
        success, updated_vote = self.run_test("Update to No Go Vote", "POST", "/gonogo", 200, nogo_vote)
        if not success:
            return False
        
        # Verify the vote was updated, not created new
        success, all_votes = self.run_test("Verify Vote Update", "GET", "/gonogo", 200)
        if success:
            user_votes = [v for v in all_votes if v.get('stakeholder_id') == stakeholder_id]
            if len(user_votes) != 1:
                print(f"❌ Expected 1 vote for stakeholder, found {len(user_votes)}")
                return False
            if user_votes[0].get('vote') != 'No Go':
                print("❌ Vote was not updated to No Go")
                return False
            print("✅ Vote update working correctly")
        
        return success

    def test_other_endpoints(self):
        """Test other existing endpoints"""
        print("\n=== OTHER ENDPOINTS TESTS ===")
        
        endpoints = [
            ("Pain Points", "/painpoints"),
            ("Requirements", "/requirements"), 
            ("Feedback", "/feedback"),
            ("Mapping Tabs", "/mappings/tabs")
        ]
        
        all_passed = True
        for name, endpoint in endpoints:
            success, _ = self.run_test(f"Get {name}", "GET", endpoint, 200)
            if not success:
                all_passed = False
        
        return all_passed

    def cleanup(self):
        """Clean up created test data"""
        print("\n=== CLEANUP ===")
        
        # Clean up Go/No-Go votes
        for vote_id in self.created_gonogo_ids[:]:
            success, _ = self.run_test(f"Cleanup Vote {vote_id}", "DELETE", f"/gonogo/{vote_id}", 200)
            if success:
                self.created_gonogo_ids.remove(vote_id)
        
        # Clean up UAT items
        for uat_id in self.created_uat_ids[:]:
            success, _ = self.run_test(f"Cleanup UAT {uat_id}", "DELETE", f"/uat/{uat_id}", 200)
            if success:
                self.created_uat_ids.remove(uat_id)
        
        # Clean up stakeholders
        for stakeholder_id in self.created_stakeholder_ids[:]:
            success, _ = self.run_test(f"Cleanup Stakeholder {stakeholder_id}", "DELETE", f"/stakeholders/{stakeholder_id}", 200)
            if success:
                self.created_stakeholder_ids.remove(stakeholder_id)

def main():
    """Run all API tests"""
    print("🚀 Starting CAS Enhancements API Testing")
    print(f"Testing against: https://fb27f3b4-bd57-498e-8de0-d102c5773493.preview.emergentagent.com/api")
    
    tester = CASEnhancementsAPITester()
    
    try:
        # Run all test suites
        tests = [
            tester.test_dashboard_api,
            tester.test_stakeholders_crud,
            tester.test_uat_crud,
            tester.test_gonogo_voting,
            tester.test_other_endpoints
        ]
        
        all_passed = True
        for test in tests:
            if not test():
                all_passed = False
        
        # Print final results
        print(f"\n📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
        
        if all_passed:
            print("✅ All test suites passed!")
        else:
            print("❌ Some tests failed")
        
        return 0 if all_passed else 1
        
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        return 1
    finally:
        tester.cleanup()

if __name__ == "__main__":
    sys.exit(main())