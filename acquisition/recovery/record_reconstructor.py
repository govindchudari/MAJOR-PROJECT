from datetime import datetime, timezone
from typing import Any, Dict, List

from acquisition.schema.schema_mapper import SchemaMapper
from acquisition.schema.unified_schema import DeviceInfo, EvidenceArtifact
from common.constants import ArtifactType, DeviceType


class RecordReconstructor:
    """Reconstructs validated byte fragments into structured EvidenceArtifacts."""

    def reconstruct_from_fragments(
        self,
        fragments: List[Dict[str, Any]],
        device_info: DeviceInfo
    ) -> List[EvidenceArtifact]:
        recovered_artifacts = []

        for frag in fragments:
            raw = frag.get("raw_bytes", b"")
            confidence = frag.get("confidence", 0.75)

            # Extract readable ASCII text from fragment
            decoded_text = "".join(chr(b) if 32 <= b <= 126 else " " for b in raw).strip()
            # Collapse multiple spaces
            cleaned_text = " ".join(decoded_text.split())

            if len(cleaned_text) >= 10:
                raw_payload = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "content": {
                        "recovered_text": cleaned_text,
                        "recovery_source": frag.get("source", "SLACK_SPACE"),
                        "raw_length_bytes": len(raw)
                    },
                    "is_recovered": True,
                    "confidence_score": confidence,
                    "uncertainty_score": frag.get("uncertainty"),
                    "uncertainty_method": "random_forest_tree_disagreement",
                }

                artifact = SchemaMapper.map_raw_to_artifact(
                    raw_payload,
                    device_info,
                    ArtifactType.RECOVERED_RECORD
                )
                recovered_artifacts.append(artifact)

        return recovered_artifacts
