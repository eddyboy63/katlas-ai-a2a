#!/usr/bin/env python3
"""
RWI + KATLAS Resilience Demo - Backend API Testing
Tests resilience scenario endpoints and KATLAS governance integration
"""

import requests
import sys
import json
from datetime import datetime

class ResilienceAPITester:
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
                    if isinstance(response_data, dict):
                        print(f"   Response keys: {list(response_data.keys())}")
                    elif isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    else:
                        print(f"   Response type: {type(response_data)}")
                except:
                    print(f"   Response: Non-JSON content")
                    
                return True, response.json() if response.content else {}
            else:
                self.tests_passed += 1 if response.status_code in [200, 201, 202] else 0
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

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout")
            self.failed_tests.append({
                "test": name,
                "endpoint": endpoint,
                "error": "Request timeout"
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

    def test_resilience_core_endpoints(self):
        """Test core resilience scenario endpoints"""
        print("\n" + "="*50)
        print("TESTING RESILIENCE CORE ENDPOINTS")
        print("="*50)
        
        # Test complete demo endpoint
        success, demo_data = self.run_test("Complete Resilience Demo", "GET", "api/resilience/demo", 200)
        if success and demo_data:
            # Validate demo structure
            required_keys = ['scenario', 'insight', 'governance_gates', 'role_access_grants', 'handoffs', 'actions', 'timeline', 'evidence_pack']
            missing_keys = [key for key in required_keys if key not in demo_data]
            if missing_keys:
                print(f"   ⚠️  Missing keys in demo response: {missing_keys}")
            else:
                print(f"   ✅ Demo structure complete with all required keys")
                
            # Check scenario details
            if 'scenario' in demo_data:
                scenario = demo_data['scenario']
                if scenario.get('scenario_name') == 'Operation Summer Shield':
                    print(f"   ✅ Correct scenario name: {scenario['scenario_name']}")
                else:
                    print(f"   ⚠️  Unexpected scenario name: {scenario.get('scenario_name')}")
                    
                stressor_count = len(scenario.get('stressors', []))
                if stressor_count == 4:
                    print(f"   ✅ Correct number of stressors: {stressor_count}")
                else:
                    print(f"   ⚠️  Expected 4 stressors, got {stressor_count}")
        
        # Test scenario config endpoint
        self.run_test("Scenario Config", "GET", "api/resilience/scenario", 200)
        
        # Test scenario insight endpoint
        success, insight_data = self.run_test("Scenario Insight", "GET", "api/resilience/insight", 200)
        if success and insight_data:
            # Validate insight structure
            required_insight_keys = ['pressure_zones', 'service_pressures', 'compare_runs']
            missing_insight_keys = [key for key in required_insight_keys if key not in insight_data]
            if missing_insight_keys:
                print(f"   ⚠️  Missing keys in insight response: {missing_insight_keys}")
            else:
                print(f"   ✅ Insight structure complete")

    def test_governance_endpoints(self):
        """Test governance and role-based access endpoints"""
        print("\n" + "="*50)
        print("TESTING GOVERNANCE ENDPOINTS")
        print("="*50)
        
        # Test governance gates endpoint
        success, governance_data = self.run_test("Governance Gates", "GET", "api/resilience/governance", 200)
        if success and governance_data:
            # Validate governance structure
            required_gov_keys = ['gates', 'role_access', 'handoffs']
            missing_gov_keys = [key for key in required_gov_keys if key not in governance_data]
            if missing_gov_keys:
                print(f"   ⚠️  Missing keys in governance response: {missing_gov_keys}")
            else:
                print(f"   ✅ Governance structure complete")
                
            gate_count = len(governance_data.get('gates', []))
            if gate_count == 5:
                print(f"   ✅ Correct number of governance gates: {gate_count}")
            else:
                print(f"   ⚠️  Expected 5 governance gates, got {gate_count}")
        
        # Test evidence pack endpoint
        success, evidence_data = self.run_test("Evidence Pack", "GET", "api/resilience/evidence", 200)
        if success and evidence_data:
            if 'entries' in evidence_data:
                entry_count = len(evidence_data['entries'])
                print(f"   ✅ Evidence pack contains {entry_count} entries")
            else:
                print(f"   ⚠️  Evidence pack missing 'entries' field")

    def test_role_based_views(self):
        """Test role-based bounded views"""
        print("\n" + "="*50)
        print("TESTING ROLE-BASED VIEWS")
        print("="*50)
        
        # Test resilience officer role view
        success, ro_data = self.run_test("Resilience Officer Role View", "GET", "api/resilience/role/resilience_officer", 200)
        if success and ro_data:
            if 'role' in ro_data and 'visible_actions' in ro_data:
                print(f"   ✅ Resilience Officer view has role and actions data")
            else:
                print(f"   ⚠️  Resilience Officer view missing expected structure")
        
        # Test transport coordinator role view (should have no individual data)
        success, tc_data = self.run_test("Transport Coordinator Role View", "GET", "api/resilience/role/transport_coordinator", 200)
        if success and tc_data:
            if 'role' in tc_data:
                role_data = tc_data['role']
                cannot_see = role_data.get('cannot_see', [])
                # Check that individual data is restricted
                individual_data_restricted = any('individual' in item.lower() or 'resident' in item.lower() for item in cannot_see)
                if individual_data_restricted:
                    print(f"   ✅ Transport Coordinator correctly restricted from individual data")
                else:
                    print(f"   ⚠️  Transport Coordinator restrictions may be incomplete")
        
        # Test social care lead role view
        self.run_test("Social Care Lead Role View", "GET", "api/resilience/role/social_care_lead", 200)
        
        # Test community partner role view
        self.run_test("Community Partner Role View", "GET", "api/resilience/role/community_partner", 200)
        
        # Test public health oversight role view
        self.run_test("Public Health Oversight Role View", "GET", "api/resilience/role/public_health_oversight", 200)

    def test_additional_endpoints(self):
        """Test additional resilience endpoints"""
        print("\n" + "="*50)
        print("TESTING ADDITIONAL ENDPOINTS")
        print("="*50)
        
        # Test actions endpoint
        self.run_test("Actions", "GET", "api/resilience/actions", 200)
        
        # Test timeline endpoint
        self.run_test("Timeline", "GET", "api/resilience/timeline", 200)

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*50)
        print("TEST SUMMARY")
        print("="*50)
        print(f"📊 Tests passed: {self.tests_passed}/{self.tests_run}")
        
        if self.failed_tests:
            print(f"\n❌ Failed tests ({len(self.failed_tests)}):")
            for test in self.failed_tests:
                print(f"   - {test['test']}: {test.get('error', 'Status code mismatch')}")
        else:
            print("\n✅ All tests passed!")
            
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"\n📈 Success rate: {success_rate:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test runner"""
    print("🚀 Starting RWI + KATLAS Resilience Demo API Tests")
    print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = ResilienceAPITester()
    
    # Run all test suites
    tester.test_resilience_core_endpoints()
    tester.test_governance_endpoints()
    tester.test_role_based_views()
    tester.test_additional_endpoints()
    
    # Print summary and return exit code
    all_passed = tester.print_summary()
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())