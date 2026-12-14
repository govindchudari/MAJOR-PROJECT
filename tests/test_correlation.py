import pytest
from datetime import datetime, timezone, timedelta
from acquisition.connectors.android_connector import AndroidConnector
from acquisition.connectors.windows_connector import WindowsConnector
from correlation.linking.event_embedder import EventEmbedder
from correlation.linking.cross_device_linker import CrossDeviceLinker
from correlation.linking.timeline_builder import TimelineBuilder

def test_event_embedder():
    android = AndroidConnector()
    artifacts = android.extract_artifacts()

    embedder = EventEmbedder()
    vecs = embedder.embed_artifacts(artifacts)

    assert vecs.shape[0] == len(artifacts)
    assert vecs.shape[1] == 384

def test_cross_device_linker_and_timeline():
    android = AndroidConnector()
    win = WindowsConnector()

    artifacts = android.extract_artifacts() + win.extract_artifacts()
    linker = CrossDeviceLinker(time_window_minutes=120.0, min_confidence=0.30)
    links = linker.find_cross_device_links(artifacts)

    builder = TimelineBuilder()
    timeline = builder.build_timeline(artifacts, links)

    assert timeline["total_events"] == len(artifacts)
    assert "events" in timeline
