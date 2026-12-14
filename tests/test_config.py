"""Unit tests for Phase 0 configuration, settings, logging, common utilities, and dataset downloader script."""

from pathlib import Path

from common.constants import ArtifactType, CaseType, DeviceType, SeverityLevel
from common.db import DatabaseManager
from common.hashing import hash_bytes, hash_dictionary, hash_string
from common.logging_config import get_logger, setup_logging
from config.settings import AppSettings, settings
from scripts.download_data import compute_sha256, verify_datasets


def test_app_settings_default() -> None:
    """Test AppSettings default configuration values."""
    assert settings.environment in ["development", "staging", "production", "test"]
    assert settings.postgres_port == 5432
    assert settings.redis_port == 6379
    assert settings.minio_bucket_raw == "evidence-raw"
    assert settings.minio_bucket_processed == "evidence-processed"
    assert settings.minio_bucket_reports == "reports"
    assert settings.is_dev is True


def test_app_settings_custom_env() -> None:
    """Test AppSettings with custom environment parameters."""
    custom_settings = AppSettings(
        environment="production",
        log_level="ERROR",
        postgres_port=5433,
    )
    assert custom_settings.environment == "production"
    assert custom_settings.log_level == "ERROR"
    assert custom_settings.postgres_port == 5433
    assert custom_settings.is_dev is False


def test_logging_setup() -> None:
    """Test structured logging initialization."""
    setup_logging(log_level="DEBUG", json_format=False)
    logger = get_logger("test_module")
    assert logger is not None

    setup_logging(log_level="INFO", json_format=True)
    json_logger = get_logger("json_test_module")
    assert json_logger is not None


def test_constants_enums() -> None:
    """Test system constants and enum values."""
    assert DeviceType.ANDROID == "ANDROID"
    assert DeviceType.WINDOWS == "WINDOWS"
    assert DeviceType.ALEXA_IOT == "ALEXA_IOT"

    assert ArtifactType.SMS == "SMS"
    assert ArtifactType.EVENT_LOG == "EVENT_LOG"

    assert CaseType.FINANCIAL_INSIDER_THREAT == "FINANCIAL_INSIDER_THREAT"
    assert CaseType.RANSOMWARE == "RANSOMWARE"
    assert not hasattr(CaseType, "CHILD_EXPLOITATION")

    assert SeverityLevel.HIGH == "HIGH"


def test_hashing_utilities() -> None:
    """Test SHA-256 hashing utility functions."""
    b_hash = hash_bytes(b"test data")
    s_hash = hash_string("test data")
    assert b_hash == s_hash
    assert len(b_hash) == 64

    d_hash = hash_dictionary({"key": "value", "num": 123})
    assert len(d_hash) == 64


def test_database_manager(tmp_path: Path) -> None:
    """Test DatabaseManager initialization and basic artifact operations."""
    db_file = tmp_path / "test_uniforensic.db"
    db_mgr = DatabaseManager(str(db_file))

    artifact = {
        "artifact_id": "art-001",
        "source_device": DeviceType.ANDROID,
        "artifact_type": ArtifactType.SMS,
        "timestamp": "2026-09-19T00:00:00Z",
        "content": "Test SMS message",
        "entities": ["UserA"],
        "relationships": [],
        "metadata": {"app": "Signal"},
        "integrity_hash": hash_string("Test SMS message"),
        "is_recovered": False,
        "confidence_score": 1.0,
    }
    db_mgr.insert_artifact(artifact)
    all_artifacts = db_mgr.get_all_artifacts()
    assert len(all_artifacts) == 1
    assert all_artifacts[0]["artifact_id"] == "art-001"


def test_compute_sha256(tmp_path: Path) -> None:
    """Test compute_sha256 function on a temporary file."""
    test_file = tmp_path / "test.txt"
    test_file.write_bytes(b"UniForensic v2 Integrity Test Data")

    digest = compute_sha256(test_file)
    assert isinstance(digest, str)
    assert len(digest) == 64


def test_verify_datasets_missing(tmp_path: Path) -> None:
    """Test verify_datasets with missing files."""
    result = verify_datasets(tmp_path)
    assert result is False


def test_sqlalchemy_models() -> None:
    """Test ORM models instantiation and default fields."""
    from datetime import datetime, timezone
    from common.models import User, Case, DeviceModel, ArtifactModel, AuditLogModel

    u = User(username="testuser", email="test@example.com", hashed_password="hashed_pw", role="examiner")
    assert u.username == "testuser"
    assert u.role == "examiner"

    c = Case(case_number="CASE-001", title="Test Case", created_by="user-1")
    assert c.case_number == "CASE-001"

    d = DeviceModel(case_id="case-1", device_id="dev-1", device_type="ANDROID")
    assert d.device_type == "ANDROID"

    a = ArtifactModel(
        source_device_id="dev-1",
        artifact_type="SMS",
        timestamp=datetime.now(timezone.utc),
        content={"text": "hello"},
        integrity_hash="a" * 64,
    )
    assert a.artifact_type == "SMS"

    audit = AuditLogModel(
        action="LOGIN",
        actor="examiner",
        input_hash="0" * 64,
        output_hash="0" * 64,
        previous_hash="0" * 64,
        entry_hash="0" * 64,
    )
    assert audit.action == "LOGIN"

