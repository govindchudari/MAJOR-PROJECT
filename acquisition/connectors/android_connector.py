from typing import List, Dict, Any
from datetime import datetime, timezone, timedelta
from acquisition.connectors.base_connector import BaseConnector
from acquisition.schema.unified_schema import EvidenceArtifact, DeviceInfo
from acquisition.schema.schema_mapper import SchemaMapper
from common.constants import DeviceType, ArtifactType

class AndroidConnector(BaseConnector):
    """Android Device Forensic Connector (ADB Logical Extraction / Database parser)."""

    def __init__(self, device_id: str = "android_pixel7_001"):
        device_info = DeviceInfo(
            device_id=device_id,
            device_type=DeviceType.ANDROID,
            model="Google Pixel 7 Pro",
            os_version="Android 14",
            serial_number="PX7-8839201"
        )
        super().__init__(device_info)

    def connect(self) -> bool:
        return True

    def extract_artifacts(self) -> List[EvidenceArtifact]:
        artifacts = []
        now = datetime.now(timezone.utc)

        # Sample SMS artifacts
        sms_raw = [
            {
                "timestamp": (now - timedelta(hours=2, minutes=15)).timestamp() * 1000,
                "content": {"sender": "+15559876543", "receiver": "+15550001111", "body": "Transfer $5000 to account 9821 immediately for transaction validation."},
                "metadata": {"database": "mmssms.db", "table": "sms"}
            },
            {
                "timestamp": (now - timedelta(hours=1, minutes=45)).timestamp() * 1000,
                "content": {"sender": "+15559876543", "receiver": "+15550001111", "body": "Don't notify anyone or I will share your personal data online."},
                "metadata": {"database": "mmssms.db", "table": "sms"}
            }
        ]
        for raw in sms_raw:
            artifacts.append(SchemaMapper.map_raw_to_artifact(raw, self.device_info, ArtifactType.SMS))

        # Sample Call Log artifact
        call_raw = {
            "timestamp": (now - timedelta(hours=2, minutes=20)).timestamp() * 1000,
            "content": {"number": "+15559876543", "type": "INCOMING", "duration_sec": 142},
            "metadata": {"database": "calllog.db", "table": "calls"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(call_raw, self.device_info, ArtifactType.CALL_LOG))

        # Sample Browser History
        browser_raw = {
            "timestamp": (now - timedelta(hours=1, minutes=30)).timestamp() * 1000,
            "content": {"url": "https://secure-crypto-tumbler-login.com", "title": "Crypto Tumbler Service", "visit_count": 5},
            "metadata": {"database": "history.db", "table": "urls"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(browser_raw, self.device_info, ArtifactType.BROWSER_HISTORY))

        return artifacts
