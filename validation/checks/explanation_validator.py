from typing import Any, Dict

import numpy as np

from correlation.explainability.federated_shap import FEATURE_NAMES, LocalSHAPExplainer
from triage.federated.triage_model import ForensicTriageModel
from validation.checks.faithfulness_metrics import FaithfulnessMetricsCalculator
from validation.checks.ground_truth_cases import GroundTruthCaseGenerator


class ExplanationValidator:
    """Validates attribution rankings against planted evidence and perturbation tests."""

    def __init__(self, model: ForensicTriageModel):
        self.model = model
        self.calculator = FaithfulnessMetricsCalculator(model)
        self.explainer = LocalSHAPExplainer(model)

    def validate_benchmark_suite(self, num_cases: int = 100) -> Dict[str, Any]:
        generator = GroundTruthCaseGenerator()
        cases = generator.generate_ground_truth_cases(num_cases=num_cases, seed=42)

        fidelity_list = []
        sufficiency_list = []
        precision_list = []
        recall_list = []

        for c in cases:
            shap_values = self.explainer.compute_case_shap_values(c)
            ranks = np.argsort(np.abs(shap_values))[::-1].tolist()
            m = self.calculator.calculate_metrics(c, ranks)
            fidelity_list.append(m["f_fidelity"])
            sufficiency_list.append(m["sufficiency_gap"])
            precision_list.append(m["evidence_precision"])
            recall_list.append(m["evidence_recall"])

        mean_precision = float(np.mean(precision_list))
        mean_recall = float(np.mean(recall_list))
        mean_fidelity = float(np.mean(fidelity_list))
        return {
            "total_validated_cases": len(cases),
            "attribution_method": "32-permutation SHAP approximation",
            "feature_names": FEATURE_NAMES,
            "mean_f_fidelity": round(mean_fidelity, 4),
            "mean_comprehensiveness": round(mean_fidelity, 4),
            "mean_sufficiency_gap": round(float(np.mean(sufficiency_list)), 4),
            "mean_evidence_precision": round(mean_precision, 4),
            "mean_evidence_recall": round(mean_recall, 4),
            "overall_faithfulness_score": round(
                0.4 * mean_precision + 0.4 * mean_recall + 0.2 * mean_fidelity,
                4
            )
        }
