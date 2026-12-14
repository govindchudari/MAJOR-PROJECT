import html
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from validation.reporting.timeline_renderer import TimelineRenderer


class ForensicReportGenerator:
    """Generates comprehensive, court-ready forensic reports with audit trails and timeline graphs."""

    def generate_html_report(
        self,
        case_id: str,
        case_type: str,
        triage_confidence: float,
        explanation_text: str,
        artifacts: List[Dict[str, Any]],
        timeline_data: Dict[str, Any],
        audit_trail: List[Dict[str, Any]],
        faithfulness_score: float = 0.92,
        privacy_evaluation: Optional[Dict[str, Any]] = None,
        reproducibility_manifest: Optional[Dict[str, Any]] = None,
        audit_chain_verified: Optional[bool] = None,
        validation_results: Optional[Dict[str, Any]] = None,
    ) -> str:
        renderer = TimelineRenderer()
        timeline_html = renderer.render_timeline_html(timeline_data)
        report_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        audit_rows_list = []
        for entry in audit_trail:
            entry_id_short = entry.get('entry_id', '')[:8]
            prev_hash_short = entry.get('previous_hash', '')[:10]
            audit_rows_list.append(
                f"<tr><td><code>{entry_id_short}</code></td><td>{entry.get('timestamp', '')}</td>"
                f"<td><strong>{entry.get('action', '')}</strong></td><td>{entry.get('actor', '')}</td>"
                f"<td><code>{prev_hash_short}...</code></td>"
                f"<td><code>{entry.get('signing_key_fingerprint', '')[:16]}...</code></td>"
                f"<td><code>{entry.get('signature', '')}</code></td></tr>"
            )
        audit_rows_html = "\n".join(audit_rows_list)

        artifact_rows_list = []
        for a in artifacts[:10]:
            art_id_short = a.get('artifact_id', '')[:8]
            dev_type = a.get('source_device', {}).get('device_type', '')
            art_type = a.get('artifact_type', '')
            status = 'RECOVERED' if a.get('is_recovered') else 'ORIGINAL'
            hash_short = a.get('integrity_hash', '')[:16]
            artifact_rows_list.append(
                f"<tr><td><code>{art_id_short}</code></td><td>{dev_type}</td><td>{art_type}</td>"
                f"<td>{a.get('timestamp', '')}</td><td>{status}</td>"
                f"<td>{a.get('confidence_score', 1.0):.3f}</td>"
                f"<td>{a.get('uncertainty_score') if a.get('uncertainty_score') is not None else 'N/A'}</td>"
                f"<td>{a.get('reliability_score') if a.get('reliability_score') is not None else 'N/A'}</td>"
                f"<td><code>{hash_short}...</code></td></tr>"
            )
        artifact_rows_html = "\n".join(artifact_rows_list)

        exp_formatted = explanation_text.replace('\n', '<br/>')
        privacy_section = ""
        if privacy_evaluation:
            privacy_section = f"""
    <h2>6. Membership-Inference Privacy Evaluation</h2>
    <p>Attack: {privacy_evaluation.get('attack', 'N/A')}</p>
    <p>ROC AUC: {privacy_evaluation.get('roc_auc', 'N/A')} |
       Maximum attack advantage: {privacy_evaluation.get('max_attack_advantage', 'N/A')}</p>
    <p>{privacy_evaluation.get('interpretation', '')}</p>
"""
        reproducibility_section = ""
        if reproducibility_manifest:
            safe_manifest = html.escape(json.dumps(reproducibility_manifest, indent=2))
            reproducibility_section = f"""
    <h2>7. Reproducibility Manifest</h2>
    <pre>{safe_manifest}</pre>
"""
        validation_section = ""
        if validation_results:
            validation_section = f"""
    <h2>5. Evidence-Grounded Explanation Validation</h2>
    <p>Attribution method: {validation_results.get('attribution_method', 'N/A')}</p>
    <p>Cases: {validation_results.get('total_validated_cases', 'N/A')} |
       Precision: {validation_results.get('mean_evidence_precision', 'N/A')} |
       Recall: {validation_results.get('mean_evidence_recall', 'N/A')} |
       Comprehensiveness: {validation_results.get('mean_comprehensiveness', 'N/A')} |
       Sufficiency gap: {validation_results.get('mean_sufficiency_gap', 'N/A')}</p>
"""
        if audit_chain_verified is True:
            audit_status = "Verified: hash chain and Ed25519 signatures are valid."
        elif audit_chain_verified is False:
            audit_status = "WARNING: hash chain or Ed25519 signature verification failed."
        else:
            audit_status = "Verification status was not supplied."
        signing_key = audit_trail[0].get("signing_public_key", "") if audit_trail else ""
        signing_mode = (
            "ephemeral (verification only; configure UNIFORENSIC_ED25519_PRIVATE_KEY for a persistent identity)"
            if audit_trail and audit_trail[0].get("signing_key_ephemeral")
            else "configured"
        )

        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>UniForensic v2 — Official Forensic Report - {case_id}</title>
    <style>
        body {{ font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; margin: 40px; color: #222; background: #fff; }}
        h1 {{ color: #1a237e; border-bottom: 2px solid #1a237e; padding-bottom: 10px; }}
        h2 {{ color: #283593; margin-top: 30px; }}
        .header-box {{ background: #e8eaf6; padding: 20px; border-radius: 8px; margin-bottom: 25px; }}
        .badge {{ background: #2e7d32; color: #fff; padding: 4px 10px; border-radius: 4px; font-weight: bold; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        th, td {{ border: 1px solid #ddd; padding: 10px; font-size: 0.9em; }}
        th {{ background: #f5f5f5; text-align: left; }}
        .explanation-box {{ background: #fff3e0; border-left: 5px solid #ff9800; padding: 15px; border-radius: 4px; }}
    </style>
</head>
<body>
    <h1>🔍 UniForensic v2 — Digital Forensics Court-Ready Report</h1>
    
    <div class="header-box">
        <p><strong>Case Reference ID:</strong> {case_id}</p>
        <p><strong>Investigation Type:</strong> <span class="badge">{case_type}</span> (Confidence: {triage_confidence * 100:.1f}%)</p>
        <p><strong>Report Generated At:</strong> {report_ts}</p>
        <p><strong>Explanation Faithfulness Score:</strong> {faithfulness_score * 100:.1f}%</p>
        <p><strong>Audit Verification:</strong> {audit_status}</p>
        <p><strong>Ed25519 signing key:</strong> {signing_mode} — {signing_key}</p>
    </div>

    <h2>1. AI Triage & Plain-English Explanation</h2>
    <div class="explanation-box">
        <p>{exp_formatted}</p>
    </div>

    <h2>2. Cross-Device Chronological Timeline</h2>
    {timeline_html}

    <h2>3. Collected & Recovered Evidence Inventory</h2>
    <p>Total Evidence Items Evaluated: {len(artifacts)}</p>
    <table>
        <thead>
            <tr>
                <th>Artifact ID</th>
                <th>Device</th>
                <th>Type</th>
                <th>Timestamp</th>
                <th>Status</th>
                <th>Confidence</th>
                <th>Uncertainty</th>
                <th>Reliability-Adjusted Score</th>
                <th>SHA-256 Integrity Hash</th>
            </tr>
        </thead>
        <tbody>
            {artifact_rows_html}
        </tbody>
    </table>

    <h2>4. Hash-Chain Audit Trail (Legal Admissibility Log)</h2>
    <table>
        <thead>
            <tr>
                <th>Entry ID</th>
                <th>Timestamp</th>
                <th>Action</th>
                <th>Actor Component</th>
                <th>Previous Hash Link</th>
                <th>Signing Key Fingerprint</th>
                <th>Ed25519 Signature</th>
            </tr>
        </thead>
        <tbody>
            {audit_rows_html}
        </tbody>
    </table>

    {validation_section}
    {privacy_section}
    {reproducibility_section}

    <hr style="margin-top: 40px;"/>
    <p style="text-align: center; color: #777; font-size: 0.85em;">
        Generated by UniForensic v2 Engine • End-to-End Auditable Digital Forensics Platform
    </p>
</body>
</html>
"""
        return html_content
