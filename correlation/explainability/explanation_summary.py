from typing import Dict, Any, List

class ExplanationSummaryGenerator:
    """Generates plain-English explanations for forensic triage decisions."""

    def generate_plain_english_explanation(
        self,
        case_id: str,
        predicted_class: str,
        confidence_pct: float,
        top_shap_features: List[Dict[str, Any]]
    ) -> str:
        lines = [
            f"Case {case_id} was classified as **{predicted_class}** with **{confidence_pct:.1f}% confidence**.",
            "The top forensic evidence drivers influencing this AI decision are:"
        ]

        for idx, feat in enumerate(top_shap_features[:3], 1):
            name = feat.get("feature_name", "Unknown").replace("_", " ").title()
            val = feat.get("value", 0.0)
            score = feat.get("shap_score", 0.0)
            lines.append(f"  {idx}. **{name}** (value: {val:.2f}, impact score: +{score:.3f})")

        lines.append("\n*Privacy Note: Explanation computed using privacy-preserving federated SHAP aggregation.*")
        return "\n".join(lines)
