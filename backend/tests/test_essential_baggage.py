"""
Test Essential Baggage Handoff Feature in Travel Demo

Tests the baggage_items, baggage_custody_chain, baggage_receipts,
baggage_actor_access, baggage_delay_notice, and baggage_messages
returned by /api/governance/travel/demo endpoint.
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestEssentialBaggageAPI:
    """Tests for Essential Baggage Handoff feature in Travel Demo"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data by fetching travel demo"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/demo")
        assert response.status_code == 200, f"Failed to fetch travel demo: {response.status_code}"
        self.data = response.json()
    
    # === BAGGAGE ITEMS TESTS ===
    
    def test_baggage_items_count(self):
        """Should return exactly 3 baggage items"""
        baggage_items = self.data.get('baggage_items', [])
        assert len(baggage_items) == 3, f"Expected 3 baggage items, got {len(baggage_items)}"
        print("PASS: baggage_items has 3 items")
    
    def test_medication_pack_item(self):
        """Medication Pack should have correct properties"""
        baggage_items = self.data.get('baggage_items', [])
        med_pack = next((i for i in baggage_items if i['title'] == 'Medication Pack'), None)
        
        assert med_pack is not None, "Medication Pack not found"
        assert med_pack['item_type'] == 'Medical', f"Expected Medical type, got {med_pack['item_type']}"
        assert med_pack['criticality'] == 'high', f"Expected high criticality, got {med_pack['criticality']}"
        assert med_pack['status'] == 'destination_ready', f"Expected destination_ready, got {med_pack['status']}"
        assert med_pack['route_path'] == 'rerouted', f"Expected rerouted path, got {med_pack['route_path']}"
        assert 'Temperature-controlled' in med_pack['handling_requirements']
        print("PASS: Medication Pack has correct properties (destination_ready, rerouted)")
    
    def test_wheelchair_item(self):
        """Powered Wheelchair should have correct properties"""
        baggage_items = self.data.get('baggage_items', [])
        wheelchair = next((i for i in baggage_items if i['title'] == 'Powered Wheelchair'), None)
        
        assert wheelchair is not None, "Powered Wheelchair not found"
        assert wheelchair['item_type'] == 'Mobility Equipment'
        assert wheelchair['criticality'] == 'high'
        assert wheelchair['status'] == 'destination_ready'
        assert wheelchair['route_path'] == 'standard', f"Expected standard path, got {wheelchair['route_path']}"
        print("PASS: Powered Wheelchair has correct properties (destination_ready, standard path)")
    
    def test_mobility_aids_item(self):
        """Mobility Aids Bag should have correct properties"""
        baggage_items = self.data.get('baggage_items', [])
        mobility_aids = next((i for i in baggage_items if i['title'] == 'Mobility Aids Bag'), None)
        
        assert mobility_aids is not None, "Mobility Aids Bag not found"
        assert mobility_aids['item_type'] == 'Mobility Equipment'
        assert mobility_aids['criticality'] == 'medium'
        assert mobility_aids['status'] == 'destination_ready'
        assert mobility_aids['route_path'] == 'standard'
        print("PASS: Mobility Aids Bag has correct properties (destination_ready, standard path)")
    
    # === CUSTODY CHAIN TESTS ===
    
    def test_custody_chain_count(self):
        """Should return 5 custody chain records"""
        custody_chain = self.data.get('baggage_custody_chain', [])
        assert len(custody_chain) == 5, f"Expected 5 custody records, got {len(custody_chain)}"
        print("PASS: baggage_custody_chain has 5 records")
    
    def test_custody_chain_progression(self):
        """Custody chain should show correct progression"""
        custody_chain = self.data.get('baggage_custody_chain', [])
        
        expected_statuses = [
            'in_passenger_custody',
            'origin_support_custody',
            'handler_custody',
            'delayed',
            'destination_ready'
        ]
        
        actual_statuses = [r['status'] for r in custody_chain]
        assert actual_statuses == expected_statuses, f"Custody chain progression mismatch: {actual_statuses}"
        print("PASS: Custody chain shows correct progression")
    
    def test_custody_chain_has_delay_record(self):
        """Custody chain should include delay/reroute record for medication"""
        custody_chain = self.data.get('baggage_custody_chain', [])
        delay_record = next((r for r in custody_chain if r['status'] == 'delayed'), None)
        
        assert delay_record is not None, "No delay record found in custody chain"
        assert 'Medication Pack' in delay_record['item_title']
        assert 'temperature' in delay_record['custody_location'].lower()
        print("PASS: Custody chain includes delay record for Medication Pack")
    
    # === RECEIPTS TESTS ===
    
    def test_baggage_receipts_count(self):
        """Should return 6 baggage receipts"""
        receipts = self.data.get('baggage_receipts', [])
        assert len(receipts) == 6, f"Expected 6 receipts, got {len(receipts)}"
        print("PASS: baggage_receipts has 6 entries")
    
    def test_receipts_have_human_readable_ids(self):
        """Receipts should have human-readable BAG-xxx IDs"""
        receipts = self.data.get('baggage_receipts', [])
        for r in receipts:
            assert r['receipt_id'].startswith('BAG-'), f"Receipt ID should start with BAG-: {r['receipt_id']}"
        print("PASS: All receipts have human-readable BAG-xxx IDs")
    
    def test_receipts_have_episode_refs(self):
        """Receipts should have baggage_episode_ref"""
        receipts = self.data.get('baggage_receipts', [])
        for r in receipts:
            assert 'baggage_episode_ref' in r, "Receipt missing baggage_episode_ref"
            assert r['baggage_episode_ref'].startswith('BAG-EP-'), f"Episode ref should start with BAG-EP-: {r['baggage_episode_ref']}"
        print("PASS: All receipts have baggage_episode_ref")
    
    def test_receipts_show_withheld_data(self):
        """Receipts should show data_withheld for bounded disclosure"""
        receipts = self.data.get('baggage_receipts', [])
        receipts_with_withheld = [r for r in receipts if r.get('data_withheld')]
        assert len(receipts_with_withheld) >= 3, f"Expected at least 3 receipts with withheld data, got {len(receipts_with_withheld)}"
        print("PASS: Receipts show data_withheld for bounded disclosure")
    
    def test_delay_receipt_exists(self):
        """Should have a receipt for handling delay"""
        receipts = self.data.get('baggage_receipts', [])
        delay_receipt = next((r for r in receipts if 'Delay' in r['action']), None)
        
        assert delay_receipt is not None, "No delay receipt found"
        assert 'Medication Pack' in delay_receipt['items_involved']
        print("PASS: Handling Delay receipt exists for Medication Pack")
    
    # === ACTOR ACCESS TESTS ===
    
    def test_baggage_actor_access_count(self):
        """Should return 5 actor access grants"""
        actor_access = self.data.get('baggage_actor_access', [])
        assert len(actor_access) == 5, f"Expected 5 actor access grants, got {len(actor_access)}"
        print("PASS: baggage_actor_access has 5 entries")
    
    def test_margaret_carer_access_limited(self):
        """Margaret (Carer) should only see status/ETA, not item details"""
        actor_access = self.data.get('baggage_actor_access', [])
        margaret = next((a for a in actor_access if 'Margaret' in a['actor_name']), None)
        
        assert margaret is not None, "Margaret (Carer) not found in actor access"
        
        # Should see status and ETA
        visible = margaret['details_visible']
        assert 'Delayed status' in visible, "Margaret should see Delayed status"
        assert 'Arrived status' in visible, "Margaret should see Arrived status"
        assert 'Reunited status' in visible, "Margaret should see Reunited status"
        assert 'Revised ETA' in visible, "Margaret should see Revised ETA"
        assert 'Meeting point' in visible, "Margaret should see Meeting point"
        
        # Should NOT see item details
        excluded = margaret['details_excluded']
        assert 'Item details' in excluded, "Margaret should NOT see Item details"
        assert 'Handling requirements' in excluded, "Margaret should NOT see Handling requirements"
        assert 'Internal routes' in excluded, "Margaret should NOT see Internal routes"
        assert 'Medical sensitivity' in excluded, "Margaret should NOT see Medical sensitivity"
        
        # items_visible should be empty
        assert margaret['items_visible'] == [], f"Margaret should not see any items, got {margaret['items_visible']}"
        
        print("PASS: Margaret (Carer) has correct bounded access (status/ETA only)")
    
    def test_rail_handler_access_limited(self):
        """Rail Handling Partner should not see passenger identity or medical specifics"""
        actor_access = self.data.get('baggage_actor_access', [])
        handler = next((a for a in actor_access if 'Rail Handling' in a['actor_name']), None)
        
        assert handler is not None, "Rail Handling Partner not found"
        
        # Should see handling requirements
        visible = handler['details_visible']
        assert 'Handling requirements' in visible
        
        # Should NOT see passenger identity or medical specifics
        excluded = handler['details_excluded']
        assert 'Passenger identity' in excluded, "Handler should NOT see Passenger identity"
        assert 'Medical specifics' in excluded, "Handler should NOT see Medical specifics"
        
        print("PASS: Rail Handling Partner has correct bounded access (no passenger identity/medical specifics)")
    
    def test_passenger_has_full_access(self):
        """Passenger should have full visibility of own baggage"""
        actor_access = self.data.get('baggage_actor_access', [])
        passenger = next((a for a in actor_access if a['actor_name'] == 'Passenger'), None)
        
        assert passenger is not None, "Passenger not found in actor access"
        assert 'All status updates' in passenger['details_visible']
        assert 'All custody locations' in passenger['details_visible']
        assert 'All receipts' in passenger['details_visible']
        print("PASS: Passenger has full visibility of own baggage")
    
    # === DELAY NOTICE TESTS ===
    
    def test_baggage_delay_notice_exists(self):
        """Should have a baggage delay notice"""
        delay_notice = self.data.get('baggage_delay_notice')
        assert delay_notice is not None, "baggage_delay_notice is missing"
        print("PASS: baggage_delay_notice exists")
    
    def test_delay_notice_has_correct_type(self):
        """Delay notice should be for temperature-controlled rerouting"""
        delay_notice = self.data.get('baggage_delay_notice')
        assert 'Temperature' in delay_notice['delay_type'], f"Expected temperature-related delay, got {delay_notice['delay_type']}"
        print("PASS: Delay notice is for Temperature-Controlled Rerouting")
    
    def test_delay_notice_has_eta_values(self):
        """Delay notice should have original and revised ETA"""
        delay_notice = self.data.get('baggage_delay_notice')
        assert delay_notice['original_eta'] == '11:45', f"Expected original ETA 11:45, got {delay_notice['original_eta']}"
        assert delay_notice['revised_eta'] == '12:15', f"Expected revised ETA 12:15, got {delay_notice['revised_eta']}"
        print("PASS: Delay notice has correct original (11:45) and revised (12:15) ETA")
    
    def test_delay_notice_affects_medication(self):
        """Delay notice should affect Medication Pack"""
        delay_notice = self.data.get('baggage_delay_notice')
        assert 'Medication Pack' in delay_notice['affected_items'], f"Expected Medication Pack in affected items, got {delay_notice['affected_items']}"
        print("PASS: Delay notice affects Medication Pack")
    
    # === MESSAGES TESTS ===
    
    def test_baggage_messages_count(self):
        """Should return 7 baggage messages"""
        messages = self.data.get('baggage_messages', [])
        assert len(messages) == 7, f"Expected 7 messages, got {len(messages)}"
        print("PASS: baggage_messages has 7 entries")
    
    def test_messages_show_conversation_flow(self):
        """Messages should show conversation flow with governance notes"""
        messages = self.data.get('baggage_messages', [])
        
        # Check for key messages
        senders = [m['sender'] for m in messages]
        assert 'You' in senders, "Missing passenger messages"
        assert 'Euston Origin Support' in senders, "Missing origin support message"
        assert 'Rail Handling Partner' in senders, "Missing handler message"
        assert 'Birmingham Destination Support' in senders, "Missing destination support message"
        
        # Check for governance notes
        messages_with_notes = [m for m in messages if m.get('governance_note')]
        assert len(messages_with_notes) >= 5, f"Expected at least 5 messages with governance notes, got {len(messages_with_notes)}"
        
        print("PASS: Messages show conversation flow with governance notes")
    
    def test_messages_include_delay_notification(self):
        """Messages should include delay notification"""
        messages = self.data.get('baggage_messages', [])
        delay_msg = next((m for m in messages if 'rerouted' in m['content'].lower()), None)
        
        assert delay_msg is not None, "No delay notification message found"
        assert delay_msg['sender'] == 'Rail Handling Partner'
        print("PASS: Messages include delay notification from Rail Handling Partner")
    
    def test_carer_notification_message(self):
        """Messages should show carer was notified with limited info"""
        messages = self.data.get('baggage_messages', [])
        
        # Find the System message that confirms Margaret was notified
        system_msg = next((m for m in messages if m['sender'] == 'System' and 'Margaret' in m['content']), None)
        
        assert system_msg is not None, "No system notification message about Margaret found"
        # The system message should indicate limited info was shared
        assert 'not shared' in system_msg['content'].lower() or 'were not shared' in system_msg['content'], \
            f"System message should indicate limited sharing: {system_msg['content']}"
        print("PASS: Messages show carer was notified with limited info")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
