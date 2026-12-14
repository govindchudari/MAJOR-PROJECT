"""Unit tests for acquisition connectors, schema, recovery, and API endpoints."""

import pytest
from fastapi.testclient import TestClient
from api.main import app
from acquisition.connectors.android_connector import AndroidConnector
from acquisition.connectors.windows_connector import WindowsConnector
from acquisition.connectors.alexa_iot_connector import AlexaIoTConnector
from acquisition.recovery.file_carver import FileCarver
from acquisition.recovery.sqlite_recovery import SQLiteRecoveryEngine
from acquisition.recovery.slack_space_scanner import SlackSpaceScanner
from acquisition.recovery.ml_classifier import MLFragmentClassifier
from acquisition.recovery.record_reconstructor import RecordReconstructor
from common.constants import DeviceType

client = TestClient(app)

def test_api_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_api_auth_and_protected_routes():
    # Attempt without token
    res = client.get("/api/v1/cases/")
    assert res.status_code == 401

    # Login
    login_res = client.post("/api/v1/auth/token", json={
        "username": "examiner",
        "password": "ExaminerPass123!"
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    # Access protected route
    cases_res = client.get("/api/v1/cases/", headers={"Authorization": f"Bearer {token}"})
    assert cases_res.status_code == 200

def test_connectors_extraction():
    android = AndroidConnector()
    win = WindowsConnector()
    alexa = AlexaIoTConnector()

    a_arts = android.extract_artifacts()
    w_arts = win.extract_artifacts()
    x_arts = alexa.extract_artifacts()

    assert len(a_arts) > 0
    assert len(w_arts) > 0
    assert len(x_arts) > 0
    assert a_arts[0].source_device.device_type == DeviceType.ANDROID

def test_recovery_pipeline():
    # 1. File Carver
    carver = FileCarver()
    raw_data = b"RANDOM_BYTES" + b"\xFF\xD8\xFF" + b"JPEG_IMAGE_DATA" + b"\xFF\xD9" + b"TRAILING"
    carved = carver.carve_buffer(raw_data)
    assert len(carved) == 1
    assert carved[0]["file_type"] == "JPEG"

    # 2. SQLite Recovery Engine
    engine = SQLiteRecoveryEngine()
    freelist_pages = engine.parse_freelist_pages(b"NOT_A_SQLITE_DB")
    assert freelist_pages == []

    # 3. Slack Space Scanner
    scanner = SlackSpaceScanner()
    slack = scanner.scan_page_slack_space(b"SHORT")
    assert slack == []

    # 4. ML Fragment Classifier
    classifier = MLFragmentClassifier()
    pos_sample = b"\x04\x00\x23\x17+15559876543Transfer funds immediately to account"
    is_valid, conf = classifier.classify_fragment(pos_sample)
    assert is_valid is True
    assert conf >= 0.5

    # 5. Record Reconstructor
    android = AndroidConnector()
    reconstructor = RecordReconstructor()
    recovered = reconstructor.reconstruct_from_fragments(
        [{"raw_bytes": pos_sample, "confidence": conf, "source": "SLACK"}],
        android.device_info
    )
    assert len(recovered) == 1
    assert recovered[0].is_recovered is True
