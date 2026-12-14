import random
import sys
from typing import Any

import numpy as np
import torch


def configure_reproducibility(seed: int = 42) -> None:
    """Seed random sources used by the prototype's data generation and model training."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True)


def build_reproducibility_manifest(seed: int = 42) -> dict[str, Any]:
    """Describe the settings needed to repeat a run, without claiming bitwise portability."""
    return {
        "pipeline_version": "2.0.0",
        "random_seed": seed,
        "deterministic_torch_algorithms": torch.are_deterministic_algorithms_enabled(),
        "runtime_versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "torch": torch.__version__,
        },
        "limitations": (
            "Records generated with current-time timestamps and random identifiers are not "
            "byte-for-byte reproducible; hardware/library differences may also change results."
        ),
    }
