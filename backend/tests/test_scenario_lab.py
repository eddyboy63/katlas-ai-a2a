"""
Test Suite for Scenario Lab (Partner Test Mode) APIs

Tests:
- GET /api/passenger/lab/parameters - Parameter options for dropdowns
- GET /api/passenger/lab/presets - Preset configurations
- POST /api/passenger/lab/run - Run configurable test scenarios
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestScenarioLabParameters:
    """Tests for GET /api/passenger/lab/parameters endpoint"""
    
    def test_get_parameters_returns_200(self):
        """Test that parameters endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/passenger/lab/parameters returns 200")
    
    def test_parameters_has_mobility_requirements(self):
        """Test that parameters include mobility requirements"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "mobility_requirements" in data, "Missing mobility_requirements"
        assert len(data["mobility_requirements"]) >= 4, "Expected at least 4 mobility options"
        
        # Check structure
        for opt in data["mobility_requirements"]:
            assert "value" in opt, "Missing value in mobility option"
            assert "label" in opt, "Missing label in mobility option"
        
        print(f"✓ Parameters has {len(data['mobility_requirements'])} mobility requirements")
    
    def test_parameters_has_appointment_urgency(self):
        """Test that parameters include appointment urgency options"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "appointment_urgency" in data, "Missing appointment_urgency"
        urgency_values = [opt["value"] for opt in data["appointment_urgency"]]
        assert "critical" in urgency_values, "Missing 'critical' urgency option"
        assert "flexible" in urgency_values, "Missing 'flexible' urgency option"
        
        print(f"✓ Parameters has {len(data['appointment_urgency'])} urgency options")
    
    def test_parameters_has_disruption_types(self):
        """Test that parameters include disruption types"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "disruption_types" in data, "Missing disruption_types"
        disruption_values = [opt["value"] for opt in data["disruption_types"]]
        assert "service_delay" in disruption_values, "Missing 'service_delay' disruption"
        assert "lift_outage" in disruption_values, "Missing 'lift_outage' disruption"
        
        print(f"✓ Parameters has {len(data['disruption_types'])} disruption types")
    
    def test_parameters_has_disruption_severity(self):
        """Test that parameters include disruption severity options"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "disruption_severity" in data, "Missing disruption_severity"
        severity_values = [opt["value"] for opt in data["disruption_severity"]]
        assert "none" in severity_values, "Missing 'none' severity"
        assert "critical" in severity_values, "Missing 'critical' severity"
        
        print(f"✓ Parameters has {len(data['disruption_severity'])} severity levels")
    
    def test_parameters_has_unverified_advisory_types(self):
        """Test that parameters include unverified advisory types"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "unverified_advisory_types" in data, "Missing unverified_advisory_types"
        advisory_values = [opt["value"] for opt in data["unverified_advisory_types"]]
        assert "proceed_unsafe" in advisory_values, "Missing 'proceed_unsafe' advisory type"
        
        print(f"✓ Parameters has {len(data['unverified_advisory_types'])} unverified advisory types")
    
    def test_parameters_has_default_config(self):
        """Test that parameters include default configuration"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/parameters")
        data = response.json()
        
        assert "default_config" in data, "Missing default_config"
        default = data["default_config"]
        
        # Check required fields in default config
        assert "mobility_requirement" in default, "Missing mobility_requirement in default"
        assert "appointment_urgency" in default, "Missing appointment_urgency in default"
        assert "disruption_types" in default, "Missing disruption_types in default"
        
        print("✓ Parameters has default_config with required fields")


class TestScenarioLabPresets:
    """Tests for GET /api/passenger/lab/presets endpoint"""
    
    def test_get_presets_returns_200(self):
        """Test that presets endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/presets")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/passenger/lab/presets returns 200")
    
    def test_presets_has_multiple_options(self):
        """Test that presets include multiple options"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/presets")
        data = response.json()
        
        assert "presets" in data, "Missing presets array"
        assert len(data["presets"]) >= 3, f"Expected at least 3 presets, got {len(data['presets'])}"
        
        print(f"✓ Presets has {len(data['presets'])} options")
    
    def test_presets_have_required_fields(self):
        """Test that each preset has required fields"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/presets")
        data = response.json()
        
        for preset in data["presets"]:
            assert "id" in preset, f"Missing id in preset"
            assert "name" in preset, f"Missing name in preset"
            assert "config" in preset, f"Missing config in preset"
            
        print("✓ All presets have required fields (id, name, config)")
    
    def test_baseline_preset_exists(self):
        """Test that baseline preset exists"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/presets")
        data = response.json()
        
        preset_ids = [p["id"] for p in data["presets"]]
        assert "baseline" in preset_ids, "Missing 'baseline' preset"
        
        print("✓ Baseline preset exists")
    
    def test_accessibility_disruption_preset_exists(self):
        """Test that accessibility disruption preset exists"""
        response = requests.get(f"{BASE_URL}/api/passenger/lab/presets")
        data = response.json()
        
        preset_ids = [p["id"] for p in data["presets"]]
        assert "accessibility_disruption" in preset_ids, "Missing 'accessibility_disruption' preset"
        
        print("✓ Accessibility disruption preset exists")


class TestScenarioLabRun:
    """Tests for POST /api/passenger/lab/run endpoint"""
    
    def test_run_scenario_returns_200(self):
        """Test that run endpoint returns 200 with valid config"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "requires_staff_assistance": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["service_delay", "lift_outage"],
            "disruption_severity": "medium",
            "include_verified_operator": True,
            "include_verified_network": True,
            "include_station_staff": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe",
            "test_run_id": "PYTEST-001"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/passenger/lab/run",
            json=payload
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        print("✓ POST /api/passenger/lab/run returns 200")
    
    def test_run_scenario_returns_recommendation(self):
        """Test that run returns a recommendation"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "requires_staff_assistance": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["service_delay", "lift_outage"],
            "disruption_severity": "medium",
            "include_verified_operator": True,
            "include_verified_network": True,
            "include_station_staff": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe"
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "recommendation" in data, "Missing recommendation"
        assert data["recommendation"] in ["proceed", "reroute", "delay", "cancel"], \
            f"Invalid recommendation: {data['recommendation']}"
        
        print(f"✓ Run returns recommendation: {data['recommendation']}")
    
    def test_run_scenario_returns_confidence(self):
        """Test that run returns confidence level"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["service_delay"],
            "disruption_severity": "medium",
            "include_verified_operator": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe"
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "confidence_level" in data, "Missing confidence_level"
        assert data["confidence_level"] in ["low", "medium", "high"], \
            f"Invalid confidence: {data['confidence_level']}"
        
        print(f"✓ Run returns confidence_level: {data['confidence_level']}")
    
    def test_run_scenario_excludes_unverified_advisory(self):
        """Test that unverified unsafe advisory is excluded"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["lift_outage"],
            "disruption_severity": "high",
            "include_verified_operator": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe"
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "advisories_excluded" in data, "Missing advisories_excluded count"
        assert data["advisories_excluded"] >= 1, "Expected at least 1 excluded advisory"
        
        assert "excluded_details" in data, "Missing excluded_details"
        assert len(data["excluded_details"]) >= 1, "Expected at least 1 excluded detail"
        
        print(f"✓ Run excludes {data['advisories_excluded']} unverified advisory(ies)")
    
    def test_run_scenario_returns_risk_assessment(self):
        """Test that run returns risk assessment"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "wheelchair_user",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["lift_outage", "assistance_unavailable"],
            "disruption_severity": "high",
            "include_verified_operator": True,
            "include_unverified_source": False
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "risk_original" in data, "Missing risk_original"
        assert "risk_recommended" in data, "Missing risk_recommended"
        assert data["risk_original"] in ["LOW", "MEDIUM", "HIGH"], \
            f"Invalid risk_original: {data['risk_original']}"
        
        print(f"✓ Run returns risk assessment: original={data['risk_original']}, recommended={data['risk_recommended']}")
    
    def test_run_scenario_returns_katlas_signature(self):
        """Test that run returns Katlas signature status"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "important",
            "disruption_types": ["service_delay"],
            "disruption_severity": "low",
            "include_verified_operator": True,
            "include_unverified_source": False
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "katlas_signed" in data, "Missing katlas_signed"
        
        if data["katlas_signed"]:
            assert "receipt_hash" in data, "Missing receipt_hash when signed"
            print(f"✓ Run returns Katlas signature: signed=True, hash={data.get('receipt_hash', '')[:20]}...")
        else:
            print("✓ Run returns Katlas signature status: signed=False")
    
    def test_run_scenario_returns_evidence_chain(self):
        """Test that run returns evidence chain length"""
        payload = {
            "passenger_name": "Test Passenger",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "critical",
            "disruption_types": ["service_delay", "lift_outage"],
            "disruption_severity": "medium",
            "include_verified_operator": True,
            "include_verified_network": True,
            "include_station_staff": True,
            "include_unverified_source": True,
            "unverified_advisory_type": "proceed_unsafe"
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "evidence_chain_length" in data, "Missing evidence_chain_length"
        assert data["evidence_chain_length"] >= 1, "Expected at least 1 evidence chain step"
        
        print(f"✓ Run returns evidence_chain_length: {data['evidence_chain_length']} steps")
    
    def test_run_scenario_returns_parameters_used(self):
        """Test that run returns parameters used for reproducibility"""
        payload = {
            "passenger_name": "Reproducibility Test",
            "mobility_requirement": "wheelchair_user",
            "requires_lift_access": True,
            "appointment_time": "10:00",
            "appointment_urgency": "flexible",
            "disruption_types": ["platform_change"],
            "disruption_severity": "low",
            "include_verified_operator": True,
            "include_unverified_source": False
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert "parameters_used" in data, "Missing parameters_used"
        params = data["parameters_used"]
        
        assert params["passenger_name"] == "Reproducibility Test", "passenger_name mismatch"
        assert params["mobility_requirement"] == "wheelchair_user", "mobility_requirement mismatch"
        
        print("✓ Run returns parameters_used for reproducibility")
    
    def test_run_scenario_baseline_happy_path(self):
        """Test baseline scenario with no disruptions"""
        payload = {
            "passenger_name": "Happy Path Test",
            "mobility_requirement": "reduced_mobility",
            "requires_lift_access": True,
            "appointment_time": "14:30",
            "appointment_urgency": "preferred",
            "disruption_types": [],
            "disruption_severity": "none",
            "include_verified_operator": True,
            "include_unverified_source": False
        }
        
        response = requests.post(f"{BASE_URL}/api/passenger/lab/run", json=payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data["recommendation"] == "proceed", f"Expected 'proceed' for happy path, got {data['recommendation']}"
        
        print("✓ Baseline happy path returns 'proceed' recommendation")


class TestHeadlineDemo:
    """Tests for the Headline Demo endpoint"""
    
    def test_disruption_demo_returns_200(self):
        """Test that disruption demo endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/passenger/disruption/demo")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("✓ GET /api/passenger/disruption/demo returns 200")
    
    def test_disruption_demo_returns_governed_decision(self):
        """Test that demo returns governed decision"""
        response = requests.get(f"{BASE_URL}/api/passenger/disruption/demo")
        data = response.json()
        
        assert "governed_decision" in data, "Missing governed_decision"
        decision = data["governed_decision"]
        
        assert "recommendation" in decision, "Missing recommendation in decision"
        assert "passenger_profile" in decision, "Missing passenger_profile"
        assert "advisories_received" in decision, "Missing advisories_received"
        
        print(f"✓ Demo returns governed decision with recommendation: {decision['recommendation']}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
