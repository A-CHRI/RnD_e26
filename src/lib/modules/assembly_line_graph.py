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
        
    def compute_throughput(
        self,
        x_overwrite: tuple[int, ...] | None = None,
        num_intervals: int = 1000,
        monte_carlo_sampling: bool = False,
        num_samples: int = 1000,
        case: int = 3,
    ) -> float:
        machine_counts = (
            tuple(x_overwrite)
            if x_overwrite is not None
            else tuple(m_info.multiplicity for _, _, m_info in self.recipe_machine_pairs)
        )
        return self.compute_subset_throughput(
            tuple(range(len(self.recipe_machine_pairs))),
            machine_counts,
            num_intervals=num_intervals,
            monte_carlo_sampling=monte_carlo_sampling,
            num_samples=num_samples,
            case=case
        )

    @lru_cache(maxsize=None)
    def compute_subset_throughput(
        self,
        indices: tuple[int, ...],
        machine_counts: tuple[int, ...],
        num_intervals: int = 1000,
        monte_carlo_sampling: bool = False,
        num_samples: int = 1000,
        case: int = 3,
    ) -> float:
        if not indices:
            return float("inf")

        selected = [
            (self.recipe_machine_pairs[i], float(count))
            for i, count in zip(indices, machine_counts)
        ]

        if monte_carlo_sampling:
            task_time_instances = [
                (params.d_coeff * machine.get_processing_time_instances(num_samples)) / count
                for (_, machine, params), count in selected
            ]
            if case == 1:
                return 1.0 / float(np.max(task_time_instances))
            elif case == 2:
                return 1.0 / float(np.max(np.mean(task_time_instances, axis=1)))
            else:
                return 1.0 / float(np.mean(np.max(task_time_instances, axis=0)))

        if len(selected) == 1:
            (_, machine, params), count = selected[0]
            return float(count / (params.d_coeff * machine.expected_processing_time()))

        # Theoretical approach: 1 / E[max_i Y_i], where Y_i = (d_i / x_i) * t_i
        # E[max_i Y_i] = integral_0^inf (1 - prod_i F_{Y_i}(z)) dz
        lower_a = max(
            (params.d_coeff / count)
            * stats.gamma.ppf(1e-8, a=machine.alpha, scale=1.0 / machine.beta)
            for (_, machine, params), count in selected
        )
        upper_b = max(
            (params.d_coeff / count)
            * stats.gamma.isf(1e-8, a=machine.alpha, scale=1.0 / machine.beta)
            for (_, machine, params), count in selected
        )

        # Integrate using simpson's rule
        z = np.linspace(lower_a, upper_b, num_intervals)
        cdf_prod = np.ones_like(z)
        for (_, machine, params), count in selected:
            cdf_prod *= stats.gamma.cdf(
                z,
                a=machine.alpha,
                scale=params.d_coeff / (count * machine.beta),
            )
        expected_cycle_time = lower_a + float(integrate.simpson(1.0 - cdf_prod, x=z))

        return 1.0 / expected_cycle_time


    def compute_total_cost(self, x_overwrite: tuple[int] | None = None) -> float:
        total_cost = 0
        for i, (_, machine, params) in enumerate(self.recipe_machine_pairs):
            machine_count = x_overwrite[i] if x_overwrite is not None else params.multiplicity
            total_cost += machine.cost * machine_count
        return total_cost