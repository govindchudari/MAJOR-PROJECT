from typing import Any, Dict

import pandas as pd
import plotly.express as px
import streamlit as st


def render_timeline_view(timeline_data: Dict[str, Any]):
    st.subheader("⏱️ Multi-Device Swimlane Timeline")
    events = timeline_data.get("events", [])
    if not events:
        st.info("No timeline events.")
        return

    df = pd.DataFrame(events)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    color_discrete_map = {
        "SMS_MESSAGE": "#06b6d4",
        "CALL_LOG": "#38bdf8",
        "SLACK_SPACE_RECORD": "#f43f5e",
        "BROWSER_HISTORY": "#a855f7",
        "EVENT_LOG": "#8b5cf6",
        "NETWORK_EXFIL": "#e11d48",
        "VOICE_TRANSCRIPT": "#10b981",
        "DEVICE_PRESENCE": "#059669",
        "NETWORK_BEACON": "#34d399",
        "GEOLOCATION_GPS": "#fbbf24",
    }

    fig = px.scatter(
        df,
        x="timestamp",
        y="device_type",
        color="artifact_type",
        color_discrete_map=color_discrete_map,
        size_max=16,
        hover_data=["artifact_id", "content_summary", "is_recovered"],
        title="Cross-Device Chronological Event Stream",
        labels={"device_type": "Device Hardware", "timestamp": "UTC Timestamp", "artifact_type": "Artifact Type"},
        template="plotly_dark",
    )
    fig.update_traces(marker=dict(size=14, line=dict(width=1.5, color="#0f172a")))
    fig.update_layout(
        paper_bgcolor="rgba(15, 23, 42, 0.6)",
        plot_bgcolor="rgba(15, 23, 42, 0.6)",
        font=dict(family="JetBrains Mono, monospace", color="#cbd5e1"),
        title_font=dict(size=15, color="#38bdf8"),
        height=420,
        margin=dict(l=20, r=20, t=50, b=20),
    )

    st.plotly_chart(fig, use_container_width=True)

    if timeline_data.get("event_chains"):
        st.markdown(
            f"""
            <div style="background: rgba(15, 23, 42, 0.8); border-left: 4px solid #f43f5e; padding: 12px 16px; border-radius: 8px; margin-top: 15px; font-family: monospace; font-size: 13px;">
                <span style="color: #f43f5e; font-weight: bold;">🚨 Detected Cross-Device Event Chains:</span> 
                <span style="color: #e2e8f0;">{len(timeline_data['event_chains'])} multi-device linked sequences confirmed via FAISS embeddings</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
