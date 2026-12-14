from typing import Any, Dict, List

import numpy as np
import torch

from triage.federated.triage_model import ForensicTriageModel


class FaithfulnessMetricsCalculator:
    """Calculates F-Fidelity, Evidence Precision, and Evidence Recall for XAI explanations."""

    def __init__(self, model: ForensicTriageModel):
        self.model = model
        self.model.eval()

    def calculate_metrics(
        self,
        case: Dict[str, Any],
        shap_feature_ranks: List[int]
    ) -> Dict[str, float]:
        X_orig = np.array(case["features"], dtype=np.float32).reshape(1, -1)
        gt_features = set(case["ground_truth_features"])
        top_k = max(len(gt_features), 1)
        highlighted = set(shap_feature_ranks[:top_k])

        # 1. Baseline Prediction
        with torch.no_grad():
            out_orig = self.model(torch.tensor(X_orig))
            prob_orig = torch.softmax(out_orig, dim=1)[0, case["label"]].item()

        # Masking tests whether the explanation-ranked features drive the prediction.
        X_masked = X_orig.copy()
        X_masked[0, list(highlighted)] = 0.0
        X_selected = np.zeros_like(X_orig)
        if highlighted:
            X_selected[0, list(highlighted)] = X_orig[0, list(highlighted)]

        with torch.no_grad():
            out_masked = self.model(torch.tensor(X_masked))
            prob_masked = torch.softmax(out_masked, dim=1)[0, case["label"]].item()
            out_selected = self.model(torch.tensor(X_selected))
            prob_selected = torch.softmax(out_selected, dim=1)[0, case["label"]].item()

        comprehensiveness = max(0.0, prob_orig - prob_masked)
        sufficiency_gap = abs(prob_orig - prob_selected)

        tp = len(highlighted.intersection(gt_features))
        precision = tp / max(len(highlighted), 1)
        recall = tp / max(len(gt_features), 1)

        return {
            "f_fidelity": round(float(comprehensiveness), 4),
            "comprehensiveness": round(float(comprehensiveness), 4),
            "sufficiency_gap": round(float(sufficiency_gap), 4),
            "evidence_precision": round(float(precision), 4),
            "evidence_recall": round(float(recall), 4)
        }
