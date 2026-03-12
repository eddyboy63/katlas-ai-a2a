#!/usr/bin/env python3
"""
KATLASNET CAR Layer Backend API Tests
Testing all backend endpoints with the public URL
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any, Tuple

class KatlasBackendTester:
    def __init__(self, base_url="https://node-api-setup.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.signed_receipt_data = None  # Store for verify test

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

    def run_all_tests(self):
        """Run all backend tests in proper order"""
        print("=" * 80)
        print("🚀 KATLASNET CAR Layer Backend API Tests (LIVE MODE)")
        print(f"📡 Testing against: {self.base_url}")
        print("🔗 Expected LIVE node: 38Ki9dy2XByG8XcWscEHNfGQxCgz")
        print("=" * 80)
        print()

        # Test basic API health first
        self.test_basic_api_health()
        
        # Test KATLAS endpoints in logical order
        self.test_katlas_status()
        self.test_katlas_sample_payload()
        self.test_katlas_sign()
        self.test_katlas_verify()
        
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
    tester = KatlasBackendTester()
    return tester.run_all_tests()


if __name__ == "__main__":
    sys.exit(main())