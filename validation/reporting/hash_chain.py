import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from common.hashing import hash_dictionary, hash_string
from validation.reporting.signatures import Ed25519Signer


class AuditEntry(Dict[str, Any]):
    """Represents a single tamper-proof step log entry in the hash chain."""
    pass

class HashChainAuditTrail:
    """Cryptographic SHA-256 hash-chain audit system for evidence integrity and court admissibility."""

    def __init__(self, signer: Optional[Ed25519Signer] = None):
        self.chain: List[Dict[str, Any]] = []
        self.signer = signer or Ed25519Signer.from_environment()

    def add_entry(
        self,
        action: str,
        actor: str,
        input_data: Any,
        output_data: Any,
        parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        prev_hash = self.chain[-1]["entry_hash"] if self.chain else "GENESIS_HASH_00000000000000000000000000000000"

        entry_id = str(uuid.uuid4())
        ts = datetime.now(timezone.utc).isoformat()

        input_hash = hash_string(str(input_data))
        output_hash = hash_string(str(output_data))

        payload = {
            "entry_id": entry_id,
            "timestamp": ts,
            "action": action,
            "actor": actor,
            "input_hash": input_hash,
            "output_hash": output_hash,
            "parameters": parameters or {},
            "previous_hash": prev_hash,
            "signing_public_key": self.signer.public_key_b64,
            "signing_key_fingerprint": self.signer.key_fingerprint,
            "signing_key_ephemeral": self.signer.ephemeral,
        }

        entry_hash = hash_dictionary(payload)
        payload["entry_hash"] = entry_hash
        payload["signature"] = self.signer.sign(entry_hash.encode("ascii"))

        self.chain.append(payload)
        return payload

    def verify_chain_integrity(self, expected_key_fingerprint: Optional[str] = None) -> bool:
        """Validate hash links and signatures, pinning to this or an explicitly supplied key."""
        if not self.chain:
            return True
        pinned_fingerprint = expected_key_fingerprint or self.signer.key_fingerprint

        for i in range(len(self.chain)):
            curr = self.chain[i]

            # 1. Verify previous hash link
            if i == 0:
                expected_prev = "GENESIS_HASH_00000000000000000000000000000000"
            else:
                expected_prev = self.chain[i - 1]["entry_hash"]

            if curr["previous_hash"] != expected_prev:
                return False

            # 2. Recompute current hash
            calc_payload = {
                "entry_id": curr["entry_id"],
                "timestamp": curr["timestamp"],
                "action": curr["action"],
                "actor": curr["actor"],
                "input_hash": curr["input_hash"],
                "output_hash": curr["output_hash"],
                "parameters": curr["parameters"],
                "previous_hash": curr["previous_hash"],
                "signing_public_key": curr["signing_public_key"],
                "signing_key_fingerprint": curr["signing_key_fingerprint"],
                "signing_key_ephemeral": curr["signing_key_ephemeral"],
            }
            if hash_dictionary(calc_payload) != curr["entry_hash"]:
                return False
            if curr["signing_key_fingerprint"] != pinned_fingerprint:
                return False
            if not Ed25519Signer.verify(
                curr["entry_hash"].encode("ascii"),
                curr["signature"],
                curr["signing_public_key"],
            ):
                return False

        return True
