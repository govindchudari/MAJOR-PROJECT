import pytest
from triage.datasets.case_generator import CaseGenerator
from triage.federated.flower_client import ForensicFlowerClient
from triage.federated.flower_server import ForensicFlowerServer
from triage.federated.centralized_baseline import CentralizedBaselineTrainer
from triage.federated.evaluation import Evaluator

def test_case_generator():
    generator = CaseGenerator(num_cases=30)
    cases = generator.generate_all_cases()
    assert len(cases) == 30
    assert "features" in cases[0]
    assert len(cases[0]["features"]) == 10

def test_federated_training():
    generator = CaseGenerator(num_cases=60)
    cases = generator.generate_all_cases()

    # Split into 3 clients
    c1 = ForensicFlowerClient("c1", cases[0:20])
    c2 = ForensicFlowerClient("c2", cases[20:40])
    c3 = ForensicFlowerClient("c3", cases[40:60])

    server = ForensicFlowerServer()
    results = server.run_federated_rounds([c1, c2, c3], rounds=2, local_epochs=1)

    assert "global_model" in results
    metrics = Evaluator.evaluate_model(results["global_model"], cases)
    assert metrics["accuracy"] >= 0.0
