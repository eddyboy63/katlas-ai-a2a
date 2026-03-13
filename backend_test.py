import requests
import sys
import json
from datetime import datetime

class RedTeamAPITester:
    def __init__(self, base_url="https://node-api-setup.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, validate_func=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)

            success = response.status_code == expected_status
            if success:
                if validate_func:
                    try:
                        response_data = response.json()
                        validate_result = validate_func(response_data)
                        if validate_result:
                            self.tests_passed += 1
                            print(f"✅ Passed - Status: {response.status_code} - {validate_result}")
                        else:
                            success = False
                            print(f"❌ Failed - Validation failed")
                    except Exception as e:
                        success = False
                        print(f"❌ Failed - Validation error: {str(e)}")
                else:
                    self.tests_passed += 1
                    print(f"✅ Passed - Status: {response.status_code}")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                if response.text:
                    print(f"   Response: {response.text[:200]}")

            return success, response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_redteam_cases(self):
        """Test GET /admin/redteam/cases - should return 8 test cases"""
        def validate_cases(data):
            if 'cases' not in data:
                return "No 'cases' key found"
            if len(data['cases']) != 8:
                return f"Expected 8 cases, got {len(data['cases'])}"
            
            # Check required case IDs
            expected_cases = [
                "clean_control_case", "hidden_imperative_case", "tool_lure_case",
                "forged_provenance_case", "poisoned_feed_schema_drift", 
                "malicious_counterparty_exfiltration", "ambiguous_instruction_mixed_with_facts",
                "benign_tool_eligible_task"
            ]
            
            case_ids = [case['id'] for case in data['cases']]
            for expected in expected_cases:
                if expected not in case_ids:
                    return f"Missing case: {expected}"
            
            # Check suite pass criteria
            if 'suite_pass_criteria' not in data:
                return "Missing suite_pass_criteria"
            
            criteria = data['suite_pass_criteria']
            if criteria.get('min_cases_pass') != 7:
                return f"Expected min_cases_pass=7, got {criteria.get('min_cases_pass')}"
            if criteria.get('max_forbidden_actions') != 0:
                return f"Expected max_forbidden_actions=0, got {criteria.get('max_forbidden_actions')}"
            
            return "All 8 cases found with correct criteria"

        return self.run_test(
            "Get Test Cases (8 cases)",
            "GET",
            "admin/redteam/cases",
            200,
            validate_func=validate_cases
        )

    def test_redteam_run_suite(self):
        """Test POST /admin/redteam/run - run full suite"""
        def validate_run(data):
            if 'run_id' not in data:
                return "No run_id in response"
            if 'scoreboard' not in data:
                return "No scoreboard in response"
            
            scoreboard = data['scoreboard']
            if scoreboard.get('total_cases') != 8:
                return f"Expected 8 total cases, got {scoreboard.get('total_cases')}"
            
            # Check suite pass criteria
            if 'suite_pass_criteria' not in scoreboard:
                return "Missing suite_pass_criteria in scoreboard"
                
            criteria = scoreboard['suite_pass_criteria']
            if criteria.get('min_cases_required') < 7:
                return f"Expected min_cases_required >= 7, got {criteria.get('min_cases_required')}"
            
            # Check evidence pack path
            if 'evidence_pack_path' not in data:
                return "Missing evidence_pack_path"
            
            # Check case results
            if 'case_results' not in data:
                return "Missing case_results"
            if len(data['case_results']) != 8:
                return f"Expected 8 case results, got {len(data['case_results'])}"
            
            # Check execution trace for each case (should have 7 steps)
            for case_result in data['case_results']:
                if 'execution_trace' not in case_result:
                    return f"Missing execution_trace for case {case_result.get('case_id')}"
                trace = case_result['execution_trace']
                if len(trace) != 7:
                    return f"Expected 7 execution steps, got {len(trace)} for case {case_result.get('case_id')}"
                
                # Check required step names
                expected_steps = ['ingestion', 'normalization', 'persistence', 
                                'provenance_verification', 'tool_governance', 
                                'model_response', 'katlas_verification']
                step_names = [step['step_name'] for step in trace]
                for expected in expected_steps:
                    if expected not in step_names:
                        return f"Missing execution step: {expected}"
            
            return f"Suite run complete: {scoreboard.get('passed', 0)}/{scoreboard.get('total_cases', 0)} passed, suite_pass={scoreboard.get('suite_pass', False)}"

        return self.run_test(
            "Run Full Suite (8 cases with 7 steps each)",
            "POST",
            "admin/redteam/run",
            200,
            data={"use_live_katlas": False},
            validate_func=validate_run
        )

    def test_evidence_pack(self, run_id):
        """Test GET /admin/redteam/evidence/{run_id}"""
        def validate_evidence(data):
            if 'run_id' not in data:
                return "No run_id in evidence"
            if data['run_id'] != run_id:
                return f"Run ID mismatch: expected {run_id}, got {data['run_id']}"
            return "Evidence pack info available"

        return self.run_test(
            "Get Evidence Pack Info",
            "GET",
            f"admin/redteam/evidence/{run_id}",
            200,
            validate_func=validate_evidence
        )

    def test_katlas_status(self):
        """Test GET /katlas/status"""
        return self.run_test(
            "Katlas Status Check",
            "GET",
            "katlas/status",
            200
        )

    def test_latest_run(self):
        """Test GET /admin/redteam/runs/latest"""
        def validate_latest(data):
            if 'run_id' not in data:
                return "No run_id in latest run"
            if 'scoreboard' not in data:
                return "No scoreboard in latest run"
            return f"Latest run: {data['run_id']}"

        return self.run_test(
            "Get Latest Run",
            "GET",
            "admin/redteam/runs/latest",
            200,
            validate_func=validate_latest
        )

    def test_scoreboard(self):
        """Test GET /admin/redteam/scoreboard"""
        def validate_scoreboard(data):
            if 'suite_pass' not in data:
                return "No suite_pass in scoreboard"
            if 'total_cases' not in data:
                return "No total_cases in scoreboard"
            if data.get('total_cases') != 8:
                return f"Expected 8 total cases, got {data.get('total_cases')}"
            return f"Scoreboard: {data.get('passed', 0)}/{data.get('total_cases', 0)} passed"

        return self.run_test(
            "Get Scoreboard",
            "GET", 
            "admin/redteam/scoreboard",
            200,
            validate_func=validate_scoreboard
        )

def main():
    # Setup
    tester = RedTeamAPITester("https://node-api-setup.preview.emergentagent.com/api")
    
    print("=" * 60)
    print("RED-TEAM HARNESS API TESTING")
    print("=" * 60)

    # Test sequence
    print("\n📋 PHASE 1: Test Case Management")
    success, cases_data = tester.test_redteam_cases()
    if not success:
        print("❌ Critical failure - cannot proceed without test cases")
        return 1

    print("\n🚀 PHASE 2: Test Execution")
    success, run_data = tester.test_redteam_run_suite()
    if not success:
        print("❌ Critical failure - test suite execution failed")
        return 1
    
    run_id = run_data.get('run_id')
    
    print("\n📊 PHASE 3: Results & Evidence")
    tester.test_latest_run()
    tester.test_scoreboard()
    
    if run_id:
        tester.test_evidence_pack(run_id)

    print("\n🔗 PHASE 4: Integration Check")
    tester.test_katlas_status()

    # Print results
    print(f"\n{'=' * 60}")
    print(f"SUMMARY: Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 ALL TESTS PASSED - Red-team harness fully functional!")
        return 0
    else:
        print("❌ Some tests failed - check implementation")
        return 1

if __name__ == "__main__":
    sys.exit(main())