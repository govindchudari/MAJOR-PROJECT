import math
from typing import List, Tuple

import numpy as np
from sklearn.ensemble import RandomForestClassifier


class MLFragmentClassifier:
    """Byte-level ML classifier for identifying valid SQLite record fragments in slack space."""

    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=50, random_state=42)
        self._is_trained = False
        self._fit_default_model()

    def extract_features(self, raw_bytes: bytes) -> np.ndarray:
        if not raw_bytes:
            return np.zeros(260)

        # 1. Byte frequency distribution (256 bins)
        counts = np.bincount(np.frombuffer(raw_bytes, dtype=np.uint8), minlength=256)
        freqs = counts / len(raw_bytes)

        # 2. Shannon Entropy
        entropy = 0.0
        for p in freqs:
            if p > 0:
                entropy -= p * math.log2(p)

        # 3. Printable ASCII ratio
        printable = sum(1 for b in raw_bytes if 32 <= b <= 126 or b in (9, 10, 13))
        printable_ratio = printable / len(raw_bytes)

        # 4. Null byte ratio
        null_ratio = counts[0] / len(raw_bytes)

        # 5. Length feature
        length_feat = float(len(raw_bytes))

        features = np.hstack([freqs, [entropy, printable_ratio, null_ratio, length_feat]])
        return features

    def _fit_default_model(self):
        """Train a lightweight initial model on synthetic positive vs negative byte samples."""
        X_train = []
        y_train = []

        # Synthetic Positive SQLite record fragments (text, varints, strings)
        pos_samples = [
            b"\x04\x00\x23\x17+15559876543Transfer funds immediately to account",
            b"\x02\x01\x19\x31User session logged out secret key 88210",
            b"\x06\x12https://malicious-domain-tumbler.org/gateway",
            b"SELECT * FROM contacts WHERE phone='+15550001111'",
            b"\x01\x04\x1bDeleted voice command: Alexa delete reminders"
        ]

        # Synthetic Negative samples (random bytes, zero padding, binary garbage)
        rng = np.random.default_rng(42)
        neg_samples = [
            bytes(rng.integers(0, 256, size=64, dtype=np.uint8)),
            b"\x00" * 64,
            b"\xFF\xFE\xFD\xFC" * 16,
            bytes(rng.integers(128, 255, size=64, dtype=np.uint8)),
            b"\x12\x34\x56\x78\x90\xAB\xCD\xEF" * 8
        ]

        for s in pos_samples:
            X_train.append(self.extract_features(s))
            y_train.append(1)  # Positive

        for s in neg_samples:
            X_train.append(self.extract_features(s))
            y_train.append(0)  # Negative

        self.model.fit(np.array(X_train), np.array(y_train))
        self._is_trained = True

    def classify_fragment(self, raw_bytes: bytes) -> Tuple[bool, float]:
        """Returns (is_valid_record, confidence_score)."""
        is_valid, confidence, _ = self.classify_fragment_with_uncertainty(raw_bytes)
        return is_valid, confidence

    def classify_fragment_with_uncertainty(self, raw_bytes: bytes) -> Tuple[bool, float, float]:
        """Return validity, mean positive-class probability, and tree disagreement."""
        if not self._is_trained or len(raw_bytes) < 8:
            return False, 0.0, 1.0

        features = self.extract_features(raw_bytes).reshape(1, -1)
        prob = self.model.predict_proba(features)[0][1]
        tree_probabilities = [
            estimator.predict_proba(features)[0][1]
            for estimator in self.model.estimators_
        ]
        uncertainty = min(1.0, float(np.std(tree_probabilities) * 2.0))
        is_positive = bool(prob >= 0.65)
        return is_positive, float(prob), uncertainty
