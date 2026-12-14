import torch
import torch.nn as nn
import torch.optim as optim
from typing import List, Dict, Any
from triage.federated.triage_model import ForensicTriageModel

class CentralizedBaselineTrainer:
    """Trains centralized baseline triage model on pooled non-private dataset for upper bound comparison."""

    def train_baseline(self, cases: List[Dict[str, Any]], epochs: int = 15, lr: float = 0.001) -> ForensicTriageModel:
        X = [c["features"] for c in cases]
        y = [c["label"] for c in cases]

        X_tensor = torch.tensor(X, dtype=torch.float32)
        y_tensor = torch.tensor(y, dtype=torch.long)

        model = ForensicTriageModel(input_dim=len(X[0]), num_classes=3)
        optimizer = optim.Adam(model.parameters(), lr=lr)
        criterion = nn.CrossEntropyLoss()

        model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            outputs = model(X_tensor)
            loss = criterion(outputs, y_tensor)
            loss.backward()
            optimizer.step()

        return model
