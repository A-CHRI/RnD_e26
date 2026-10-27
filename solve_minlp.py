#!/usr/bin/env python3
"""Assembly Line Balancing: Proposer Comparison Script.

Compares the project's proposed algorithm (NonDeterministicProposer from nd_proposer.py)
against the MINLP solver baselines (MINLPProposer from minlp_proposer.py).

Problem formulation (Section 5.3):
    Minimize Z = sum_{i in V} w_i * x_i
    Subject to:
        E[T(x)] = E[min_{i in V} (x_i / t_i)] >= T_target
        x_i in {1, 2, ...} for all i in V

Methods compared:
1. NonDeterministicProposer: Project's proposed algorithm (nd_proposer.py)
2. MINLPProposer (milp_saa): SAA MILP solver baseline (HiGHS)
3. MINLPProposer (differential_evolution): Global black-box MINLP solver baseline
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# Add src to python path so this can be run directly
root_dir = Path(__file__).resolve().parent
src_dir = root_dir / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

import numpy as np

from resources.config import TICKS_PER_SECOND
from lib import Item, NonDeterministicProposer, OptimizationMetrics, OptimizationResult, RecipeGraph
from lib.line_proposers.lib import expected_throughput_of_system
from lib.line_proposers.minlp_proposer import MINLPProposer


def run_minlp_solver(
    system,
    solver_name: str,
    target_t_ticks: float,
    scenarios: int = 250,
) -> OptimizationResult:
    """Run a single solver baseline via MINLPProposer."""
    proposer = MINLPProposer(
        solver=solver_name,  # type: ignore
        max_machines_per_stage=15,
        saa_scenarios=scenarios,
        random_seed=42,
    )
    return proposer.solve(system, target_t_ticks, solver=solver_name)  # type: ignore


def run_nd_proposer(
    item_id: str,
    metrics: OptimizationMetrics,
    system,
    target_t_ticks: float,
) -> OptimizationResult:
    """Run the project's NonDeterministicProposer from nd_proposer.py."""
    start_time = time.perf_counter()
    nd_p = NonDeterministicProposer()
    nd_system = nd_p(Item(item_id), metrics)
    elapsed_time = time.perf_counter() - start_time

    # Determine allocation vector by counting machines per stage
    counts = {}
    for m in nd_system.machines:
        base_type = m.raw["id"]
        counts[base_type] = counts.get(base_type, 0) + 1
    x_nd = np.array([counts.get(m.raw["id"], 1) for m in system.machines], dtype=int)
    achieved_ticks = expected_throughput_of_system(system, x_nd)

    return OptimizationResult(
        solver_name="NonDeterministicProposer (nd_proposer.py)",
        success=bool(achieved_ticks >= target_t_ticks * 0.999),
        machine_counts={m.id: int(x_nd[i]) for i, m in enumerate(system.machines)},
        x_vector=x_nd,
        total_cost=float(np.sum(x_nd)),
        expected_throughput_ticks=achieved_ticks,
        expected_throughput_sec=achieved_ticks * TICKS_PER_SECOND,
        execution_time_seconds=elapsed_time,
        message="Completed via nd_proposer.py",
    )


def compare_proposers(
    system,
    item_id: str,
    metrics: OptimizationMetrics,
    target_t_ticks: float,
    scenarios: int = 250,
) -> dict[str, OptimizationResult]:
    """Compare nd_proposer against all minlp_proposer solver baselines."""
    results = {}

    # 1. SciPy MILP (SAA) baseline
    results["milp_saa"] = run_minlp_solver(
        system, "milp_saa", target_t_ticks, scenarios=scenarios
    )

    # 2. SciPy Differential Evolution baseline
    results["differential_evolution"] = run_minlp_solver(
        system, "differential_evolution", target_t_ticks, scenarios=scenarios
    )

    # 3. Project's proposed algorithm (nd_proposer)
    results["nd_proposer"] = run_nd_proposer(
        item_id, metrics, system, target_t_ticks
    )

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Compare NonDeterministicProposer against MINLP solver baselines."
    )
    parser.add_argument(
        "--item",
        type=str,
        default="bronze_ingot",
        help="Target output item ID (default: bronze_ingot)",
    )
    parser.add_argument(
        "--throughput",
        type=float,
        default=0.11,
        help="Target throughput in items/second (default: 0.11)",
    )
    parser.add_argument(
        "--method",
        type=str,
        choices=["all", "milp_saa", "differential_evolution", "nd_proposer"],
        default="all",
        help="Proposer / baseline to run (default: all)",
    )
    parser.add_argument(
        "--scenarios",
        type=int,
        default=250,
        help="Number of scenarios for SAA MILP (default: 250)",
    )
    parser.add_argument(
        "--illustrate",
        action="store_true",
        help="Whether to illustrate the resulting optimized system graph",
    )
    args = parser.parse_args()

    print("=" * 80)
    print("ASSEMBLY LINE BALANCING: PROPOSER & SOLVER COMPARISON")
    print("=" * 80)
    print(f"Target Item:            {args.item}")
    print(f"Target Throughput:      {args.throughput:.4f} items/second ({args.throughput / TICKS_PER_SECOND:.6f} items/tick)")
    print(f"Ticks Per Second:       {TICKS_PER_SECOND}")
    print(f"Selected Method:        {args.method}")
    print("=" * 80)

    # 1. Build recipe subgraph and base system
    recipe_graph = RecipeGraph.from_all_machines()
    compound_recipe = recipe_graph.find_subgraph(args.item)
    system = compound_recipe.return_as_system(args.item)

    print(f"\nAssembly line recipe requires {len(system.machines)} machine stages:")
    for i, m in enumerate(system.machines):
        alpha, beta = m.get_duration
        mean_ticks = alpha / beta
        var_ticks = alpha / (beta ** 2)
        print(
            f"  Stage {i + 1:02d}: {m.id:<22} "
            f"| E[t_i] = {mean_ticks:6.1f} ticks, Var = {var_ticks:4.1f} "
            f"| Cap/machine = {TICKS_PER_SECOND / mean_ticks:.4f} items/s"
        )

    # 2. Run selected method(s)
    metrics = OptimizationMetrics(throughput=args.throughput)
    target_t_ticks = args.throughput / TICKS_PER_SECOND

    if args.method == "all":
        results = compare_proposers(
            system, args.item, metrics, target_t_ticks, scenarios=args.scenarios
        )
    elif args.method in ("milp_saa", "differential_evolution"):
        res = run_minlp_solver(system, args.method, target_t_ticks, scenarios=args.scenarios)
        results = {args.method: res}
    elif args.method == "nd_proposer":
        res = run_nd_proposer(args.item, metrics, system, target_t_ticks)
        results = {"nd_proposer": res}
    else:
        raise ValueError(f"Unknown method: {args.method}")

    # 3. Print comparison table
    print("\n" + "=" * 80)
    print("OPTIMIZATION RESULTS SUMMARY")
    print("=" * 80)
    header = f"{'Method':<45} | {'Cost':<5} | {'E[T] items/s':<13} | {'Time (s)':<9} | {'Status'}"
    print(header)
    print("-" * 80)

    for key, res in results.items():
        status = "FEASIBLE" if res.success else "INFEASIBLE"
        print(
            f"{res.solver_name:<45} | "
            f"{res.total_cost:<5.0f} | "
            f"{res.expected_throughput_sec:<13.4f} | "
            f"{res.execution_time_seconds:<9.3f} | "
            f"{status}"
        )

    print("\nDetailed Machine Allocation per Stage (x*):")
    print("-" * 80)
    for key, res in results.items():
        print(f"\n>>> {res.solver_name}:")
        print(f"    Allocation Vector: {res.x_vector.tolist()}")
        for m_id, count in res.machine_counts.items():
            print(f"      - {m_id:<22}: {count} machine(s)")

    # 4. Construct System from best feasible result
    feasible_results = [r for r in results.values() if r.success]
    best_result = min(feasible_results, key=lambda r: r.total_cost) if feasible_results else list(results.values())[0]

    print("\n" + "=" * 80)
    print(f"Best Feasible Configuration: {best_result.solver_name}")
    print(f"Total Machines: {int(best_result.total_cost)} (Achieved E[T] = {best_result.expected_throughput_sec:.4f} items/s)")
    print("=" * 80)

    optimized_system = MINLPProposer.system_with_machine_counts(system, best_result.x_vector)
    print(f"\nSuccessfully built optimized System with {len(optimized_system.machines)} machine nodes and {len(optimized_system.pipes)} pipe edges.")

    if args.illustrate:
        print("\nIllustrating System Graph:")
        optimized_system.illustrate(layout="hierarchical")

    return 0


if __name__ == "__main__":
    sys.exit(main())
