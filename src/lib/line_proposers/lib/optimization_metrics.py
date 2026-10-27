from __future__ import annotations

from dataclasses import dataclass
import numpy as np

@dataclass
class OptimizationMetrics:
    throughput: float

@dataclass
class OptimizationResult:
    solver_name: str
    success: bool
    machine_counts: dict[str, int]
    x_vector: np.ndarray
    total_cost: float
    expected_throughput_ticks: float
    expected_throughput_sec: float
    execution_time_seconds: float
    message: str = ""

