import torch
from typing import List, Dict, Any
from triage.federated.triage_model import ForensicTriageModel
from triage.federated.flower_client import ForensicFlowerClient

class ForensicFlowerServer:
    """Federated Learning Server implementing FedAvg (Federated Averaging)."""

    def __init__(self, input_dim: int = 10, num_classes: int = 3):
        self.global_model = ForensicTriageModel(input_dim=input_dim, num_classes=num_classes)
        self.history = []

    def aggregate_fedavg(self, client_updates: List[Dict[str, Any]]):
        """Averages client weight updates weighted by client sample counts."""
        total_samples = sum(u["num_samples"] for u in client_updates)
        if total_samples == 0:
            return

        global_weights = self.global_model.get_weights()
        new_weights = [torch.zeros_like(w) for w in global_weights]

        for u in client_updates:
            weight_factor = u["num_samples"] / total_samples
            for i, w in enumerate(u["weights"]):
                new_weights[i] += w * weight_factor

        self.global_model.set_weights(new_weights)

    def run_federated_rounds(self, clients: List[ForensicFlowerClient], rounds: int = 5, local_epochs: int = 3) -> Dict[str, Any]:
        """Runs FL training rounds across participating clients."""
        for r in range(rounds):
            current_global_weights = self.global_model.get_weights()
            client_updates = []

            round_loss = 0.0
            for client in clients:
                client.model.set_weights(current_global_weights)
                w_up, num_s, loss = client.train_local(epochs=local_epochs)
                client_updates.append({"weights": w_up, "num_samples": num_s, "loss": loss})
                round_loss += loss

            self.aggregate_fedavg(client_updates)
            avg_round_loss = round_loss / max(len(clients), 1)
            self.history.append({"round": r + 1, "loss": avg_round_loss})

        return {"global_model": self.global_model, "history": self.history}
