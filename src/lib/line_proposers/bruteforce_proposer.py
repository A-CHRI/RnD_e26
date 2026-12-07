import math

from ..graph import Item, System, Machine, Pipe
from .lib import OptimizationMetrics, LineProposer, RecipeGraph, expected_throughput_of_system
from resources.config import TICKS_PER_SECOND
from functools import lru_cache
import numpy as np

class BruteforceProposer(LineProposer):
    def __init__(self):
        self.recipe_graph = RecipeGraph.from_all_machines()

    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        output_id = wanted_output_item.id if hasattr(wanted_output_item, "id") else str(wanted_output_item)

        # Find the needed path through recipes
        compound_recipe = self.recipe_graph.find_subgraph(output_id)

        # Determine how many of each machine is needed to fulfill the optimization metrics
        # THROUGHPUT:
        target_throughput = (
            optimization_metrics.throughput
            if optimization_metrics and hasattr(optimization_metrics, "throughput") and optimization_metrics.throughput is not None
            else 0.0
        )

        simple_system = compound_recipe.return_as_system(output_id)

        return self._optimize_system(simple_system, target_throughput)

    @staticmethod
    def _optimize_system(system: System, target_throughput: float) -> System:
        if target_throughput <= 0 or not system.machines:
            return system

        option_queue = [(1,) * len(system.machines)] 

        @lru_cache(maxsize=None)
        def _get_throughput(machine_count: tuple[int]) -> float:
            # Calculate the expected throughput of the system with the current machine counts
            expected_throughput = expected_throughput_of_system(system, np.array(machine_count)) * 20
            print(f"{machine_count}: {expected_throughput}", end="\r")
            return expected_throughput
                
        while True:
            # Pop the option with the highest expected throughput
            current_machine_count = option_queue.pop(0)
            current_throughput = _get_throughput(current_machine_count)

            # If the current throughput meets or exceeds the target, return the system with the current machine counts
            if current_throughput >= target_throughput:
                return LineProposer.system_with_machine_counts(system, np.array(current_machine_count)), np.array(current_machine_count)

            # Add children to option queue
            for i, _ in enumerate(system.machines):
                machine_count_temp = list(current_machine_count)
                machine_count_temp[i] += 1  # Increment the count of the current machine
                option_queue.append(tuple(machine_count_temp))