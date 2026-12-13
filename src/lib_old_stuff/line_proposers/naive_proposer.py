import math

from ..graph import Item, System, Machine, Pipe
from .lib import OptimizationMetrics, LineProposer, RecipeGraph
from resources.config import TICKS_PER_SECOND

class NaiveProposer(LineProposer):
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

        optimized_system = System(bottleneck_threshold=system.bottleneck_threshold)
        machine_groups: dict[str, list[Machine]] = {}

        for base_machine in system.machines:
            duration = base_machine.duration_ticks
            capacity_per_sec = TICKS_PER_SECOND / duration if duration else TICKS_PER_SECOND
            machine_count = max(1, math.ceil(target_throughput / capacity_per_sec))
            factory = getattr(Machine, base_machine.raw["id"], None)
            if factory is None:
                raise ValueError(f"Unknown machine type: {base_machine.raw['id']}")

            machines: list[Machine] = []
            for _ in range(machine_count):
                machine = factory()
                for output in base_machine.recipes[0].outputs:
                    machine.select_wanted_output(output.id)
                optimized_system.add_machine(machine)
                machines.append(machine)
            machine_groups[base_machine.id] = machines

        for chest in system.chests:
            optimized_system.add_chest(chest)

        for pipe in system.pipes:
            sources = machine_groups.get(pipe.source, [system.get_node(pipe.source)])
            targets = machine_groups.get(pipe.target, [system.get_node(pipe.target)])
            for source in sources:
                for target in targets:
                    optimized_system.connect(
                        Pipe.cobblestone_transport_pipe(),
                        source.id,
                        target.id,
                    )

        return optimized_system
