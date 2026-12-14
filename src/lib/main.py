from lib.task_scalers.scipy_task_scaler import ScipyTaskScaler
from lib.task_scalers.custom_task_scaler import CustomTaskScaler, Stage2Algorithm
from lib.modules.visualize import illustrate_assembly_line
from lib.modules.item import Item
from lib.modules.simulation import Simulation
from lib.modules.recipe_graph import RecipeGraph
from pathlib import Path
import argparse

import numpy as np

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--simulate",
        action=argparse.BooleanOptionalAction,
        help="Run simulation"
    )

    parser.add_argument(
        "--duration",
        type=float,
        default=10_000,
        help="Simulation duration (Default: 10,000)"
    )

    args = parser.parse_args()

    # Load Recipes from buildcraft machines and ic2 machines
    recipe_graph = RecipeGraph.from_folders([
        Path("resources/nondeterministic_time/buildcraft_machines/"), 
        Path("resources/nondeterministic_time/ic2_machines")
    ])

    assembly_line = recipe_graph.get_assembly_line_subgraph(Item.advanced_machine_block())

    print("Found graph")

    scaled_assembly_line = CustomTaskScaler.scale(assembly_line, 0.11, Stage2Algorithm.COMBINATION)
    pred_throughput = scaled_assembly_line.compute_throughput()
    print(f"Predicted throughput: {pred_throughput:.4f} batches/second")

    print("Scaled graph")

    # illustrate_assembly_line(scaled_assembly_line)

    if args.simulate:
        sim_throughput, sim_states = Simulation(
            scaled_assembly_line,
            buffer_capacity=None
        ).simulate(args.duration)
        print(f"Simulated throughput: {sim_throughput:.4f} batches/second")

        print("Final machine states:")
        for index, ((_, machine, parameters), state) in enumerate(
            zip(scaled_assembly_line.recipe_machine_pairs, sim_states),
            start=1,
        ):
            print(
                f"  {index}. {machine.id} x{parameters.multiplicity}: "
                f"{state.value.upper()}"
            )

        illustrate_assembly_line(
            scaled_assembly_line,
            machine_states=sim_states,
            simulated_throughput=sim_throughput,
        )

def compare_assembly_line_scalers():
    # Load Recipes from buildcraft machines and ic2 machines
    recipe_graph = RecipeGraph.from_folders([
        Path("resources/nondeterministic_time/buildcraft_machines/"), 
        Path("resources/nondeterministic_time/ic2_machines")
    ])
    
    assembly_line = recipe_graph.get_assembly_line_subgraph(Item.advanced_machine_block())

    # Test algorithms
    throughput = 0.11
    scaled_assembly_line_greedy, time_greedy = CustomTaskScaler.time_solution(assembly_line, throughput, Stage2Algorithm.GREEDY)
    print("Greedy: " + str(time_greedy) + " seconds")
    print(f"Greedy Machine Multiplicities: {[m[2].multiplicity for m in scaled_assembly_line_greedy.recipe_machine_pairs]}")

    scaled_assembly_line_combination, time_combination = CustomTaskScaler.time_solution(assembly_line, throughput, Stage2Algorithm.COMBINATION)
    print("Combination: " + str(time_combination) + " seconds")
    print(f"Combination Machine Multiplicities: {[m[2].multiplicity for m in scaled_assembly_line_combination.recipe_machine_pairs]}")
    
    scaled_assembly_line_bnb, time_bnb = CustomTaskScaler.time_solution(assembly_line, throughput, Stage2Algorithm.BNB)
    print("Branch and Bound: " + str(time_bnb) + " seconds")
    print(f"Branch and Bound Machine Multiplicities: {[m[2].multiplicity for m in scaled_assembly_line_bnb.recipe_machine_pairs]}")

    # scaled_assembly_line_bnb_no_stage_1, time_bnb_no_stage_1 = CustomTaskScaler.time_solution(assembly_line, throughput, Stage2Algorithm.BNB_NO_STAGE_1)
    # print("Branch and Bound (no stage 1): " + str(time_bnb_no_stage_1) + " seconds")

    scaled_assembly_line_scipy, time_scipy = ScipyTaskScaler.time_solution(assembly_line, throughput)
    print("Scipy: " + str(time_scipy) + " seconds")
    print(f"Scipy Machine Multiplicities: {[m[2].multiplicity for m in scaled_assembly_line_scipy.recipe_machine_pairs]}")
    