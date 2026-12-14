import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import List

class ForensicTriageModel(nn.Module):
    """Multi-layer feedforward neural network for cross-case forensic triage classification."""

    def __init__(self, input_dim: int = 10, num_classes: int = 3):
        super(ForensicTriageModel, self).__init__()
        self.fc1 = nn.Linear(input_dim, 256)
        self.drop1 = nn.Dropout(0.3)
        self.fc2 = nn.Linear(256, 128)
        self.drop2 = nn.Dropout(0.3)
        self.fc3 = nn.Linear(128, 64)
        self.fc4 = nn.Linear(64, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = F.relu(self.fc1(x))
        x = self.drop1(x)
        x = F.relu(self.fc2(x))
        x = self.drop2(x)
        x = F.relu(self.fc3(x))
        x = self.fc4(x)
        return x

    def get_weights(self) -> List[torch.Tensor]:
        return [val.cpu().detach().clone() for val in self.state_dict().values()]

    def set_weights(self, weights: List[torch.Tensor]):
        state_dict = self.state_dict()
        for k, w in zip(state_dict.keys(), weights):
            state_dict[k] = w.clone()
        self.load_state_dict(state_dict)
