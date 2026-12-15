import numpy as np

from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
from lib.task_scalers.general_task_scaler import TaskScaler
from scipy.optimize import NonlinearConstraint, differential_evolution

class DETaskScaler(TaskScaler):

    @classmethod
    def scale(
        cls,
        al: AssemblyLineGraph,
        target_throughput: float,
        num_scenarios: int = 1000,
    ) -> AssemblyLineGraph:

        # Extract variables
        n = len(al.recipe_machine_pairs)
        costs = np.array([m.cost for _, m, _ in al.recipe_machine_pairs], dtype=float)
        d_coeffs = np.array([p.d_coeff for _, _, p in al.recipe_machine_pairs], dtype=float)
        t_samples = np.array([
            m.get_processing_time_instances(num_scenarios)
            for _, m, _ in al.recipe_machine_pairs
        ])

        lower = np.maximum(
            1,
            np.ceil(d_coeffs * t_samples.mean(axis=1) * target_throughput),
        )
        x_feasible = np.maximum(
            lower,
            np.ceil(d_coeffs * t_samples.max(axis=1) * target_throughput),
        )
        delta_cost = float(np.dot(costs, x_feasible - lower))
        upper = lower + np.floor(delta_cost / costs)
        upper = np.maximum(lower, upper)

        objective_fn = lambda x: np.dot(costs, x)
        constraint_fn = lambda x: al.compute_throughput(tuple(x))

        constraint = NonlinearConstraint(constraint_fn, lb=target_throughput, ub=np.inf)

        res = differential_evolution(
            objective_fn,
            bounds=[(int(lower[i]), int(upper[i])) for i in range(n)],
            constraints=constraint,
            integrality=[True] * n,
            polish=False,
            maxiter=100,
            popsize=5
        )

        if res.x is None:
            raise RuntimeError(f"SciPy differential evolution failed: {res.message}")

        x_opt = np.round(res.x[:n]).astype(int)
        achieved_throughput = al.compute_throughput(tuple(x_opt))
        if achieved_throughput < target_throughput:
            raise RuntimeError(
                f"SciPy differential evolution failed to find a feasible solution: "
                f"{achieved_throughput=} {target_throughput=}"
            )

        return AssemblyLineGraph(
            al.adj_matrix,
            [
                (r, m, MachineParameters(d_coeff=m_info.d_coeff, multiplicity=int(x_i)))
                for (r, m, m_info), x_i in zip(al.recipe_machine_pairs, x_opt)
            ],
        )