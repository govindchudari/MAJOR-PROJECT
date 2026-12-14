from typing import List
from datetime import datetime, timezone, timedelta
from acquisition.connectors.base_connector import BaseConnector
from acquisition.schema.unified_schema import EvidenceArtifact, DeviceInfo
from acquisition.schema.schema_mapper import SchemaMapper
from common.constants import DeviceType, ArtifactType

class AlexaIoTConnector(BaseConnector):
    """Alexa / IoT Smart Home Device Forensic Connector."""

    def __init__(self, device_id: str = "alexa_echo_003"):
        device_info = DeviceInfo(
            device_id=device_id,
            device_type=DeviceType.ALEXA_IOT,
            model="Amazon Echo Dot 5th Gen",
            os_version="Fire OS 7.5",
            serial_number="ECHO-773910"
        )
        super().__init__(device_info)

    def connect(self) -> bool:
        return True

    def extract_artifacts(self) -> List[EvidenceArtifact]:
        artifacts = []
        now = datetime.now(timezone.utc)

        # Voice command log artifact
        voice_raw = {
            "timestamp": (now - timedelta(hours=2, minutes=0)).isoformat(),
            "content": {
                "utterance": "Alexa, delete my call history and clear reminders.",
                "intent": "DeleteHistoryIntent",
                "device_room": "Living Room Echo"
            },
            "metadata": {"cloud_api": "Alexa Cloud Activity Log"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(voice_raw, self.device_info, ArtifactType.VOICE_COMMAND))

        # Smart lock IoT event
        iot_raw = {
            "timestamp": (now - timedelta(hours=2, minutes=12)).isoformat(),
            "content": {
                "smart_device": "Front Door Smart Lock",
                "event_type": "UNLOCKED_VIA_PIN",
                "user_id": "PIN_USER_3"
            },
            "metadata": {"source": "Companion App SQLite DB"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(iot_raw, self.device_info, ArtifactType.IOT_EVENT))

        return artifacts
