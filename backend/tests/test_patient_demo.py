"""
Test suite for Wallet-Centric Patient Demo API
Tests the /api/governance/patient/demo endpoint for:
- Wallet credentials with provenance levels
- Data requests with sharing status
- Receipt pack with audit trail
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestPatientDemoAPI:
    """Tests for GET /api/governance/patient/demo endpoint"""
    
    def test_endpoint_returns_200(self):
        """Test that the endpoint returns 200 OK"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Endpoint returns 200 OK")
    
    def test_response_has_required_fields(self):
        """Test that response contains all required top-level fields"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        required_fields = [
            'domain', 'workflow', 'pathway', 'wallet_credentials',
            'pending_requests', 'receipt_pack', 'appointments', 
            'referrals', 'messages', 'documents'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        assert data['domain'] == 'assisted_patient', f"Expected domain 'assisted_patient', got {data['domain']}"
        print("✓ Response has all required fields")


class TestWalletCredentials:
    """Tests for wallet_credentials array"""
    
    def test_wallet_credentials_count(self):
        """Test that wallet_credentials has exactly 4 items"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        credentials = data.get('wallet_credentials', [])
        assert len(credentials) == 4, f"Expected 4 wallet credentials, got {len(credentials)}"
        print("✓ Wallet credentials count is 4")
    
    def test_wallet_credentials_have_provenance_level(self):
        """Test that all credentials have provenance_level field"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        valid_provenance_levels = ['patient_provided', 'clinician_issued', 'diagnostic_source', 'specialist_reviewed']
        
        for cred in data.get('wallet_credentials', []):
            assert 'provenance_level' in cred, f"Credential {cred.get('title')} missing provenance_level"
            assert cred['provenance_level'] in valid_provenance_levels, \
                f"Invalid provenance_level: {cred['provenance_level']}"
        
        print("✓ All credentials have valid provenance_level")
    
    def test_wallet_credentials_have_sharing_status(self):
        """Test that all credentials have sharing_status field"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        valid_sharing_statuses = ['shared', 'withheld', 'pending', 'expired']
        
        for cred in data.get('wallet_credentials', []):
            assert 'sharing_status' in cred, f"Credential {cred.get('title')} missing sharing_status"
            assert cred['sharing_status'] in valid_sharing_statuses, \
                f"Invalid sharing_status: {cred['sharing_status']}"
        
        print("✓ All credentials have valid sharing_status")
    
    def test_wallet_credentials_provenance_distribution(self):
        """Test that credentials have expected provenance levels"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        provenance_counts = {}
        for cred in data.get('wallet_credentials', []):
            level = cred['provenance_level']
            provenance_counts[level] = provenance_counts.get(level, 0) + 1
        
        # Should have at least one of each expected type
        assert 'patient_provided' in provenance_counts, "Missing patient_provided credential"
        assert 'clinician_issued' in provenance_counts, "Missing clinician_issued credential"
        assert 'diagnostic_source' in provenance_counts, "Missing diagnostic_source credential"
        
        print(f"✓ Provenance distribution: {provenance_counts}")
    
    def test_wallet_credentials_sharing_distribution(self):
        """Test that credentials have both shared and withheld items"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        sharing_counts = {}
        for cred in data.get('wallet_credentials', []):
            status = cred['sharing_status']
            sharing_counts[status] = sharing_counts.get(status, 0) + 1
        
        assert 'shared' in sharing_counts, "No shared credentials found"
        assert 'withheld' in sharing_counts, "No withheld credentials found"
        
        print(f"✓ Sharing distribution: {sharing_counts}")


class TestPendingRequests:
    """Tests for pending_requests array"""
    
    def test_pending_requests_count(self):
        """Test that pending_requests has exactly 2 items"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        requests_list = data.get('pending_requests', [])
        assert len(requests_list) == 2, f"Expected 2 pending requests, got {len(requests_list)}"
        print("✓ Pending requests count is 2")
    
    def test_pending_requests_have_one_shared_one_withheld(self):
        """Test that there is 1 shared and 1 withheld request"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        statuses = [req['status'] for req in data.get('pending_requests', [])]
        
        assert 'shared' in statuses, "No shared request found"
        assert 'withheld' in statuses, "No withheld request found"
        
        print("✓ Pending requests have 1 shared and 1 withheld")
    
    def test_pending_requests_have_required_fields(self):
        """Test that pending requests have all required fields"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        required_fields = ['request_id', 'requested_by', 'requested_by_role', 
                          'data_requested', 'purpose', 'urgency', 'status']
        
        for req in data.get('pending_requests', []):
            for field in required_fields:
                assert field in req, f"Request missing field: {field}"
        
        print("✓ All pending requests have required fields")


class TestReceiptPack:
    """Tests for receipt_pack array"""
    
    def test_receipt_pack_count(self):
        """Test that receipt_pack has exactly 6 entries"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        receipt_pack = data.get('receipt_pack', [])
        assert len(receipt_pack) == 6, f"Expected 6 receipt pack entries, got {len(receipt_pack)}"
        print("✓ Receipt pack count is 6")
    
    def test_receipt_pack_entries_have_receipt_hash(self):
        """Test that all receipt pack entries have receipt_hash for audit trail"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        for entry in data.get('receipt_pack', []):
            assert 'receipt_hash' in entry, f"Entry {entry.get('action')} missing receipt_hash"
            assert entry['receipt_hash'].startswith('receipt:'), \
                f"Invalid receipt_hash format: {entry['receipt_hash']}"
            assert len(entry['receipt_hash']) > 10, "Receipt hash too short"
        
        print("✓ All receipt pack entries have valid receipt_hash")
    
    def test_receipt_pack_entries_have_required_fields(self):
        """Test that receipt pack entries have all required fields"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        required_fields = ['action', 'actor', 'actor_role', 'timestamp', 
                          'data_involved', 'purpose', 'outcome', 'receipt_hash']
        
        for entry in data.get('receipt_pack', []):
            for field in required_fields:
                assert field in entry, f"Receipt entry missing field: {field}"
        
        print("✓ All receipt pack entries have required fields")
    
    def test_receipt_pack_has_expected_actions(self):
        """Test that receipt pack contains expected governance actions"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        actions = [entry['action'] for entry in data.get('receipt_pack', [])]
        
        # Check for key actions in the demo scenario
        expected_keywords = ['Referral', 'Authorised', 'Triage', 'ECG', 'Withheld', 'Appointment']
        
        for keyword in expected_keywords:
            found = any(keyword in action for action in actions)
            assert found, f"No action containing '{keyword}' found in receipt pack"
        
        print(f"✓ Receipt pack contains expected actions: {actions}")


class TestWorkflowState:
    """Tests for workflow state"""
    
    def test_workflow_has_custody_records(self):
        """Test that workflow has custody records"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        custody_records = workflow.get('custody_records', [])
        
        assert len(custody_records) >= 4, f"Expected at least 4 custody records, got {len(custody_records)}"
        
        # Check that custody records show patient as custodian
        for record in custody_records:
            assert record['custodian_role'] == 'patient', \
                f"Expected patient as custodian, got {record['custodian_role']}"
        
        print("✓ Workflow has custody records with patient as custodian")
    
    def test_workflow_has_governance_steps(self):
        """Test that workflow has governance steps with receipts"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        steps = workflow.get('governance_steps', [])
        
        assert len(steps) >= 6, f"Expected at least 6 governance steps, got {len(steps)}"
        
        for step in steps:
            assert step.get('receipt_generated') is True, "Step should have receipt_generated=True"
            assert 'receipt_hash' in step, "Step missing receipt_hash"
        
        print(f"✓ Workflow has {len(steps)} governance steps with receipts")
    
    def test_workflow_has_handoffs(self):
        """Test that workflow has governed handoffs"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        handoffs = workflow.get('handoffs', [])
        
        assert len(handoffs) >= 1, "Expected at least 1 handoff"
        
        for handoff in handoffs:
            assert 'minimum_disclosure' in handoff, "Handoff missing minimum_disclosure"
            assert 'excluded_from_disclosure' in handoff, "Handoff missing excluded_from_disclosure"
        
        print("✓ Workflow has governed handoffs")


class TestPathway:
    """Tests for care pathway"""
    
    def test_pathway_has_milestones(self):
        """Test that pathway has expected and completed milestones"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        pathway = data.get('pathway', {})
        
        assert 'expected_milestones' in pathway, "Pathway missing expected_milestones"
        assert 'completed_milestones' in pathway, "Pathway missing completed_milestones"
        assert len(pathway['expected_milestones']) >= 6, "Expected at least 6 milestones"
        
        print(f"✓ Pathway has {len(pathway['expected_milestones'])} milestones")


class TestAppointments:
    """Tests for appointments"""
    
    def test_appointments_exist(self):
        """Test that appointments are present"""
        response = requests.get(f"{BASE_URL}/api/governance/patient/demo")
        data = response.json()
        
        appointments = data.get('appointments', [])
        assert len(appointments) >= 1, "Expected at least 1 appointment"
        
        for apt in appointments:
            assert 'appointment_type' in apt, "Appointment missing type"
            assert 'status' in apt, "Appointment missing status"
            assert 'scheduled_for' in apt, "Appointment missing scheduled_for"
        
        print(f"✓ Found {len(appointments)} appointment(s)")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
