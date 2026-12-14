from typing import Any, Dict, List

import pandas as pd
import streamlit as st


def render_evidence_viewer(artifacts: List[Dict[str, Any]]):
    st.subheader("📱 Multi-Device Evidence Artifact Browser")
    if not artifacts:
        st.info("No evidence artifacts available.")
        return

    # Convert to pandas DataFrame for interactive sorting/filtering
    data = []
    for a in artifacts:
        data.append({
            "Artifact ID": a.get("artifact_id", "")[:12],
            "Device": a.get("source_device", {}).get("device_type", "UNKNOWN"),
            "Type": a.get("artifact_type", ""),
            "Timestamp": str(a.get("timestamp", "")),
            "Status": "RECOVERED" if a.get("is_recovered") else "ORIGINAL",
            "Confidence": f"{a.get('confidence_score', 1.0)*100:.0f}%",
            "Uncertainty": (
                f"{a['uncertainty_score'] * 100:.0f}%"
                if a.get("uncertainty_score") is not None else "N/A"
            ),
            "Reliability-Adjusted Score": (
                f"{a['reliability_score'] * 100:.0f}%"
                if a.get("reliability_score") is not None else "N/A"
            ),
            "Integrity Hash": f"{a.get('integrity_hash', '')[:16]}..."
        })

    df = pd.DataFrame(data)

    col1, col2 = st.columns(2)
    with col1:
        dev_filter = st.multiselect("Filter by Device:", options=list(df["Device"].unique()), default=list(df["Device"].unique()))
    with col2:
        status_filter = st.multiselect("Filter by Status:", options=list(df["Status"].unique()), default=list(df["Status"].unique()))

    filtered_df = df[(df["Device"].isin(dev_filter)) & (df["Status"].isin(status_filter))]

    st.dataframe(filtered_df, width="stretch")
