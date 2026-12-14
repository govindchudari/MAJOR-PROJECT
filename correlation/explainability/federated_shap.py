from typing import Any, Dict, List

import numpy as np
import torch

from triage.federated.triage_model import ForensicTriageModel

FEATURE_NAMES = [
    "transaction_count",
    "flagged_contacts_count",
    "activity_burst_frequency",
    "tumbler_site_visits",
    "threatening_keywords_count",
    "usb_storage_insertions",
    "tor_browser_executions",
    "network_exfiltration_mb",
    "late_night_activity_ratio",
    "unique_entity_count"
]

class LocalSHAPExplainer:
    """Computes permutation-SHAP attributions and shares only aggregate summaries."""

    def __init__(self, model: ForensicTriageModel, random_seed: int = 42):
        self.model = model
        self.model.eval()
        self.random_seed = random_seed

    def compute_case_shap_values(
        self,
        case: Dict[str, Any],
        num_permutations: int = 32,
    ) -> np.ndarray:
        """Estimate per-feature Shapley values with deterministic feature permutations."""
        features = np.asarray(case["features"], dtype=np.float32)
        if features.ndim != 1 or features.size != len(FEATURE_NAMES):
            raise ValueError(f"Expected {len(FEATURE_NAMES)} case features")

        if num_permutations < 1:
            raise ValueError("num_permutations must be at least 1")

        feature_count = features.size
        case_id_suffix = str(case.get("case_id", "0"))[-3:]
        case_seed = self.random_seed + int(case_id_suffix) if case_id_suffix.isdigit() else self.random_seed
        rng = np.random.default_rng(case_seed)
        permutations = [rng.permutation(feature_count) for _ in range(num_permutations)]
        paths = []
        for permutation in permutations:
            current = np.zeros(feature_count, dtype=np.float32)
            paths.append(current.copy())
            for feature_index in permutation:
                current = current.copy()
                current[feature_index] = features[feature_index]
                paths.append(current)

        target_class = int(case.get("label", 0))
        with torch.no_grad():
            outputs = self.model(torch.tensor(np.asarray(paths), dtype=torch.float32))
            scores = outputs[:, target_class].cpu().numpy().reshape(num_permutations, feature_count + 1)

        attributions = np.zeros(feature_count, dtype=np.float64)
        for permutation_index, permutation in enumerate(permutations):
            marginal_contributions = np.diff(scores[permutation_index])
            for step, feature_index in enumerate(permutation):
                attributions[feature_index] += marginal_contributions[step]

        return (attributions / num_permutations).astype(np.float32)

    def compute_local_shap_summary(
        self,
        cases: List[Dict[str, Any]],
        num_permutations: int = 32,
    ) -> Dict[str, Any]:
        if not cases:
            return {"sample_count": 0, "mean_abs_shap": [], "top_features": []}

        shap_matrix = np.stack([
            self.compute_case_shap_values(case, num_permutations)
            for case in cases
        ])
        mean_abs_shap = np.mean(np.abs(shap_matrix), axis=0).tolist()

        return {
            "sample_count": len(cases),
            "mean_abs_shap": mean_abs_shap,
            "top_features": [FEATURE_NAMES[idx] for idx in np.argsort(mean_abs_shap)[::-1][:3]]
        }
