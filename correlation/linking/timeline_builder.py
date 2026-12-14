from typing import List, Dict, Any
from datetime import datetime
from acquisition.schema.unified_schema import EvidenceArtifact

class TimelineBuilder:
    """Builds unified multi-device chronological timeline and detects cross-device event chains."""

    def build_timeline(
        self,
        artifacts: List[EvidenceArtifact],
        links: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        # 1. Sort artifacts chronologically
        sorted_artifacts = sorted(artifacts, key=lambda x: x.timestamp)

        timeline_events = []
        for art in sorted_artifacts:
            timeline_events.append({
                "artifact_id": art.artifact_id,
                "device_id": art.source_device.device_id,
                "device_type": art.source_device.device_type.value,
                "artifact_type": art.artifact_type.value,
                "timestamp": art.timestamp.isoformat(),
                "content_summary": str(art.content)[:120],
                "is_recovered": art.is_recovered,
                "integrity_hash": art.integrity_hash
            })

        # 2. Build Event Chains from cross-device links
        event_chains = []
        visited = set()
        link_map = {}
        for l in links:
            e_a = l["event_a_id"]
            e_b = l["event_b_id"]
            link_map.setdefault(e_a, []).append(e_b)
            link_map.setdefault(e_b, []).append(e_a)

        for l in links:
            start_node = l["event_a_id"]
            if start_node in visited:
                continue

            chain = [start_node]
            visited.add(start_node)
            queue = [start_node]

            while queue:
                curr = queue.pop(0)
                for neighbor in link_map.get(curr, []):
                    if neighbor not in visited:
                        visited.add(neighbor)
                        chain.append(neighbor)
                        queue.append(neighbor)

            if len(chain) > 1:
                event_chains.append(chain)

        # 3. Detect Anomalies (e.g. rapid event bursts < 2 seconds across distinct devices)
        anomalies = []
        for i in range(len(sorted_artifacts) - 1):
            a1 = sorted_artifacts[i]
            a2 = sorted_artifacts[i + 1]
            if a1.source_device.device_id != a2.source_device.device_id:
                diff_sec = abs((a2.timestamp - a1.timestamp).total_seconds())
                if diff_sec < 2.0:
                    anomalies.append({
                        "anomaly_type": "SUSPICIOUS_RAPID_CROSS_DEVICE_BURST",
                        "event_1": a1.artifact_id,
                        "event_2": a2.artifact_id,
                        "delta_seconds": diff_sec
                    })

        return {
            "total_events": len(timeline_events),
            "events": timeline_events,
            "event_chains": event_chains,
            "anomalies": anomalies
        }
