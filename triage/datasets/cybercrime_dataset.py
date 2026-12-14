import random
from typing import Dict, Any
from common.constants import CaseType

class CybercrimeDatasetGenerator:
    """Generates synthetic evidence cases for Cybercrime & Exfiltration investigations."""

    @staticmethod
    def generate_case(case_id: str) -> Dict[str, Any]:
        num_transactions = random.randint(0, 5)
        num_flagged_contacts = random.randint(0, 2)
        burst_frequency = random.uniform(1.0, 5.0)
        browser_tumbler_visits = random.randint(0, 2)
        threatening_keywords = 0
        usb_insertions = random.randint(2, 8)
        tor_execs = random.randint(1, 5)
        network_exfil_mb = random.uniform(100.0, 2500.0)

        features = [
            num_transactions / 100.0,
            num_flagged_contacts / 20.0,
            burst_frequency / 30.0,
            browser_tumbler_visits / 20.0,
            threatening_keywords / 10.0,
            usb_insertions / 5.0,
            tor_execs / 2.0,
            network_exfil_mb / 500.0,
            random.uniform(0.1, 0.5),
            random.randint(5, 20) / 100.0
        ]

        return {
            "case_id": case_id,
            "case_type": CaseType.CYBERCRIME.value,
            "features": features,
            "label": 2,  # Class 2: Cybercrime
            "metadata": {
                "usb_insertions": usb_insertions,
                "network_exfil_mb": network_exfil_mb
            }
        }
