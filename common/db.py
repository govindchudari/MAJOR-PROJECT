"""Manages SQLite database storage for EvidenceArtifacts and Audit Logs."""

import sqlite3
from typing import Any


class DatabaseManager:
    """Manages SQLite database storage for EvidenceArtifacts and Audit Logs."""

    def __init__(self, db_path: str = "uniforensic.db") -> None:
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS artifacts (
                artifact_id TEXT PRIMARY KEY,
                source_device TEXT,
                artifact_type TEXT,
                timestamp TEXT,
                content TEXT,
                entities TEXT,
                relationships TEXT,
                metadata TEXT,
                integrity_hash TEXT,
                is_recovered INTEGER DEFAULT 0,
                confidence_score REAL DEFAULT 1.0,
                uncertainty_score REAL,
                uncertainty_method TEXT,
                reliability_score REAL
            )
            """)
            artifact_columns = {
                row["name"] for row in cursor.execute("PRAGMA table_info(artifacts)").fetchall()
            }
            if "uncertainty_score" not in artifact_columns:
                cursor.execute("ALTER TABLE artifacts ADD COLUMN uncertainty_score REAL")
            if "uncertainty_method" not in artifact_columns:
                cursor.execute("ALTER TABLE artifacts ADD COLUMN uncertainty_method TEXT")
            if "reliability_score" not in artifact_columns:
                cursor.execute("ALTER TABLE artifacts ADD COLUMN reliability_score REAL")
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                entry_id TEXT PRIMARY KEY,
                timestamp TEXT,
                action TEXT,
                actor TEXT,
                input_hash TEXT,
                output_hash TEXT,
                parameters TEXT,
                previous_hash TEXT,
                entry_hash TEXT,
                signature TEXT,
                signing_public_key TEXT,
                signing_key_fingerprint TEXT,
                signing_key_ephemeral INTEGER
            )
            """)
            audit_columns = {
                row["name"] for row in cursor.execute("PRAGMA table_info(audit_logs)").fetchall()
            }
            audit_additions = {
                "signature": "TEXT",
                "signing_public_key": "TEXT",
                "signing_key_fingerprint": "TEXT",
                "signing_key_ephemeral": "INTEGER",
            }
            for column, data_type in audit_additions.items():
                if column not in audit_columns:
                    cursor.execute(f"ALTER TABLE audit_logs ADD COLUMN {column} {data_type}")
            conn.commit()

    def insert_artifact(self, artifact_dict: dict[str, Any]) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
            INSERT OR REPLACE INTO artifacts 
            (artifact_id, source_device, artifact_type, timestamp, content, entities, relationships, metadata, integrity_hash, is_recovered, confidence_score, uncertainty_score, uncertainty_method, reliability_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    artifact_dict.get("artifact_id"),
                    str(artifact_dict.get("source_device")),
                    str(artifact_dict.get("artifact_type")),
                    str(artifact_dict.get("timestamp")),
                    str(artifact_dict.get("content")),
                    str(artifact_dict.get("entities")),
                    str(artifact_dict.get("relationships")),
                    str(artifact_dict.get("metadata")),
                    artifact_dict.get("integrity_hash"),
                    1 if artifact_dict.get("is_recovered") else 0,
                    artifact_dict.get("confidence_score", 1.0),
                    artifact_dict.get("uncertainty_score"),
                    artifact_dict.get("uncertainty_method"),
                    artifact_dict.get("reliability_score"),
                ),
            )
            conn.commit()

    def insert_audit_entry(self, entry: dict[str, Any]) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO audit_logs
                (entry_id, timestamp, action, actor, input_hash, output_hash, parameters,
                 previous_hash, entry_hash, signature, signing_public_key,
                 signing_key_fingerprint, signing_key_ephemeral)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.get("entry_id"),
                    entry.get("timestamp"),
                    entry.get("action"),
                    entry.get("actor"),
                    entry.get("input_hash"),
                    entry.get("output_hash"),
                    str(entry.get("parameters", {})),
                    entry.get("previous_hash"),
                    entry.get("entry_hash"),
                    entry.get("signature"),
                    entry.get("signing_public_key"),
                    entry.get("signing_key_fingerprint"),
                    1 if entry.get("signing_key_ephemeral") else 0,
                ),
            )
            conn.commit()

    def get_all_artifacts(self) -> list[dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM artifacts ORDER BY timestamp ASC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_all_audit_entries(self) -> list[dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp ASC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
