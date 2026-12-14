from lib.task_scalers.scipy_task_scaler import ScipyTaskScaler
from lib.task_scalers.custom_task_scaler import CustomTaskScaler, Stage2Algorithm
from lib.modules.visualize import illustrate_assembly_line
from lib.modules.item import Item
from lib.modules.recipe_graph import RecipeGraph
from pathlib import Path

import numpy as np

def main():
    # Load Recipes from buildcraft machines and ic2 machines
    recipe_graph = RecipeGraph.from_folders([
        Path("resources/nondeterministic_time/buildcraft_machines/"), 
        Path("resources/nondeterministic_time/ic2_machines")
    ])

    assembly_line = recipe_graph.get_assembly_line_subgraph(Item.advanced_machine_block())

    print("Found graph")

    scaled_assembly_line = CustomTaskScaler.scale(assembly_line, 0.11, Stage2Algorithm.BNB)

    print("Scaled graph")

    illustrate_assembly_line(scaled_assembly_line)

def compare_assembly_line_scalers():
    pass    

    