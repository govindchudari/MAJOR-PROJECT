import random
from typing import Dict, Any, List
from datetime import datetime, timezone, timedelta
from common.constants import CaseType, DeviceType, ArtifactType

class FraudDatasetGenerator:
    """Generates synthetic evidence cases for Financial Fraud investigations."""

    @staticmethod
    def generate_case(case_id: str) -> Dict[str, Any]:
        num_transactions = random.randint(15, 60)
        num_flagged_contacts = random.randint(3, 10)
        burst_frequency = random.uniform(5.0, 20.0)  # High burst frequency
        browser_tumbler_visits = random.randint(2, 12)
        threatening_keywords = 0

        # Feature vector (10 normalized numerical features)
        # [num_transactions, num_flagged_contacts, burst_freq, browser_tumbler, threatening_kw,
        #  usb_insertions, tor_execs, network_exfil_mb, night_activity_ratio, unique_entities]
        features = [
            num_transactions / 100.0,
            num_flagged_contacts / 20.0,
            burst_frequency / 30.0,
            browser_tumbler_visits / 20.0,
            threatening_keywords / 10.0,
            random.randint(0, 2) / 5.0,
            random.randint(0, 1) / 2.0,
            random.uniform(0, 5) / 500.0,
            random.uniform(0.3, 0.8),
            (num_flagged_contacts + num_transactions) / 100.0
        ]

        return {
            "case_id": case_id,
            "case_type": CaseType.FRAUD.value,
            "features": features,
            "label": 0,  # Class 0: Fraud
            "metadata": {
                "num_transactions": num_transactions,
                "num_flagged_contacts": num_flagged_contacts
            }
        }
