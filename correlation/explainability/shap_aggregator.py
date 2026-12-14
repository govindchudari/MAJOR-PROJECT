import numpy as np
from typing import List, Dict, Any
from correlation.explainability.federated_shap import FEATURE_NAMES

class PrivacyPreservingSHAPAggregator:
    """Aggregates client SHAP summaries into global feature importance rankings without raw data exposure."""

    def aggregate_summaries(self, client_summaries: List[Dict[str, Any]]) -> Dict[str, Any]:
        total_samples = sum(s["sample_count"] for s in client_summaries)
        if total_samples == 0:
            return {"global_feature_importance": {}}

        num_features = len(FEATURE_NAMES)
        global_shap = np.zeros(num_features)

        for s in client_summaries:
            weight = s["sample_count"] / total_samples
            global_shap += np.array(s["mean_abs_shap"]) * weight

        ranking = np.argsort(global_shap)[::-1]
        feature_importance_dict = {
            FEATURE_NAMES[idx]: round(float(global_shap[idx]), 4)
            for idx in ranking
        }

        return {
            "total_cases_evaluated": total_samples,
            "global_feature_importance": feature_importance_dict,
            "top_global_drivers": [FEATURE_NAMES[idx] for idx in ranking[:3]]
        }
