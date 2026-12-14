import base64
import hashlib
import os

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


class Ed25519Signer:
    """Signs audit hashes using a configured key or a clearly marked ephemeral key."""

    def __init__(self, private_key: Ed25519PrivateKey, ephemeral: bool):
        self._private_key = private_key
        self.ephemeral = ephemeral
        self.public_key_bytes = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.public_key_b64 = base64.b64encode(self.public_key_bytes).decode("ascii")
        self.key_fingerprint = hashlib.sha256(self.public_key_bytes).hexdigest()

    @classmethod
    def from_environment(cls) -> "Ed25519Signer":
        encoded_key = os.getenv("UNIFORENSIC_ED25519_PRIVATE_KEY")
        if encoded_key:
            try:
                raw_key = base64.b64decode(encoded_key, validate=True)
                private_key = Ed25519PrivateKey.from_private_bytes(raw_key)
            except (ValueError, TypeError) as exc:
                raise ValueError(
                    "UNIFORENSIC_ED25519_PRIVATE_KEY must be base64-encoded 32-byte Ed25519 key material"
                ) from exc
            return cls(private_key, ephemeral=False)

        return cls(Ed25519PrivateKey.generate(), ephemeral=True)

    def sign(self, message: bytes) -> str:
        return self._private_key.sign(message).hex()

    @staticmethod
    def verify(message: bytes, signature_hex: str, public_key_b64: str) -> bool:
        try:
            public_key_bytes = base64.b64decode(public_key_b64, validate=True)
            public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
            public_key.verify(bytes.fromhex(signature_hex), message)
            return True
        except (InvalidSignature, ValueError, TypeError):
            return False
