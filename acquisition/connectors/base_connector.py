from abc import ABC, abstractmethod
from typing import List
from acquisition.schema.unified_schema import EvidenceArtifact, DeviceInfo

class BaseConnector(ABC):
    """Abstract base connector for evidence collection across devices."""

    def __init__(self, device_info: DeviceInfo):
        self.device_info = device_info

    @abstractmethod
    def connect(self) -> bool:
        """Establishes connection to the physical device, service API, or directory image."""
        pass

    @abstractmethod
    def extract_artifacts(self) -> List[EvidenceArtifact]:
        """Extracts artifacts and normalizes them into unified EvidenceArtifact list."""
        pass
