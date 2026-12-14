from typing import List
from datetime import datetime, timezone, timedelta
from acquisition.connectors.base_connector import BaseConnector
from acquisition.schema.unified_schema import EvidenceArtifact, DeviceInfo
from acquisition.schema.schema_mapper import SchemaMapper
from common.constants import DeviceType, ArtifactType

class WindowsConnector(BaseConnector):
    """Windows PC Forensic Connector (EVTX, Registry, Prefetch, Chrome History)."""

    def __init__(self, device_id: str = "win_workstation_002"):
        device_info = DeviceInfo(
            device_id=device_id,
            device_type=DeviceType.WINDOWS,
            model="Dell XPS 15 Workstation",
            os_version="Windows 11 Pro 23H2",
            serial_number="WIN-99201482"
        )
        super().__init__(device_info)

    def connect(self) -> bool:
        return True

    def extract_artifacts(self) -> List[EvidenceArtifact]:
        artifacts = []
        now = datetime.now(timezone.utc)

        # Windows Event Log artifact
        evtx_raw = {
            "timestamp": (now - timedelta(hours=2, minutes=10)).isoformat(),
            "content": {
                "event_id": 4624,
                "log_channel": "Security",
                "user": "ADMINISTRATOR",
                "ip_address": "192.168.1.105",
                "description": "Successful Network Logon from remote host 192.168.1.105"
            },
            "metadata": {"log_file": "Security.evtx"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(evtx_raw, self.device_info, ArtifactType.EVENT_LOG))

        # Windows Registry USB History
        reg_raw = {
            "timestamp": (now - timedelta(hours=2, minutes=5)).isoformat(),
            "content": {
                "hive": "SYSTEM",
                "key": "ControlSet001\\Enum\\USBSTOR",
                "device_name": "SanDisk Ultra USB 3.0",
                "serial": "4C530001290802119283"
            },
            "metadata": {"source": "SYSTEM hive"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(reg_raw, self.device_info, ArtifactType.REGISTRY))

        # Windows Prefetch file artifact
        prefetch_raw = {
            "timestamp": (now - timedelta(hours=1, minutes=40)).isoformat(),
            "content": {
                "executable": "TOR.EXE",
                "run_count": 3,
                "last_run_time": (now - timedelta(hours=1, minutes=40)).isoformat(),
                "file_path": "C:\\Users\\Admin\\Downloads\\TorBrowser\\tor.exe"
            },
            "metadata": {"source": "TOR.EXE-88A23B.pf"}
        }
        artifacts.append(SchemaMapper.map_raw_to_artifact(prefetch_raw, self.device_info, ArtifactType.PREFETCH))

        return artifacts
