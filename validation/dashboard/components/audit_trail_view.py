from typing import Any, Dict, List

import pandas as pd
import streamlit as st


def render_audit_trail_view(audit_chain: List[Dict[str, Any]], is_valid: bool):
    st.subheader("🛡️ Hash-Chain Audit Trail (Legal Admissibility Log)")

    if is_valid:
        st.success("✅ Chain Integrity Verified: All SHA-256 links intact. No evidence tampering detected.")
    else:
        st.error("⚠️ ALERT: Audit chain tampering detected!")

    if audit_chain:
        df = pd.DataFrame([
            {
                "Step ID": e.get("entry_id", "")[:8],
                "Timestamp": e.get("timestamp", ""),
                "Action": e.get("action", ""),
                "Actor": e.get("actor", ""),
                "Prev Hash": f"{e.get('previous_hash', '')[:12]}...",
                "Entry Hash": f"{e.get('entry_hash', '')[:12]}...",
                "Signing Key": f"{e.get('signing_key_fingerprint', '')[:12]}...",
                "Signature": f"{e.get('signature', '')[:16]}...",
                "Key Mode": "EPHEMERAL" if e.get("signing_key_ephemeral") else "CONFIGURED"
            }
            for e in audit_chain
        ])
        st.dataframe(df, width="stretch")
        if audit_chain:
            st.caption(
                "Configure UNIFORENSIC_ED25519_PRIVATE_KEY with base64-encoded 32-byte key "
                "material to use a persistent signing identity. The default ephemeral key "
                "supports same-run verification only."
            )
