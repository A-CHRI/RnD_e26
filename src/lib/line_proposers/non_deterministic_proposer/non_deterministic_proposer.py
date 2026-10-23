import math

from ...graph import Item, System, Chest, Machine, Pipe
from ..optimization_metrics import OptimizationMetrics
from ..line_proposer import LineProposer
from .recipe_graph import RecipeGraph
from resources.config import TICKS_PER_SECOND

class NonDeterministicProposer(LineProposer):
    def __init__(self):
        self.recipe_graph = RecipeGraph.from_all_machines()

    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        output_id = wanted_output_item.id if hasattr(wanted_output_item, "id") else str(wanted_output_item)
        compound_recipe = self.recipe_graph.find_subgraph(output_id)

        system = System()

        if not compound_recipe.recipes:
            source_chest = Chest(items=[Item(output_id, 64)] * 500, is_source=True)
            sink_chest = Chest(is_source=False)
            system.add_chest(source_chest)
            system.add_chest(sink_chest)
            system.connect(Pipe.cobblestone_transport_pipe(), source_chest.id, sink_chest.id)
            return system
        
        recipes = []
        seen_recipe_ids = set()
        for r in compound_recipe.recipes:
            if r.id not in seen_recipe_ids:
                seen_recipe_ids.add(r.id)
                recipes.append(r)

        # find_subgraph records recipes output-first; reverse it for production order.
        recipes.reverse()
        recipe_machines = {}
        item_producers = {}

        # Instantiate one machine for each recipe in the production chain.
        for recipe in recipes:
            base_id = getattr(recipe, "machine", None)
            if not base_id:
                base_id = recipe.id.rsplit("_r", 1)[0].rsplit("_", 1)[0]

            if not hasattr(Machine, base_id):
                raise ValueError(f"Unknown machine type: {base_id} for recipe {recipe.id}")

            machine = getattr(Machine, base_id)()
            if recipe.outputs:
                machine.select_wanted_output(recipe.outputs[0].id)
            system.add_machine(machine)
            recipe_machines[recipe.id] = machine
            for output in recipe.outputs:
                item_producers[output.id] = machine

        # Supply ingredients that are not produced by another recipe in this line.
        for recipe in recipes:
            machine = recipe_machines[recipe.id]
            for input_item in recipe.input:
                if input_item.id in item_producers:
                    continue

                source_chest = Chest(
                    items=[Item(input_item.id, 64)] * 500,
                    is_source=True,
                )
                system.add_chest(source_chest)
                system.connect(
                    Pipe.cobblestone_transport_pipe(),
                    source_chest.id,
                    machine.id,
                )

        # Connect machine steps in series and collect the requested output.
        machines = [recipe_machines[recipe.id] for recipe in recipes]
        for source, target in zip(machines, machines[1:]):
            system.connect(
                Pipe.cobblestone_transport_pipe(),
                source.id,
                target.id,
            )

        sink_chest = Chest(is_source=False)
        system.add_chest(sink_chest)
        final_machine = item_producers.get(output_id)
        if final_machine is not None:
            system.connect(
                Pipe.cobblestone_transport_pipe(),
                final_machine.id,
                sink_chest.id,
            )

        return system



