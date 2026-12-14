"""Dashboard endpoints providing full pipeline analytics, network graphs, and reports."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from acquisition.connectors.alexa_iot_connector import AlexaIoTConnector
from acquisition.connectors.android_connector import AndroidConnector
from acquisition.connectors.windows_connector import WindowsConnector
from acquisition.recovery.ml_classifier import MLFragmentClassifier
from acquisition.recovery.record_reconstructor import RecordReconstructor
from acquisition.recovery.slack_space_scanner import SlackSpaceScanner
from correlation.explainability.explanation_summary import ExplanationSummaryGenerator
from correlation.explainability.federated_shap import LocalSHAPExplainer
from correlation.explainability.shap_aggregator import PrivacyPreservingSHAPAggregator
from correlation.linking.cross_device_linker import CrossDeviceLinker
from correlation.linking.timeline_builder import TimelineBuilder
from triage.datasets.case_generator import CaseGenerator
from triage.federated.flower_client import ForensicFlowerClient
from triage.federated.flower_server import ForensicFlowerServer
from validation.checks.explanation_validator import ExplanationValidator
from validation.checks.privacy_evaluator import MembershipInferenceEvaluator
from validation.reporting.hash_chain import HashChainAuditTrail
from validation.reporting.report_generator import ForensicReportGenerator
from validation.reporting.reproducibility import (
    build_reproducibility_manifest,
    configure_reproducibility,
)

router = APIRouter()

# In-memory cached pipeline data
_cached_pipeline_data: Optional[Dict[str, Any]] = None


def generate_pipeline_data(seed: int = 42) -> Dict[str, Any]:
    configure_reproducibility(seed)
    audit_trail = HashChainAuditTrail()
    reproducibility_manifest = build_reproducibility_manifest(seed)
    audit_trail.add_entry(
        "REPRODUCIBILITY_CONFIGURATION",
        "DashboardRunner",
        "Pipeline initialization",
        reproducibility_manifest,
        parameters={"seed": seed},
    )

    # 1. Evidence Ingestion
    android = AndroidConnector()
    windows = WindowsConnector()
    alexa = AlexaIoTConnector()

    art1 = android.extract_artifacts()
    audit_trail.add_entry("ACQUISITION", "AndroidConnector", "Logical ADB", [a.artifact_id for a in art1])
    art2 = windows.extract_artifacts()
    audit_trail.add_entry("ACQUISITION", "WindowsConnector", "EVTX/Registry", [a.artifact_id for a in art2])
    art3 = alexa.extract_artifacts()
    audit_trail.add_entry("ACQUISITION", "AlexaIoTConnector", "IoT Cloud JSON", [a.artifact_id for a in art3])

    all_artifacts = art1 + art2 + art3

    # 2. Slack-Space Recovery
    scanner = SlackSpaceScanner()
    classifier = MLFragmentClassifier()
    reconstructor = RecordReconstructor()

    recovered_text = b"\x04\x00\x23\x17+15559876543Recovered secret transaction note"
    content_start = 8 + len(recovered_text)
    fake_page = bytearray(4096)
    fake_page[0] = 0x0D
    fake_page[5:7] = content_start.to_bytes(2, "big")
    fake_page[8:content_start] = recovered_text
    slack_frags = scanner.scan_page_slack_space(bytes(fake_page))
    valid_frags = []
    for f in slack_frags:
        is_val, conf, uncertainty = classifier.classify_fragment_with_uncertainty(f["raw_bytes"])
        if is_val:
            f["confidence"] = conf
            f["uncertainty"] = uncertainty
            valid_frags.append(f)

    rec_arts = reconstructor.reconstruct_from_fragments(valid_frags, android.device_info)
    audit_trail.add_entry("RECOVERY", "MLSlackScanner", "Page Slack", [a.artifact_id for a in rec_arts])
    all_artifacts.extend(rec_arts)

    # 3. Federated Triage
    gen = CaseGenerator(num_cases=60, seed=seed)
    cases = gen.generate_all_cases()
    c1 = ForensicFlowerClient("dept_fraud", cases[0:20])
    c2 = ForensicFlowerClient("dept_harassment", cases[20:40])
    c3 = ForensicFlowerClient("dept_cyber", cases[40:60])

    server = ForensicFlowerServer()
    fl_res = server.run_federated_rounds([c1, c2, c3], rounds=3, local_epochs=2)
    model = fl_res["global_model"]
    holdout_cases = CaseGenerator(num_cases=60, seed=seed + 1).generate_all_cases()
    privacy_results = MembershipInferenceEvaluator(model).evaluate(cases, holdout_cases)

    audit_trail.add_entry(
        "PRIVACY_LEAKAGE_EVALUATION",
        "MembershipInferenceEvaluator",
        "Synthetic case training vs holdout",
        privacy_results,
    )
    audit_trail.add_entry("FEDERATED_TRAINING", "FlowerServer", "FedAvg", "Global Model Checkpoint")

    # 4. SHAP & Faithfulness
    exp1 = LocalSHAPExplainer(model).compute_local_shap_summary(cases[0:20])
    exp2 = LocalSHAPExplainer(model).compute_local_shap_summary(cases[20:40])
    exp3 = LocalSHAPExplainer(model).compute_local_shap_summary(cases[40:60])

    aggregator = PrivacyPreservingSHAPAggregator()
    shap_summary = aggregator.aggregate_summaries([exp1, exp2, exp3])
    audit_trail.add_entry("SHAP_EXPLAINABILITY", "FederatedSHAP", "Aggregated Summaries", shap_summary["global_feature_importance"])

    faithfulness_results = ExplanationValidator(model).validate_benchmark_suite(num_cases=30)
    audit_trail.add_entry(
        "EXPLANATION_FAITHFULNESS_VALIDATION",
        "ExplanationValidator",
        "Planted synthetic evidence cases",
        faithfulness_results,
    )

    # 5. Correlation & Timeline
    linker = CrossDeviceLinker(time_window_minutes=180.0, min_confidence=0.30)
    links = linker.find_cross_device_links(all_artifacts)

    builder = TimelineBuilder()
    timeline_data = builder.build_timeline(all_artifacts, links)
    audit_trail.add_entry("CORRELATION", "CrossDeviceLinker", "FAISS/Proximity", f"{len(links)} links found")

    # 6. Explanation
    summary_gen = ExplanationSummaryGenerator()
    top_shap = [
        {"feature_name": k, "shap_score": v, "value": 0.85}
        for k, v in shap_summary["global_feature_importance"].items()
    ]
    exp_text = summary_gen.generate_plain_english_explanation("CASE-2026-X99", "FINANCIAL FRAUD", 94.2, top_shap)

    # 7. Build Graph Network (Nodes & Links)
    graph_nodes: List[Dict[str, Any]] = []
    graph_links: List[Dict[str, Any]] = []
    seen_nodes = set()

    def add_node(node_id: str, label: str, node_type: str, details: Dict[str, Any]):
        if node_id not in seen_nodes:
            seen_nodes.add(node_id)
            graph_nodes.append({
                "id": node_id,
                "label": label,
                "type": node_type,
                "details": details
            })

    # Add devices
    add_node("dev_android", "Pixel 7 Pro (Android)", "device", {"os": "Android 14", "evidence_count": len(art1) + len(rec_arts)})
    add_node("dev_windows", "Investigator Workstation (Windows)", "device", {"os": "Windows 11 Pro", "evidence_count": len(art2)})
    add_node("dev_alexa", "Echo Dot 5th Gen (Alexa/IoT)", "device", {"os": "FireOS/IoT", "evidence_count": len(art3)})

    # Extract entities from artifacts
    for art in all_artifacts:
        art_id = art.artifact_id[:8]
        dev_id = f"dev_{art.source_device.device_type.lower()}"
        add_node(art_id, f"{art.artifact_type}: {art_id}", "artifact", {
            "type": art.artifact_type,
            "is_recovered": art.is_recovered,
            "confidence": art.confidence_score,
            "timestamp": art.timestamp.isoformat()
        })
        graph_links.append({
            "source": dev_id,
            "target": art_id,
            "relation": "EXTRACTED_FROM",
            "weight": 0.8
        })

        for ent in art.entities:
            ent_val = ent.value if hasattr(ent, "value") else str(ent)
            ent_type = ent.entity_type if hasattr(ent, "entity_type") else "ENTITY"
            ent_id = f"ent_{ent_val}"
            add_node(ent_id, str(ent_val), "entity", {"category": ent_type})
            graph_links.append({
                "source": art_id,
                "target": ent_id,
                "relation": "MENTIONS",
                "weight": 0.9
            })

    # Link correlated events
    for l in links:
        s_id = (l.get("event_a_id") or l.get("artifact_a_id") or "")[:8]
        t_id = (l.get("event_b_id") or l.get("artifact_b_id") or "")[:8]
        conf = float(l.get("confidence_score", 0.8))
        if s_id and t_id:
            graph_links.append({
                "source": s_id,
                "target": t_id,
                "relation": "CORRELATED_LINK",
                "similarity": conf,
                "weight": conf
            })

    # Stats calculations
    total_artifacts = len(all_artifacts)
    recovered_count = sum(1 for a in all_artifacts if a.is_recovered)
    original_count = total_artifacts - recovered_count

    stats = {
        "case_id": "CASE-2026-X99",
        "case_title": "Multi-Device Cross-Border Financial Fraud & Extortion",
        "triage_confidence": 0.942,
        "total_artifacts": total_artifacts,
        "recovered_count": recovered_count,
        "original_count": original_count,
        "links_count": len(links),
        "event_chains_count": len(timeline_data.get("event_chains", [])),
        "faithfulness_score": faithfulness_results.get("overall_faithfulness_score", 0.0),
        "evidence_precision": faithfulness_results.get("mean_evidence_precision", 0.0),
        "evidence_recall": faithfulness_results.get("mean_evidence_recall", 0.0),
        "roc_auc": privacy_results.get("roc_auc", 0.0),
        "max_attack_advantage": privacy_results.get("max_attack_advantage", 0.0),
        "chain_verified": audit_trail.verify_chain_integrity(),
    }

    return {
        "stats": stats,
        "artifacts": [a.model_dump() for a in all_artifacts],
        "timeline_data": timeline_data,
        "shap_importance": shap_summary["global_feature_importance"],
        "local_shap_breakdown": [
            {"department": "Fraud Division", "importance": exp1},
            {"department": "Harassment Taskforce", "importance": exp2},
            {"department": "Cybercrime Unit", "importance": exp3},
        ],
        "explanation_text": exp_text,
        "audit_chain": audit_trail.chain,
        "is_valid_chain": audit_trail.verify_chain_integrity(),
        "privacy_evaluation": privacy_results,
        "reproducibility_manifest": reproducibility_manifest,
        "faithfulness_results": faithfulness_results,
        "graph": {
            "nodes": graph_nodes,
            "links": graph_links
        }
    }


def get_cached_pipeline_data() -> Dict[str, Any]:
    global _cached_pipeline_data
    if _cached_pipeline_data is None:
        _cached_pipeline_data = generate_pipeline_data()
    return _cached_pipeline_data


@router.get("/overview")
def get_dashboard_overview():
    """Retrieve full cached dashboard metrics, artifacts, timeline, SHAP, and audit chain."""
    return get_cached_pipeline_data()


class SimulateRequest(BaseModel):
    seed: int = 42


@router.post("/simulate")
def run_simulation(request: SimulateRequest):
    """Trigger a fresh pipeline simulation and update cache."""
    global _cached_pipeline_data
    _cached_pipeline_data = generate_pipeline_data(seed=request.seed)
    return {"status": "success", "data": _cached_pipeline_data}


@router.get("/report-html", response_class=HTMLResponse)
def get_report_html():
    """Generate and return court-ready forensic HTML report."""
    data = get_cached_pipeline_data()
    gen = ForensicReportGenerator()
    html_content = gen.generate_html_report(
        case_id=data["stats"]["case_id"],
        case_type="FINANCIAL FRAUD",
        triage_confidence=data["stats"]["triage_confidence"],
        explanation_text=data["explanation_text"],
        artifacts=data["artifacts"],
        timeline_data=data["timeline_data"],
        audit_trail=data["audit_chain"],
        faithfulness_score=data["stats"]["faithfulness_score"],
        privacy_evaluation=data["privacy_evaluation"],
        reproducibility_manifest=data["reproducibility_manifest"],
        audit_chain_verified=data["is_valid_chain"],
        validation_results=data["faithfulness_results"],
    )
    return HTMLResponse(content=html_content)
