import math
import numpy as np
import scipy.integrate as integrate
import scipy.stats as stats

from typing import List, Tuple

from ..graph import Item, System, Machine, Pipe
from .lib import OptimizationMetrics, LineProposer, RecipeGraph
from resources.config import TICKS_PER_SECOND

class NonDeterministicProposer(LineProposer):
    def __init__(self):
        self.recipe_graph = RecipeGraph.from_all_machines()

    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        output_id = wanted_output_item.id if hasattr(wanted_output_item, "id") else str(wanted_output_item)

        # Find the needed path through recipes
        compound_recipe = self.recipe_graph.find_subgraph(output_id)

        # Determine how many of each machine is needed to fulfill the optimization metrics
        # THROUGHPUT:
        target_throughput = (
            optimization_metrics.throughput
            if optimization_metrics and hasattr(optimization_metrics, "throughput") and optimization_metrics.throughput is not None
            else 0.0
        )

        self.system = compound_recipe.return_as_system(output_id)
        return self._optimize_system(np.ones(len(self.system.machines)), target_throughput)

    def _optimize_system(self, x: np.ndarray, target_throughput: float) -> System:

        # # Determine i-star
        # i_star = np.argmax([self._throughput_gain_per_cost(x, i) for i, _ in enumerate(x)])

        # # Add machine to layer i-star
        # m: Machine = Machine()
        # system.add_machine(m)

        # return system

        print(self._expected_throughtput_of_system(x))

        return self.system


    def _throughput_gain_per_cost(self, x: np.ndarray, layer_idx: int) -> float:
        E_x_e = self._expected_throughtput_of_system(x + self._basis_vector(len(x), layer_idx))
        E_x = self._expected_throughtput_of_system(x)
        w_i = 1.0
        return (E_x_e - E_x) / w_i

    def _expected_throughtput_of_system(self, x: np.ndarray) -> float:
        gamma_parameters = [m.get_duration for m in self.system.machines]

        print(gamma_parameters)

        assembly_line_throughtput_cdf = lambda z: self._throughput_cdf(gamma_parameters, x, z)

        b = 20000
        N = 30000
        n = np.linspace(0, b, N)
        cdf_samples = [assembly_line_throughtput_cdf(i) for i in n]

        return integrate.simpson(cdf_samples, dx = b / N)

    @staticmethod
    def _throughput_cdf(gamma_parameters: List[Tuple[float, float]], x: np.ndarray, z: float) -> float:
        return np.prod([
            stats.gamma.cdf(z / x_i, a=alpha, scale=1/beta)
            for (alpha, beta), x_i in zip(gamma_parameters, x)
        ])

    @staticmethod
    def _basis_vector(d, i) -> np.ndarray:
        v = np.zeros(d)
        v[i] = 1
        return v

