import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from common.constants import ArtifactType, DeviceType
from common.hashing import hash_dictionary


class DeviceInfo(BaseModel):
    device_id: str
    device_type: DeviceType
    model: str = "Unknown"
    os_version: str = "Unknown"
    serial_number: Optional[str] = None

class Entity(BaseModel):
    entity_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    entity_type: str  # PHONE_NUMBER, EMAIL, IP_ADDRESS, NAME, URL
    value: str

class Relationship(BaseModel):
    source_entity: str
    target_entity: str
    relationship_type: str  # COMMUNICATED_WITH, ACCESSED, SENT_TO

class EvidenceArtifact(BaseModel):
    artifact_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_device: DeviceInfo
    artifact_type: ArtifactType
    timestamp: datetime
    content: Dict[str, Any]
    entities: List[Entity] = []
    relationships: List[Relationship] = []
    metadata: Dict[str, Any] = {}
    integrity_hash: Optional[str] = None
    is_recovered: bool = False
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)
    uncertainty_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    uncertainty_method: Optional[str] = None
    reliability_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)

    def compute_integrity_hash(self) -> str:
        payload = {
            "artifact_id": self.artifact_id,
            "source_device": self.source_device.model_dump(),
            "artifact_type": self.artifact_type.value,
            "timestamp": self.timestamp.isoformat(),
            "content": self.content,
            "entities": [entity.model_dump() for entity in self.entities],
            "relationships": [relationship.model_dump() for relationship in self.relationships],
            "metadata": self.metadata,
            "is_recovered": self.is_recovered,
            "confidence_score": self.confidence_score,
            "uncertainty_score": self.uncertainty_score,
            "uncertainty_method": self.uncertainty_method,
            "reliability_score": self.reliability_score,
        }
        self.integrity_hash = hash_dictionary(payload)
        return self.integrity_hash
