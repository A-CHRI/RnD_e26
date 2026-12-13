from __future__ import annotations

import time
from typing import List, Literal, Tuple

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, NonlinearConstraint, differential_evolution, milp

from resources.config import TICKS_PER_SECOND
from ..graph import Item, System
from .lib import (
    LineProposer,
    OptimizationMetrics,
    OptimizationResult,
    RecipeGraph,
    expected_throughput,
)


class MINLPProposer(LineProposer):
    """Line proposer that implements solver baselines for the Mixed Integer Non-Linear

    Programming (MINLP) formulation from Section 5.3:
        Minimize Z = sum_{i in V} w_i * x_i
        Subject to:
            E[T(x)] = E[min_{i in V} (x_i / t_i)] >= T_target
            x_i >= 1, x_i in Z  for all i in V

    Implements the following Python solver baselines:
      - "milp_saa": Sample Average Approximation (SAA) linearizing the stochastic MINLP
        into an exact MILP solved with scipy.optimize.milp (HiGHS branch-and-cut).
      - "differential_evolution": SciPy's global MINLP solver with integer variables
        and a black-box NonlinearConstraint evaluated via Simpson's rule integration.
    """

    def __init__(
        self,
        solver: Literal["milp_saa", "differential_evolution"] = "milp_saa",
        max_machines_per_stage: int = 15,
        saa_scenarios: int = 200,
        random_seed: int = 42,
    ):
        self.recipe_graph = RecipeGraph.from_all_machines()
        self.solver = solver
        self.max_machines_per_stage = max_machines_per_stage
        self.saa_scenarios = saa_scenarios
        self.random_seed = random_seed

    def __call__(
        self,
        wanted_output_item: Item,
        optimization_metrics: OptimizationMetrics,
    ) -> System:
        """Find the optimal machine counts and construct the corresponding System graph."""
        output_id = wanted_output_item.id if hasattr(wanted_output_item, "id") else str(wanted_output_item)

        compound_recipe = self.recipe_graph.find_subgraph(output_id)
        system_template = compound_recipe.return_as_system(output_id)

        target_throughput_sec = (
            optimization_metrics.throughput
            if optimization_metrics and hasattr(optimization_metrics, "throughput") and optimization_metrics.throughput is not None
            else 0.0
        )
        target_throughput_ticks = target_throughput_sec / TICKS_PER_SECOND

        res = self.solve(
            system=system_template,
            target_throughput_ticks=target_throughput_ticks,
            solver=self.solver
        )

        return self.system_with_machine_counts(system_template, res.x_vector)

    def solve(
        self,
        system: System,
        target_throughput_ticks: float,
        solver: Literal["milp_saa", "differential_evolution"] | None = None,
        weights: np.ndarray | None = None,
    ) -> OptimizationResult:
        """Solve the MINLP problem using the selected solver baseline."""
        machines = system.machines
        num_machines = len(machines)
        w = np.ones(num_machines) if weights is None else np.asarray(weights, dtype=float)

        gamma_parameters: List[Tuple[float, float]] = [m.get_duration for m in machines]

        start_time = time.perf_counter()

        if self.solver in ("milp_saa", "saa"):
            result = self._solve_milp_saa(
                gamma_parameters, target_throughput_ticks, w
            )
        elif self.solver in ("differential_evolution", "de"):
            result = self._solve_differential_evolution(
                gamma_parameters, target_throughput_ticks, w
            )
        else:
            raise ValueError(
                f"Unknown solver: {self.solver}. Supported solver baselines: 'milp_saa', 'differential_evolution'"
            )

        result.execution_time_seconds = time.perf_counter() - start_time
        result.machine_counts = {
            m.id: int(result.x_vector[i]) for i, m in enumerate(machines)
        }
        return result

    # -------------------------------------------------------------------------
    # Solver Baseline 1: Sample Average Approximation (SAA) via SciPy MILP
    # -------------------------------------------------------------------------
    def _solve_milp_saa(
        self,
        gamma_parameters: List[Tuple[float, float]],
        target_throughput_ticks: float,
        weights: np.ndarray,
    ) -> OptimizationResult:
        """Reformulate the stochastic MINLP into a standard MILP using Sample Average

        Approximation (SAA) with S Monte Carlo scenarios, solved with scipy.optimize.milp.
        """
        num_machines = len(gamma_parameters)
        S = self.saa_scenarios

        rng = np.random.default_rng(self.random_seed)
        duration_samples = np.array([
            rng.gamma(shape=alpha, scale=1.0 / beta, size=S)
            for alpha, beta in gamma_parameters
        ])  # Shape: (num_machines, S)

        # Variables: [x_0, ..., x_{M-1}, T^(0), ..., T^(S-1)]
        c = np.concatenate([weights, np.zeros(S)])
        integrality = np.concatenate([np.ones(num_machines, dtype=int), np.zeros(S, dtype=int)])

        num_linking = S * num_machines
        total_constraints = num_linking + 1

        A = np.zeros((total_constraints, num_machines + S))
        lhs = np.full(total_constraints, -np.inf)
        rhs = np.zeros(total_constraints)

        row_idx = 0
        for s in range(S):
            for i in range(num_machines):
                A[row_idx, i] = -1.0 / duration_samples[i, s]
                A[row_idx, num_machines + s] = 1.0
                rhs[row_idx] = 0.0
                row_idx += 1

        A[row_idx, num_machines:] = 1.0
        lhs[row_idx] = S * target_throughput_ticks
        rhs[row_idx] = np.inf

        lb = np.concatenate([np.ones(num_machines), np.zeros(S)])
        ub = np.concatenate([
            np.full(num_machines, self.max_machines_per_stage),
            np.full(S, np.inf),
        ])

        constraints = LinearConstraint(A, lhs, rhs)
        bounds = Bounds(lb, ub)

        res = milp(c=c, integrality=integrality, constraints=constraints, bounds=bounds)

        x_opt = np.round(res.x[:num_machines]).astype(int)
        achieved_throughput = expected_throughput(gamma_parameters, x_opt)

        return OptimizationResult(
            solver_name="SciPy MILP (Sample Average Approximation - SAA)",
            success=bool(res.success and achieved_throughput >= target_throughput_ticks * 0.999),
            machine_counts={},
            x_vector=x_opt,
            total_cost=float(np.dot(weights, x_opt)),
            expected_throughput_ticks=achieved_throughput,
            expected_throughput_sec=achieved_throughput * TICKS_PER_SECOND,
            execution_time_seconds=0.0,
            message=res.message,
        )

    # -------------------------------------------------------------------------
    # Solver Baseline 2: Black-Box MINLP via SciPy Differential Evolution
    # -------------------------------------------------------------------------
    def _solve_differential_evolution(
        self,
        gamma_parameters: List[Tuple[float, float]],
        target_throughput_ticks: float,
        weights: np.ndarray,
    ) -> OptimizationResult:
        """Solve MINLP directly using SciPy's differential_evolution with integer variables

        and black-box NonlinearConstraint.
        """
        num_vars = len(gamma_parameters)
        bounds = [(1, self.max_machines_per_stage) for _ in range(num_vars)]

        def objective(x: np.ndarray) -> float:
            return float(np.dot(weights, x))

        def throughput_constraint_fn(x: np.ndarray) -> float:
            return expected_throughput(gamma_parameters, x, num_intervals=400)

        nlc = NonlinearConstraint(
            throughput_constraint_fn,
            lb=target_throughput_ticks,
            ub=np.inf,
        )

        res = differential_evolution(
            objective,
            bounds=bounds,
            constraints=nlc,
            integrality=[True] * num_vars,
            strategy="best1bin",
            popsize=8,
            maxiter=35,
            mutation=(0.5, 1.0),
            recombination=0.7,
            seed=self.random_seed,
            polish=False,
        )

        x_opt = np.round(res.x).astype(int)
        achieved_throughput = expected_throughput(gamma_parameters, x_opt)
        is_feasible = bool(achieved_throughput >= target_throughput_ticks * 0.999)

        return OptimizationResult(
            solver_name="SciPy Differential Evolution (Black-Box MINLP)",
            success=is_feasible,
            machine_counts={},
            x_vector=x_opt,
            total_cost=float(np.dot(weights, x_opt)),
            expected_throughput_ticks=achieved_throughput,
            expected_throughput_sec=achieved_throughput * TICKS_PER_SECOND,
            execution_time_seconds=0.0,
            message=res.message,
        )
