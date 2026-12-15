import argparse
import sys
from collections import Counter
from collections.abc import Generator
from contextlib import contextmanager
from itertools import cycle
from pathlib import Path
from threading import Event, Thread

from lib.modules.assembly_line_graph import AssemblyLineGraph
from lib.modules.item import Item
from lib.modules.recipe_graph import RecipeGraph
from lib.modules.simulation import MachineState, Simulation
from lib.modules.visualize import illustrate_assembly_line
from lib.task_scalers.custom_task_scaler import CustomTaskScaler, Stage2Algorithm
from lib.task_scalers.scipy_task_scaler import ScipyTaskScaler
from lib.task_scalers.DE_task_scaler import DETaskScaler
from resources.config import VARIANCE_SCALE_FACTOR


DEFAULT_RECIPE_FOLDERS = (
    Path("resources/nondeterministic_time/buildcraft_machines/"),
    Path("resources/nondeterministic_time/ic2_machines/"),
)


@contextmanager
def _spinner(label: str) -> Generator[None, None, None]:
    if not sys.stderr.isatty():
        yield
        return

    stopped = Event()

    def animate() -> None:
        for frame in cycle("|/-\\"):
            if stopped.wait(0.1):
                break
            print(f"\r{frame} {label}", end="", file=sys.stderr, flush=True)

    thread = Thread(target=animate, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stopped.set()
        thread.join()
        print("\r\033[K", end="", file=sys.stderr, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scale and simulate an assembly line")
    parser.add_argument("--target-throughput", type=float, default=0.11)
    parser.add_argument("--target-item", default="advanced_machine_block")
    parser.add_argument("--buffer-capacity", type=int, default=None)
    parser.add_argument(
        "--variance-scale-factor",
        type=float,
        default=VARIANCE_SCALE_FACTOR,
    )
    parser.add_argument(
        "--stage-2-algorithm",
        choices=[algorithm.value for algorithm in Stage2Algorithm],
        default=Stage2Algorithm.COMBINATION.value,
    )
    parser.add_argument("--simulate", action="store_true")
    parser.add_argument("--duration", type=float, default=10_000)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    with _spinner("Loading recipes"):
        recipe_graph = RecipeGraph.from_folders(
            list(DEFAULT_RECIPE_FOLDERS),
            variance_scale_factor=args.variance_scale_factor,
        )
        assembly_line = recipe_graph.get_assembly_line_subgraph(
            Item(args.target_item)
        )
    with _spinner(f"Scaling with {args.stage_2_algorithm}"):
        scaled_assembly_line = CustomTaskScaler.scale(
            assembly_line,
            args.target_throughput,
            Stage2Algorithm(args.stage_2_algorithm),
        )
    pred_throughput = scaled_assembly_line.compute_throughput()
    print(f"Assembly line: {args.target_item}")
    print(f"Target throughput: {args.target_throughput:.4f} batches/s")
    print(f"Predicted throughput: {pred_throughput:.4f} batches/s")

    if not args.simulate:
        return

    with _spinner(f"Simulating for {args.duration:g}s"):
        sim_throughput, sim_states = Simulation(
            scaled_assembly_line,
            buffer_capacity=args.buffer_capacity, # None = infinite buffer
            seed=args.seed,
        ).simulate(args.duration)
    print(f"Simulated throughput: {sim_throughput:.4f} batches/s")

    state_counts = Counter(sim_states)
    state_summary = ", ".join(
        f"{state_counts[state]} {state.value}"
        for state in MachineState
        if state_counts[state]
    )
    print(f"Final stage states: {state_summary}")

    illustrate_assembly_line(
        scaled_assembly_line,
        machine_states=sim_states,
        simulated_throughput=sim_throughput,
    )


def compare_assembly_line_scalers() -> None:
    parser = argparse.ArgumentParser(description="Compare assembly-line scaling algorithms")
    parser.add_argument("--target-throughput", type=float, default=0.11)
    parser.add_argument("--target-item", default="advanced_machine_block")
    parser.add_argument(
        "--variance-scale-factor",
        type=float,
        default=VARIANCE_SCALE_FACTOR,
    )
    args = parser.parse_args()

    with _spinner("Loading recipes"):
        recipe_graph = RecipeGraph.from_folders(
            list(DEFAULT_RECIPE_FOLDERS),
            variance_scale_factor=args.variance_scale_factor,
        )
        assembly_line = recipe_graph.get_assembly_line_subgraph(
            Item(args.target_item)
        )
    target_throughput = args.target_throughput

    results: list[tuple[str, AssemblyLineGraph, float]] = []
    for label, algorithm in (
        ("Greedy", Stage2Algorithm.GREEDY),
        ("Combination", Stage2Algorithm.COMBINATION),
        ("Branch and bound", Stage2Algorithm.BNB),
    ):
        with _spinner(f"Scaling with {label}"):
            scaled, elapsed = CustomTaskScaler.time_solution(
                assembly_line, target_throughput, algorithm
            )
        results.append((label, scaled, elapsed))

    with _spinner("Scaling with SciPy"):
        scaled, elapsed = ScipyTaskScaler.time_solution(
            assembly_line, target_throughput
        )
    results.append(("SciPy", scaled, elapsed))

    with _spinner("Scaling with Differential Evolution"):
        scaled, elapsed = DETaskScaler.time_solution(
            assembly_line, target_throughput
        )
    results.append(("DE", scaled, elapsed))

    print(f"{'Algorithm':<18} {'Time (s)':>10} {'Cost':>12} {'Throughput':>14}")
    for label, scaled, elapsed in results:
        print(
            f"{label:<18} {elapsed:>10.3f} "
            f"{scaled.compute_total_cost():>12.2f} "
            f"{scaled.compute_throughput():>14.4f}"
        )


if __name__ == "__main__":
    main()
