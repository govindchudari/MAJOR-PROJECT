from typing import Any

import numpy as np
import torch

from triage.federated.triage_model import ForensicTriageModel

MEMBERSHIP_THRESHOLD = 0.5


class MembershipInferenceEvaluator:
    """Measures whether model confidence distinguishes training cases from held-out cases."""

    def __init__(self, model: ForensicTriageModel):
        self.model = model
        self.model.eval()

    def _confidence_scores(self, cases: list[dict[str, Any]]) -> np.ndarray:
        if not cases:
            return np.asarray([], dtype=np.float64)

        features = torch.tensor([case["features"] for case in cases], dtype=torch.float32)
        labels = torch.tensor([case["label"] for case in cases], dtype=torch.long)
        with torch.no_grad():
            probabilities = torch.softmax(self.model(features), dim=1)
            return probabilities.gather(1, labels.unsqueeze(1)).squeeze(1).cpu().numpy()

    def evaluate(
        self,
        member_cases: list[dict[str, Any]],
        non_member_cases: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Run a confidence-based membership attack; higher AUC means more leakage."""
        if not member_cases or not non_member_cases:
            raise ValueError("Membership evaluation requires members and non-members")

        member_scores = self._confidence_scores(member_cases)
        non_member_scores = self._confidence_scores(non_member_cases)
        comparisons = [
            float(member > non_member) + 0.5 * float(member == non_member)
            for member in member_scores
            for non_member in non_member_scores
        ]
        auc = float(np.mean(comparisons))
        all_scores = np.concatenate((member_scores, non_member_scores))
        thresholds = np.unique(all_scores)
        advantages = [
            float(np.mean(member_scores >= threshold) - np.mean(non_member_scores >= threshold))
            for threshold in thresholds
        ]
        accuracy = float(
            (
                np.sum(member_scores >= MEMBERSHIP_THRESHOLD)
                + np.sum(non_member_scores < MEMBERSHIP_THRESHOLD)
            )
            / (len(member_scores) + len(non_member_scores))
        )
        return {
            "attack": "correct-label confidence threshold",
            "member_count": len(member_scores),
            "non_member_count": len(non_member_scores),
            "roc_auc": round(auc, 4),
            "max_attack_advantage": round(max(advantages, default=0.0), 4),
            "accuracy_at_threshold_0_5": round(accuracy, 4),
            "interpretation": (
                "Higher AUC or attack advantage indicates greater membership leakage; "
                "this is an empirical synthetic-data check, not a privacy guarantee."
            ),
        }
