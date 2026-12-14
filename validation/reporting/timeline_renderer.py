from typing import Dict, Any, List

class TimelineRenderer:
    """Renders interactive multi-device swimlane timeline charts using Plotly or HTML representations."""

    def render_timeline_html(self, timeline_data: Dict[str, Any]) -> str:
        events = timeline_data.get("events", [])
        html_lines = [
            "<div style='font-family: Arial, sans-serif; margin: 20px 0;'>",
            "<h3>Multi-Device Chronological Timeline Swimlanes</h3>",
            "<div style='border-left: 3px solid #2b5c8f; padding-left: 15px;'>"
        ]

        for e in events:
            dev = e.get("device_type", "UNKNOWN")
            art_type = e.get("artifact_type", "EVENT")
            ts = e.get("timestamp", "")
            summary = e.get("content_summary", "")
            recovered = " (RECOVERED)" if e.get("is_recovered") else ""

            color = "#1e88e5" if dev == "ANDROID" else "#43a047" if dev == "WINDOWS" else "#fb8c00"

            html_lines.append(f"""
            <div style='margin-bottom: 12px; background: #f8f9fa; padding: 10px; border-radius: 6px; border-left: 5px solid {color};'>
                <strong>[{ts}]</strong> <span style='color: {color};'>[{dev} - {art_type}]</span>{recovered}<br/>
                <small style='color: #555;'>{summary}</small><br/>
                <code style='font-size: 0.8em; color: #888;'>Hash: {e.get('integrity_hash', '')[:16]}...</code>
            </div>
            """)

        html_lines.append("</div></div>")
        return "\n".join(html_lines)
