import random
from typing import Dict, Any
from common.constants import CaseType

class HarassmentDatasetGenerator:
    """Generates synthetic evidence cases for Cyberstalking & Harassment investigations."""

    @staticmethod
    def generate_case(case_id: str) -> Dict[str, Any]:
        num_transactions = random.randint(0, 3)
        num_flagged_contacts = random.randint(1, 3)
        burst_frequency = random.uniform(10.0, 40.0)  # High message burst frequency
        browser_tumbler_visits = 0
        threatening_keywords = random.randint(5, 25)

        features = [
            num_transactions / 100.0,
            num_flagged_contacts / 20.0,
            burst_frequency / 30.0,
            browser_tumbler_visits / 20.0,
            threatening_keywords / 10.0,
            0.0,
            0.0,
            0.0,
            random.uniform(0.6, 0.95),  # High late-night messaging ratio
            random.randint(2, 5) / 100.0
        ]

        return {
            "case_id": case_id,
            "case_type": CaseType.HARASSMENT.value,
            "features": features,
            "label": 1,  # Class 1: Harassment
            "metadata": {
                "threatening_keywords": threatening_keywords,
                "burst_frequency": burst_frequency
            }
        }
