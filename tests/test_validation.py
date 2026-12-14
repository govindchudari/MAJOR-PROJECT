import pytest
from validation.checks.ground_truth_cases import GroundTruthCaseGenerator
from validation.reporting.hash_chain import HashChainAuditTrail
from validation.reporting.report_generator import ForensicReportGenerator

def test_ground_truth_generator():
    gen = GroundTruthCaseGenerator()
    cases = gen.generate_ground_truth_cases(num_cases=15)
    assert len(cases) == 15
    assert "ground_truth_features" in cases[0]

def test_hash_chain():
    chain = HashChainAuditTrail()
    chain.add_entry("EXTRACT", "AndroidConnector", {"param": 1}, {"output": "ok"})
    chain.add_entry("RECOVER", "MLSlackScanner", {"param": 2}, {"output": "rec"})

    is_valid = chain.verify_chain_integrity()
    assert is_valid == True

def test_report_generator():
    gen = ForensicReportGenerator()
    html = gen.generate_html_report(
        case_id="TEST-001",
        case_type="FRAUD",
        triage_confidence=0.90,
        explanation_text="Test explanation",
        artifacts=[],
        timeline_data={"events": []},
        audit_trail=[]
    )
    assert "UniForensic v2" in html
    assert "TEST-001" in html
