# UniForensic v2 Architecture Specification

UniForensic v2 is a production-grade digital forensics platform designed for multi-device evidence processing, machine-learning powered deleted record recovery, privacy-preserving federated case triage, cross-device timeline correlation, federated SHAP explanations, and cryptographic faithfulness validation.

---

## 1. System Data Flow Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["1. Evidence Ingestion & Isolation"]
        A[Multi-Device Evidence: Android, Windows, Alexa/IoT] -->|SHA-256 Digest| B[MinIO Read-Only Bucket]
        B --> C[Sandboxed Parser Container - No Network]
    end

    subgraph Acquisition ["2. Unified Parsers & Database Schema"]
        C --> D[Connectors: Android / Windows / IoT]
        D --> E[PostgreSQL Unified Schema]
    end

    subgraph Recovery ["3. SQLite & Slack Recovery ML"]
        E --> F[Carver & Freelist / WAL Parser]
        F --> G[Slack-Space ML Classifier PyTorch]
        G --> H[Reconstructed Data Fragments with Confidence Scores]
    end

    subgraph Correlation ["4. Correlation & Linker Engine"]
        H --> I[Sentence-Transformers Embeddings]
        I --> J[FAISS Vector Index]
        J --> K[Cross-Device Entity & Timeline Linker]
    end

    subgraph Triage ["5. Federated Triage and Membership-Leakage Evaluation"]
        K --> L[Flower Federated Learning Clients]
        L -->|mTLS / Summary Aggregation| M[Federated Aggregator Server]
        M --> N[Federated SHAP Explanations and Confidence-Based Membership Attack]
    end

    subgraph Validation ["6. Faithfulness & Court Report"]
        N --> O[OpenXAI Faithfulness Metrics F-Fidelity]
        O --> P[Append-Only Ed25519 Audit Hash Chain]
        P --> Q[Signed PDF Report WeasyPrint & Jinja2]
    end
```

---

## 2. Append-Only Cryptographic Audit Hash Chain

Every pipeline operation records a block into PostgreSQL containing:

- `timestamp_iso`: UTC ISO-8601 timestamp.
- `input_hash`: SHA-256 digest of input artifacts.
- `output_hash`: SHA-256 digest of generated outputs.
- `params`: JSON dictionary of hyperparameters/configuration parameters.
- `model_version`: Git SHA + model artifact checksum.
- `git_commit`: Active git commit SHA.
- `seed`: Fixed random seed used during step.
- `previous_hash`: SHA-256 digest of preceding chain block.
- `signature`: Ed25519 signature over the canonical `entry_hash`.

In the current prototype, each audit entry's canonical hash is Ed25519-signed and
verified together with the SHA-256 chain. Set `UNIFORENSIC_ED25519_PRIVATE_KEY` to
base64-encoded 32-byte private-key material to use a persistent signing identity.
If unset, a fresh ephemeral key is generated and explicitly marked in entries and
reports; its signature is verifiable but does not establish a persistent identity.
Pipeline audit records, including signatures and public-key fingerprints, are
persisted in the local SQLite database.

The prototype records a seeded reproducibility manifest and runs two empirical
validation checks: permutation-SHAP attribution tests against synthetic planted
evidence, and a confidence-based membership-inference attack using synthetic
training/holdout cases. These measurements are not a real-world privacy guarantee
or proof of explanation correctness. Recovered-fragment uncertainty is estimated
from Random Forest tree disagreement; reliability-adjusted score is calculated as
classifier confidence multiplied by one minus this uncertainty estimate.

---

## 3. Security & Access Control Model

- **Authentication**: OAuth2 / JWT short-lived access tokens with refresh token rotation, Argon2 password hashing, and TOTP MFA.
- **RBAC Roles**:
  - `admin`: System management, audit inspection, role allocation.
  - `lead_examiner`: Full case creation, processing execution, report signing.
  - `examiner`: Case evidence ingestion, parser execution, ML triage viewing.
  - `reviewer`: Read-only access to case timelines and generated reports.
  - `auditor`: Immutable access to audit chain logs and verification tools.
- **Network Scoping**: Worker parser containers run with `--network none` isolated execution environment.