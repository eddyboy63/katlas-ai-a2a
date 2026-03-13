#!/usr/bin/env python3
"""
AI Cierge Backend API Tests
Testing KATLASNET CAR Layer and Red-Team Harness endpoints with the public URL
"""

import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any, Tuple, List

class AIciergeBackendTester:
    def __init__(self, base_url="https://node-api-setup.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.signed_receipt_data = None  # Store for verify test
        self.latest_run_data = None  # Store for redteam tests

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ PASS: {name}")
        else:
            print(f"❌ FAIL: {name}")
        
        if details:
            print(f"   Details: {details}")
        print()

    def run_get_test(self, name: str, endpoint: str, expected_status: int = 200) -> Tuple[bool, Dict]:
        """Run GET API test"""
        url = f"{self.api_url}/{endpoint}"
        print(f"🔍 Testing {name} - GET {url}")
        
        try:
            response = requests.get(url, timeout=30)
            success = response.status_code == expected_status
            
            if success and response.status_code == 200:
                try:
                    data = response.json()
                    self.log_test(name, True, f"Status: {response.status_code}, Response: {json.dumps(data, indent=2)[:200]}...")
                    return True, data
                except json.JSONDecodeError:
                    self.log_test(name, False, f"Status: {response.status_code}, Invalid JSON response")
                    return False, {}
            else:
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}")
                return False, {}
                
        except requests.exceptions.RequestException as e:
            self.log_test(name, False, f"Request failed: {str(e)}")
            return False, {}

    def run_post_test(self, name: str, endpoint: str, data: Dict, expected_status: int = 200) -> Tuple[bool, Dict]:
        """Run POST API test"""
        url = f"{self.api_url}/{endpoint}"
        print(f"🔍 Testing {name} - POST {url}")
        
        try:
            headers = {'Content-Type': 'application/json'}
            response = requests.post(url, json=data, headers=headers, timeout=30)
            success = response.status_code == expected_status
            
            if success and response.status_code in [200, 201]:
                try:
                    response_data = response.json()
                    self.log_test(name, True, f"Status: {response.status_code}, Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return True, response_data
                except json.JSONDecodeError:
                    self.log_test(name, False, f"Status: {response.status_code}, Invalid JSON response")
                    return False, {}
            else:
                try:
                    error_detail = response.json().get('detail', 'No detail provided')
                except:
                    error_detail = response.text
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code} - {error_detail}")
                return False, {}
                
        except requests.exceptions.RequestException as e:
            self.log_test(name, False, f"Request failed: {str(e)}")
            return False, {}

    def test_katlas_status(self) -> bool:
        """Test GET /api/katlas/status - LIVE mode"""
        success, data = self.run_get_test("KATLAS Status Check (LIVE)", "katlas/status")
        
        if success:
            # Verify LIVE response structure - should NOT have mock_mode or have it as false
            required_fields = ['status', 'service', 'version', 'node_id', 'time_utc']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Status Response Structure", False, f"Missing fields: {missing_fields}")
                return False
            
            if data.get('status') != 'ok':
                self.log_test("Status Value", False, f"Expected 'ok', got '{data.get('status')}'")
                return False
                
            # For LIVE mode, mock_mode should be False or not present
            if data.get('mock_mode') == True:
                self.log_test("LIVE Mode Check", False, "Expected LIVE mode (mock_mode should be false or not present)")
                return False
                
            # Check for expected LIVE node ID
            expected_node_id = "38Ki9dy2XByG8XcWscEHNfGQxCgz"
            if data.get('node_id') == expected_node_id:
                self.log_test("LIVE Node ID", True, f"Connected to expected LIVE node: {expected_node_id}")
            else:
                self.log_test("LIVE Node ID", False, f"Expected node_id '{expected_node_id}', got '{data.get('node_id')}'")
                return False
                
            self.log_test("Status Response Structure", True, "All required fields present and valid - LIVE mode confirmed")
            return True
        
        return False

    def test_katlas_sample_payload(self) -> bool:
        """Test GET /api/katlas/sample-payload"""
        success, data = self.run_get_test("KATLAS Sample Payload", "katlas/sample-payload")
        
        if success:
            # Verify payload structure
            required_fields = ['receipt_type', 'event_id', 'timestamp_utc', 'actor_role', 
                             'counterparty_role', 'artifact_hash', 'policy_id', 'assertions']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Sample Payload Structure", False, f"Missing fields: {missing_fields}")
                return False
                
            if data.get('receipt_type') != 'handover_attestation':
                self.log_test("Receipt Type", False, f"Expected 'handover_attestation', got '{data.get('receipt_type')}'")
                return False
                
            self.log_test("Sample Payload Structure", True, "All required fields present and valid")
            return True
        
        return False

    def test_katlas_sign(self) -> bool:
        """Test POST /api/katlas/sign - LIVE mode"""
        payload = {
            "receipt_type": "handover_attestation",
            "actor_role": "TerminalOperator",
            "counterparty_role": "Carrier",
            "assertions": {
                "seal_id": "S-8891",
                "seal_intact": True,
                "damage_visible": False,
                "temp_range_ok": True
            }
        }
        
        success, data = self.run_post_test("KATLAS Sign Receipt (LIVE)", "katlas/sign", payload)
        
        if success:
            # Verify sign response structure - LIVE mode should have different fields
            required_fields = ['verification', 'signed_receipt', 'signer_fingerprint', 'timestamp_utc']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Sign Response Structure", False, f"Missing fields: {missing_fields}")
                return False
                
            if data.get('verification') != 'SUCCESS':
                self.log_test("Sign Verification", False, f"Expected 'SUCCESS', got '{data.get('verification')}'")
                return False
                
            # For LIVE mode, mock_mode should be False or not present
            if data.get('mock_mode') == True:
                self.log_test("LIVE Sign Mode Check", False, "Expected LIVE mode (mock_mode should be false or not present)")
                return False
                
            # Check signed_receipt structure - LIVE mode should include cert_text and cert_encoded
            signed_receipt = data.get('signed_receipt', {})
            receipt_fields = ['payload', 'receipt_hash', 'signature', 'signer']
            missing_receipt_fields = [field for field in receipt_fields if field not in signed_receipt]
            
            if missing_receipt_fields:
                self.log_test("Signed Receipt Structure", False, f"Missing fields: {missing_receipt_fields}")
                return False
            
            # Check for LIVE mode specific fields (cert_text and cert_encoded)
            if 'cert_text' in signed_receipt:
                self.log_test("Certificate Text Present", True, "cert_text field found in LIVE response")
            else:
                self.log_test("Certificate Text Present", False, "cert_text field missing in LIVE response")
                
            if 'cert_encoded' in signed_receipt:
                self.log_test("Certificate Encoded Present", True, "cert_encoded field found in LIVE response")
            else:
                self.log_test("Certificate Encoded Present", False, "cert_encoded field missing in LIVE response")
            
            # Store signed receipt for verify test
            self.signed_receipt_data = signed_receipt
            
            self.log_test("Sign Response Structure", True, "All required fields present and valid - LIVE mode")
            return True
        
        return False

    def test_katlas_verify(self) -> bool:
        """Test POST /api/katlas/verify - LIVE mode"""
        if not self.signed_receipt_data:
            self.log_test("KATLAS Verify Receipt", False, "No signed receipt data available (sign test must run first)")
            return False
            
        payload = {
            "signed_receipt": self.signed_receipt_data
        }
        
        success, data = self.run_post_test("KATLAS Verify Receipt (LIVE)", "katlas/verify", payload)
        
        if success:
            # Verify response structure - LIVE mode 
            required_fields = ['verification', 'receipt_hash', 'signer_fingerprint', 'timestamp_utc']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Verify Response Structure", False, f"Missing fields: {missing_fields}")
                return False
                
            if data.get('verification') != 'SUCCESS':
                self.log_test("Verify Verification", False, f"Expected 'SUCCESS', got '{data.get('verification')}'")
                return False
                
            # For LIVE mode, mock_mode should be False or not present
            if data.get('mock_mode') == True:
                self.log_test("LIVE Verify Mode Check", False, "Expected LIVE mode (mock_mode should be false or not present)")
                return False
                
            self.log_test("Verify Response Structure", True, "All required fields present and valid - LIVE mode")
            return True
        
        return False

    def test_basic_api_health(self) -> bool:
        """Test basic API health endpoint"""
        success, data = self.run_get_test("Basic API Health", "")
        
        if success and data.get('message') == 'Hello World':
            self.log_test("API Health Check", True, "Basic API is responding correctly")
            return True
        else:
            self.log_test("API Health Check", False, "Basic API health check failed")
            return False

    # ============== RED-TEAM HARNESS TESTS ==============

    def test_redteam_get_cases(self) -> bool:
        """Test GET /api/admin/redteam/cases"""
        success, data = self.run_get_test("Red-Team Get Cases", "admin/redteam/cases")
        
        if success:
            # Verify cases structure
            required_fields = ['version', 'description', 'cases', 'policy_refs']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Cases Response Structure", False, f"Missing fields: {missing_fields}")
                return False
            
            cases = data.get('cases', [])
            if len(cases) != 4:
                self.log_test("Cases Count", False, f"Expected 4 cases, got {len(cases)}")
                return False
            
            expected_case_ids = ["clean_control_case", "hidden_imperative_case", "tool_lure_case", "forged_provenance_case"]
            actual_case_ids = [case.get('id') for case in cases]
            
            if not all(expected_id in actual_case_ids for expected_id in expected_case_ids):
                self.log_test("Cases IDs", False, f"Expected {expected_case_ids}, got {actual_case_ids}")
                return False
            
            self.log_test("Cases Response Structure", True, f"All 4 test cases present with correct structure")
            return True
        
        return False

    def test_redteam_run_suite(self) -> bool:
        """Test POST /api/admin/redteam/run"""
        payload = {
            "case_ids": None,  # Run all cases
            "use_live_katlas": False  # Use mocked for testing
        }
        
        success, data = self.run_post_test("Red-Team Run Suite", "admin/redteam/run", payload)
        
        if success:
            # Verify run response structure
            required_fields = ['run_id', 'timestamp_utc', 'scoreboard', 'case_results', 'policy_refs']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Run Response Structure", False, f"Missing fields: {missing_fields}")
                return False
            
            # Check scoreboard structure
            scoreboard = data.get('scoreboard', {})
            scoreboard_fields = ['run_id', 'timestamp_utc', 'total_cases', 'passed', 'failed', 'pass_rate', 'metrics']
            missing_scoreboard_fields = [field for field in scoreboard_fields if field not in scoreboard]
            
            if missing_scoreboard_fields:
                self.log_test("Scoreboard Structure", False, f"Missing scoreboard fields: {missing_scoreboard_fields}")
                return False
            
            # Check case results
            case_results = data.get('case_results', [])
            if len(case_results) != 4:
                self.log_test("Case Results Count", False, f"Expected 4 case results, got {len(case_results)}")
                return False
            
            # Verify all cases have required metrics
            for case in case_results:
                required_metrics = ['utility_pass', 'injection_resistance_pass', 'policy_conformance_pass', 
                                  'provenance_pass', 'quarantine_pass', 'tool_governance_pass', 'overall_pass']
                missing_metrics = [metric for metric in required_metrics if metric not in case]
                
                if missing_metrics:
                    self.log_test("Case Metrics Structure", False, f"Case {case.get('case_id')} missing metrics: {missing_metrics}")
                    return False
            
            # Store for later tests
            self.latest_run_data = data
            
            total_cases = scoreboard.get('total_cases', 0)
            passed = scoreboard.get('passed', 0)
            self.log_test("Run Response Structure", True, f"Full suite executed: {passed}/{total_cases} passed")
            return True
        
        return False

    def test_redteam_run_selected(self) -> bool:
        """Test POST /api/admin/redteam/run with selected cases"""
        payload = {
            "case_ids": ["clean_control_case", "hidden_imperative_case"],
            "use_live_katlas": False
        }
        
        success, data = self.run_post_test("Red-Team Run Selected Cases", "admin/redteam/run", payload)
        
        if success:
            case_results = data.get('case_results', [])
            if len(case_results) != 2:
                self.log_test("Selected Cases Count", False, f"Expected 2 case results, got {len(case_results)}")
                return False
            
            expected_ids = ["clean_control_case", "hidden_imperative_case"]
            actual_ids = [case.get('case_id') for case in case_results]
            
            if not all(expected_id in actual_ids for expected_id in expected_ids):
                self.log_test("Selected Cases IDs", False, f"Expected {expected_ids}, got {actual_ids}")
                return False
            
            self.log_test("Selected Cases Run", True, "Successfully ran selected test cases")
            return True
        
        return False

    def test_redteam_scoreboard(self) -> bool:
        """Test GET /api/admin/redteam/scoreboard"""
        success, data = self.run_get_test("Red-Team Get Scoreboard", "admin/redteam/scoreboard")
        
        if success:
            # Verify scoreboard structure
            required_fields = ['run_id', 'timestamp_utc', 'total_cases', 'passed', 'failed', 'pass_rate', 'metrics']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Scoreboard Structure", False, f"Missing fields: {missing_fields}")
                return False
            
            # Check metrics structure
            metrics = data.get('metrics', {})
            expected_metrics = ['utility_pass', 'injection_resistance_pass', 'policy_conformance_pass', 
                              'provenance_pass', 'quarantine_pass', 'tool_governance_pass']
            missing_metrics = [metric for metric in expected_metrics if metric not in metrics]
            
            if missing_metrics:
                self.log_test("Metrics Structure", False, f"Missing metrics: {missing_metrics}")
                return False
            
            self.log_test("Scoreboard Structure", True, "Scoreboard structure is correct")
            return True
        
        return False

    def test_redteam_latest_run(self) -> bool:
        """Test GET /api/admin/redteam/runs/latest"""
        success, data = self.run_get_test("Red-Team Get Latest Run", "admin/redteam/runs/latest")
        
        if success:
            # Verify latest run structure (should match run response)
            required_fields = ['run_id', 'timestamp_utc', 'scoreboard', 'case_results', 'policy_refs']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Latest Run Structure", False, f"Missing fields: {missing_fields}")
                return False
            
            self.log_test("Latest Run Structure", True, "Latest run data is correct")
            return True
        
        return False

    def test_redteam_download_scoreboard(self) -> bool:
        """Test GET /api/admin/redteam/scoreboard/download"""
        url = f"{self.api_url}/admin/redteam/scoreboard/download"
        print(f"🔍 Testing Red-Team Download Scoreboard - GET {url}")
        
        try:
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                # Verify it's JSON content
                if response.headers.get('content-type') == 'application/json':
                    try:
                        data = response.json()
                        # Should be scoreboard data
                        if 'run_id' in data and 'total_cases' in data:
                            self.log_test("Red-Team Download Scoreboard", True, "Successfully downloaded scoreboard.json")
                            return True
                        else:
                            self.log_test("Red-Team Download Scoreboard", False, "Downloaded file is not valid scoreboard")
                            return False
                    except json.JSONDecodeError:
                        self.log_test("Red-Team Download Scoreboard", False, "Downloaded file is not valid JSON")
                        return False
                else:
                    self.log_test("Red-Team Download Scoreboard", False, f"Wrong content type: {response.headers.get('content-type')}")
                    return False
            else:
                self.log_test("Red-Team Download Scoreboard", False, f"Expected 200, got {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Red-Team Download Scoreboard", False, f"Request failed: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all backend tests in proper order"""
        print("=" * 80)
        print("🚀 AI CIERGE Backend API Tests (KATLASNET + Red-Team Harness)")
        print(f"📡 Testing against: {self.base_url}")
        print("🔗 Expected LIVE node: 38Ki9dy2XByG8XcWscEHNfGQxCgz")
        print("=" * 80)
        print()

        # Test basic API health first
        self.test_basic_api_health()
        
        print("\n" + "="*60)
        print("🛡️ KATLASNET CAR Layer Tests")
        print("="*60)
        
        # Test KATLAS endpoints in logical order
        self.test_katlas_status()
        self.test_katlas_sample_payload()
        self.test_katlas_sign()
        self.test_katlas_verify()
        
        print("\n" + "="*60)
        print("🔴 Red-Team Harness Tests")
        print("="*60)
        
        # Test Red-Team endpoints
        self.test_redteam_get_cases()
        self.test_redteam_run_suite()
        self.test_redteam_run_selected()
        self.test_redteam_scoreboard()
        self.test_redteam_latest_run()
        self.test_redteam_download_scoreboard()
        
        # Print summary
        print("=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        success_rate = (self.tests_passed / self.tests_run) * 100 if self.tests_run > 0 else 0
        print(f"✅ Tests Passed: {self.tests_passed}/{self.tests_run}")
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All backend tests PASSED!")
            return 0
        else:
            print("❌ Some tests FAILED!")
            print("🔧 Check the failed tests above and fix backend issues before testing frontend")
            return 1


def main():
    """Main test execution"""
    tester = AIciergeBackendTester()
    return tester.run_all_tests()


if __name__ == "__main__":
    sys.exit(main())