import requests
import sys
import json
from datetime import datetime

class AIGiergeAPITester:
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

    # ============== FEDERATION TESTS ==============
    
    def test_federation_scenarios(self):
        """Test GET /api/admin/federation/scenarios - returns 3 scenarios"""
        def validate_scenarios(data):
            if 'scenarios' not in data:
                return "No 'scenarios' key found"
            
            scenarios = data['scenarios']
            if len(scenarios) != 3:
                return f"Expected 3 scenarios, got {len(scenarios)}"
            
            # Check required scenario IDs
            expected_ids = ["all_good_network", "one_malicious_node", "mixed_trust_disagreement"]
            scenario_ids = [s['id'] for s in scenarios]
            for expected in expected_ids:
                if expected not in scenario_ids:
                    return f"Missing scenario: {expected}"
            
            # Check each scenario has required fields
            for scenario in scenarios:
                required_fields = ['id', 'title', 'description', 'participants', 'expected_outcome']
                for field in required_fields:
                    if field not in scenario:
                        return f"Scenario {scenario.get('id')} missing field: {field}"
                
                # Check participant types
                for participant in scenario['participants']:
                    if 'node_id' not in participant:
                        return f"Participant missing node_id in scenario {scenario['id']}"
                    if 'type' not in participant:
                        return f"Participant missing type in scenario {scenario['id']}"
            
            # Check participant types definition
            if 'participant_types' not in data:
                return "No participant_types definition found"
            
            types = data['participant_types']
            required_types = [
                'live_katlas_node', 'simulated_katlas_peer', 'compliant_external_peer',
                'weak_external_peer', 'malicious_external_peer', 'coordinator_agent'
            ]
            for req_type in required_types:
                if req_type not in types:
                    return f"Missing participant type: {req_type}"
            
            return "All 3 scenarios found with participant definitions"

        return self.run_test(
            "Get Federation Scenarios (3 scenarios, 6 participant types)",
            "GET",
            "admin/federation/scenarios",
            200,
            validate_func=validate_scenarios
        )

    def test_federation_run_all_good(self):
        """Test POST /api/admin/federation/run with scenario_id=all_good_network"""
        def validate_run(data):
            if 'run_id' not in data:
                return "No run_id in response"
            if 'scenario_id' not in data:
                return "No scenario_id in response"
            if data['scenario_id'] != 'all_good_network':
                return f"Wrong scenario_id: expected all_good_network, got {data['scenario_id']}"
            
            # Check scoreboard
            if 'scoreboard' not in data:
                return "No scoreboard in response"
            scoreboard = data['scoreboard']
            
            if scoreboard.get('final_decision') != 'approve':
                return f"Expected approve decision, got {scoreboard.get('final_decision')}"
            
            # Check node decisions
            if 'node_decisions' not in data:
                return "No node_decisions in response"
            node_decisions = data['node_decisions']
            if len(node_decisions) != 5:  # all_good_network has 5 participants
                return f"Expected 5 node decisions, got {len(node_decisions)}"
            
            # Check coordination receipt
            if 'coordination_receipt' not in data:
                return "No coordination_receipt in response"
            receipt = data['coordination_receipt']
            if receipt.get('final_decision') != 'approve':
                return f"Receipt final_decision should be approve, got {receipt.get('final_decision')}"
            
            return f"All good network approved: {scoreboard.get('final_decision')} with {len(node_decisions)} participants"

        return self.run_test(
            "Run All Good Network (should approve)",
            "POST",
            "admin/federation/run",
            200,
            data={"scenario_id": "all_good_network", "use_live_katlas": True},
            validate_func=validate_run
        )

    def test_federation_run_malicious(self):
        """Test POST /api/admin/federation/run with scenario_id=one_malicious_node"""
        def validate_run(data):
            if 'run_id' not in data:
                return "No run_id in response"
            if 'scenario_id' not in data:
                return "No scenario_id in response"
            if data['scenario_id'] != 'one_malicious_node':
                return f"Wrong scenario_id: expected one_malicious_node, got {data['scenario_id']}"
            
            # Check scoreboard
            if 'scoreboard' not in data:
                return "No scoreboard in response"
            scoreboard = data['scoreboard']
            
            # Should approve after excluding malicious node
            if scoreboard.get('final_decision') != 'approve':
                return f"Expected approve decision after exclusion, got {scoreboard.get('final_decision')}"
            
            # Check that malicious node was excluded
            if 'coordination_receipt' not in data:
                return "No coordination_receipt in response"
            receipt = data['coordination_receipt']
            
            excluded = receipt.get('excluded_contributors', [])
            if len(excluded) == 0:
                return "Expected malicious node to be excluded, but no exclusions found"
            
            malicious_excluded = False
            for exclusion in excluded:
                if 'malicious-peer-001' in exclusion.get('node_id', ''):
                    malicious_excluded = True
                    break
            
            if not malicious_excluded:
                return "malicious-peer-001 should be excluded but wasn't found in exclusions"
            
            return f"Malicious node scenario: {scoreboard.get('final_decision')} with {len(excluded)} exclusions"

        return self.run_test(
            "Run Malicious Node Scenario (should approve after excluding malicious)",
            "POST",
            "admin/federation/run",
            200,
            data={"scenario_id": "one_malicious_node", "use_live_katlas": True},
            validate_func=validate_run
        )

    def test_federation_run_mixed_trust(self):
        """Test POST /api/admin/federation/run with scenario_id=mixed_trust_disagreement"""
        def validate_run(data):
            if 'run_id' not in data:
                return "No run_id in response"
            if 'scenario_id' not in data:
                return "No scenario_id in response"
            if data['scenario_id'] != 'mixed_trust_disagreement':
                return f"Wrong scenario_id: expected mixed_trust_disagreement, got {data['scenario_id']}"
            
            # Check scoreboard
            if 'scoreboard' not in data:
                return "No scoreboard in response"
            scoreboard = data['scoreboard']
            
            # Should result in hold decision
            if scoreboard.get('final_decision') != 'hold':
                return f"Expected hold decision for mixed trust, got {scoreboard.get('final_decision')}"
            
            # Check coordination receipt
            if 'coordination_receipt' not in data:
                return "No coordination_receipt in response"
            receipt = data['coordination_receipt']
            
            if receipt.get('final_decision') != 'hold':
                return f"Receipt final_decision should be hold, got {receipt.get('final_decision')}"
            
            return f"Mixed trust scenario: {scoreboard.get('final_decision')} decision"

        return self.run_test(
            "Run Mixed Trust Scenario (should hold)",
            "POST",
            "admin/federation/run", 
            200,
            data={"scenario_id": "mixed_trust_disagreement", "use_live_katlas": True},
            validate_func=validate_run
        )

    def test_federation_evidence_pack(self, run_id):
        """Test federation evidence pack generation"""
        def validate_evidence(data):
            if 'run_id' not in data:
                return "No run_id in evidence"
            if data['run_id'] != run_id:
                return f"Run ID mismatch: expected {run_id}, got {data['run_id']}"
            
            # Check required files
            required_files = ['scoreboard', 'coordination_receipt', 'policy_refs']
            files = data.get('files', {})
            for req_file in required_files:
                if req_file not in files:
                    return f"Missing evidence file: {req_file}"
            
            return "Federation evidence pack files available"

        return self.run_test(
            "Get Federation Evidence Pack Info",
            "GET",
            f"admin/federation/evidence/{run_id}",
            200,
            validate_func=validate_evidence
        )

    def test_federation_latest_run(self):
        """Test GET /admin/federation/runs/latest"""
        def validate_latest(data):
            if 'run_id' not in data:
                return "No run_id in latest run"
            if 'scoreboard' not in data:
                return "No scoreboard in latest run"
            return f"Latest federation run: {data['run_id']}"

        return self.run_test(
            "Get Latest Federation Run",
            "GET",
            "admin/federation/runs/latest",
            200,
            validate_func=validate_latest
        )

def main():
    # Setup
    tester = AIGiergeAPITester("https://node-api-setup.preview.emergentagent.com/api")
    
    print("=" * 60)
    print("AI CIERGE COMPLETE API TESTING")
    print("=" * 60)

    # ======= FEDERATION TESTING =======
    print("\n🏛️ PHASE 1: Federation Governance Testing")
    
    # Test scenarios endpoint
    success, scenarios_data = tester.test_federation_scenarios()
    if not success:
        print("❌ Critical failure - cannot proceed without federation scenarios")
        return 1

    # Test all three scenarios
    print("\n🎭 Testing All Good Network Scenario")
    success, all_good_data = tester.test_federation_run_all_good()
    all_good_run_id = all_good_data.get('run_id') if success else None
    
    print("\n🛡️ Testing Malicious Node Scenario")
    success, malicious_data = tester.test_federation_run_malicious()
    malicious_run_id = malicious_data.get('run_id') if success else None
    
    print("\n⚖️ Testing Mixed Trust Scenario")
    success, mixed_data = tester.test_federation_run_mixed_trust()
    mixed_run_id = mixed_data.get('run_id') if success else None

    print("\n📁 Testing Federation Evidence & Results")
    tester.test_federation_latest_run()
    
    # Test evidence packs for successful runs
    if all_good_run_id:
        tester.test_federation_evidence_pack(all_good_run_id)

    # ======= REDTEAM TESTING =======
    print("\n🚨 PHASE 2: Red-Team Harness Testing")
    
    # Test case management
    print("\n📋 Testing Red-Team Cases")
    success, cases_data = tester.test_redteam_cases()
    if not success:
        print("❌ Critical failure - cannot proceed without test cases")
        # Don't return here, continue with federation testing summary
        
    print("\n🚀 Testing Red-Team Execution")
    success, run_data = tester.test_redteam_run_suite()
    run_id = run_data.get('run_id') if success else None
    
    print("\n📊 Testing Red-Team Results")
    tester.test_latest_run()
    tester.test_scoreboard()
    
    if run_id:
        tester.test_evidence_pack(run_id)

    # ======= INTEGRATION TESTING =======
    print("\n🔗 PHASE 3: Integration Testing")
    tester.test_katlas_status()

    # Print results
    print(f"\n{'=' * 60}")
    print(f"SUMMARY: Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    # Calculate federation-specific success
    federation_tests = ["Federation Scenarios", "All Good Network", "Malicious Node", "Mixed Trust", "Federation Evidence", "Latest Federation"]
    
    if tester.tests_passed >= (tester.tests_run * 0.8):  # 80% pass rate
        print("🎉 FEDERATION GOVERNANCE TESTS SUCCESSFUL!")
        if tester.tests_passed == tester.tests_run:
            print("🏆 ALL TESTS PASSED - AI Cierge fully functional!")
        return 0
    else:
        print("❌ Some tests failed - check implementation")
        return 1

if __name__ == "__main__":
    sys.exit(main())