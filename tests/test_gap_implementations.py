import sqlite3

import numpy as np
import pytest
import torch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from acquisition.connectors.android_connector import AndroidConnector
from acquisition.recovery.ml_classifier import MLFragmentClassifier
from acquisition.recovery.record_reconstructor import RecordReconstructor
from acquisition.recovery.slack_space_scanner import SlackSpaceScanner
from common.db import DatabaseManager
from correlation.explainability.federated_shap import LocalSHAPExplainer
from triage.federated.triage_model import ForensicTriageModel
from validation.checks.explanation_validator import ExplanationValidator
from validation.checks.ground_truth_cases import GroundTruthCaseGenerator
from validation.checks.privacy_evaluator import MembershipInferenceEvaluator
from validation.reporting.hash_chain import HashChainAuditTrail
from validation.reporting.report_generator import ForensicReportGenerator
from validation.reporting.reproducibility import (
    build_reproducibility_manifest,
    configure_reproducibility,
)
from validation.reporting.signatures import Ed25519Signer


class LinearTriageModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.weights = torch.nn.Parameter(torch.zeros((3, 10)))
        with torch.no_grad():
            self.weights[0, 0] = 3.0
            self.weights[0, 3] = 2.0

    def forward(self, features):
        return features @ self.weights.T


def test_permutation_shap_ranks_planted_evidence():
    case = GroundTruthCaseGenerator().generate_ground_truth_cases(num_cases=1)[0]
    values = LocalSHAPExplainer(LinearTriageModel()).compute_case_shap_values(case)
    top_features = np.argsort(np.abs(values))[::-1][:2].tolist()
    assert set(top_features) == {0, 3}


def test_explanation_validator_returns_evidence_grounded_metrics():
    results = ExplanationValidator(LinearTriageModel()).validate_benchmark_suite(num_cases=6)
    assert results["total_validated_cases"] == 6
    assert results["attribution_method"] == "32-permutation SHAP approximation"
    assert 0.0 <= results["mean_evidence_precision"] <= 1.0
    assert 0.0 <= results["mean_evidence_recall"] <= 1.0
    assert 0.0 <= results["overall_faithfulness_score"] <= 1.0


def test_membership_inference_evaluator_reports_no_signal_for_constant_model():
    model = ForensicTriageModel()
    with torch.no_grad():
        for parameter in model.parameters():
            parameter.zero_()
    cases = GroundTruthCaseGenerator().generate_ground_truth_cases(num_cases=6)
    result = MembershipInferenceEvaluator(model).evaluate(cases[:3], cases[3:])
    assert result["roc_auc"] == 0.5
    assert result["member_count"] == 3
    assert 0.0 <= result["max_attack_advantage"] <= 1.0


def test_recovered_evidence_carries_uncertainty_and_adjusted_reliability():
    classifier = MLFragmentClassifier()
    sample = b"\x04\x00\x23\x17+15559876543Transfer funds immediately to account"
    is_valid, confidence, uncertainty = classifier.classify_fragment_with_uncertainty(sample)
    assert is_valid
    assert 0.0 <= uncertainty <= 1.0

    recovered = RecordReconstructor().reconstruct_from_fragments(
        [{"raw_bytes": sample, "confidence": confidence, "uncertainty": uncertainty}],
        AndroidConnector().device_info,
    )[0]
    assert recovered.uncertainty_score == uncertainty
    assert recovered.uncertainty_method == "random_forest_tree_disagreement"
    assert recovered.reliability_score == pytest.approx(confidence * (1.0 - uncertainty))
    original_integrity_hash = recovered.integrity_hash
    recovered.uncertainty_score = min(1.0, uncertainty + 0.1)
    assert recovered.compute_integrity_hash() != original_integrity_hash


def test_sample_sqlite_slack_fragment_is_recovered_end_to_end():
    fragment = b"\x04\x00\x23\x17+15559876543Transfer funds immediately to account"
    content_start = 8 + len(fragment)
    page = bytearray(4096)
    page[0] = 0x0D
    page[5:7] = content_start.to_bytes(2, "big")
    page[8:content_start] = fragment

    fragments = SlackSpaceScanner().scan_page_slack_space(bytes(page))
    assert len(fragments) == 1
    assert fragments[0]["raw_bytes"] == fragment
    is_valid, confidence, uncertainty = MLFragmentClassifier().classify_fragment_with_uncertainty(
        fragments[0]["raw_bytes"]
    )
    assert is_valid
    recovered = RecordReconstructor().reconstruct_from_fragments(
        [{
            "raw_bytes": fragments[0]["raw_bytes"],
            "confidence": confidence,
            "uncertainty": uncertainty,
        }],
        AndroidConnector().device_info,
    )
    assert len(recovered) == 1
    assert recovered[0].is_recovered


def test_audit_chain_signatures_detect_tampering():
    signer = Ed25519Signer(Ed25519PrivateKey.generate(), ephemeral=False)
    chain = HashChainAuditTrail(signer=signer)
    chain.add_entry("EXTRACT", "test", {"in": 1}, {"out": 2})
    assert chain.verify_chain_integrity(expected_key_fingerprint=signer.key_fingerprint)

    chain.chain[0]["action"] = "ALTERED"
    assert not chain.verify_chain_integrity()


def test_database_persists_reliability_and_signed_audit_fields(tmp_path):
    db = DatabaseManager(str(tmp_path / "evidence.db"))
    db.insert_artifact({
        "artifact_id": "artifact-1",
        "confidence_score": 0.9,
        "uncertainty_score": 0.2,
        "uncertainty_method": "tree disagreement",
        "reliability_score": 0.72,
    })
    artifact = db.get_all_artifacts()[0]
    assert artifact["uncertainty_score"] == 0.2
    assert artifact["reliability_score"] == 0.72

    chain = HashChainAuditTrail()
    entry = chain.add_entry("RECOVERY", "test", "input", "output")
    db.insert_audit_entry(entry)
    stored_entry = db.get_all_audit_entries()[0]
    assert stored_entry["signature"] == entry["signature"]
    assert stored_entry["signing_key_fingerprint"] == entry["signing_key_fingerprint"]


def test_database_migrates_legacy_artifact_and_audit_tables(tmp_path):
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as connection:
        connection.execute("""
            CREATE TABLE artifacts (
                artifact_id TEXT PRIMARY KEY, source_device TEXT, artifact_type TEXT,
                timestamp TEXT, content TEXT, entities TEXT, relationships TEXT,
                metadata TEXT, integrity_hash TEXT, is_recovered INTEGER DEFAULT 0,
                confidence_score REAL DEFAULT 1.0
            )
        """)
        connection.execute("""
            CREATE TABLE audit_logs (
                entry_id TEXT PRIMARY KEY, timestamp TEXT, action TEXT, actor TEXT,
                input_hash TEXT, output_hash TEXT, parameters TEXT, previous_hash TEXT,
                entry_hash TEXT
            )
        """)

    db = DatabaseManager(str(path))
    with sqlite3.connect(path) as connection:
        artifact_columns = {row[1] for row in connection.execute("PRAGMA table_info(artifacts)")}
        audit_columns = {row[1] for row in connection.execute("PRAGMA table_info(audit_logs)")}
    assert {"uncertainty_score", "uncertainty_method", "reliability_score"} <= artifact_columns
    assert {
        "signature",
        "signing_public_key",
        "signing_key_fingerprint",
        "signing_key_ephemeral",
    } <= audit_columns
    assert db.get_all_artifacts() == []


def test_ground_truth_generation_is_seed_reproducible():
    generator = GroundTruthCaseGenerator()
    first = generator.generate_ground_truth_cases(num_cases=9, seed=10)
    second = generator.generate_ground_truth_cases(num_cases=9, seed=10)
    assert first == second


def test_reproducibility_manifest_records_seed_and_runtime():
    configure_reproducibility(123)
    first = torch.rand(3)
    configure_reproducibility(123)
    second = torch.rand(3)
    assert torch.equal(first, second)
    manifest = build_reproducibility_manifest(123)
    assert manifest["random_seed"] == 123
    assert manifest["deterministic_torch_algorithms"]


def test_report_includes_privacy_and_validation_results():
    chain = HashChainAuditTrail()
    chain.add_entry("TEST", "test", "input", "output")
    report = ForensicReportGenerator().generate_html_report(
        case_id="CASE-1",
        case_type="TEST",
        triage_confidence=0.9,
        explanation_text="example",
        artifacts=[],
        timeline_data={"events": []},
        audit_trail=chain.chain,
        privacy_evaluation={
            "attack": "test attack",
            "roc_auc": 0.6,
            "max_attack_advantage": 0.2,
            "interpretation": "synthetic evaluation",
        },
        validation_results={
            "attribution_method": "permutation SHAP",
            "total_validated_cases": 3,
            "mean_evidence_precision": 0.8,
            "mean_evidence_recall": 0.9,
            "mean_comprehensiveness": 0.2,
            "mean_sufficiency_gap": 0.1,
        },
        audit_chain_verified=True,
    )
    assert "Membership-Inference Privacy Evaluation" in report
    assert "Evidence-Grounded Explanation Validation" in report
    assert chain.chain[0]["signature"] in report
    assert chain.chain[0]["signing_public_key"] in report
