import random
from typing import Any, Dict, List


class GroundTruthCaseGenerator:
    """Generates planted forensic test cases with known ground-truth evidence features for XAI validation."""

    def generate_ground_truth_cases(self, num_cases: int = 100, seed: int = 42) -> List[Dict[str, Any]]:
        rng = random.Random(seed)
        cases = []
        for i in range(num_cases):
            case_type = i % 3
            # Planted ground truth key feature index
            # 0 -> Fraud (feat index 0 & 3)
            # 1 -> Harassment (feat index 2 & 4)
            # 2 -> Cybercrime (feat index 5, 6, 7)
            
            features = [0.0] * 10
            if case_type == 0:
                planted_features = [0, 3]
                features[0] = 0.85  # high transaction count
                features[3] = 0.70  # high tumbler visits
                # Noise distractors
                features[1] = rng.uniform(0.01, 0.05)
                features[8] = rng.uniform(0.01, 0.05)
            elif case_type == 1:
                planted_features = [2, 4]
                features[2] = 0.90  # high burst frequency
                features[4] = 0.80  # high threatening keywords
                # Noise distractors
                features[0] = rng.uniform(0.01, 0.05)
                features[5] = rng.uniform(0.01, 0.05)
            else:
                planted_features = [5, 6, 7]
                features[5] = 0.75  # usb insertions
                features[6] = 0.80  # tor execs
                features[7] = 0.95  # network exfil
                # Noise distractors
                features[3] = rng.uniform(0.01, 0.05)

            cases.append({
                "case_id": f"GT-{i+1:03d}",
                "case_type": case_type,
                "features": features,
                "label": case_type,
                "ground_truth_features": planted_features
            })
        return cases
