#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class CASEnhancementsAPITester:
    def __init__(self, base_url="https://prd-automation-hub.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.feedback_items = []
        self.mapping_rows = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status} - {name}")
        if details:
            print(f"   {details}")
        if success:
            self.tests_passed += 1
        return success

    def test_api_health(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Message: {data.get('message', 'N/A')}"
            return self.log_test("API Health Check", success, details)
        except Exception as e:
            return self.log_test("API Health Check", False, f"Error: {str(e)}")

    def test_create_feedback(self, name, role, category, comment):
        """Test POST /feedback"""
        try:
            payload = {
                "stakeholder_name": name,
                "role": role,
                "category": category,
                "comment": comment
            }
            response = requests.post(f"{self.base_url}/feedback", json=payload, timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                if "id" in data:
                    self.feedback_items.append(data)
                    details += f", Created feedback ID: {data['id'][:8]}..."
                else:
                    success = False
                    details += ", Missing 'id' in response"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test(f"Create Feedback ({category})", success, details)
        except Exception as e:
            return self.log_test(f"Create Feedback ({category})", False, f"Error: {str(e)}")

    def test_get_feedback(self):
        """Test GET /feedback"""
        try:
            response = requests.get(f"{self.base_url}/feedback", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    details += f", Retrieved {len(data)} items"
                    # Verify our created items are there
                    if len(self.feedback_items) > 0:
                        created_ids = [item['id'] for item in self.feedback_items]
                        retrieved_ids = [item['id'] for item in data]
                        found_items = sum(1 for cid in created_ids if cid in retrieved_ids)
                        details += f", Found {found_items}/{len(created_ids)} created items"
                else:
                    success = False
                    details += ", Response is not a list"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test("Get All Feedback", success, details)
        except Exception as e:
            return self.log_test("Get All Feedback", False, f"Error: {str(e)}")

    def test_update_feedback_status(self, feedback_item):
        """Test PATCH /feedback/{id}/status"""
        if not feedback_item:
            return self.log_test("Update Feedback Status", False, "No feedback item to test")
        
        try:
            feedback_id = feedback_item['id']
            statuses = ["In Review", "Resolved", "Open"]
            
            for new_status in statuses:
                payload = {"status": new_status}
                response = requests.patch(
                    f"{self.base_url}/feedback/{feedback_id}/status", 
                    json=payload, 
                    timeout=10
                )
                success = response.status_code == 200
                details = f"Status: {response.status_code}, Update to: {new_status}"
                
                if success:
                    data = response.json()
                    if data.get("status") == new_status:
                        details += " ✓"
                    else:
                        success = False
                        details += f", Got status: {data.get('status')}"
                else:
                    details += f", Response: {response.text[:100]}"
                
                if not self.log_test(f"Status Update ({new_status})", success, details):
                    return False
            
            return True
        except Exception as e:
            return self.log_test("Update Feedback Status", False, f"Error: {str(e)}")

    def test_invalid_status_update(self, feedback_item):
        """Test invalid status update"""
        if not feedback_item:
            return self.log_test("Invalid Status Update", False, "No feedback item to test")
        
        try:
            feedback_id = feedback_item['id']
            payload = {"status": "InvalidStatus"}
            response = requests.patch(
                f"{self.base_url}/feedback/{feedback_id}/status", 
                json=payload, 
                timeout=10
            )
            success = response.status_code == 400
            details = f"Status: {response.status_code} (expected 400)"
            
            return self.log_test("Invalid Status Update", success, details)
        except Exception as e:
            return self.log_test("Invalid Status Update", False, f"Error: {str(e)}")

    def test_feedback_summary(self):
        """Test GET /feedback/summary"""
        try:
            response = requests.get(f"{self.base_url}/feedback/summary", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                if "total" in data and "breakdown" in data:
                    details += f", Total: {data['total']}, Categories: {len(data['breakdown'])}"
                    # Verify totals match
                    breakdown_sum = sum(data['breakdown'].values())
                    if breakdown_sum == data['total']:
                        details += " ✓"
                    else:
                        details += f" (total mismatch: {breakdown_sum} != {data['total']})"
                else:
                    success = False
                    details += ", Missing 'total' or 'breakdown' fields"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test("Feedback Summary", success, details)
        except Exception as e:
            return self.log_test("Feedback Summary", False, f"Error: {str(e)}")

    def test_not_found_feedback(self):
        """Test updating non-existent feedback"""
        try:
            fake_id = "non-existent-id"
            payload = {"status": "Resolved"}
            response = requests.patch(
                f"{self.base_url}/feedback/{fake_id}/status", 
                json=payload, 
                timeout=10
            )
            success = response.status_code == 404
            details = f"Status: {response.status_code} (expected 404)"
            
            return self.log_test("Non-existent Feedback Update", success, details)
        except Exception as e:
            return self.log_test("Non-existent Feedback Update", False, f"Error: {str(e)}")

    # =====================================================
    # MAPPING API TESTS
    # =====================================================
    
    def test_mapping_tabs(self):
        """Test GET /mappings/tabs"""
        try:
            response = requests.get(f"{self.base_url}/mappings/tabs", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                if "tabs" in data and isinstance(data["tabs"], list):
                    tabs = data["tabs"]
                    details += f", Tabs: {tabs}"
                    # After seeding, we expect all tabs or at least some tabs
                    if len(tabs) >= 2:  # At least some tabs present
                        details += " ✓"
                    else:
                        success = False
                        details += ", Too few tabs"
                else:
                    success = False
                    details += ", Missing 'tabs' field or not a list"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test("Get Mapping Tabs", success, details)
        except Exception as e:
            return self.log_test("Get Mapping Tabs", False, f"Error: {str(e)}")

    def test_get_mappings(self, tab="FLSA"):
        """Test GET /mappings/{tab}"""
        try:
            response = requests.get(f"{self.base_url}/mappings/{tab}", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Tab: {tab}"
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    details += f", Retrieved {len(data)} rows"
                    # Verify expected row count (FLSA=105, others=111)
                    expected_count = 105 if tab == "FLSA" else 111
                    if len(data) == expected_count:
                        details += f" (expected {expected_count}) ✓"
                    else:
                        details += f" (expected {expected_count})"
                    
                    # Verify row structure if data exists
                    if data:
                        row = data[0]
                        required_fields = ["id", "tab", "section", "cas_label", "cas_api_field", 
                                         "sf_object", "sf_field", "logic", "enhancement_status"]
                        if all(field in row for field in required_fields):
                            details += ", Structure ✓"
                            # Store some rows for further testing
                            self.mapping_rows.extend(data[:3])  # Store first 3 rows
                        else:
                            missing = [f for f in required_fields if f not in row]
                            details += f", Missing fields: {missing}"
                else:
                    success = False
                    details += ", Response is not a list"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test(f"Get Mappings ({tab})", success, details)
        except Exception as e:
            return self.log_test(f"Get Mappings ({tab})", False, f"Error: {str(e)}")

    def test_create_mapping(self, tab="FLSA"):
        """Test POST /mappings/{tab}"""
        try:
            payload = {
                "section": "Test Section",
                "cas_label": "Test Field",
                "cas_api_field": "test_field_api",
                "sf_object": "Lead",
                "sf_field": "Test_Field__c",
                "logic": "Direct mapping",
                "enhancement_status": "New Enhancement"
            }
            response = requests.post(f"{self.base_url}/mappings/{tab}", json=payload, timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Tab: {tab}"
            
            if success:
                data = response.json()
                if "id" in data and data["tab"] == tab:
                    self.mapping_rows.append(data)
                    details += f", Created row ID: {data['id'][:8]}..."
                    # Verify all fields were set
                    for key, value in payload.items():
                        if data.get(key) != value:
                            success = False
                            details += f", Field '{key}' mismatch"
                            break
                    if success:
                        details += " ✓"
                else:
                    success = False
                    details += ", Missing 'id' or incorrect 'tab'"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test(f"Create Mapping ({tab})", success, details)
        except Exception as e:
            return self.log_test(f"Create Mapping ({tab})", False, f"Error: {str(e)}")

    def test_update_mapping(self, row):
        """Test PATCH /mappings/{row_id}"""
        if not row:
            return self.log_test("Update Mapping", False, "No mapping row to test")
        
        try:
            row_id = row["id"]
            updates = {
                "cas_label": "Updated Test Field",
                "logic": "Updated logic mapping",
                "enhancement_status": "Current"
            }
            response = requests.patch(f"{self.base_url}/mappings/{row_id}", json=updates, timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Row: {row_id[:8]}..."
            
            if success:
                data = response.json()
                # Verify updates were applied
                for key, value in updates.items():
                    if data.get(key) != value:
                        success = False
                        details += f", Update '{key}' failed"
                        break
                if success:
                    details += " ✓"
                    # Update our stored row
                    row.update(updates)
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test("Update Mapping", success, details)
        except Exception as e:
            return self.log_test("Update Mapping", False, f"Error: {str(e)}")

    def test_delete_mapping(self, row):
        """Test DELETE /mappings/{row_id}"""
        if not row:
            return self.log_test("Delete Mapping", False, "No mapping row to test")
        
        try:
            row_id = row["id"]
            response = requests.delete(f"{self.base_url}/mappings/{row_id}", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Row: {row_id[:8]}..."
            
            if success:
                data = response.json()
                if data.get("status") == "deleted":
                    details += " ✓"
                else:
                    success = False
                    details += f", Unexpected response: {data}"
            else:
                details += f", Response: {response.text[:100]}"
                
            return self.log_test("Delete Mapping", success, details)
        except Exception as e:
            return self.log_test("Delete Mapping", False, f"Error: {str(e)}")

    def test_mapping_not_found(self):
        """Test updating/deleting non-existent mapping"""
        try:
            fake_id = "non-existent-mapping-id"
            
            # Test update
            payload = {"cas_label": "Test"}
            response = requests.patch(f"{self.base_url}/mappings/{fake_id}", json=payload, timeout=10)
            update_success = response.status_code == 404
            
            # Test delete
            response = requests.delete(f"{self.base_url}/mappings/{fake_id}", timeout=10)
            delete_success = response.status_code == 404
            
            success = update_success and delete_success
            details = f"Update 404: {update_success}, Delete 404: {delete_success}"
            
            return self.log_test("Non-existent Mapping Operations", success, details)
        except Exception as e:
            return self.log_test("Non-existent Mapping Operations", False, f"Error: {str(e)}")

    def test_mapping_validation(self):
        """Test mapping validation (empty updates)"""
        try:
            if not self.mapping_rows:
                return self.log_test("Mapping Validation", False, "No mapping row to test")
            
            row_id = self.mapping_rows[0]["id"]
            # Try update with no fields
            payload = {}
            response = requests.patch(f"{self.base_url}/mappings/{row_id}", json=payload, timeout=10)
            success = response.status_code == 400
            details = f"Status: {response.status_code} (expected 400 for empty update)"
            
            return self.log_test("Mapping Validation", success, details)
        except Exception as e:
            return self.log_test("Mapping Validation", False, f"Error: {str(e)}")

    def run_comprehensive_test(self):
        """Run all tests"""
        print(f"\n🚀 Starting CAS Enhancements API Tests")
        print(f"📍 Testing against: {self.base_url}")
        print("=" * 60)

        # 1. Health check
        if not self.test_api_health():
            print("❌ API not accessible, stopping tests")
            return False

        # 2. Create sample feedback items
        test_feedback = [
            ("Alice Johnson", "Advisor", "Enhancement", "Great automation feature! Saves a lot of time."),
            ("Bob Smith", "Manager", "Bug", "Found an issue with the reference field mapping."),
            ("Carol Davis", "EA", "Approval", "This looks good to implement."),
            ("David Wilson", "Developer", "Question", "How does this handle edge cases?"),
            ("Eve Brown", "AEA", "Concern", "Worried about data accuracy during migration.")
        ]

        print("\n📝 Testing Feedback Creation...")
        for name, role, category, comment in test_feedback:
            self.test_create_feedback(name, role, category, comment)

        # 3. Test feedback retrieval
        print("\n📋 Testing Feedback Retrieval...")
        self.test_get_feedback()

        # 4. Test feedback status updates
        print("\n🔄 Testing Feedback Status Updates...")
        if self.feedback_items:
            self.test_update_feedback_status(self.feedback_items[0])
            self.test_invalid_status_update(self.feedback_items[0])
        
        # 5. Test feedback summary
        print("\n📊 Testing Feedback Summary...")
        self.test_feedback_summary()

        # 6. Test feedback error cases
        print("\n🚨 Testing Feedback Error Cases...")
        self.test_not_found_feedback()

        # 7. NEW: Test mapping functionality
        print("\n🗺️  Testing Mapping APIs...")
        self.test_mapping_tabs()
        
        # Test all tabs
        tabs = ["FLSA", "CASM", "TXAU", "TXDA"]
        print(f"\n📊 Testing Mapping Data for All Tabs...")
        for tab in tabs:
            self.test_get_mappings(tab)
        
        # Test CRUD operations
        print(f"\n🔧 Testing Mapping CRUD Operations...")
        self.test_create_mapping("FLSA")
        
        if self.mapping_rows:
            # Test update with the first available row
            test_row = next((r for r in self.mapping_rows if r.get("tab") == "FLSA"), None)
            if test_row:
                self.test_update_mapping(test_row)
            
            # Test delete with the created row (should be the last one)
            created_rows = [r for r in self.mapping_rows if r.get("section") == "Test Section"]
            if created_rows:
                self.test_delete_mapping(created_rows[0])
        
        print(f"\n🚨 Testing Mapping Error Cases...")
        self.test_mapping_not_found()
        self.test_mapping_validation()

        # Results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} test(s) failed")
            return False

def main():
    tester = CASEnhancementsAPITester()
    success = tester.run_comprehensive_test()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())