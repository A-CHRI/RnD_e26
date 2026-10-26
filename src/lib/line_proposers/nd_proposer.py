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
            optimization_metrics.throughput / TICKS_PER_SECOND
            if optimization_metrics and hasattr(optimization_metrics, "throughput") and optimization_metrics.throughput is not None
            else 0.0
        )

        self.system = compound_recipe.return_as_system(output_id)
        return self._optimize_system(np.ones(len(self.system.machines)), target_throughput)

    def _optimize_system(self, x: np.ndarray, target_throughput: float) -> System:
        if not self.system.machines:
            return self.system

        print("#" * 70)
        print(f"Target throughput: {target_throughput} items/second")
        max_iter = 10
        iter = 0
        expected_throughput = [self._expected_throughput_of_system(x)]
        while expected_throughput[-1] < target_throughput and max_iter > iter:
            gain_list = [self._throughput_gain_per_cost(x, i).item() for i, _ in enumerate(x)]
            i_star = np.argmax(gain_list)
            x[i_star] += 1

            curr_throughput = self._expected_throughput_of_system(x)
            expected_throughput.append(curr_throughput)

            print(f"Iteration: {iter + 1} | Expected throughput: {curr_throughput} | Gains: {gain_list}")

            iter += 1

        print("Done!")
        print("#" * 70)

        return self._system_with_machine_counts(self.system, x)

    @staticmethod
    def _system_with_machine_counts(system: System, x: np.ndarray) -> System:
        if len(x) != len(system.machines):
            raise ValueError(
                "Machine count vector must contain one value for each machine step."
            )
        if not np.all(np.isfinite(x)) or not np.all(x >= 1) or not np.all(x == np.floor(x)):
            raise ValueError("Machine counts must be positive integers.")

        optimized_system = System(bottleneck_threshold=system.bottleneck_threshold)
        machine_groups: dict[str, list[Machine]] = {}

        for base_machine, machine_count in zip(system.machines, x):
            factory = getattr(Machine, base_machine.raw["id"], None)
            if factory is None:
                raise ValueError(f"Unknown machine type: {base_machine.raw['id']}")

            machines: list[Machine] = []
            for _ in range(int(machine_count)):
                machine = factory()
                machine.recipes = base_machine.recipes.copy()
                optimized_system.add_machine(machine)
                machines.append(machine)
            machine_groups[base_machine.id] = machines

        for chest in system.chests:
            optimized_system.add_chest(chest)

        for pipe in system.pipes:
            sources = machine_groups.get(
                pipe.source, [system.get_node(pipe.source)]
            )
            targets = machine_groups.get(
                pipe.target, [system.get_node(pipe.target)]
            )
            for source in sources:
                for target in targets:
                    optimized_system.connect(
                        Pipe(pipe.raw),
                        source.id,
                        target.id,
                    )

        return optimized_system


    def _throughput_gain_per_cost(self, x: np.ndarray, layer_idx: int, expected_throughput: float | None = None) -> float:
        E_x_e = self._expected_throughput_of_system(x + self._basis_vector(len(x), layer_idx))
        E_x = self._expected_throughput_of_system(x) if expected_throughput is None else expected_throughput
        w_i = 1.0
        return (E_x_e - E_x) / w_i

    def _expected_throughput_of_system(self, x: np.ndarray) -> float:
        gamma_parameters = [m.get_duration for m in self.system.machines]

        b = 1
        N = 10000
        z = np.linspace(0, b, N)
        cdf_samples = self._throughput_cdf(gamma_parameters, x, z)

        return integrate.simpson(cdf_samples, dx = b / N)

    @staticmethod
    def _throughput_cdf(
        gamma_parameters: List[Tuple[float, float]],
        x: np.ndarray,
        z: np.ndarray,
    ) -> np.ndarray:
        # Prepare res ndarray
        res = np.ones_like(z)

        # Exclude zeros
        non_zero_indexes = z != 0
        z_nz = z[non_zero_indexes]

        # Update res with cdfs
        res[non_zero_indexes] = np.prod([
            stats.gamma.cdf(x_i / z_nz, a=alpha, scale=1/beta)
            for (alpha, beta), x_i in zip(gamma_parameters, x)
        ], axis=0)

        return res

    @staticmethod
    def _basis_vector(d, i) -> np.ndarray:
        v = np.zeros(d)
        v[i] = 1
        return v
