from typing import Any, Dict

import pandas as pd
import plotly.express as px
import streamlit as st


def render_shap_visualizer(
    shap_importance: Dict[str, float],
    explanation_text: str,
    faithfulness_results: Dict[str, Any] | None = None,
    privacy_results: Dict[str, Any] | None = None,
):
    st.subheader("🧠 Privacy-Preserving AI SHAP Explanations")

    st.markdown(
        f"""
        <div style="background: rgba(6, 182, 212, 0.08); border: 1px solid rgba(6, 182, 212, 0.3); padding: 16px; border-radius: 12px; margin-bottom: 20px;">
            <div style="font-family: monospace; font-size: 11px; color: #38bdf8; font-weight: bold; margin-bottom: 4px; text-transform: uppercase;">
                🤖 Automated Plain-English Forensic Assessment
            </div>
            <div style="color: #e2e8f0; font-size: 14px; line-height: 1.6;">
                {explanation_text}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if shap_importance:
        df = pd.DataFrame([
            {"Feature": k.replace("_", " ").upper(), "SHAP Importance Score": v}
            for k, v in shap_importance.items()
        ]).sort_values(by="SHAP Importance Score", ascending=True)

        fig = px.bar(
            df,
            x="SHAP Importance Score",
            y="Feature",
            orientation="h",
            title="Global Federated Feature Importance (Mean |SHAP|)",
            color="SHAP Importance Score",
            color_continuous_scale=["#0e7490", "#06b6d4", "#38bdf8", "#34d399"],
            template="plotly_dark",
        )
        fig.update_layout(
            paper_bgcolor="rgba(15, 23, 42, 0.6)",
            plot_bgcolor="rgba(15, 23, 42, 0.6)",
            font=dict(family="JetBrains Mono, monospace", color="#cbd5e1"),
            title_font=dict(size=15, color="#38bdf8"),
            height=380,
            margin=dict(l=20, r=20, t=50, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    if faithfulness_results:
        st.markdown("### 🎯 Faithfulness Validation (Planted Benchmark Suite)")
        cols = st.columns(4)
        cols[0].metric("Faithfulness Score", f"{faithfulness_results['overall_faithfulness_score']:.1%}")
        cols[1].metric("Evidence Precision", f"{faithfulness_results['mean_evidence_precision']:.1%}")
        cols[2].metric("Evidence Recall", f"{faithfulness_results['mean_evidence_recall']:.1%}")
        cols[3].metric("Comprehensiveness", f"{faithfulness_results['mean_comprehensiveness']:.3f}")
        st.caption(
            f"Evaluated via {faithfulness_results['attribution_method']} on "
            f"{faithfulness_results['total_validated_cases']} synthetic benchmark cases; "
            f"mean sufficiency gap: {faithfulness_results['mean_sufficiency_gap']:.3f}."
        )

    if privacy_results:
        st.markdown("### 🛡️ Federated Privacy Leakage & Membership Risk")
        cols = st.columns(3)
        cols[0].metric("Attack ROC AUC", f"{privacy_results['roc_auc']:.3f}")
        cols[1].metric("Max Attack Advantage", f"{privacy_results['max_attack_advantage']:.3f}")
        cols[2].metric("Attack Accuracy @ 0.5", f"{privacy_results['accuracy_at_threshold_0_5']:.1%}")
        st.caption(f"Status: {privacy_results['interpretation']}")
