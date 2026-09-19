"""Recipe graph: a directed graph where nodes are items and edges
represent recipe transformations between them.

Stores the full multi-item recipe requirements so that complex recipes
(e.g., item A + item B -> item C, along with ingredient quantities) are
explicitly tracked and queryable for line proposers and graph analysis.
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rnd_e26.graph_modeling.base_graph import Graph, Node, Edge
from rnd_e26.graph_modeling.machine import Machine, Recipe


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
    def __init__(self) -> None:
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
    ) -> RecipePathGraph:
        """Find a subgraph between the output item and its most basic component, or one of the listed inputs.

        Args:
            output_item: The target item (ID string or Item object).
            input_items: Optional allowed input item(s) (string, Item, or iterable of them).
                         If None, searches for a most basic component (in-degree 0).

        Returns:
            A RecipePathGraph containing strictly the nodes and edges along that path.

        Raises:
            NoPathFoundError: If no path exists between the target output and the inputs / basic components.
        """
        output_item_id 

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

        def get_recipe_generating_item(item_id: str):
            for r in self.recipes:
                if item_id in [o.id for o in r.outputs]:
                    return r


        # Helper to get predecessors of a node in self.graph
        def get_predecessors(node_id: str) -> list[str]:
            selected_recipe = get_recipe_generating_item(node_id) # TODO: Maybe in the future consider all possible paths

            if selected_recipe is None:
                return [] # The item is not created from any recipes

            return [iit.id for iit in selected_recipe.input]

        # Helper to check if a node is a valid start point
        def has_no_preds_or_is_input(node_id: str) -> bool:
            if target_input_ids is not None:
                return node_id in target_input_ids
            # Basic component: no incoming recipe edges
            return len(get_predecessors(node_id)) == 0

        def find_subgraph_req(output_item_id, r_graph: RecipeGraph | None = None):
            if r_graph == None:
                r_graph = RecipeGraph()

            r_graph.graph.add_node(Node(output_item_id, output_item_id))

            if has_no_preds_or_is_input(output_item_id):
                return # Return if this is somewhere the assembly line must- or can start

            r_graph.recipes.append(get_recipe_generating_item(output_item_id))
            for predecessor in get_predecessors(output_item_id):
                # Add subgraph
                find_subgraph_req(predecessor, r_graph)
                
                # Add node and edge connecting output_item to the subgraph
                r_graph.graph.add_edge(Edge(predecessor, output_item_id))
            
            return r_graph

        return find_subgraph_req(output_item_id)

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