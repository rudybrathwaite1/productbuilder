"""
CAS Enhancements PRD - Full API Regression Tests
Tests all major endpoints: Dashboard, Milestones, Stakeholders, Pain Points, 
Requirements, UAT, Go/No-Go, Mappings, Feedback, Process Flow
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestCoreAPI:
    """Test core API health and dashboard"""
    
    def test_api_root(self):
        """Test API root endpoint returns success"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "CAS Enhancements PRD API" in data["message"]
        print("✓ API root endpoint working")

    def test_dashboard_endpoint(self):
        """Test dashboard returns aggregated data"""
        response = requests.get(f"{BASE_URL}/api/dashboard")
        assert response.status_code == 200
        data = response.json()
        # Verify all expected dashboard fields
        assert "painpoints" in data
        assert "requirements" in data
        assert "uat" in data
        assert "stakeholders" in data
        assert "milestones" in data
        assert "gonogo" in data
        assert "feedback" in data
        # Verify milestone sub-fields
        assert "total" in data["milestones"]
        assert "completed" in data["milestones"]
        assert "in_progress" in data["milestones"]
        assert "delayed" in data["milestones"]
        print(f"✓ Dashboard: {data['milestones']['completed']}/{data['milestones']['total']} milestones completed")


class TestMilestones:
    """Test Milestones CRUD and reorder"""
    
    def test_get_milestones(self):
        """Test milestones list endpoint"""
        response = requests.get(f"{BASE_URL}/api/milestones")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            milestone = data[0]
            assert "id" in milestone
            assert "title" in milestone
            assert "status" in milestone
            assert "target_start" in milestone
            assert "target_end" in milestone
            # Verify status is one of the allowed values
            allowed_statuses = ["Not Started", "On Time", "At Risk", "Off Track", "Completed"]
            assert milestone["status"] in allowed_statuses, f"Status '{milestone['status']}' not in allowed: {allowed_statuses}"
        print(f"✓ Milestones: Retrieved {len(data)} milestones")

    def test_create_and_delete_milestone(self):
        """Test creating and deleting a milestone"""
        # Create
        payload = {
            "title": "TEST_Milestone_Regression",
            "target_start": "2026-06-01",
            "target_end": "2026-06-15",
            "status": "Not Started"
        }
        response = requests.post(f"{BASE_URL}/api/milestones", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == payload["title"]
        assert "id" in data
        milestone_id = data["id"]
        print(f"✓ Created milestone: {milestone_id}")
        
        # Delete
        delete_response = requests.delete(f"{BASE_URL}/api/milestones/{milestone_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted milestone: {milestone_id}")

    def test_milestone_reorder_endpoint(self):
        """Test milestones reorder endpoint exists"""
        # Get current milestones
        response = requests.get(f"{BASE_URL}/api/milestones")
        milestones = response.json()
        if len(milestones) >= 2:
            reorder_data = {"items": [{"id": m["id"], "order": i} for i, m in enumerate(milestones)]}
            reorder_response = requests.post(f"{BASE_URL}/api/milestones/reorder", json=reorder_data)
            assert reorder_response.status_code == 200
            print("✓ Milestones reorder endpoint working")


class TestStakeholders:
    """Test Stakeholders CRUD"""
    
    def test_get_stakeholders(self):
        """Test stakeholders list endpoint"""
        response = requests.get(f"{BASE_URL}/api/stakeholders")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            stakeholder = data[0]
            assert "id" in stakeholder
            assert "name" in stakeholder
            # Check type field for business/IT classification
            if "type" in stakeholder:
                assert stakeholder["type"] in ["business", "it"]
        print(f"✓ Stakeholders: Retrieved {len(data)} stakeholders")

    def test_create_and_delete_stakeholder(self):
        """Test creating and deleting a stakeholder"""
        payload = {
            "name": "TEST_Stakeholder_Regression",
            "position": "Test Position",
            "type": "business"
        }
        response = requests.post(f"{BASE_URL}/api/stakeholders", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == payload["name"]
        stakeholder_id = data["id"]
        print(f"✓ Created stakeholder: {stakeholder_id}")
        
        # Delete
        delete_response = requests.delete(f"{BASE_URL}/api/stakeholders/{stakeholder_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted stakeholder: {stakeholder_id}")


class TestPainPoints:
    """Test Pain Points CRUD"""
    
    def test_get_painpoints(self):
        """Test pain points list endpoint"""
        response = requests.get(f"{BASE_URL}/api/painpoints")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            pp = data[0]
            assert "id" in pp
            assert "title" in pp
            assert "description" in pp
            assert "status" in pp
        print(f"✓ Pain Points: Retrieved {len(data)} pain points")

    def test_create_update_delete_painpoint(self):
        """Test full CRUD for pain points"""
        # Create
        payload = {"title": "TEST_PainPoint_Regression", "description": "Test description"}
        response = requests.post(f"{BASE_URL}/api/painpoints", json=payload)
        assert response.status_code == 200
        data = response.json()
        pp_id = data["id"]
        print(f"✓ Created pain point: {pp_id}")
        
        # Update
        update_payload = {"title": "TEST_PainPoint_Updated"}
        update_response = requests.patch(f"{BASE_URL}/api/painpoints/{pp_id}", json=update_payload)
        assert update_response.status_code == 200
        assert update_response.json()["title"] == "TEST_PainPoint_Updated"
        print(f"✓ Updated pain point: {pp_id}")
        
        # Delete
        delete_response = requests.delete(f"{BASE_URL}/api/painpoints/{pp_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted pain point: {pp_id}")


class TestRequirements:
    """Test Requirements CRUD"""
    
    def test_get_requirements(self):
        """Test requirements list endpoint"""
        response = requests.get(f"{BASE_URL}/api/requirements")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Requirements: Retrieved {len(data)} requirements")

    def test_create_and_delete_requirement(self):
        """Test creating and deleting a requirement"""
        payload = {
            "title": "TEST_Requirement_Regression",
            "description": "Test description",
            "priority": "P1"
        }
        response = requests.post(f"{BASE_URL}/api/requirements", json=payload)
        assert response.status_code == 200
        data = response.json()
        req_id = data["id"]
        print(f"✓ Created requirement: {req_id}")
        
        delete_response = requests.delete(f"{BASE_URL}/api/requirements/{req_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted requirement: {req_id}")


class TestUAT:
    """Test UAT Items CRUD"""
    
    def test_get_uat_items(self):
        """Test UAT items list endpoint"""
        response = requests.get(f"{BASE_URL}/api/uat")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            item = data[0]
            assert "id" in item
            assert "title" in item
            # Verify tester_name field exists (required feature)
            assert "tester_name" in item
        print(f"✓ UAT: Retrieved {len(data)} UAT items")

    def test_create_and_delete_uat_item(self):
        """Test creating and deleting a UAT item"""
        payload = {
            "title": "TEST_UAT_Regression",
            "description": "Test UAT description",
            "priority": "P1"
        }
        response = requests.post(f"{BASE_URL}/api/uat", json=payload)
        assert response.status_code == 200
        data = response.json()
        uat_id = data["id"]
        print(f"✓ Created UAT item: {uat_id}")
        
        delete_response = requests.delete(f"{BASE_URL}/api/uat/{uat_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted UAT item: {uat_id}")


class TestGoNoGo:
    """Test Go/No-Go voting"""
    
    def test_get_gonogo_votes(self):
        """Test Go/No-Go votes list endpoint"""
        response = requests.get(f"{BASE_URL}/api/gonogo")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            vote = data[0]
            assert "id" in vote
            assert "stakeholder_name" in vote
            assert "vote" in vote
            # Vote should be Go or No Go
            assert vote["vote"] in ["Go", "No Go"]
        print(f"✓ Go/No-Go: Retrieved {len(data)} votes")

    def test_create_and_delete_vote(self):
        """Test creating and deleting a vote"""
        # First create a test stakeholder
        stakeholder_payload = {"name": "TEST_Voter_Regression", "type": "business"}
        stakeholder_response = requests.post(f"{BASE_URL}/api/stakeholders", json=stakeholder_payload)
        stakeholder_id = stakeholder_response.json()["id"]
        
        # Create vote
        vote_payload = {
            "stakeholder_id": stakeholder_id,
            "stakeholder_name": "TEST_Voter_Regression",
            "vote": "Go",
            "comment": "Test comment"
        }
        response = requests.post(f"{BASE_URL}/api/gonogo", json=vote_payload)
        assert response.status_code == 200
        data = response.json()
        vote_id = data["id"]
        print(f"✓ Created Go/No-Go vote: {vote_id}")
        
        # Delete vote and stakeholder
        requests.delete(f"{BASE_URL}/api/gonogo/{vote_id}")
        requests.delete(f"{BASE_URL}/api/stakeholders/{stakeholder_id}")
        print(f"✓ Cleaned up test vote and stakeholder")


class TestMappings:
    """Test Field Mappings with Program Filter"""
    
    def test_get_programs(self):
        """Test programs endpoint returns PTCAS, OTCAS, CSDCAS"""
        response = requests.get(f"{BASE_URL}/api/mappings/programs")
        assert response.status_code == 200
        data = response.json()
        assert "programs" in data
        assert "program_tabs" in data
        # Verify all 3 programs exist
        assert "PTCAS" in data["programs"]
        assert "OTCAS" in data["programs"]
        assert "CSDCAS" in data["programs"]
        # Verify CSDCAS has no FLMI tab (key requirement)
        assert "FLMI" not in data["program_tabs"]["CSDCAS"]
        # Verify PTCAS has FLMI tab
        assert "FLMI" in data["program_tabs"]["PTCAS"]
        print("✓ Programs endpoint: PTCAS/OTCAS/CSDCAS with correct tabs")

    def test_get_mappings_csdcas(self):
        """Test getting mappings for CSDCAS"""
        response = requests.get(f"{BASE_URL}/api/mappings/FLSA?program=CSDCAS")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            row = data[0]
            assert "id" in row
            assert "program" in row
            assert row["program"] == "CSDCAS"
            assert "enhancement_status" in row
        print(f"✓ CSDCAS FLSA mappings: Retrieved {len(data)} rows")

    def test_get_mappings_ptcas_flmi(self):
        """Test getting FLMI mappings for PTCAS (FLMI available for PTCAS/OTCAS only)"""
        response = requests.get(f"{BASE_URL}/api/mappings/FLMI?program=PTCAS")
        assert response.status_code == 200
        data = response.json()
        # Should return mappings (may clone from FLSA initially)
        print(f"✓ PTCAS FLMI mappings: Retrieved {len(data)} rows")

    def test_create_and_delete_mapping(self):
        """Test creating and deleting a mapping row"""
        payload = {
            "section": "TEST_Section",
            "cas_label": "TEST_Label",
            "cas_api_field": "test_field",
            "sf_object": "Lead",
            "sf_field": "Test__c",
            "enhancement_status": "New Enhancement"
        }
        response = requests.post(f"{BASE_URL}/api/mappings/FLSA?program=CSDCAS", json=payload)
        assert response.status_code == 200
        data = response.json()
        mapping_id = data["id"]
        print(f"✓ Created mapping: {mapping_id}")
        
        delete_response = requests.delete(f"{BASE_URL}/api/mappings/{mapping_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted mapping: {mapping_id}")


class TestFeedback:
    """Test Stakeholder Feedback CRUD"""
    
    def test_get_feedback(self):
        """Test feedback list endpoint"""
        response = requests.get(f"{BASE_URL}/api/feedback")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Feedback: Retrieved {len(data)} feedback items")

    def test_create_and_delete_feedback(self):
        """Test creating and deleting feedback"""
        payload = {
            "stakeholder_name": "TEST_Feedback_Regression",
            "role": "Tester",
            "category": "Feature Request",
            "comment": "Test comment"
        }
        response = requests.post(f"{BASE_URL}/api/feedback", json=payload)
        assert response.status_code == 200
        data = response.json()
        feedback_id = data["id"]
        print(f"✓ Created feedback: {feedback_id}")
        
        delete_response = requests.delete(f"{BASE_URL}/api/feedback/{feedback_id}")
        assert delete_response.status_code == 200
        print(f"✓ Deleted feedback: {feedback_id}")


class TestProcessFlow:
    """Test Process Flow image endpoints"""
    
    def test_get_asis_flow_image(self):
        """Test As-Is process flow image endpoint"""
        response = requests.get(f"{BASE_URL}/api/process-flow/image/asis")
        assert response.status_code == 200
        data = response.json()
        assert "url" in data
        print(f"✓ As-Is flow image endpoint working")

    def test_get_tobe_flow_image(self):
        """Test To-Be process flow image endpoint"""
        response = requests.get(f"{BASE_URL}/api/process-flow/image/tobe")
        assert response.status_code == 200
        data = response.json()
        assert "url" in data
        print(f"✓ To-Be flow image endpoint working")


class TestProjectGoal:
    """Test Project Goal (Overview rich text)"""
    
    def test_get_project_goal(self):
        """Test project goal endpoint"""
        response = requests.get(f"{BASE_URL}/api/project-goal")
        assert response.status_code == 200
        data = response.json()
        assert "text" in data
        print(f"✓ Project goal endpoint working")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
