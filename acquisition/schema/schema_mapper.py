import re
from datetime import datetime, timezone
from typing import Any, Dict, List

from acquisition.schema.unified_schema import DeviceInfo, Entity, EvidenceArtifact
from common.constants import ArtifactType, DeviceType


class SchemaMapper:
    """Transforms device-specific raw dictionary payloads into unified EvidenceArtifact objects."""

    @staticmethod
    def extract_entities(text: str) -> List[Entity]:
        entities = []
        if not text:
            return entities

        # Phone numbers
        phones = re.findall(r'\+?\d{10,15}', text)
        for phone in phones:
            entities.append(Entity(entity_type="PHONE_NUMBER", value=phone))

        # Emails
        emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
        for email in emails:
            entities.append(Entity(entity_type="EMAIL", value=email))

        # IPs
        ips = re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text)
        for ip in ips:
            entities.append(Entity(entity_type="IP_ADDRESS", value=ip))

        return entities

    @classmethod
    def map_raw_to_artifact(
        cls,
        raw_payload: Dict[str, Any],
        device_info: DeviceInfo,
        artifact_type: ArtifactType
    ) -> EvidenceArtifact:
        # Timestamp normalization
        ts_val = raw_payload.get("timestamp")
        if isinstance(ts_val, (int, float)):
            # Epoch milliseconds or seconds
            if ts_val > 1e11:
                dt = datetime.fromtimestamp(ts_val / 1000.0, tz=timezone.utc)
            else:
                dt = datetime.fromtimestamp(ts_val, tz=timezone.utc)
        elif isinstance(ts_val, str):
            try:
                dt = datetime.fromisoformat(ts_val.replace("Z", "+00:00"))
            except Exception:
                dt = datetime.now(timezone.utc)
        elif isinstance(ts_val, datetime):
            dt = ts_val if ts_val.tzinfo else ts_val.replace(tzinfo=timezone.utc)
        else:
            dt = datetime.now(timezone.utc)

        # Extract entities from string contents
        content_str = str(raw_payload.get("content", raw_payload))
        entities = cls.extract_entities(content_str)

        artifact = EvidenceArtifact(
            source_device=device_info,
            artifact_type=artifact_type,
            timestamp=dt,
            content=raw_payload.get("content", raw_payload),
            entities=entities,
            metadata=raw_payload.get("metadata", {}),
            is_recovered=raw_payload.get("is_recovered", False),
            confidence_score=raw_payload.get("confidence_score", 1.0),
            uncertainty_score=raw_payload.get("uncertainty_score"),
            uncertainty_method=raw_payload.get("uncertainty_method"),
            reliability_score=raw_payload.get(
                "reliability_score",
                (
                    raw_payload.get("confidence_score", 1.0)
                    * (1.0 - raw_payload["uncertainty_score"])
                    if raw_payload.get("uncertainty_score") is not None
                    else None
                ),
            ),
        )
        artifact.compute_integrity_hash()
        return artifact
