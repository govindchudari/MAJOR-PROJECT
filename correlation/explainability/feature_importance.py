from typing import Dict, Any, List
from correlation.explainability.federated_shap import FEATURE_NAMES

class FeatureImportanceAnalyzer:
    """Categorizes global and case-specific feature importance drivers."""

    FEATURE_CATEGORIES = {
        "FINANCIAL": ["transaction_count", "tumbler_site_visits"],
        "COMMUNICATION": ["flagged_contacts_count", "activity_burst_frequency", "threatening_keywords_count"],
        "CYBER_EXFIL": ["usb_storage_insertions", "tor_browser_executions", "network_exfiltration_mb"],
        "TEMPORAL": ["late_night_activity_ratio"]
    }

    def analyze_case_type_profile(self, case_type: str, shap_scores: Dict[str, float]) -> Dict[str, Any]:
        category_scores = {}
        for cat, feats in self.FEATURE_CATEGORIES.items():
            score = sum(shap_scores.get(f, 0.0) for f in feats)
            category_scores[cat] = round(score, 4)

        dominant_category = max(category_scores.items(), key=lambda x: x[1])[0]

        return {
            "case_type": case_type,
            "category_breakdown": category_scores,
            "dominant_category": dominant_category
        }
