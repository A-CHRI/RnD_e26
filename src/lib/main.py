import argparse
import multiprocessing
import random
import sys
from collections import Counter
from collections.abc import Callable, Generator
from contextlib import contextmanager
from itertools import cycle
from pathlib import Path
from threading import Event, Thread
from typing import Any

import numpy as np

from lib.modules.assembly_line_graph import AssemblyLineGraph
from lib.modules.item import Item
from lib.modules.recipe_graph import RecipeGraph
from lib.modules.results_io import BenchmarkResult, save_comparison_results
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
TARGET_ITEMS = (
    "coal_dust",
    "stone_dust",
    "gold_dust",
    "copper_cable",
    "bronze_item_casing",
    "advanced_alloy",
    "advanced_machine_block",
)
FINAL_THROUGHPUT_INTERVALS = 100_001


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


def _timeout_worker(conn: Any, fn: Callable[..., Any], args: tuple[Any, ...]) -> None:
    try:
        # Fork inherits the parent's RNG state; re-seed so each worker draws fresh samples.
        random.seed()
        np.random.seed()
        conn.send(("ok", fn(*args)))
    except BaseException as exc:
        conn.send(("err", exc))
    finally:
        conn.close()


def _run_with_timeout(
    spinner_label: str, timeout: float, fn: Callable[..., Any], *args: Any
) -> Any | None:
    """Run ``fn(*args)`` in a forked worker process and terminate it if ``timeout`` elapses."""
    ctx = multiprocessing.get_context("fork")
    parent_conn, child_conn = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_timeout_worker, args=(child_conn, fn, args))
    # Fork before starting the spinner thread so the parent is single-threaded at fork time.
    proc.start()
    child_conn.close()
    try:
        with _spinner(spinner_label):
            if parent_conn.poll(timeout):
                try:
                    status, payload = parent_conn.recv()
                except EOFError as exc:
                    raise RuntimeError("Scaler worker exited unexpectedly") from exc
                proc.join()
                if status == "ok":
                    return payload
                raise payload

        proc.terminate()
        proc.join(timeout=2.0)
        if proc.is_alive():
            proc.kill()
            proc.join()
        return None
    finally:
        if proc.is_alive():
            proc.terminate()
            proc.join(timeout=2.0)
            if proc.is_alive():
                proc.kill()
                proc.join()
        parent_conn.close()


def _benchmark_scaler(
    label: str,
    spinner_base: str,
    tries: int,
    timeout: float,
    fn: Callable[..., Any],
    *args: Any,
) -> BenchmarkResult:
    """Run ``fn(*args)`` up to ``tries`` times and aggregate per-try measurements."""
    times: list[float] = []
    costs: list[float] = []
    throughputs: list[float] = []
    for attempt in range(1, tries + 1):
        spinner_label = f"{spinner_base} ({attempt}/{tries})" if tries > 1 else spinner_base
        outcome = _run_with_timeout(spinner_label, timeout, fn, *args)
        if outcome is None:
            return BenchmarkResult(
                label=label,
                timed_out=True,
                mean_time=None,
                mean_cost=None,
                mean_throughput=None,
                times=times,
                costs=costs,
                throughputs=throughputs,
            )
        scaled, elapsed = outcome
        times.append(elapsed)
        costs.append(scaled.compute_total_cost())
        throughputs.append(
            scaled.compute_throughput(
                num_intervals=FINAL_THROUGHPUT_INTERVALS,
                monte_carlo_sampling=False,
            )
        )
    return BenchmarkResult(
        label=label,
        timed_out=False,
        mean_time=sum(times) / tries,
        mean_cost=sum(costs) / tries,
        mean_throughput=sum(throughputs) / tries,
        times=times,
        costs=costs,
        throughputs=throughputs,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Scale and simulate an assembly line")
    parser.add_argument("--target-throughput", type=float, default=0.25)
    parser.add_argument(
        "--target-item",
        default="all",
        help="Target item to scale, or 'all' to process every supported item",
    )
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

    selected_items = TARGET_ITEMS if args.target_item == "all" else (args.target_item,)

    with _spinner("Loading recipes"):
        recipe_graph = RecipeGraph.from_folders(
            list(DEFAULT_RECIPE_FOLDERS),
            variance_scale_factor=args.variance_scale_factor,
        )
        assembly_lines = [
            recipe_graph.get_assembly_line_subgraph(Item(item))
            for item in selected_items
        ]

    for target_item, assembly_line in zip(selected_items, assembly_lines):
        with _spinner(f"Scaling {target_item} with {args.stage_2_algorithm}"):
            scaled_assembly_line = CustomTaskScaler.scale(
                assembly_line,
                args.target_throughput,
                Stage2Algorithm(args.stage_2_algorithm),
            )
        pred_throughput = scaled_assembly_line.compute_throughput(case=1, monte_carlo_sampling=True)
        print(f"Assembly line: {target_item}")
        print(f"Target throughput: {args.target_throughput:.4f} batches/s")
        print(f"Predicted throughput: {pred_throughput:.4f} batches/s")

        if not args.simulate:
            continue

        with _spinner(f"Simulating {target_item} for {args.duration:g}s"):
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

        # illustrate_assembly_line(
        #     scaled_assembly_line,
        #     machine_states=sim_states,
        #     simulated_throughput=sim_throughput,
        # )


def run_throughput_comparison() -> None:
    parser = argparse.ArgumentParser(
        description="Compare expected and simulated assembly-line throughput"
    )
    parser.add_argument("--target-throughput", type=float, default=0.25)
    parser.add_argument(
        "--target-item",
        default="all",
        help="Target item to scale, or 'all' to process every supported item",
    )
    parser.add_argument("--case", type=int, default=1)
    parser.add_argument("--duration", type=float, default=10_000)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    selected_items = TARGET_ITEMS if args.target_item == "all" else (args.target_item,)

    buffer_capacity = 0 if args.case == 3 else None
    variance_scale_factor = 0 if args.case == 1 else 10

    print(f"Running case {args.case} | Buffer capacity: {buffer_capacity} | Variance scale factor: {variance_scale_factor}")

    with _spinner("Loading recipes"):
        recipe_graph = RecipeGraph.from_folders(
            list(DEFAULT_RECIPE_FOLDERS),
            variance_scale_factor=variance_scale_factor,
        )
        assembly_lines = [
            recipe_graph.get_assembly_line_subgraph(Item(item))
            for item in selected_items
        ]

    for target_item, assembly_line in zip(selected_items, assembly_lines):
        with _spinner(f"Scaling {target_item}"):
            scaled_assembly_line = ScipyTaskScaler.scale(
                assembly_line,
                args.target_throughput,
            )
        expected_throughput = scaled_assembly_line.compute_throughput(monte_carlo_sampling=True, case=args.case)

        with _spinner(f"Simulating {target_item} for {args.duration:g}s"):
            simulated_throughput, _ = Simulation(
                scaled_assembly_line,
                buffer_capacity=buffer_capacity,
                seed=args.seed,
            ).simulate(args.duration)

        print("-" * 50)
        print(f"Assembly line: {target_item}")
        print(f"Expected throughput: {expected_throughput:.4f} batches/s")
        print(f"Simulated throughput: {simulated_throughput:.4f} batches/s")


def compare_assembly_line_scalers() -> None:
    parser = argparse.ArgumentParser(description="Compare assembly-line scaling algorithms")
    parser.add_argument("--target-throughput", type=float, default=0.25)
    parser.add_argument("--target-item", default="all") # write a specific you want to compare only on that one
    parser.add_argument(
        "--variance-scale-factor",
        type=float,
        default=VARIANCE_SCALE_FACTOR,
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=60.0,
        help="Per-algorithm timeout in seconds (Default: 60)",
    )
    parser.add_argument(
        "-n",
        "--tries",
        type=int,
        default=1,
        help="Number of tries to average results over (Default: 1)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("comparison_results.txt"),
        help="Path to save the Typst results table (Default: comparison_results.txt)",
    )
    parser.add_argument(
        "--json-output",
        type=Path,
        default=None,
        help="Path to save JSON results for plotting (Default: <output stem>.json)",
    )
    args = parser.parse_args()
    if args.tries < 1:
        parser.error("--tries must be at least 1")
    json_output = (
        args.json_output
        if args.json_output is not None
        else args.output.with_suffix(".json")
    )

    selected_items = TARGET_ITEMS if args.target_item == "all" else (args.target_item,)

    with _spinner("Loading recipes"):
        recipe_graph = RecipeGraph.from_folders(
            list(DEFAULT_RECIPE_FOLDERS),
            variance_scale_factor=args.variance_scale_factor,
        )
        assembly_lines = [
            recipe_graph.get_assembly_line_subgraph(Item(item))
            for item in selected_items
        ]
    target_throughput = args.target_throughput
    item_specs = [
        (item, len(al.recipe_machine_pairs))
        for item, al in zip(selected_items, assembly_lines)
    ]
    all_results: dict[str, dict[str, BenchmarkResult]] = {
        item: {} for item in selected_items
    }
    save_comparison_results(
        args.output,
        json_output,
        item_specs,
        all_results,
        target_throughput=target_throughput,
        variance_scale_factor=args.variance_scale_factor,
        tries=args.tries,
        timeout=args.timeout,
    )

    for assembly_line, target_item in zip(assembly_lines, selected_items):
        results: list[BenchmarkResult] = []
        scaler_runs: tuple[tuple[str, str, Callable[..., Any], tuple[Any, ...]], ...] = (
            ("Greedy", "Scaling with Greedy", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.GREEDY, False)),
            ("Combination", "Scaling with Combination", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.COMBINATION, False)),
            ("Branch and bound", "Scaling with Branch and bound", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.BNB, False)),
            ("Greedy (SAA)", "Scaling with Greedy (SAA)", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.GREEDY, True)),
            ("Combination (SAA)", "Scaling with Combination (SAA)", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.COMBINATION, True)),
            ("Branch and bound (SAA)", "Scaling with Branch and bound (SAA)", CustomTaskScaler.time_solution, (assembly_line, target_throughput, Stage2Algorithm.BNB, True)),
            ("SciPy", "Scaling with SciPy", ScipyTaskScaler.time_solution, (assembly_line, target_throughput)),
            ("DE", "Scaling with Differential Evolution", DETaskScaler.time_solution, (assembly_line, target_throughput)),
        )

        for label, spinner_base, fn, fn_args in scaler_runs:
            result = _benchmark_scaler(
                label,
                spinner_base,
                args.tries,
                args.timeout,
                fn,
                *fn_args,
            )
            results.append(result)
            all_results[target_item][label] = result
            save_comparison_results(
                args.output,
                json_output,
                item_specs,
                all_results,
                target_throughput=target_throughput,
                variance_scale_factor=args.variance_scale_factor,
                tries=args.tries,
                timeout=args.timeout,
            )

        header_suffix = f" (mean over {args.tries} tries)" if args.tries > 1 else ""
        print(f"\nItem: {target_item}{header_suffix}")
        print(f"{'Algorithm':<24} {'Time (s)':>10} {'Cost':>12} {'Throughput':>14}")
        for res in results:
            if (
                res.timed_out
                or res.mean_time is None
                or res.mean_cost is None
                or res.mean_throughput is None
            ):
                print(f"{res.label:<24} {'TIMEOUT':>10} {'-':>12} {'-':>14}")
            else:
                print(
                    f"{res.label:<24} {res.mean_time:>10.3f} "
                    f"{res.mean_cost:>12.2f} "
                    f"{res.mean_throughput:>14.4f}"
                )

    print(f"\nSaved results table to {args.output} and JSON data to {json_output}")


if __name__ == "__main__":
    main()
