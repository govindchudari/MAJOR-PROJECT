from typing import Dict, Any
from triage.datasets.case_generator import CaseGenerator
from triage.federated.flower_server import ForensicFlowerServer
from triage.federated.flower_client import ForensicFlowerClient
from validation.checks.explanation_validator import ExplanationValidator

class BenchmarkRunner:
    """Orchestrates end-to-end system benchmark validation."""

    def run_full_benchmark(self) -> Dict[str, Any]:
        # 1. Dataset Generation
        gen = CaseGenerator(num_cases=90)
        cases = gen.generate_all_cases()

        # 2. Federated Learning Simulation
        c1 = ForensicFlowerClient("client_dept_a", cases[0:30])
        c2 = ForensicFlowerClient("client_dept_b", cases[30:60])
        c3 = ForensicFlowerClient("client_dept_c", cases[60:90])

        server = ForensicFlowerServer()
        fl_res = server.run_federated_rounds([c1, c2, c3], rounds=3, local_epochs=2)
        model = fl_res["global_model"]

        # 3. Explanation Faithfulness Benchmark
        validator = ExplanationValidator(model)
        val_res = validator.validate_benchmark_suite(num_cases=100)

        return {
            "dataset_cases": 90,
            "fl_rounds_executed": 3,
            "faithfulness_results": val_res
        }
