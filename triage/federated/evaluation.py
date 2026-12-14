import torch
from typing import List, Dict, Any
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from triage.federated.triage_model import ForensicTriageModel

class Evaluator:
    """Evaluates triage models across classification metrics."""

    @staticmethod
    def evaluate_model(model: ForensicTriageModel, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        model.eval()
        X = [c["features"] for c in test_cases]
        y_true = [c["label"] for c in test_cases]

        X_tensor = torch.tensor(X, dtype=torch.float32)

        with torch.no_grad():
            outputs = model(X_tensor)
            _, y_pred = torch.max(outputs, 1)

        y_pred = y_pred.numpy()

        acc = accuracy_score(y_true, y_pred)
        prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted')

        return {
            "accuracy": float(acc),
            "precision": float(prec),
            "recall": float(rec),
            "f1_score": float(f1)
        }
