import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
from lib.task_scalers.general_task_scaler import TaskScaler


class ScipyTaskScaler(TaskScaler):
    """Task scaler solving the Case 3 non-buffered stochastic problem via SciPy MILP.

    Approximates 1 / E[max_i (d_i * t_i / x_i)] >= T_target with S Sample Average
    Approximation (SAA) scenarios, continuous reciprocals y_i = 1 / x_i constrained by
    exact integer secant cuts, and scenario cycle-time epigraph variables C^(s).
    """

    @classmethod
    def scale(
        cls,
        al: AssemblyLineGraph,
        target_throughput: float,
        num_scenarios: int = 1000,
    ) -> AssemblyLineGraph:
        """Return a scaled AssemblyLineGraph minimizing total machine cost."""
        if target_throughput <= 0:
            raise ValueError("target_throughput must be positive.")
        if num_scenarios <= 0:
            raise ValueError("num_scenarios must be positive.")

        n = len(al.recipe_machine_pairs)
        if n == 0:
            return AssemblyLineGraph(al.adj_matrix, [])

        costs = np.array([m.cost for _, m, _ in al.recipe_machine_pairs], dtype=float)
        d_coeffs = np.array([p.d_coeff for _, _, p in al.recipe_machine_pairs], dtype=float)
        t_samples = np.array([
            m.get_processing_time_instances(num_scenarios)
            for _, m, _ in al.recipe_machine_pairs
        ])

        dt = d_coeffs[:, None] * t_samples
        t_means = t_samples.mean(axis=1)
        t_maxs = t_samples.max(axis=1)

        # Lower bound L from sample means; upper bound U from worst-case feasible cost slack
        lower = np.maximum(1, np.ceil(d_coeffs * t_means * target_throughput)).astype(int)
        x_safe = np.maximum(lower, np.ceil(d_coeffs * t_maxs * target_throughput)).astype(int)
        delta_cost = float(np.dot(costs, x_safe - lower))
        upper = lower + np.floor(delta_cost / costs).astype(int)

        # Decision vector: [x_0..x_{n-1}, y_0..y_{n-1}, C_0..C_{S-1}]
        num_vars = 2 * n + num_scenarios
        c = np.concatenate([costs, np.zeros(n + num_scenarios)])
        integrality = np.concatenate([
            np.ones(n, dtype=int),
            np.zeros(n + num_scenarios, dtype=int),
        ])

        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        lhs: list[float] = []
        rhs: list[float] = []
        row = 0

        # 1. Exact convex secants for y_i >= 1 / x_i over integers x_i in [L_i, U_i]
        for i in range(n):
            for k in range(int(lower[i]), int(upper[i])):
                slope = 1.0 / (k * (k + 1))
                rows.extend([row, row])
                cols.extend([i, n + i])
                vals.extend([slope, 1.0])
                lhs.append((2 * k + 1) * slope)
                rhs.append(np.inf)
                row += 1

        # 2. Epigraph constraints: C^(s) - d_i * t_{i,s} * y_i >= 0
        for s in range(num_scenarios):
            for i in range(n):
                rows.extend([row, row])
                cols.extend([n + i, 2 * n + s])
                vals.extend([-float(dt[i, s]), 1.0])
                lhs.append(0.0)
                rhs.append(np.inf)
                row += 1

        # 3. Sample average cycle time constraint: sum_s C^(s) <= S / T_target
        for s in range(num_scenarios):
            rows.append(row)
            cols.append(2 * n + s)
            vals.append(1.0)
        lhs.append(-np.inf)
        rhs.append(num_scenarios / target_throughput)
        row += 1

        A = csc_matrix((vals, (rows, cols)), shape=(row, num_vars))
        lb = np.concatenate([lower.astype(float), 1.0 / upper.astype(float), np.zeros(num_scenarios)])
        ub = np.concatenate([upper.astype(float), 1.0 / lower.astype(float), np.full(num_scenarios, np.inf)])

        res = milp(
            c=c,
            integrality=integrality,
            constraints=LinearConstraint(A, lhs, rhs),
            bounds=Bounds(lb, ub),
        )
        if not res.success or res.x is None:
            raise RuntimeError(f"SciPy MILP solver failed: {res.message}")

        x_opt = np.round(res.x[:n]).astype(int)
        return AssemblyLineGraph(
            al.adj_matrix,
            [
                (r, m, MachineParameters(d_coeff=m_info.d_coeff, multiplicity=int(x_i)))
                for (r, m, m_info), x_i in zip(al.recipe_machine_pairs, x_opt)
            ],
        )
