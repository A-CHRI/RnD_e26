from resources.config import TICKS_PER_SECOND, VARIANCE_SCALE_FACTOR
from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
import json
from pathlib import Path

from lib.modules.item import Item
from lib.modules.machine import Machine
from lib.modules.stack import Stack

import numpy as np


class Recipe:
    def __init__(self, inputs: list[Stack], outputs: list[Stack]):
        self.inputs: list[Stack] = inputs
        self.outputs: list[Stack] = outputs

class RecipeGraph:
    def __init__(self, recipe_machine_pairs: list[tuple[Recipe, Machine]]):
        self.recipe_machine_pairs: list[tuple[Recipe, Machine]] = recipe_machine_pairs

        # Construct weighted adjacency matrix
        num_recipes = len(recipe_machine_pairs)
        self.adj_matrix = np.zeros((num_recipes, num_recipes))
        
        # For every recipe, add a weight equal to the amount of output items needed by the next recipe in adj_matrix[i, j]
        for i, (recipe, machine) in enumerate(self.recipe_machine_pairs):
            for j, (next_recipe, next_machine) in enumerate(self.recipe_machine_pairs):
                for output in recipe.outputs:
                    # Check if output item, in next input
                    for i_stack in next_recipe.inputs:
                        if output.item == i_stack.item:
                            self.adj_matrix[i, j] += i_stack.amount / output.amount


    @classmethod
    def from_folders(cls, paths: list[Path], variance_scale_factor: float = VARIANCE_SCALE_FACTOR):
        recipe_machine_pairs = _load_recipes_from_folders(paths, variance_scale_factor=variance_scale_factor)
        return cls(recipe_machine_pairs)

    def get_assembly_line_subgraph(self, item: Item) -> AssemblyLineGraph:
        _, indexes = _get_producers_of_item(item, self.recipe_machine_pairs)
        longest_graph: AssemblyLineGraph | None = None

        # For all possible end tasks
        for i in indexes:
            resulting_subgraph = _build_longest_tree(i, self.adj_matrix, self.recipe_machine_pairs)
            if resulting_subgraph is None:
                continue

            subgraph_nodes, subgraph_edges = resulting_subgraph
            if longest_graph is None or len(subgraph_nodes) > len(longest_graph.recipe_machine_pairs):
                adj_matrix = np.zeros((len(subgraph_nodes), len(subgraph_nodes)))
                for u, v, w in subgraph_edges:
                    adj_matrix[u, v] = w
                longest_graph = AssemblyLineGraph(adj_matrix, subgraph_nodes)

        if longest_graph is None:
            raise ValueError(f"No non-looping recipe tree produces item {item.id!r}")
        return longest_graph

# ===================================================================================
# Private methods
# ===================================================================================

def _load_recipes_from_folders(
    paths: list[Path],
    *,
    variance_scale_factor: float,
) -> list[tuple[Recipe, Machine]]:
    recipe_machine_pairs: list[tuple[Recipe, Machine]] = []
    src_root = Path(__file__).resolve().parents[2]

    for path in paths:
        folder = src_root / path
        if not folder.is_dir():
            raise FileNotFoundError(f"Recipe folder not found: {path}")

        for json_file in sorted(folder.glob("*.json")):
            # Read file
            with open(json_file) as f:
                data = json.load(f)
            
            # Instantiate machine
            machine = Machine(
                data["id"], 
                data["cost"],
                data["base_specs"]["mean_duration_ticks"] / TICKS_PER_SECOND,
                variance_scale_factor * data["base_specs"]["variance_duration"] / (TICKS_PER_SECOND**2),
                ) 

            # Instantiate recipes
            for recipe_data in data.get("primary_recipes", []):
                recipe = Recipe(
                    inputs=[
                        Stack(Item(entry["item"]), entry["amount"])
                        for entry in recipe_data["input"]
                    ],
                    outputs=[
                        Stack(Item(entry["item"]), entry["amount"])
                        for entry in recipe_data["output"]
                    ],
                )
                # Append recipe machine pair
                recipe_machine_pairs.append((recipe, machine))
    
    return recipe_machine_pairs

def _get_producers_of_item(item: Item, recipe_machine_list: list[tuple[Recipe, Machine]]) -> tuple[list[tuple[Recipe, Machine]], list[int]]:
    producers = []
    indexes = []
    for i, (recipe, machine) in enumerate(recipe_machine_list):
        for output in recipe.outputs:
            if output.item == item:
                producers.append((recipe, machine))
                indexes.append(i)
    return producers, indexes


def _build_longest_tree(i: int, adj_matrix: np.ndarray, recipe_machine_pairs: list[tuple[Recipe, Machine]], d_coeff: float = 1.0, visited: set[str] = set()) -> tuple[list[tuple[Recipe, Machine, MachineParameters]], list[tuple[int, int, float]]] | None:
    recipe, machine = recipe_machine_pairs[i]
    visited = visited | {out.item.id for out in recipe.outputs} # Union of 2 sets
    # Check for cycles
    if any(inp.item.id in visited for inp in recipe.inputs): 
        return None

    nodes: list[tuple[Recipe, Machine, MachineParameters]] = [(recipe, machine, MachineParameters(d_coeff=d_coeff))]
    edges: list[tuple[int, int, float]] = []
    i_col = adj_matrix[:, i]

    for inp in recipe.inputs:
        _, producer_indexes = _get_producers_of_item(inp.item, recipe_machine_pairs)
        best_sub_graph: tuple[list, list, float] | None = None
        for u in producer_indexes:
            weight = float(i_col[u])
            # Recursive call to keep building assembly line
            sub_graph = _build_longest_tree(u, adj_matrix, recipe_machine_pairs, d_coeff * weight, visited)
            if sub_graph is None:
                continue 
            sub_graph_nodes, sub_graph_edges = sub_graph
            if best_sub_graph is None or len(sub_graph_nodes) > len(best_sub_graph[0]):
                best_sub_graph = (sub_graph_nodes, sub_graph_edges, weight)

        if best_sub_graph is not None:
            sub_nodes, sub_edges, weight = best_sub_graph
            offset = len(nodes)
            nodes.extend(sub_nodes)
            edges.extend((u + offset, v + offset, w) for u, v, w in sub_edges)
            edges.append((offset, 0, weight))

    return nodes, edges