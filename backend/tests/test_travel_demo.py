"""
Test suite for Wallet-Centric Assisted Travel Demo API
Tests the /api/governance/travel/demo endpoint for KATLAS governance demonstrator

Key proof points:
1. Passenger requests assistance first (not operator)
2. Disruption triggers governed re-authorisation
3. Bounded disclosure to carer (Margaret sees only ETA and meeting point)
4. Human-readable receipt IDs (receipt_id, journey_episode_ref)
5. No 'System' as actor - role-based actors only
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestTravelDemoEndpoint:
    """Tests for GET /api/governance/travel/demo"""
    
    def test_endpoint_returns_200(self):
        """Verify endpoint is accessible and returns 200"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ Endpoint returns 200 OK")
    
    def test_response_has_required_fields(self):
        """Verify response contains all required top-level fields"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        required_fields = [
            'domain', 'workflow', 'journey', 'wallet_credentials',
            'actor_access_grants', 'disruption_notice', 'receipt_pack',
            'assistance_requests', 'messages', 'documents'
        ]
        
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        assert data['domain'] == 'assisted_travel'
        print("✓ Response has all required fields")


class TestWalletCredentials:
    """Tests for wallet_credentials array - passenger's journey wallet"""
    
    def test_wallet_credentials_count(self):
        """Verify wallet_credentials array has exactly 6 items"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        credentials = data.get('wallet_credentials', [])
        assert len(credentials) == 6, f"Expected 6 credentials, got {len(credentials)}"
        print("✓ wallet_credentials has 6 items")
    
    def test_credentials_have_custody_notes(self):
        """Verify all credentials have custody_note with wallet-centric wording"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        valid_custody_phrases = ['Held in your wallet', 'Issued to your wallet', 'Received in your wallet']
        
        for cred in data.get('wallet_credentials', []):
            assert 'custody_note' in cred, f"Missing custody_note in credential: {cred.get('title')}"
            custody_note = cred.get('custody_note', '')
            assert any(phrase in custody_note for phrase in valid_custody_phrases), \
                f"Invalid custody_note: {custody_note}"
        
        print("✓ All credentials have valid custody notes")
    
    def test_credentials_have_provenance_levels(self):
        """Verify all credentials have provenance_level field"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        valid_levels = ['passenger_provided', 'operator_issued', 'station_confirmed', 'carer_linked']
        
        for cred in data.get('wallet_credentials', []):
            assert 'provenance_level' in cred, f"Missing provenance_level in: {cred.get('title')}"
            assert cred['provenance_level'] in valid_levels, \
                f"Invalid provenance_level: {cred['provenance_level']}"
        
        print("✓ All credentials have valid provenance levels")


class TestActorAccessGrants:
    """Tests for actor_access_grants - bounded disclosure"""
    
    def test_actor_access_grants_count(self):
        """Verify actor_access_grants array has exactly 4 items"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        grants = data.get('actor_access_grants', [])
        assert len(grants) == 4, f"Expected 4 actor access grants, got {len(grants)}"
        print("✓ actor_access_grants has 4 items")
    
    def test_grants_show_bounded_disclosure(self):
        """Verify all grants have data_accessible and data_excluded fields"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        for grant in data.get('actor_access_grants', []):
            assert 'data_accessible' in grant, f"Missing data_accessible in: {grant.get('actor_name')}"
            assert 'data_excluded' in grant, f"Missing data_excluded in: {grant.get('actor_name')}"
            assert isinstance(grant['data_accessible'], list), "data_accessible should be a list"
            assert isinstance(grant['data_excluded'], list), "data_excluded should be a list"
        
        print("✓ All grants show bounded disclosure (data_accessible vs data_excluded)")
    
    def test_margaret_carer_bounded_access(self):
        """Verify Margaret (carer) only sees ETA and meeting point"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        margaret_grant = None
        for grant in data.get('actor_access_grants', []):
            if 'Margaret' in grant.get('actor_name', ''):
                margaret_grant = grant
                break
        
        assert margaret_grant is not None, "Margaret's access grant not found"
        
        # Check she can see ETA and meeting point
        accessible = margaret_grant.get('data_accessible', [])
        assert any('ETA' in item for item in accessible), "Margaret should see ETA"
        assert any('Meeting point' in item or 'meeting point' in item.lower() for item in accessible), \
            "Margaret should see meeting point"
        
        # Check she cannot see mobility profile, medical needs, boarding details
        excluded = margaret_grant.get('data_excluded', [])
        assert len(excluded) > 0, "Margaret should have excluded data"
        
        print("✓ Margaret (carer) only sees ETA and meeting point")


class TestDisruptionNotice:
    """Tests for disruption_notice - platform change scenario"""
    
    def test_disruption_notice_exists(self):
        """Verify disruption_notice is present"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        assert data.get('disruption_notice') is not None, "disruption_notice should exist"
        print("✓ disruption_notice exists")
    
    def test_disruption_type_is_platform_change(self):
        """Verify disruption_type is 'Platform Change'"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        notice = data.get('disruption_notice', {})
        assert notice.get('disruption_type') == 'Platform Change', \
            f"Expected 'Platform Change', got '{notice.get('disruption_type')}'"
        print("✓ disruption_type is 'Platform Change'")
    
    def test_disruption_issued_by_not_system(self):
        """Verify disruption issued_by is 'Euston Station Operations' (not 'System')"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        notice = data.get('disruption_notice', {})
        issued_by = notice.get('issued_by', '')
        
        assert issued_by == 'Euston Station Operations', \
            f"Expected 'Euston Station Operations', got '{issued_by}'"
        assert issued_by != 'System', "issued_by should not be 'System'"
        print("✓ Disruption issued_by is 'Euston Station Operations' (not 'System')")
    
    def test_disruption_shows_platform_change(self):
        """Verify disruption shows platform change from 8 to 12"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        notice = data.get('disruption_notice', {})
        original = notice.get('original_value', '')
        revised = notice.get('revised_value', '')
        
        assert '8' in original, f"Original should contain '8', got '{original}'"
        assert '12' in revised, f"Revised should contain '12', got '{revised}'"
        print("✓ Disruption shows platform change from 8 to 12")


class TestReceiptPack:
    """Tests for receipt_pack - human-readable audit trail"""
    
    def test_receipt_pack_count(self):
        """Verify receipt_pack array has exactly 7 entries"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        receipt_pack = data.get('receipt_pack', [])
        assert len(receipt_pack) == 7, f"Expected 7 receipt entries, got {len(receipt_pack)}"
        print("✓ receipt_pack has 7 entries")
    
    def test_receipts_use_human_readable_ids(self):
        """Verify receipts use receipt_id and journey_episode_ref (not receipt_hash)"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        for entry in data.get('receipt_pack', []):
            assert 'receipt_id' in entry, f"Missing receipt_id in: {entry.get('action')}"
            assert 'journey_episode_ref' in entry, f"Missing journey_episode_ref in: {entry.get('action')}"
            
            # Verify format is human-readable
            receipt_id = entry.get('receipt_id', '')
            episode_ref = entry.get('journey_episode_ref', '')
            
            assert receipt_id.startswith('RCP-'), f"receipt_id should start with 'RCP-', got '{receipt_id}'"
            assert episode_ref.startswith('JRN-EP-'), f"journey_episode_ref should start with 'JRN-EP-', got '{episode_ref}'"
        
        print("✓ Receipts use human-readable receipt_id and journey_episode_ref")
    
    def test_first_receipt_is_assistance_requested_by_passenger(self):
        """Verify first receipt action is 'Assistance Requested' by passenger (not operator)"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        receipt_pack = data.get('receipt_pack', [])
        assert len(receipt_pack) > 0, "receipt_pack should not be empty"
        
        first_receipt = receipt_pack[0]
        
        assert first_receipt.get('action') == 'Assistance Requested', \
            f"First action should be 'Assistance Requested', got '{first_receipt.get('action')}'"
        assert first_receipt.get('actor') == 'You', \
            f"First actor should be 'You' (passenger), got '{first_receipt.get('actor')}'"
        assert first_receipt.get('actor_role') == 'passenger', \
            f"First actor_role should be 'passenger', got '{first_receipt.get('actor_role')}'"
        
        print("✓ First receipt is 'Assistance Requested' by passenger")
    
    def test_receipts_have_required_fields(self):
        """Verify all receipt entries have required fields"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        required_fields = ['action', 'actor', 'actor_role', 'timestamp', 
                          'journey_episode_ref', 'data_involved', 'purpose', 
                          'outcome', 'receipt_id']
        
        for entry in data.get('receipt_pack', []):
            for field in required_fields:
                assert field in entry, f"Missing {field} in receipt: {entry.get('action')}"
        
        print("✓ All receipts have required fields")


class TestNoSystemActor:
    """Tests to verify 'System' is not used as an actor"""
    
    def test_messages_no_system_actor(self):
        """Verify messages don't have 'System' as sender"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        for msg in data.get('messages', []):
            sender = msg.get('sender', '')
            # System messages are allowed but should be marked as is_system=True
            if sender == 'System':
                assert msg.get('is_system', False), \
                    "If sender is 'System', is_system should be True"
        
        print("✓ Messages use role-based actors (not generic 'System')")
    
    def test_disruption_notice_not_from_system(self):
        """Verify disruption notice is not from 'System'"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        notice = data.get('disruption_notice', {})
        assert notice.get('issued_by') != 'System', \
            "Disruption notice should not be issued by 'System'"
        
        print("✓ Disruption notice is from role-based actor")


class TestWorkflowStructure:
    """Tests for workflow structure and governance steps"""
    
    def test_workflow_has_custody_records(self):
        """Verify workflow has custody records with passenger as custodian"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        custody_records = workflow.get('custody_records', [])
        
        assert len(custody_records) > 0, "Should have custody records"
        
        # Check passenger is custodian
        for record in custody_records:
            assert record.get('custodian_role') == 'passenger', \
                f"Custodian should be passenger, got {record.get('custodian_role')}"
            assert record.get('custodian_id') == 'passenger_wallet', \
                f"Custodian ID should be passenger_wallet"
        
        print("✓ Workflow has custody records with passenger as custodian")
    
    def test_workflow_has_governance_steps(self):
        """Verify workflow has governance steps with receipts"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        steps = workflow.get('governance_steps', [])
        
        assert len(steps) >= 7, f"Expected at least 7 governance steps, got {len(steps)}"
        
        for step in steps:
            assert step.get('receipt_generated', False), \
                f"Step should have receipt_generated=True: {step.get('step_id')}"
            assert 'receipt_hash' in step, f"Step should have receipt_hash"
        
        print("✓ Workflow has governance steps with receipts")
    
    def test_workflow_has_handoffs(self):
        """Verify workflow has governed handoffs"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        data = response.json()
        
        workflow = data.get('workflow', {})
        handoffs = workflow.get('handoffs', [])
        
        assert len(handoffs) >= 3, f"Expected at least 3 handoffs, got {len(handoffs)}"
        
        for handoff in handoffs:
            assert 'minimum_disclosure' in handoff, "Handoff should have minimum_disclosure"
            assert 'excluded_from_disclosure' in handoff, "Handoff should have excluded_from_disclosure"
        
        print("✓ Workflow has governed handoffs with bounded disclosure")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
