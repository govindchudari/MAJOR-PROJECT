import hashlib
import json
from typing import Any


def hash_bytes(data: bytes) -> str:
    """Computes SHA-256 hash of raw bytes."""
    return hashlib.sha256(data).hexdigest()

def hash_string(text: str) -> str:
    """Computes SHA-256 hash of a string."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def hash_dictionary(data_dict: dict[str, Any]) -> str:
    """Computes SHA-256 hash of a dictionary (sorted keys)."""
    serialized = json.dumps(data_dict, sort_keys=True, default=str)
    return hash_string(serialized)
