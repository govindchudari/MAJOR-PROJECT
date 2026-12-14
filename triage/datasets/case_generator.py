import random
from typing import List, Dict, Any
from triage.datasets.fraud_dataset import FraudDatasetGenerator
from triage.datasets.harassment_dataset import HarassmentDatasetGenerator
from triage.datasets.cybercrime_dataset import CybercrimeDatasetGenerator

class CaseGenerator:
    """Orchestrates generation of multi-case synthetic forensic datasets."""

    def __init__(self, num_cases: int = 500, seed: int = 42):
        self.num_cases = num_cases
        random.seed(seed)

    def generate_all_cases(self) -> List[Dict[str, Any]]:
        cases = []
        for i in range(self.num_cases):
            case_id = f"CASE-{i+1001:04d}"
            case_type_idx = i % 3
            if case_type_idx == 0:
                c = FraudDatasetGenerator.generate_case(case_id)
            elif case_type_idx == 1:
                c = HarassmentDatasetGenerator.generate_case(case_id)
            else:
                c = CybercrimeDatasetGenerator.generate_case(case_id)
            cases.append(c)

        random.shuffle(cases)
        return cases
