from __future__ import annotations

from typing import List, Tuple
import numpy as np

from ..graph import Item, System
from .lib import (
    LineProposer,
    OptimizationMetrics,
    RecipeGraph,
    basis_vector,
    expected_throughput_of_system,
    jensen_lower_bound
)
from resources.config import TICKS_PER_SECOND


class NonDeterministicProposer(LineProposer):
    def __init__(self, verbose: bool = True):
        self.recipe_graph = RecipeGraph.from_all_machines()
        self.verbose = verbose

    # Macro logic
    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        output_id = wanted_output_item.id if hasattr(wanted_output_item, "id") else str(wanted_output_item)

        # Determine throughput in ticks
        target_throughput = (
            optimization_metrics.throughput / TICKS_PER_SECOND
            if optimization_metrics and hasattr(optimization_metrics, "throughput") and optimization_metrics.throughput is not None
            else 0.0
        )

        # Find the needed path through recipes
        self.system = self.recipe_graph.find_subgraph(output_id).return_as_system(output_id)


        # initial_machine_counts = np.ones(len(self.system.machines)) # TODO: Swap for Jensen Inequality estimate
        initial_machine_counts = jensen_lower_bound(self.system, target_throughput)
        if self.verbose:
            print("KIG HER:", expected_throughput_of_system(self.system, initial_machine_counts))

        return self._optimize_system(initial_machine_counts, target_throughput)

    def _optimize_system(self, x: np.ndarray, target_throughput: float) -> System:
        if not self.system.machines:
            return self.system

        if self.verbose:
            print("#" * 70)
            print(f"Target throughput: {target_throughput} items/second")
        max_iter = 10
        i = 0
        expected_system_throughput_history = [expected_throughput_of_system(self.system, x)]
        while expected_system_throughput_history[-1] < target_throughput and i < max_iter:
            gain_list = [float(self._throughput_gain_per_cost(x, i)) for i, _ in enumerate(x)] # Get the expected gain for each added machine
            i_star = np.argmax(gain_list) # Get the machine-layer granting the largest gain
            x[i_star] += 1 # Add one machine to that layer

            # Get estimated throughput of system
            curr_throughput = expected_throughput_of_system(self.system, x)
            expected_system_throughput_history.append(curr_throughput)

            if self.verbose:
                print(f"Iteration: {i + 1} | Expected throughput: {curr_throughput} | Gains: {gain_list}")

            i += 1

        if self.verbose:
            print("Done!")
            print("#" * 70)

        return self.system_with_machine_counts(self.system, x), x

    def _throughput_gain_per_cost(self, x: np.ndarray, layer_idx: int, expected_throughput_val: float | None = None) -> float:
        e_x_plus = expected_throughput_of_system(self.system , x + basis_vector(len(x), layer_idx))
        e_x = expected_throughput_of_system(self.system, x) if expected_throughput_val is None else expected_throughput_val
        w_i = 1.0
        return (e_x_plus - e_x) / w_i
