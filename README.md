# UniForensic v2 - Production-Grade Digital Forensics Platform

[![CI](https://github.com/uniforensic/uniforensic-v2/actions/workflows/ci.yml/badge.svg)](https://github.com/uniforensic/uniforensic-v2/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

UniForensic v2 is a digital forensics prototype supporting multi-device evidence ingestion (Android, Windows, Alexa/IoT), machine-learning powered deleted SQLite data recovery, federated case triage with empirical privacy-leakage evaluation, cross-device timeline correlation, federated SHAP explanations, and cryptographic faithfulness validation for forensic reports.

---

## Technical Architecture & Flow

```
Upload -> MinIO (Read-Only SHA-256) -> Parsers & Unified Schema -> PostgreSQL
  -> SQLite & Slack Recovery (ML Classifier) -> Embeddings & FAISS Linker -> Timeline
  -> Federated Triage (Flower + mTLS) -> Federated SHAP -> Faithfulness Metrics -> Signed Report
```

- **Data Integrity**: Append-only cryptographic audit hash chain (Ed25519 signatures, git commit, model version, seed).
- **Security & Sandboxing**: Workers execute parsing tasks in isolated network-disabled containers. OAuth2/JWT with short-lived access tokens, refresh token rotation, Argon2 password hashing, and TOTP MFA.

---

## Stack Specifications

- **Backend Framework**: Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2 + Alembic.
- **Database Engine**: PostgreSQL 16 (SQLite for unit testing only).
- **Object Storage**: MinIO (S3-compatible).
- **Async Processing**: Celery + Redis.
- **Machine Learning & Privacy**: PyTorch, scikit-learn, SHAP, Flower (`flwr`), `sentence-transformers`, `faiss-cpu`, MLflow.
- **Forensic Parsers**: `pytsk3`, `libewf`, `python-evtx`, `regipy`, `libscca`, `ALEAPP`.
- **Frontend Dashboard**: React + Vite + Plotly (Streamlit throwaway viewer for internal debug).
- **Court Reports**: Jinja2 + WeasyPrint.
- **Infrastructure**: Docker Compose, GitHub Actions, pre-commit (`ruff`, `mypy`, `gitleaks`), pytest, Hypothesis.

---

## Quickstart Guide

### 1. Repository Setup

```bash
# Install development dependencies
pip install -e .[dev]

# Install pre-commit hooks
pre-commit install
```

### 2. Local Environment & Infrastructure

```bash
# Copy environment template
cp .env.example .env

# Start infrastructure services (PostgreSQL, Redis, MinIO, MLflow)
docker compose up -d
```

### 3. Run Verification & Test Suite

```bash
# Execute unit tests with 80% coverage check requirement
pytest
```

---

## Dataset Management

Refer to [DATASETS.md](file:///h:/MAJOR%20PROJECT/DATASETS.md) for full dataset inventory details and licensing information. To verify local dataset checksums:

```bash
python scripts/download_data.py --verify-all
```

---

## Documentation Links

- [System Architecture Specification](file:///h:/MAJOR%20PROJECT/ARCHITECTURE.md)
- [Dataset Inventory & Rules](file:///h:/MAJOR%20PROJECT/DATASETS.md)
- [Project Changelog](file:///h:/MAJOR%20PROJECT/CHANGELOG.md)

## Implemented validation features in this prototype

The current Python prototype includes the following evidence and model checks:

- **Explanation validation:** local attributions are estimated with deterministic
  32-permutation SHAP, then ranked against synthetic cases with planted evidence.
  The validator reports evidence precision/recall and model-output comprehensiveness
  and sufficiency-gap measurements. This is a synthetic benchmark, not proof that
  explanations are correct for real investigations.
- **Privacy leakage check:** a confidence-based membership-inference attack compares
  training cases with held-out synthetic cases and reports ROC AUC and attack
  advantage. It measures risk; it does not implement differential privacy or prove
  that model updates cannot leak information.
- **Recovery uncertainty:** recovered-fragment confidence comes from the classifier's
  positive-class probability. Uncertainty is the normalized disagreement among its
  Random Forest trees; the displayed reliability-adjusted score is
  `confidence × (1 − uncertainty)`. These scores are not calibrated probabilities.
- **Signed audit and repeatability metadata:** audit entries are SHA-256 chained and
  Ed25519 signed. To use a persistent signing identity, set
  `UNIFORENSIC_ED25519_PRIVATE_KEY` to a base64-encoded 32-byte Ed25519 private key.
  Without it, the program generates an ephemeral key; the resulting signature is
  verifiable for that run but is not a persistent investigator identity. The pipeline
  persists audit records in SQLite and exposes them through the auditor/admin-only
  `GET /api/v1/evidence/audit` endpoint.
- **Reproducibility:** Python, NumPy, and PyTorch random sources are seeded, deterministic
  PyTorch operations are enabled, and the report records the seed and runtime versions.
  Current-time timestamps, UUIDs, hardware, or library differences mean reports are
  not guaranteed to be byte-for-byte identical across runs.

The acquisition connectors, case data, and recovery inputs in this checkout remain
prototype/synthetic examples; they do not perform live device acquisition.
