"""
CPS Brief & Advocate Allocation Demo API Tests

Tests the CPS demo endpoint for:
- Advocate validation (credentials reviewed, scope approved)
- Governed brief sharing (scoped bundle shared, exclusions visible)
- Allocation update (assignment attributed, conflict flagged)
- Human-readable receipt IDs and case episode references
- No 'System' actor - all role-based actors
- KATLAS custody wording (held by CPS, shared under scoped access)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestCPSDemoEndpoint:
    """Tests for GET /api/governance/cps/demo endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Fetch demo data once for all tests in this class"""
        response = requests.get(f"{BASE_URL}/api/governance/cps/demo")
        assert response.status_code == 200, f"API returned {response.status_code}"
        self.data = response.json()
    
    # === Basic Response Structure ===
    
    def test_endpoint_returns_200(self):
        """GET /api/governance/cps/demo returns 200 OK"""
        response = requests.get(f"{BASE_URL}/api/governance/cps/demo")
        assert response.status_code == 200
    
    def test_response_has_case_reference(self):
        """Response contains case_reference field"""
        assert "case_reference" in self.data
        assert self.data["case_reference"] == "CPS-2026-MIT-0042"
    
    def test_response_has_case_title(self):
        """Response contains case_title field"""
        assert "case_title" in self.data
        assert self.data["case_title"] == "R v Mitchell"
    
    def test_response_has_all_required_fields(self):
        """Response contains all required top-level fields"""
        required_fields = [
            "domain", "case_reference", "case_title", "advocate_profile",
            "bundles", "actor_access_grants", "allocation_record",
            "receipt_pack", "messages", "workflow"
        ]
        for field in required_fields:
            assert field in self.data, f"Missing field: {field}"
    
    # === Advocate Profile Tests ===
    
    def test_advocate_profile_exists(self):
        """advocate_profile is present in response"""
        assert "advocate_profile" in self.data
        assert self.data["advocate_profile"] is not None
    
    def test_advocate_validation_status_scope_approved(self):
        """Advocate validation_status is 'scope_approved'"""
        profile = self.data["advocate_profile"]
        assert profile["validation_status"] == "scope_approved"
    
    def test_advocate_validated_by_role_based_actor(self):
        """Advocate validated by role-based actor (not 'System')"""
        profile = self.data["advocate_profile"]
        assert profile["validated_by"] == "James Wright"
        assert profile["validated_by_role"] == "cps_reviewing_manager"
        assert profile["validated_by"] != "System"
    
    def test_advocate_profile_has_required_fields(self):
        """Advocate profile has all required fields"""
        profile = self.data["advocate_profile"]
        required = ["advocate_id", "name", "role", "bar_registration", 
                    "chambers", "practice_areas", "validation_status",
                    "validated_by", "validated_by_role"]
        for field in required:
            assert field in profile, f"Missing advocate field: {field}"
    
    # === Bundles Tests ===
    
    def test_bundles_array_has_5_items(self):
        """bundles array contains exactly 5 items"""
        assert len(self.data["bundles"]) == 5
    
    def test_bundles_have_custody_location(self):
        """All bundles have custody_location field"""
        for bundle in self.data["bundles"]:
            assert "custody_location" in bundle
    
    def test_bundles_custody_locations_use_katlas_wording(self):
        """Bundles use KATLAS custody wording"""
        valid_locations = [
            "held_by_cps", "held_by_advocate", 
            "shared_under_scoped_access", "restricted_to_cps_internal_review"
        ]
        for bundle in self.data["bundles"]:
            assert bundle["custody_location"] in valid_locations, \
                f"Invalid custody_location: {bundle['custody_location']}"
    
    def test_bundles_have_exclusions(self):
        """Bundles show excluded_materials for bounded disclosure"""
        bundles_with_exclusions = [b for b in self.data["bundles"] 
                                   if len(b.get("excluded_materials", [])) > 0]
        assert len(bundles_with_exclusions) >= 2, "Expected at least 2 bundles with exclusions"
    
    def test_brief_bundle_has_scoped_access(self):
        """Brief bundle has shared_under_scoped_access custody"""
        brief_bundles = [b for b in self.data["bundles"] if b["bundle_type"] == "brief"]
        assert len(brief_bundles) == 1
        assert brief_bundles[0]["custody_location"] == "shared_under_scoped_access"
    
    # === Actor Access Grants Tests ===
    
    def test_actor_access_grants_has_4_items(self):
        """actor_access_grants array contains exactly 4 items"""
        assert len(self.data["actor_access_grants"]) == 4
    
    def test_actor_access_grants_show_bounded_disclosure(self):
        """Actor access grants show bundles_accessible vs bundles_excluded"""
        for grant in self.data["actor_access_grants"]:
            assert "bundles_accessible" in grant
            assert "bundles_excluded" in grant
    
    def test_advocate_has_limited_access(self):
        """Advocate (Helena Okonkwo) has limited access with exclusions"""
        advocate_grant = next(
            (g for g in self.data["actor_access_grants"] 
             if g["actor_name"] == "Helena Okonkwo"), None
        )
        assert advocate_grant is not None
        assert len(advocate_grant["bundles_excluded"]) > 0
        assert "Case Instruction Bundle" in advocate_grant["bundles_excluded"]
    
    def test_reviewing_manager_has_full_access(self):
        """Reviewing Manager has access to all bundles"""
        manager_grant = next(
            (g for g in self.data["actor_access_grants"] 
             if g["actor_role"] == "cps_reviewing_manager"), None
        )
        assert manager_grant is not None
        assert len(manager_grant["bundles_accessible"]) >= 5
    
    # === Allocation Record Tests ===
    
    def test_allocation_record_exists(self):
        """allocation_record is present in response"""
        assert "allocation_record" in self.data
        assert self.data["allocation_record"] is not None
    
    def test_allocation_has_conflict_flags(self):
        """Allocation record has conflict_flags array"""
        allocation = self.data["allocation_record"]
        assert "conflict_flags" in allocation
        assert len(allocation["conflict_flags"]) > 0
    
    def test_allocation_assigned_by_role_based_actor(self):
        """Allocation assigned by role-based actor (not 'System')"""
        allocation = self.data["allocation_record"]
        assert allocation["assigned_by"] == "Marcus Thompson"
        assert allocation["assigned_by_role"] == "allocation_officer"
        assert allocation["assigned_by"] != "System"
    
    def test_allocation_has_required_fields(self):
        """Allocation record has all required fields"""
        allocation = self.data["allocation_record"]
        required = ["allocation_id", "case_reference", "court_session",
                    "assigned_advocate", "assigned_by", "status", "conflict_flags"]
        for field in required:
            assert field in allocation, f"Missing allocation field: {field}"
    
    # === Receipt Pack Tests ===
    
    def test_receipt_pack_has_7_entries(self):
        """receipt_pack array contains exactly 7 entries"""
        assert len(self.data["receipt_pack"]) == 7
    
    def test_receipts_use_human_readable_receipt_id(self):
        """Receipt entries use human-readable receipt_id (RCP-xxx)"""
        for receipt in self.data["receipt_pack"]:
            assert "receipt_id" in receipt
            assert receipt["receipt_id"].startswith("RCP-")
    
    def test_receipts_use_case_episode_ref(self):
        """Receipt entries use case_episode_ref (human-readable)"""
        for receipt in self.data["receipt_pack"]:
            assert "case_episode_ref" in receipt
            assert receipt["case_episode_ref"].startswith("CPS-2026-MIT-0042-")
    
    def test_no_system_actor_in_receipts(self):
        """No 'System' actor in any receipt - all role-based actors"""
        for receipt in self.data["receipt_pack"]:
            assert receipt["actor"] != "System", \
                f"Found 'System' actor in receipt: {receipt['action']}"
            assert receipt["actor_role"] != "system", \
                f"Found 'system' role in receipt: {receipt['action']}"
    
    def test_receipts_have_required_fields(self):
        """Receipt entries have all required fields"""
        required = ["action", "actor", "actor_role", "timestamp",
                    "case_episode_ref", "data_involved", "data_withheld",
                    "purpose", "outcome", "receipt_id"]
        for receipt in self.data["receipt_pack"]:
            for field in required:
                assert field in receipt, f"Missing receipt field: {field}"
    
    def test_receipts_cover_three_episodes(self):
        """Receipts cover all three governed episodes"""
        actions = [r["action"] for r in self.data["receipt_pack"]]
        # Episode 1: Advocate Validation
        assert "Credentials Submitted" in actions
        assert "Eligibility Verified" in actions
        assert "Scope Approved" in actions
        # Episode 2: Brief Sharing
        assert "Brief Bundle Prepared" in actions
        assert "Brief Shared" in actions
        # Episode 3: Allocation Update
        assert "Allocation Updated" in actions
        assert "Conflict Acknowledged" in actions
    
    # === Messages Tests ===
    
    def test_messages_exist(self):
        """messages array is present and non-empty"""
        assert "messages" in self.data
        assert len(self.data["messages"]) > 0
    
    def test_no_system_actor_in_messages(self):
        """No 'System' actor in messages - all role-based actors"""
        for msg in self.data["messages"]:
            assert msg["sender"] != "System", \
                f"Found 'System' sender in message: {msg['content'][:50]}"
            assert msg["sender_role"] != "system", \
                f"Found 'system' role in message: {msg['content'][:50]}"
    
    # === Workflow Tests ===
    
    def test_workflow_exists(self):
        """workflow object is present in response"""
        assert "workflow" in self.data
        assert self.data["workflow"] is not None
    
    def test_workflow_has_governance_steps(self):
        """Workflow has governance_steps array"""
        workflow = self.data["workflow"]
        assert "governance_steps" in workflow
        assert len(workflow["governance_steps"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
