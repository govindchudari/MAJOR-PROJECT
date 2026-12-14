import torch
import torch.nn as nn
import torch.optim as optim
from typing import List, Dict, Any, Tuple
from triage.federated.triage_model import ForensicTriageModel

class ForensicFlowerClient:
    """Federated Learning client representing a local investigation case/agency."""

    def __init__(self, client_id: str, case_data: List[Dict[str, Any]], input_dim: int = 10, num_classes: int = 3):
        self.client_id = client_id
        self.case_data = case_data
        self.model = ForensicTriageModel(input_dim=input_dim, num_classes=num_classes)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.criterion = nn.CrossEntropyLoss()

        # Prepare PyTorch Tensors
        X = [c["features"] for c in self.case_data]
        y = [c["label"] for c in self.case_data]
        self.X_tensor = torch.tensor(X, dtype=torch.float32)
        self.y_tensor = torch.tensor(y, dtype=torch.long)

    def train_local(self, epochs: int = 3) -> Tuple[List[torch.Tensor], int, float]:
        """Trains local model for specified epochs and returns (updated_weights, num_samples, local_loss)."""
        self.model.train()
        total_loss = 0.0
        for _ in range(epochs):
            self.optimizer.zero_grad()
            outputs = self.model(self.X_tensor)
            loss = self.criterion(outputs, self.y_tensor)
            loss.backward()
            self.optimizer.step()
            total_loss += loss.item()

        avg_loss = total_loss / max(epochs, 1)
        return self.model.get_weights(), len(self.case_data), avg_loss
