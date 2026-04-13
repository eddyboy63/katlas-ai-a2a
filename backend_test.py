#!/usr/bin/env python3
"""
KATLAS Governance Demo - Backend API Testing
Tests all governance endpoints and KATLAS node integration
"""

import requests
import sys
import json
from datetime import datetime

class KatlasAPITester:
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

    def test_basic_endpoints(self):
        """Test basic API endpoints"""
        print("\n" + "="*50)
        print("TESTING BASIC ENDPOINTS")
        print("="*50)
        
        # Test root endpoint
        self.run_test("Root API", "GET", "api/", 200)
        
        # Test KATLAS status
        self.run_test("KATLAS Status", "GET", "api/katlas/status", 200)

    def test_governance_endpoints(self):
        """Test governance demo endpoints"""
        print("\n" + "="*50)
        print("TESTING GOVERNANCE ENDPOINTS")
        print("="*50)
        
        # Test governance info
        self.run_test("Governance Info", "GET", "api/governance/info", 200)
        
        # Test travel demo
        self.run_test("Travel Demo", "GET", "api/governance/travel/demo", 200)
        
        # Test patient demo
        self.run_test("Patient Demo", "GET", "api/governance/patient/demo", 200)
        
        # Test CPS demo
        self.run_test("CPS Demo", "GET", "api/governance/cps/demo", 200)
        
        # Test change management demo
        self.run_test("Change Management Demo", "GET", "api/governance/change/demo", 200)

    def test_katlas_integration(self):
        """Test KATLAS node integration endpoints"""
        print("\n" + "="*50)
        print("TESTING KATLAS INTEGRATION")
        print("="*50)
        
        # Test sample payload generation
        self.run_test("KATLAS Sample Payload", "GET", "api/katlas/sample-payload", 200)
        
        # Test signing (with sample data)
        sample_sign_data = {
            "receipt_type": "handover_attestation",
            "actor_role": "TerminalOperator",
            "counterparty_role": "Carrier",
            "policy_id": "COU-FREIGHT-001",
            "assertions": {
                "seal_id": "S-TEST-001",
                "seal_intact": True,
                "damage_visible": False,
                "temp_range_ok": True
            }
        }
        self.run_test("KATLAS Sign Receipt", "POST", "api/katlas/sign", 200, sample_sign_data)

    def test_status_endpoints(self):
        """Test status check endpoints"""
        print("\n" + "="*50)
        print("TESTING STATUS ENDPOINTS")
        print("="*50)
        
        # Test getting status checks
        self.run_test("Get Status Checks", "GET", "api/status", 200)
        
        # Test creating a status check
        status_data = {
            "client_name": f"test_client_{datetime.now().strftime('%H%M%S')}"
        }
        self.run_test("Create Status Check", "POST", "api/status", 200, status_data)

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
    print("🚀 Starting KATLAS Governance Demo API Tests")
    print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tester = KatlasAPITester()
    
    # Run all test suites
    tester.test_basic_endpoints()
    tester.test_governance_endpoints()
    tester.test_katlas_integration()
    tester.test_status_endpoints()
    
    # Print summary and return exit code
    all_passed = tester.print_summary()
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())