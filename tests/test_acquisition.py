import pytest
from acquisition.connectors.android_connector import AndroidConnector
from acquisition.connectors.windows_connector import WindowsConnector
from acquisition.connectors.alexa_iot_connector import AlexaIoTConnector
from acquisition.recovery.file_carver import FileCarver
from acquisition.recovery.sqlite_recovery import SQLiteRecoveryEngine
from acquisition.recovery.ml_classifier import MLFragmentClassifier

def test_connectors():
    android = AndroidConnector()
    win = WindowsConnector()
    alexa = AlexaIoTConnector()

    a_artifacts = android.extract_artifacts()
    w_artifacts = win.extract_artifacts()
    ax_artifacts = alexa.extract_artifacts()

    assert len(a_artifacts) >= 3
    assert len(w_artifacts) >= 3
    assert len(ax_artifacts) >= 2

    for art in a_artifacts + w_artifacts + ax_artifacts:
        assert art.integrity_hash is not None
        assert len(art.integrity_hash) == 64

def test_file_carver():
    carver = FileCarver()
    data = b"RANDOMHEADER" + b"\xFF\xD8\xFFImageBytesHere\xFF\xD9" + b"FOOTER"
    carved = carver.carve_buffer(data)
    assert len(carved) == 1
    assert carved[0]["file_type"] == "JPEG"

def test_ml_classifier():
    classifier = MLFragmentClassifier()
    pos_data = b"\x04\x00+15559876543 Transfer funds immediately"
    is_valid, conf = classifier.classify_fragment(pos_data)
    assert conf >= 0.0
