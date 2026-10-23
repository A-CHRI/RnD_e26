import math

from ..graph import Item, System, Machine, Pipe
from .lib import OptimizationMetrics, LineProposer, RecipeGraph
from resources.config import TICKS_PER_SECOND

class NonDeterministicProposer(LineProposer):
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
        return system
