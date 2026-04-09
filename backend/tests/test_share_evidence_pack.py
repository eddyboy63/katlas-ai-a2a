"""
Test Share Evidence Pack Feature for Essential Baggage

Tests the new Share Evidence Pack feature that allows:
- Creating expiring share links (48 hours)
- Audience-specific bounded views (passenger, insurer_support, operations)
- PDF-ready content generation
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestShareEvidencePackEndpoints:
    """Test the Share Evidence Pack API endpoints"""
    
    # ==================== GET /api/governance/travel/baggage/evidence-pack ====================
    
    def test_evidence_pack_passenger_view(self):
        """Test evidence pack returns full view for passenger audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=passenger")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify audience type
        assert data["audience_type"] == "passenger"
        assert data["audience_label"] == "Passenger View"
        
        # Verify summary
        assert data["summary"]["total_items"] == 3
        assert data["summary"]["items_delivered"] == 3
        assert data["summary"]["items_rerouted"] == 1
        assert data["summary"]["custody_transfers"] == 5
        assert "journey_reference" in data["summary"]
        
        # Verify items have BOTH criticality AND handling_requirements (passenger sees all)
        for item in data["items"]:
            assert "criticality" in item and item["criticality"] is not None, f"Passenger should see criticality for {item['title']}"
            assert "handling_requirements" in item and item["handling_requirements"] is not None, f"Passenger should see handling_requirements for {item['title']}"
        
        # Verify custody chain has timestamps for passenger
        for record in data["custody_chain"]:
            assert "timestamp" in record and record["timestamp"] is not None, "Passenger should see timestamps"
        
        print("PASS: Passenger view shows both criticality AND handling requirements")
    
    def test_evidence_pack_insurer_support_view(self):
        """Test evidence pack returns bounded view for insurer/support audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=insurer_support")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify audience type
        assert data["audience_type"] == "insurer_support"
        assert data["audience_label"] == "Insurer / Support Contact View"
        
        # Verify items have criticality but NOT handling_requirements
        for item in data["items"]:
            assert "criticality" in item and item["criticality"] is not None, f"Insurer should see criticality for {item['title']}"
            assert item.get("handling_requirements") is None, f"Insurer should NOT see handling_requirements for {item['title']}"
        
        # Verify custody chain does NOT have timestamps for insurer
        for record in data["custody_chain"]:
            assert record.get("timestamp") is None, "Insurer should NOT see timestamps"
        
        # Verify disclosure notice
        assert "insurance/support purposes" in data["disclosure_notice"].lower()
        
        print("PASS: Insurer/Support view shows criticality but NOT handling requirements")
    
    def test_evidence_pack_operations_view(self):
        """Test evidence pack returns bounded view for operations audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=operations")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify audience type
        assert data["audience_type"] == "operations"
        assert data["audience_label"] == "Operations View"
        
        # Verify items have handling_requirements but NOT criticality
        for item in data["items"]:
            assert item.get("criticality") is None, f"Operations should NOT see criticality for {item['title']}"
            assert "handling_requirements" in item and item["handling_requirements"] is not None, f"Operations should see handling_requirements for {item['title']}"
        
        # Verify custody chain does NOT have timestamps for operations
        for record in data["custody_chain"]:
            assert record.get("timestamp") is None, "Operations should NOT see timestamps"
        
        # Verify disclosure notice
        assert "operational" in data["disclosure_notice"].lower()
        
        print("PASS: Operations view shows handling requirements but NOT criticality")
    
    # ==================== POST /api/governance/travel/baggage/share ====================
    
    def test_create_share_link_passenger(self):
        """Test creating a share link for passenger audience"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=48")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify share link structure
        assert "share_id" in data
        assert data["share_id"].startswith("SHR-"), f"Share ID should start with SHR-, got {data['share_id']}"
        assert data["audience_type"] == "passenger"
        assert "created_at" in data
        assert "expires_at" in data
        assert data["expiry_hours"] == 48
        assert data["max_accesses"] == 10
        assert "share_url_hint" in data
        assert data["share_id"] in data["share_url_hint"]
        
        print(f"PASS: Created share link {data['share_id']} for passenger")
    
    def test_create_share_link_insurer_support(self):
        """Test creating a share link for insurer/support audience"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=insurer_support&expiry_hours=48")
        assert response.status_code == 200
        
        data = response.json()
        
        assert data["share_id"].startswith("SHR-")
        assert data["audience_type"] == "insurer_support"
        assert data["expiry_hours"] == 48
        
        print(f"PASS: Created share link {data['share_id']} for insurer_support")
    
    def test_create_share_link_operations(self):
        """Test creating a share link for operations audience"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=operations&expiry_hours=48")
        assert response.status_code == 200
        
        data = response.json()
        
        assert data["share_id"].startswith("SHR-")
        assert data["audience_type"] == "operations"
        assert data["expiry_hours"] == 48
        
        print(f"PASS: Created share link {data['share_id']} for operations")
    
    def test_create_share_link_custom_expiry(self):
        """Test creating a share link with custom expiry hours"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=24")
        assert response.status_code == 200
        
        data = response.json()
        assert data["expiry_hours"] == 24
        
        print("PASS: Created share link with custom 24-hour expiry")
    
    # ==================== GET /api/governance/travel/baggage/evidence-pack/pdf-content ====================
    
    def test_pdf_content_passenger(self):
        """Test PDF content generation for passenger audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack/pdf-content?audience=passenger")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify PDF content structure
        assert data["title"] == "Essential Baggage Evidence Pack"
        assert data["subtitle"] == "Passenger View"
        assert "generated" in data
        assert "journey_ref" in data
        
        # Verify summary
        assert data["summary"]["total_items"] == 3
        assert data["summary"]["delivered"] == 3
        assert data["summary"]["rerouted"] == 1
        assert data["summary"]["custody_transfers"] == 5
        
        # Verify items have both criticality and handling for passenger
        for item in data["items"]:
            assert "criticality" in item and item["criticality"] is not None
            assert "handling" in item and item["handling"] is not None
        
        # Verify custody chain
        assert len(data["custody_chain"]) == 5
        
        # Verify disclosure notice and footer
        assert "disclosure_notice" in data
        assert "footer" in data
        assert "KATLAS governance" in data["footer"]
        
        print("PASS: PDF content for passenger includes all details")
    
    def test_pdf_content_insurer_support(self):
        """Test PDF content generation for insurer/support audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack/pdf-content?audience=insurer_support")
        assert response.status_code == 200
        
        data = response.json()
        
        assert data["subtitle"] == "Insurer / Support Contact View"
        
        # Verify items have criticality but NOT handling
        for item in data["items"]:
            assert "criticality" in item and item["criticality"] is not None
            assert item.get("handling") is None
        
        print("PASS: PDF content for insurer shows criticality but NOT handling")
    
    def test_pdf_content_operations(self):
        """Test PDF content generation for operations audience"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack/pdf-content?audience=operations")
        assert response.status_code == 200
        
        data = response.json()
        
        assert data["subtitle"] == "Operations View"
        
        # Verify items have handling but NOT criticality
        for item in data["items"]:
            assert item.get("criticality") is None
            assert "handling" in item and item["handling"] is not None
        
        print("PASS: PDF content for operations shows handling but NOT criticality")
    
    # ==================== GET /api/governance/travel/baggage/share/{share_id} ====================
    
    def test_get_shared_evidence_by_share_id(self):
        """Test retrieving shared evidence pack by share ID"""
        # First create a share link
        create_response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=48")
        assert create_response.status_code == 200
        share_id = create_response.json()["share_id"]
        
        # Then retrieve the evidence pack using the share ID
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/share/{share_id}?audience=passenger")
        assert response.status_code == 200
        
        data = response.json()
        
        # Verify the share_id is included in the response
        assert data["share_id"] == share_id
        assert data["audience_type"] == "passenger"
        
        print(f"PASS: Retrieved shared evidence pack using share ID {share_id}")


class TestBoundedDisclosureRules:
    """Test that bounded disclosure rules are correctly applied"""
    
    def test_passenger_sees_all(self):
        """Verify passenger sees both criticality AND handling requirements"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=passenger")
        data = response.json()
        
        medication_pack = next(item for item in data["items"] if item["title"] == "Medication Pack")
        
        # Passenger should see criticality
        assert medication_pack["criticality"] == "high"
        
        # Passenger should see handling requirements
        assert "Temperature-controlled" in medication_pack["handling_requirements"]
        assert "Time-sensitive" in medication_pack["handling_requirements"]
        
        print("PASS: Passenger sees both criticality (high) AND handling requirements (Temperature-controlled, etc.)")
    
    def test_insurer_sees_criticality_not_handling(self):
        """Verify insurer sees criticality but NOT handling requirements"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=insurer_support")
        data = response.json()
        
        medication_pack = next(item for item in data["items"] if item["title"] == "Medication Pack")
        
        # Insurer should see criticality
        assert medication_pack["criticality"] == "high"
        
        # Insurer should NOT see handling requirements
        assert medication_pack.get("handling_requirements") is None
        
        print("PASS: Insurer sees criticality (high) but NOT handling requirements")
    
    def test_operations_sees_handling_not_criticality(self):
        """Verify operations sees handling requirements but NOT criticality"""
        response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience=operations")
        data = response.json()
        
        medication_pack = next(item for item in data["items"] if item["title"] == "Medication Pack")
        
        # Operations should NOT see criticality
        assert medication_pack.get("criticality") is None
        
        # Operations should see handling requirements
        assert "Temperature-controlled" in medication_pack["handling_requirements"]
        
        print("PASS: Operations sees handling requirements but NOT criticality")
    
    def test_summary_stats_consistent_across_audiences(self):
        """Verify summary stats are consistent across all audiences"""
        audiences = ["passenger", "insurer_support", "operations"]
        summaries = []
        
        for audience in audiences:
            response = requests.get(f"{BASE_URL}/api/governance/travel/baggage/evidence-pack?audience={audience}")
            summaries.append(response.json()["summary"])
        
        # All audiences should see the same summary stats
        for summary in summaries:
            assert summary["total_items"] == 3
            assert summary["items_delivered"] == 3
            assert summary["items_rerouted"] == 1
            assert summary["custody_transfers"] == 5
        
        print("PASS: Summary stats (3 items, 3 delivered, 1 rerouted, 5 transfers) consistent across all audiences")


class TestShareLinkProperties:
    """Test share link properties and validation"""
    
    def test_share_id_format(self):
        """Verify share ID has correct format (SHR- prefix)"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=48")
        data = response.json()
        
        share_id = data["share_id"]
        assert share_id.startswith("SHR-")
        assert len(share_id) == 16  # SHR- + 12 hex chars
        
        print(f"PASS: Share ID format correct: {share_id}")
    
    def test_expiry_time_calculation(self):
        """Verify expiry time is correctly calculated"""
        from datetime import datetime
        
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=48")
        data = response.json()
        
        created = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(data["expires_at"].replace("Z", "+00:00"))
        
        diff_hours = (expires - created).total_seconds() / 3600
        assert 47.9 < diff_hours < 48.1, f"Expected ~48 hours, got {diff_hours}"
        
        print(f"PASS: Expiry time correctly set to 48 hours from creation")
    
    def test_max_accesses_default(self):
        """Verify max_accesses defaults to 10"""
        response = requests.post(f"{BASE_URL}/api/governance/travel/baggage/share?audience=passenger&expiry_hours=48")
        data = response.json()
        
        assert data["max_accesses"] == 10
        
        print("PASS: max_accesses defaults to 10")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
