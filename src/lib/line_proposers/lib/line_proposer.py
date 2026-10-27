from __future__ import annotations

from abc import ABC, abstractmethod
import numpy as np

from ...graph import Item, Machine, Pipe, System
from .optimization_metrics import OptimizationMetrics


class LineProposer(ABC):
    @abstractmethod
    def __init__(self):
        raise Exception("__init__ not implemented")

    @abstractmethod
    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        raise Exception("__call__ not implemented")

    @staticmethod
    def system_with_machine_counts(system: System, x: np.ndarray) -> System:
        """Build a new System with parallel machines and connected transport pipes

        matching the machine allocation count vector x.
        """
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
                if base_machine.recipes:
                    machine.recipes = base_machine.recipes.copy()
                    if base_machine.recipes[0].outputs:
                        for out in base_machine.recipes[0].outputs:
                            machine.select_wanted_output(out.id)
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
                        Pipe(pipe.raw) if hasattr(pipe, "raw") and pipe.raw else Pipe.cobblestone_transport_pipe(),
                        source.id,
                        target.id,
                    )

        return optimized_system
