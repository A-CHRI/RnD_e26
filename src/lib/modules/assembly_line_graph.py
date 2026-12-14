from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from lib.modules.machine import Machine
import numpy as np
import scipy.integrate as integrate
import scipy.stats as stats
from functools import lru_cache

if TYPE_CHECKING:
    from lib.modules.recipe_graph import Recipe

@dataclass
class MachineParameters:
    d_coeff: float
    multiplicity: int = 1
    

class AssemblyLineGraph:
    def __init__(self, adj_matrix: np.ndarray, recipe_machine_pairs: list[tuple[Recipe, Machine, MachineParameters]]):
        self.adj_matrix: np.ndarray = adj_matrix
        
        self.recipe_machine_pairs: list[tuple[Recipe, Machine, MachineParameters]] = recipe_machine_pairs
        
    @lru_cache
    def compute_throughput(self, x_overwrite: tuple[int, ...] | None = None, num_intervals: int = 1000, estimate_saa: bool = False, num_samples: int = 1000) -> float:
        machine_counts = (
            np.asarray(x_overwrite, dtype=float)
            if x_overwrite is not None
            else np.array([m_info.multiplicity for _, _, m_info in self.recipe_machine_pairs], dtype=float)
        )

        if estimate_saa:
            task_time_instances = [
                (params.d_coeff * machine.get_processing_time_instances(num_samples)) / machine_count
                for (_, machine, params), machine_count in zip(self.recipe_machine_pairs, machine_counts)
            ]
            return 1 / float(np.mean(np.max(task_time_instances, axis=0)))

        # Theoretical approach: 1 / E[max_i Y_i], where Y_i = (d_i / x_i) * t_i
        # E[max_i Y_i] = integral_0^inf (1 - prod_i F_{Y_i}(z)) dz

        # This does some smart initial value setting for the integration to be faster and more accurate. 
        lower_a = max( 
            (params.d_coeff / machine_count)
            * stats.gamma.ppf(1e-8, a=machine.alpha, scale=1.0 / machine.beta)
            for (_, machine, params), machine_count in zip(self.recipe_machine_pairs, machine_counts)
        )
        # Determine upper bound < infty with little loss
        upper_b = max(
            (params.d_coeff / machine_count)
            * stats.gamma.isf(1e-8, a=machine.alpha, scale=1.0 / machine.beta)
            for (_, machine, params), machine_count in zip(self.recipe_machine_pairs, machine_counts)
        )

        # Integrate using simpson's rule
        z = np.linspace(lower_a, upper_b, num_intervals)
        cdf_prod = np.ones_like(z)
        for (_, machine, params), machine_count in zip(self.recipe_machine_pairs, machine_counts):
            cdf_prod *= stats.gamma.cdf(
                z,
                a=machine.alpha,
                scale=params.d_coeff / (machine_count * machine.beta),
            )
        expected_cycle_time = lower_a + float(integrate.simpson(1.0 - cdf_prod, x=z))

        return 1.0 / expected_cycle_time

    def compute_total_cost(self, x_overwrite: tuple[int] | None = None) -> float:
        total_cost = 0
        for i, (_, machine, params) in enumerate(self.recipe_machine_pairs):
            machine_count = x_overwrite[i] if x_overwrite is not None else params.multiplicity
            total_cost += machine.cost * machine_count
        return total_cost