"""Recipe graph: a directed graph where nodes are items and edges
represent recipe transformations between them.

Stores the full multi-item recipe requirements so that complex recipes
(e.g., item A + item B -> item C, along with ingredient quantities) are
explicitly tracked and queryable for line proposers and graph analysis.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from ...graph import Chest, Graph, Item, Machine, Pipe, Recipe, System, Node, Edge


# ---------------------------------------------------------------------------
# All known machine factory methods. Machines without ``primary_recipes``
# (Recycler, Mass Fabricator) are intentionally excluded — they have
# probabilistic / EU-based mechanics rather than deterministic item→item
# recipes.
# ---------------------------------------------------------------------------
_MACHINE_FACTORIES: list[tuple[str, Any]] = [
    ("Macerator",            Machine.macerator),
    ("Electric Furnace",     Machine.electric_furnace),
    ("Induction Furnace",    Machine.induction_furnace),
    ("Compressor",           Machine.compressor),
    ("Extractor",            Machine.extractor),
    ("Ore Washing Plant",    Machine.ore_washing_plant),
    ("Thermal Centrifuge",   Machine.thermal_centrifuge),
    ("Metal Former",         Machine.metal_former),
    ("Canning Machine",      Machine.canning_machine),
    ("Auto Workbench",       Machine.auto_workbench),
]

class NoPathFoundError(ValueError):
    """Raised when no recipe path exists between the target output and the requested inputs or basic components."""
    pass


class RecipeGraph:
    def __init__(self):
        self.graph = Graph()
        # Master list of all full recipe records
        self.recipes: list[Recipe] = []
        # Item lookup indices
        self._recipes_producing: dict[str, list[Recipe]] = defaultdict(list)
        self._recipes_consuming: dict[str, list[Recipe]] = defaultdict(list)

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def _ensure_node(self, item_id: str) -> Node:
        """Add a node for *item_id* if it doesn't already exist and return it."""
        if not self.graph.has_node(item_id):
            label = item_id.replace("_", " ").title()
            node = Node(
                id=item_id,
                label=label,
            )
            self.graph.add_node(node)
            return node
        return self.graph.get_node(item_id)

    def add_recipe(
        self,
        recipe: Recipe,
    ) -> RecipeRecord:
        """Register a recipe with its complete input and output item combinations.
        """

        # Add recipe to list
        self.recipes.append(recipe)
        
        # Add lookup for recipes producing items
        for oit in recipe.outputs:
            self._recipes_producing[oit] = recipe.id
            self.graph.add_node(Node(oit.id, oit.id))

        # Add lookup for recipes consuming items
        for iit in recipe.input:
            self._recipes_consuming[iit] = recipe.id
            self.graph.add_node(Node(iit.id, iit.id))

        # Add edges based on recipe
        for oit in recipe.outputs:
            for iit in recipe.input:
                self.graph.get_node(oit.id)
                self.graph.get_node(iit.id)

                e = Edge(iit.id, oit.id)
                self.graph.add_edge(e)

    def add_machine(self, machine: Machine, machine_name: str | None = None) -> None:
        """Ingest all ``primary_recipes`` from a *machine* instance preserving ingredients & amounts."""
        name = machine_name or machine.label
        for idx, recipe in enumerate(machine.recipes):
            rid = f"{machine.id}_r{idx + 1}"
            recipe.id = rid
            self.add_recipe(recipe)

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def from_all_machines(cls) -> RecipeGraph:
        """Build a RecipeGraph containing every recipe from every IC2 machine."""
        Machine._counters = {}
        rg = cls()
        for name, factory in _MACHINE_FACTORIES:
            machine = factory()
            rg.add_machine(machine, machine_name=name)
        return rg

    # ------------------------------------------------------------------
    # Pathfinder
    # ------------------------------------------------------------------

    def successors(self, item_id: str) -> list[str]:
        """Return IDs of items that can be directly produced from *item_id*."""
        return [tgt for (src, tgt) in self.graph.edge_map if src == item_id]

    def predecessors(self, item_id: str) -> list[str]:
        """Return IDs of items that directly contribute to producing *item_id*."""
        return [src for (src, tgt) in self.graph.edge_map if tgt == item_id]

    def find_subgraph(
        self,
        output_item_id: str,
        input_items: list[str] = None,
    ) -> RecipeGraph:
        """Find a subgraph between the output item and its most basic component, or one of the listed inputs.

        Args:
            output_item: The target item (ID string or Item object).
            input_items: Optional allowed input item(s) (string, Item, or iterable of them).
                         If None, searches for a most basic component (in-degree 0).

        Returns:
            A RecipeGraph containing strictly the nodes and edges along that path.

        Raises:
            NoPathFoundError: If no path exists between the target output and the inputs / basic components.
        """
        if not self.graph.has_node(output_item_id):
            raise NoPathFoundError(
                f"Output item {output_item_id!r} does not exist in the recipe graph."
            )

        # Parse target input items if provided
        target_input_ids: set[str] | None = None
        if input_items is not None:
            target_input_ids = {
                item.id if hasattr(item, "id") else str(item)
                for item in input_items
            }
            if len(target_input_ids) == 0:
                raise NoPathFoundError("The provided input_items set is empty.")

        visited: set[str] = set()
        r_graph = RecipeGraph()

        def get_recipe_generating_item(item_id: str):
            for r in self.recipes:
                if item_id in [o.id for o in r.outputs]:
                    if not any(inp.id in visited for inp in r.input):
                        return r
            return None

        def find_subgraph_recursive(item_id: str):
            r_graph.graph.add_node(Node(item_id, item_id))
            visited.add(item_id)

            if target_input_ids and item_id in target_input_ids: 
                return # if input is output return

            recipe = get_recipe_generating_item(item_id)
            if recipe is None:
                return # If no recipe generating item, no possible compound recipe

            r_graph.recipes.append(recipe)
            for inp in recipe.input:
                if inp.id not in visited:
                    find_subgraph_recursive(inp.id)
                r_graph.graph.add_edge(Edge(inp.id, item_id))

        find_subgraph_recursive(output_item_id)

        # 
        if target_input_ids is not None:
            # Find source items (items that cannot be produced)
            sources = [
                n.id for n in r_graph.graph.nodes
                if not any(tgt == n.id for (src, tgt) in r_graph.graph.edge_map)
            ]

            # If any of the needed sources are not in the target input ids, raise exception
            if not sources or not all(s in target_input_ids for s in sources):
                raise NoPathFoundError(
                    f"No recipe path exists between {output_item_id} and {target_input_ids}"
                )

        return r_graph

    def return_as_system(self, output_item_id: str) -> System:
        """Build a System with one machine for each recipe in this graph."""
        system = System()
        recipes: list[Recipe] = []
        seen_recipe_ids: set[str] = set()
        for recipe in self.recipes:
            if recipe.id not in seen_recipe_ids:
                seen_recipe_ids.add(recipe.id)
                recipes.append(recipe)

        if not recipes:
            if not self.graph.has_node(output_item_id):
                raise ValueError(f"Output item {output_item_id!r} is not in this recipe graph.")
            source_chest = Chest(items=[Item(output_item_id, 64)] * 500, is_source=True)
            sink_chest = Chest(is_source=False)
            system.add_chest(source_chest)
            system.add_chest(sink_chest)
            system.connect(Pipe.cobblestone_transport_pipe(), source_chest.id, sink_chest.id)
            return system

        item_producers: dict[str, list[Machine]] = defaultdict(list)
        recipe_machines: dict[str, Machine] = {}
        source_chests: dict[str, Chest] = {}

        for recipe in recipes:
            machine_id = recipe.machine
            if not machine_id:
                machine_id = recipe.id.rsplit("_r", 1)[0].rsplit("_", 1)[0]
            factory = getattr(Machine, machine_id, None)
            if factory is None:
                raise ValueError(f"Unknown machine type: {machine_id} for recipe {recipe.id}")

            machine = factory()
            for output in recipe.outputs:
                machine.select_wanted_output(output.id)
                item_producers[output.id].append(machine)
            system.add_machine(machine)
            recipe_machines[recipe.id] = machine

        for recipe in recipes:
            target_machine = recipe_machines[recipe.id]
            for input_item in recipe.input:
                source_machines = item_producers.get(input_item.id)
                if source_machines:
                    for source_machine in source_machines:
                        if (source_machine.id, target_machine.id) not in system.edge_map:
                            system.connect(
                                Pipe.cobblestone_transport_pipe(),
                                source_machine.id,
                                target_machine.id,
                            )
                    continue

                source_chest = source_chests.get(input_item.id)
                if source_chest is None:
                    source_chest = Chest(
                        items=[Item(input_item.id, 64)] * 500,
                        is_source=True,
                    )
                    source_chests[input_item.id] = source_chest
                    system.add_chest(source_chest)
                if (source_chest.id, target_machine.id) not in system.edge_map:
                    system.connect(
                        Pipe.cobblestone_transport_pipe(),
                        source_chest.id,
                        target_machine.id,
                    )

        sink_chest = Chest(is_source=False)
        system.add_chest(sink_chest)
        final_machines = item_producers.get(output_item_id)
        if not final_machines:
            raise ValueError(
                f"No recipe in this graph produces output item {output_item_id!r}."
            )
        for machine in final_machines:
            system.connect(
                Pipe.cobblestone_transport_pipe(),
                machine.id,
                sink_chest.id,
            )

        return system

# ------------------------------------------------------------------
# Visualization
# ------------------------------------------------------------------

from .visualization import illustrate

# Attach illustrate() method dynamically without modifying the RecipeGraph class definition
RecipeGraph.illustrate = illustrate

__all__ = [
    "RecipeGraph",
    "NoPathFoundError",
    "illustrate",
]