import argparse
import multiprocessing
import sys
from collections import Counter
from collections.abc import Callable, Generator
from contextlib import contextmanager
from itertools import cycle
from pathlib import Path
from threading import Event, Thread
from typing import Any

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


def _timeout_worker(conn: Any, fn: Callable[..., Any], args: tuple[Any, ...]) -> None:
    try:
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
    args = parser.parse_args()

    target_items = ["coal_dust", "stone_dust", "gold_dust", "copper_cable", "bronze_item_casing", "advanced_machine_block", "low_voltage_solar_array", "hv_transformer"]
    selected_items = target_items if args.target_item == "all" else [args.target_item]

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

    for assembly_line, target_item in zip(assembly_lines, selected_items):
        results: list[tuple[str, AssemblyLineGraph | None, float | None]] = []
        for label, algorithm in (
            ("Greedy", Stage2Algorithm.GREEDY),
            ("Combination", Stage2Algorithm.COMBINATION),
            ("Branch and bound", Stage2Algorithm.BNB),
        ):
            outcome = _run_with_timeout(
                f"Scaling with {label}",
                args.timeout,
                CustomTaskScaler.time_solution,
                assembly_line,
                target_throughput,
                algorithm,
            )
            if outcome is None:
                results.append((label, None, None))
            else:
                scaled, elapsed = outcome
                results.append((label, scaled, elapsed))

        for label, spinner_label, fn in (
            ("SciPy", "Scaling with SciPy", ScipyTaskScaler.time_solution),
            ("DE", "Scaling with Differential Evolution", DETaskScaler.time_solution),
        ):
            outcome = _run_with_timeout(
                spinner_label,
                args.timeout,
                fn,
                assembly_line,
                target_throughput,
            )
            if outcome is None:
                results.append((label, None, None))
            else:
                scaled, elapsed = outcome
                results.append((label, scaled, elapsed))

        print(f"\nItem: {target_item}")
        print(f"{'Algorithm':<18} {'Time (s)':>10} {'Cost':>12} {'Throughput':>14}")
        for label, scaled, elapsed in results:
            if scaled is None or elapsed is None:
                print(f"{label:<18} {'TIMEOUT':>10} {'-':>12} {'-':>14}")
            else:
                print(
                    f"{label:<18} {elapsed:>10.3f} "
                    f"{scaled.compute_total_cost():>12.2f} "
                    f"{scaled.compute_throughput():>14.4f}"
                )


if __name__ == "__main__":
    main()
