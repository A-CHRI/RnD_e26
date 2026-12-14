from __future__ import annotations

import heapq
from enum import Enum

import numpy as np

from lib.modules.assembly_line_graph import AssemblyLineGraph


class MachineState(Enum):
    IDLE = "idle"
    STARVED = "starved"
    CONGESTED = "congested"
    WORKING = "busy"


class Simulation:
    def __init__(self, assembly_line: AssemblyLineGraph, seed: int | None = None):
        self.pairs = assembly_line.recipe_machine_pairs
        self.rng = np.random.default_rng(seed)

        # Use one array column per item, so buffers and requirements share a
        # consistent stage-by-item layout.
        self.item_indices: dict[str, int] = {}
        for recipe, _, _ in self.pairs:
            for stack in (*recipe.inputs, *recipe.outputs):
                self.item_indices.setdefault(stack.item.id, len(self.item_indices))

        num_stages = len(self.pairs)
        num_items = len(self.item_indices)
        self.input_requirements = np.zeros((num_stages, num_items), dtype=np.int64)
        # Each route is (consumer stage, item column, amount produced per batch).
        self.output_routes: list[list[tuple[int, int, int]]] = [
            [] for _ in self.pairs
        ]

        # Only items connected by an assembly-line edge must be supplied by
        # another stage; unconnected inputs are treated as externally available.
        for producer_index, (producer_recipe, _, _) in enumerate(self.pairs):
            produced_item_ids = {stack.item.id for stack in producer_recipe.outputs}
            for consumer_index, (consumer_recipe, _, _) in enumerate(self.pairs):
                if assembly_line.adj_matrix[producer_index, consumer_index] <= 0:
                    continue

                connected_item_ids = produced_item_ids & {
                    stack.item.id for stack in consumer_recipe.inputs
                }

                for item_id in connected_item_ids:
                    item_index = self.item_indices[item_id]
                    produced_amount = sum(
                        stack.amount
                        for stack in producer_recipe.outputs
                        if stack.item.id == item_id
                    )
                    self.output_routes[producer_index].append(
                        (consumer_index, item_index, produced_amount)
                    )
                    self.input_requirements[consumer_index, item_index] = sum(
                        stack.amount
                        for stack in consumer_recipe.inputs
                        if stack.item.id == item_id
                    )

    def simulate(self, duration_seconds: float) -> tuple[float, list[MachineState]]:
        pairs = self.pairs
        buffers = np.zeros_like(self.input_requirements)
        # Track the number of free machines per stage; machine identities do
        # not affect scheduling because machines within a stage are equivalent.
        idle_machines = np.array(
            [parameters.multiplicity for _, _, parameters in pairs],
            dtype=np.int64,
        )
        # The heap is ordered by completion time: (time, stage index).
        busy_machines: list[tuple[float, int]] = []
        completed_root_batches = 0

        def start_available_machines(current_time: float) -> None:
            for stage_index, (_, machine, _) in enumerate(pairs):
                requirements = self.input_requirements[stage_index]
                # Start every free machine that has a complete batch of inputs.
                while idle_machines[stage_index] > 0 and np.all(
                    buffers[stage_index] >= requirements
                ):
                    buffers[stage_index] -= requirements
                    idle_machines[stage_index] -= 1
                    processing_time = float(self.rng.gamma(machine.alpha, 1.0 / machine.beta))
                    heapq.heappush(
                        busy_machines,
                        (current_time + processing_time, stage_index),
                    )

        start_available_machines(0.0)
        # Jump the clock to the next completion instead of simulating tiny time steps.
        while busy_machines and busy_machines[0][0] <= duration_seconds:
            finish_time, stage_index = heapq.heappop(busy_machines)
            idle_machines[stage_index] += 1

            # Stage zero is the final recipe whose throughput is being measured.
            if stage_index == 0:
                completed_root_batches += 1

            for consumer_index, item_index, produced_amount in self.output_routes[stage_index]:
                buffers[consumer_index, item_index] += produced_amount

            start_available_machines(finish_time)

        # Report one state per stage, in the same order as recipe-machine pairs.
        states: list[MachineState] = []
        for stage_index, (_, _, parameters) in enumerate(pairs):
            idle_count = int(idle_machines[stage_index])
            busy_count = parameters.multiplicity - idle_count
            requirements = self.input_requirements[stage_index]
            has_buffered_inputs = bool(np.any(requirements))
            has_ready_batch = has_buffered_inputs and bool(
                np.all(buffers[stage_index] >= requirements)
            )

            # A ready buffered batch with no free machine is queued work;
            # idle capacity without a complete batch is waiting for inputs.
            if idle_count == 0 and has_ready_batch:
                state = MachineState.CONGESTED
            elif idle_count > 0 and has_buffered_inputs and not has_ready_batch:
                state = MachineState.STARVED
            elif busy_count > 0:
                state = MachineState.WORKING
            else:
                state = MachineState.IDLE
            states.append(state)

        return completed_root_batches / duration_seconds, states