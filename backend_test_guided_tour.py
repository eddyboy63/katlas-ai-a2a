#!/usr/bin/env python3
"""
Guided Tour Specific Backend API Testing
Tests the auto-apply functionality for stressor toggles and severity changes
"""

import requests
import sys
import json
from datetime import datetime

class GuidedTourAPITester:
    def __init__(self, base_url="https://atlas-ai-test.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status=200, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                
                # Try to parse JSON response
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    print(f"   Response: Non-JSON content")
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    "test": name,
                    "endpoint": endpoint,
                    "expected": expected_status,
                    "actual": response.status_code,
                    "error": response.text[:200]
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                "test": name,
                "endpoint": endpoint,
                "error": str(e)
            })
            return False, {}

    def test_stressor_auto_apply(self):
        """Test stressor toggle auto-apply functionality"""
        print("\n" + "="*60)
        print("TESTING STRESSOR AUTO-APPLY FUNCTIONALITY")
        print("="*60)
        
        # Test baseline (all stressors)
        success, baseline_data = self.run_test("Baseline Demo (All Stressors)", "GET", "api/resilience/demo", 200)
        if not success:
            return
            
        baseline_zones = len(baseline_data.get('insight', {}).get('pressure_zones', []))
        baseline_actions = len(baseline_data.get('actions', []))
        baseline_evidence = len(baseline_data.get('evidence_pack', {}).get('entries', []))
        
        print(f"   📊 Baseline: {baseline_zones} zones, {baseline_actions} actions, {baseline_evidence} evidence entries")
        
        # Test with reduced stressors (power_outage off)
        success, reduced_data = self.run_test("Reduced Stressors (power_outage off)", "GET", "api/resilience/demo?stressors=heatwave,transport_disruption,public_event", 200)
        if success:
            reduced_zones = len(reduced_data.get('insight', {}).get('pressure_zones', []))
            reduced_actions = len(reduced_data.get('actions', []))
            reduced_evidence = len(reduced_data.get('evidence_pack', {}).get('entries', []))
            
            print(f"   📊 Reduced: {reduced_zones} zones, {reduced_actions} actions, {reduced_evidence} evidence entries")
            
            # Verify changes (should be different)
            if reduced_actions != baseline_actions:
                print(f"   ✅ Stressor toggle affects actions: {baseline_actions} → {reduced_actions} (Δ{reduced_actions - baseline_actions})")
            else:
                print(f"   ⚠️  Stressor toggle may not be affecting actions")
                
            if reduced_evidence != baseline_evidence:
                print(f"   ✅ Stressor toggle affects evidence: {baseline_evidence} → {reduced_evidence} (Δ{reduced_evidence - baseline_evidence})")
            else:
                print(f"   ⚠️  Stressor toggle may not be affecting evidence")
        
        # Test with minimal stressors (only heatwave)
        success, minimal_data = self.run_test("Minimal Stressors (heatwave only)", "GET", "api/resilience/demo?stressors=heatwave", 200)
        if success:
            minimal_zones = len(minimal_data.get('insight', {}).get('pressure_zones', []))
            minimal_actions = len(minimal_data.get('actions', []))
            minimal_evidence = len(minimal_data.get('evidence_pack', {}).get('entries', []))
            
            print(f"   📊 Minimal: {minimal_zones} zones, {minimal_actions} actions, {minimal_evidence} evidence entries")
            
            # Should be even more reduced
            if minimal_actions < reduced_actions:
                print(f"   ✅ Further stressor reduction affects actions: {reduced_actions} → {minimal_actions}")
            else:
                print(f"   ⚠️  Further stressor reduction may not be working as expected")

    def test_severity_auto_apply(self):
        """Test severity selector auto-apply functionality"""
        print("\n" + "="*60)
        print("TESTING SEVERITY AUTO-APPLY FUNCTIONALITY")
        print("="*60)
        
        # Test different severity levels
        severities = ['low', 'moderate', 'high', 'critical']
        severity_results = {}
        
        for severity in severities:
            success, data = self.run_test(f"Severity: {severity}", "GET", f"api/resilience/demo?severity={severity}", 200)
            if success:
                insight = data.get('insight', {})
                total_pop = insight.get('total_population_affected', 0)
                vulnerable_pop = insight.get('vulnerable_population', 0)
                capacity_ratio = insight.get('service_pressures', [{}])[0].get('capacity_ratio', 0) if insight.get('service_pressures') else 0
                
                severity_results[severity] = {
                    'total_population': total_pop,
                    'vulnerable_population': vulnerable_pop,
                    'capacity_ratio': capacity_ratio
                }
                
                print(f"   📊 {severity.upper()}: {total_pop:,} total pop, {vulnerable_pop:,} vulnerable, {capacity_ratio}x capacity")
        
        # Verify scaling (critical should be highest, low should be lowest)
        if len(severity_results) >= 2:
            low_pop = severity_results.get('low', {}).get('total_population', 0)
            critical_pop = severity_results.get('critical', {}).get('total_population', 0)
            
            if critical_pop > low_pop:
                print(f"   ✅ Severity scaling works: Low ({low_pop:,}) < Critical ({critical_pop:,})")
                delta = critical_pop - low_pop
                print(f"   📈 Population delta: +{delta:,} from low to critical")
            else:
                print(f"   ⚠️  Severity scaling may not be working correctly")

    def test_role_view_differences(self):
        """Test role-based view differences for Step 8"""
        print("\n" + "="*60)
        print("TESTING ROLE-BASED VIEW DIFFERENCES")
        print("="*60)
        
        roles = [
            'resilience_officer',
            'social_care_lead', 
            'transport_coordinator',
            'community_partner',
            'public_health_oversight'
        ]
        
        role_results = {}
        
        for role in roles:
            success, data = self.run_test(f"Role View: {role}", "GET", f"api/resilience/role/{role}", 200)
            if success:
                visible_actions = len(data.get('visible_actions', []))
                visible_gates = len(data.get('visible_gates', []))
                visible_handoffs = len(data.get('visible_handoffs', []))
                
                role_results[role] = {
                    'actions': visible_actions,
                    'gates': visible_gates,
                    'handoffs': visible_handoffs
                }
                
                print(f"   📊 {role}: {visible_actions} actions, {visible_gates} gates, {visible_handoffs} handoffs")
        
        # Verify role differences
        if len(role_results) >= 2:
            resilience_officer = role_results.get('resilience_officer', {})
            community_partner = role_results.get('community_partner', {})
            public_health = role_results.get('public_health_oversight', {})
            
            if resilience_officer.get('actions', 0) > community_partner.get('actions', 0):
                print(f"   ✅ Role-based access working: Resilience Officer sees more actions than Community Partner")
            
            if public_health.get('actions', 0) == 0:
                print(f"   ✅ Public Health role correctly has read-only access (0 actions)")

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("GUIDED TOUR API TEST SUMMARY")
        print("="*60)
        print(f"📊 Tests passed: {self.tests_passed}/{self.tests_run}")
        
        if self.failed_tests:
            print(f"\n❌ Failed tests ({len(self.failed_tests)}):")
            for test in self.failed_tests:
                print(f"   - {test['test']}: {test.get('error', 'Status code mismatch')}")
        else:
            print("\n✅ All guided tour API tests passed!")
            
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"\n📈 Success rate: {success_rate:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test runner"""
    print("🚀 Starting Guided Tour API Tests")
    print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = GuidedTourAPITester()
    
    # Run guided tour specific tests
    tester.test_stressor_auto_apply()
    tester.test_severity_auto_apply()
    tester.test_role_view_differences()
    
    # Print summary and return exit code
    all_passed = tester.print_summary()
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())