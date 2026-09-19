import math
from line_proposers.line_proposer import LineProposer

from ..naive_proposer.recipe_graph import RecipeGraph
from rnd_e26.graph_modeling import Item, System, Chest, Machine, Pipe
from rnd_e26.minecraft_data import TICKS_PER_SECOND
from ..optimization_metrics import OptimizationMetrics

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

        # Create system
        system = System()

        if not compound_recipe.recipes:
            source_chest = Chest(items=[Item(output_id, 64)] * 500, is_source=True)
            sink_chest = Chest(is_source=False)
            system.add_chest(source_chest)
            system.add_chest(sink_chest)
            system.connect(Pipe.cobblestone_transport_pipe(), source_chest.id, sink_chest.id)
            return system

        # Map each produced item id to the list of machines that produce it
        item_producer: dict[str, list[Machine]] = {}
        # Map recipe id to its created machines
        recipe_machines: dict[str, list[Machine]] = {}
        # Map raw item id to source chest
        source_chests: dict[str, Chest] = {}

        # 1. Instantiate machines for each recipe in compound_recipe respecting throughput
        recipes = []
        seen_recipe_ids = set()
        for r in compound_recipe.recipes:
            if r.id not in seen_recipe_ids:
                seen_recipe_ids.add(r.id)
                recipes.append(r)

        for r in recipes:
            base_id = getattr(r, "machine", None)
            if not base_id:
                base_id = r.id.rsplit("_r", 1)[0].rsplit("_", 1)[0]

            if not hasattr(Machine, base_id):
                raise ValueError(f"Unknown machine type: {base_id} for recipe {r.id}")

            factory = getattr(Machine, base_id)
            dummy = factory()
            duration = dummy.duration_ticks
            rate_per_tick = 1.0 if duration == 0 else 1.0 / duration
            capacity_per_sec = TICKS_PER_SECOND * rate_per_tick

            if target_throughput > 0:
                needed = max(1, math.ceil(target_throughput / capacity_per_sec))
            else:
                needed = 1

            machines: list[Machine] = []
            for _ in range(needed):
                machine: Machine = factory()
                for out in r.outputs:
                    machine.select_wanted_output(out.id)
                system.add_machine(machine)
                machines.append(machine)

            recipe_machines[r.id] = machines
            for out in r.outputs:
                item_producer[out.id] = machines

        # 2. Wire inputs to each machine (from upstream machines or source chests)
        for r in recipes:
            target_machines = recipe_machines[r.id]

            for inp in r.input:
                if inp.id in item_producer:
                    src_machines = item_producer[inp.id]
                    for sm in src_machines:
                        for tm in target_machines:
                            if (sm.id, tm.id) not in system.edge_map:
                                system.connect(
                                    Pipe.cobblestone_transport_pipe(),
                                    sm.id,
                                    tm.id,
                                )
                else:
                    if inp.id not in source_chests:
                        src_chest = Chest(
                            items=[Item(inp.id, 64)] * 500,
                            is_source=True,
                        )
                        source_chests[inp.id] = src_chest
                        system.add_chest(src_chest)
                    else:
                        src_chest = source_chests[inp.id]

                    for tm in target_machines:
                        if (src_chest.id, tm.id) not in system.edge_map:
                            system.connect(
                                Pipe.cobblestone_transport_pipe(),
                                src_chest.id,
                                tm.id,
                            )

        # 3. Create sink chest and wire the target output
        sink_chest = Chest(is_source=False)
        system.add_chest(sink_chest)

        if output_id in item_producer:
            final_machines = item_producer[output_id]
            for fm in final_machines:
                system.connect(
                    Pipe.cobblestone_transport_pipe(),
                    fm.id,
                    sink_chest.id,
                )
        elif recipes:
            first_machines = recipe_machines[recipes[0].id]
            for fm in first_machines:
                system.connect(
                    Pipe.cobblestone_transport_pipe(),
                    fm.id,
                    sink_chest.id,
                )

        return system
