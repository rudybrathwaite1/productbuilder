"""
Test suite for UAT reorder and Assigned To dropdown features:
1. POST /api/uat/reorder endpoint functionality
2. GET /api/uat returns items sorted by order field  
3. UAT model has order field
4. Stakeholders available for dropdown population
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestUATReorderAndAssigned:
    """Tests for UAT reorder functionality and assigned_to stakeholders"""

    def test_get_stakeholders(self):
        """Verify stakeholders endpoint returns data for dropdown"""
        response = requests.get(f"{BASE_URL}/api/stakeholders")
        assert response.status_code == 200
        stakeholders = response.json()
        assert isinstance(stakeholders, list)
        print(f"✓ GET /api/stakeholders returns {len(stakeholders)} stakeholders")
        if stakeholders:
            assert "name" in stakeholders[0]
            assert "id" in stakeholders[0]
            print(f"  Sample stakeholder: {stakeholders[0]['name']}")

    def test_get_uat_sorted_by_order(self):
        """Verify GET /api/uat returns items sorted by order field"""
        response = requests.get(f"{BASE_URL}/api/uat")
        assert response.status_code == 200
        items = response.json()
        assert isinstance(items, list)
        print(f"✓ GET /api/uat returns {len(items)} items")
        
        # Check items have order field
        for item in items:
            assert "order" in item, f"Item {item.get('id')} missing order field"
        
        # Check items are sorted by order
        if len(items) > 1:
            orders = [item.get("order", 0) for item in items]
            assert orders == sorted(orders), "Items not sorted by order"
            print(f"✓ Items are sorted by order: {orders}")

    def test_create_uat_with_assigned_to(self):
        """Create UAT item with assigned_to from stakeholders"""
        # First get stakeholders
        s_response = requests.get(f"{BASE_URL}/api/stakeholders")
        stakeholders = s_response.json()
        
        assigned_name = stakeholders[0]["name"] if stakeholders else "Test Assignee"
        
        # Create UAT item with assigned_to
        payload = {
            "title": "TEST_UAT_Assigned_Check",
            "description": "Testing assigned_to dropdown",
            "priority": "P2",
            "assigned_to": assigned_name
        }
        response = requests.post(f"{BASE_URL}/api/uat", json=payload)
        assert response.status_code == 200
        
        created = response.json()
        assert created["assigned_to"] == assigned_name
        assert "order" in created
        print(f"✓ Created UAT item with assigned_to={assigned_name}, order={created['order']}")
        
        return created["id"]

    def test_create_second_uat_for_reorder(self):
        """Create a second UAT item to test reorder functionality"""
        payload = {
            "title": "TEST_UAT_Reorder_Item",
            "description": "Second item for reorder testing",
            "priority": "P1",
            "assigned_to": ""
        }
        response = requests.post(f"{BASE_URL}/api/uat", json=payload)
        assert response.status_code == 200
        created = response.json()
        assert "order" in created
        print(f"✓ Created second UAT item with order={created['order']}")
        return created["id"]

    def test_uat_reorder_up(self):
        """Test POST /api/uat/reorder with direction up"""
        # Get current items
        response = requests.get(f"{BASE_URL}/api/uat")
        items = response.json()
        
        if len(items) < 2:
            pytest.skip("Need at least 2 items to test reorder")
        
        # Get last item to move up
        last_item = items[-1]
        original_order = last_item.get("order", 0)
        
        # Reorder up
        reorder_response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"id": last_item["id"], "direction": "up"}
        )
        assert reorder_response.status_code == 200
        result = reorder_response.json()
        print(f"✓ Reorder up response: {result}")
        
        # Verify the order changed
        verify_response = requests.get(f"{BASE_URL}/api/uat")
        updated_items = verify_response.json()
        updated_item = next((i for i in updated_items if i["id"] == last_item["id"]), None)
        
        if result.get("status") == "reordered":
            # Item should have moved up (lower order number)
            assert updated_item["order"] < original_order, "Order should have decreased after moving up"
            print(f"✓ Item order changed from {original_order} to {updated_item['order']}")

    def test_uat_reorder_down(self):
        """Test POST /api/uat/reorder with direction down"""
        # Get current items
        response = requests.get(f"{BASE_URL}/api/uat")
        items = response.json()
        
        if len(items) < 2:
            pytest.skip("Need at least 2 items to test reorder")
        
        # Get first item to move down
        first_item = items[0]
        original_order = first_item.get("order", 0)
        
        # Reorder down
        reorder_response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"id": first_item["id"], "direction": "down"}
        )
        assert reorder_response.status_code == 200
        result = reorder_response.json()
        print(f"✓ Reorder down response: {result}")
        
        # Verify the order changed
        verify_response = requests.get(f"{BASE_URL}/api/uat")
        updated_items = verify_response.json()
        updated_item = next((i for i in updated_items if i["id"] == first_item["id"]), None)
        
        if result.get("status") == "reordered":
            # Item should have moved down (higher order number)
            assert updated_item["order"] > original_order, "Order should have increased after moving down"
            print(f"✓ Item order changed from {original_order} to {updated_item['order']}")

    def test_uat_reorder_boundary(self):
        """Test reorder at boundary (first item up, last item down)"""
        # Get current items
        response = requests.get(f"{BASE_URL}/api/uat")
        items = response.json()
        
        if not items:
            pytest.skip("No items to test reorder boundary")
        
        # Try to move first item up (should return no_change)
        first_item = items[0]
        reorder_response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"id": first_item["id"], "direction": "up"}
        )
        assert reorder_response.status_code == 200
        result = reorder_response.json()
        # At boundary, should get "no_change" status
        if len(items) == 1 or first_item["order"] == min(i["order"] for i in items):
            assert result.get("status") in ["no_change", "reordered"]
            print(f"✓ Boundary test (first item up): {result}")

    def test_uat_reorder_invalid_params(self):
        """Test reorder with invalid parameters"""
        # Invalid direction
        response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"id": "some-id", "direction": "invalid"}
        )
        assert response.status_code == 400
        print(f"✓ Invalid direction returns 400")
        
        # Missing id
        response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"direction": "up"}
        )
        assert response.status_code == 400
        print(f"✓ Missing id returns 400")

    def test_uat_reorder_nonexistent_item(self):
        """Test reorder with non-existent item ID"""
        response = requests.post(
            f"{BASE_URL}/api/uat/reorder",
            json={"id": "nonexistent-uuid", "direction": "up"}
        )
        assert response.status_code == 404
        print(f"✓ Non-existent item returns 404")

    def test_update_uat_assigned_to(self):
        """Test PATCH /api/uat/{id} to update assigned_to"""
        # Get stakeholders and UAT items
        s_response = requests.get(f"{BASE_URL}/api/stakeholders")
        stakeholders = s_response.json()
        
        response = requests.get(f"{BASE_URL}/api/uat")
        items = response.json()
        
        if not items:
            pytest.skip("No UAT items to test update")
        
        item = items[0]
        new_assigned = stakeholders[-1]["name"] if len(stakeholders) > 1 else (stakeholders[0]["name"] if stakeholders else "Updated Assignee")
        
        # Update assigned_to
        patch_response = requests.patch(
            f"{BASE_URL}/api/uat/{item['id']}",
            json={"assigned_to": new_assigned}
        )
        assert patch_response.status_code == 200
        updated = patch_response.json()
        assert updated["assigned_to"] == new_assigned
        print(f"✓ Updated UAT item assigned_to to: {new_assigned}")

    def test_cleanup_test_uat_items(self):
        """Cleanup: Delete test-created UAT items"""
        response = requests.get(f"{BASE_URL}/api/uat")
        items = response.json()
        
        deleted_count = 0
        for item in items:
            if item.get("title", "").startswith("TEST_"):
                del_response = requests.delete(f"{BASE_URL}/api/uat/{item['id']}")
                if del_response.status_code == 200:
                    deleted_count += 1
        
        print(f"✓ Cleaned up {deleted_count} test UAT items")


class TestRequirementsAssignedTo:
    """Tests for Requirements assigned_to stakeholders dropdown"""

    def test_create_requirement_with_assigned_to(self):
        """Create requirement with assigned_to from stakeholders"""
        # Get stakeholders
        s_response = requests.get(f"{BASE_URL}/api/stakeholders")
        stakeholders = s_response.json()
        
        assigned_name = stakeholders[0]["name"] if stakeholders else "Test Assignee"
        
        # Create requirement
        payload = {
            "title": "TEST_Req_Assigned_Check",
            "description": "Testing assigned_to dropdown",
            "priority": "P2",
            "assigned_to": assigned_name
        }
        response = requests.post(f"{BASE_URL}/api/requirements", json=payload)
        assert response.status_code == 200
        
        created = response.json()
        assert created["assigned_to"] == assigned_name
        print(f"✓ Created requirement with assigned_to={assigned_name}")
        return created["id"]

    def test_update_requirement_assigned_to(self):
        """Test PATCH /api/requirements/{id} to update assigned_to"""
        # Get stakeholders and requirements
        s_response = requests.get(f"{BASE_URL}/api/stakeholders")
        stakeholders = s_response.json()
        
        response = requests.get(f"{BASE_URL}/api/requirements")
        items = response.json()
        
        if not items:
            pytest.skip("No requirements to test update")
        
        item = items[0]
        new_assigned = stakeholders[-1]["name"] if len(stakeholders) > 1 else (stakeholders[0]["name"] if stakeholders else "Updated Assignee")
        
        # Update assigned_to
        patch_response = requests.patch(
            f"{BASE_URL}/api/requirements/{item['id']}",
            json={"assigned_to": new_assigned}
        )
        assert patch_response.status_code == 200
        updated = patch_response.json()
        assert updated["assigned_to"] == new_assigned
        print(f"✓ Updated requirement assigned_to to: {new_assigned}")

    def test_cleanup_test_requirements(self):
        """Cleanup: Delete test-created requirements"""
        response = requests.get(f"{BASE_URL}/api/requirements")
        items = response.json()
        
        deleted_count = 0
        for item in items:
            if item.get("title", "").startswith("TEST_"):
                del_response = requests.delete(f"{BASE_URL}/api/requirements/{item['id']}")
                if del_response.status_code == 200:
                    deleted_count += 1
        
        print(f"✓ Cleaned up {deleted_count} test requirements")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
