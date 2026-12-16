from __future__ import annotations

import math
from collections import Counter, deque
from collections.abc import Generator
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import numpy as np
import simpy
from simpy.resources.store import StoreGet

from lib.modules.assembly_line_graph import AssemblyLineGraph


class MachineState(Enum):
    IDLE = "idle"
    STARVED = "starved"
    CONGESTED = "congested"
    WORKING = "busy"


class _OutputBuffer:
    """Queue completed output batches; capacity zero means direct handoff."""

    def __init__(self, env: simpy.Environment, capacity: int | float | None):
        self.env = env
        self.store = (
            simpy.Store(env, capacity=math.inf if capacity is None else capacity)
            if capacity != 0
            else None
        )
        self.waiting_outputs: deque[tuple[dict[str, int], simpy.Event]] = deque()
        self.waiting_consumers: deque[simpy.Event] = deque()

    def put(self, batch: dict[str, int]) -> simpy.Event:
        if self.store is not None:
            return self.store.put(batch)

        put_event = self.env.event()
        if self.waiting_consumers:
            self.waiting_consumers.popleft().succeed(batch)
            put_event.succeed()
        else:
            self.waiting_outputs.append((batch, put_event))
        return put_event

    def get(self) -> simpy.Event:
        if self.store is not None:
            return self.store.get()

        get_event = self.env.event()
        if self.waiting_outputs:
            batch, put_event = self.waiting_outputs.popleft()
            get_event.succeed(batch)
            put_event.succeed()
        else:
            self.waiting_consumers.append(get_event)
        return get_event

    def cancel_get(self, event: simpy.Event) -> None:
        if event.triggered:
            return
        if isinstance(event, StoreGet):
            event.cancel()
        else:
            self.waiting_consumers.remove(event)


@dataclass
class _MachineInstance:
    """Runtime state and ingredients already collected for the next recipe."""

    current_inputs: dict[str, int] = field(default_factory=dict)
    state: MachineState = MachineState.IDLE


class Simulation:
    """Simulate a line with output queues between producer and consumer stages.

    ``buffer_capacity`` counts completed batches on each edge; ``None`` means
    unbounded capacity and zero means producers hand batches directly to waiting
    consumers.
    """

    def __init__(
        self,
        assembly_line: AssemblyLineGraph,
        buffer_capacity: int | float | None = None,
        seed: int | None = None,
    ):
        self.pairs = assembly_line.recipe_machine_pairs
        self.buffer_capacity = buffer_capacity
        self.rng = np.random.default_rng(seed)
        self.clock = 0.0

        # Build the input recipe and the output batches carried by each graph edge.
        self.input_requirements: list[dict[str, int]] = [
            {} for _ in self.pairs
        ]
        self.input_sources: list[dict[str, list[int]]] = [
            {} for _ in self.pairs
        ]
        self.output_routes: list[list[tuple[int, dict[str, int]]]] = [
            [] for _ in self.pairs
        ]

        for producer_index, (producer, _, _) in enumerate(self.pairs):
            produced_items = {stack.item.id for stack in producer.outputs}

            for consumer_index, (consumer, _, _) in enumerate(self.pairs):
                if assembly_line.adj_matrix[producer_index, consumer_index] <= 0:
                    continue

                connected_items = produced_items & {
                    stack.item.id for stack in consumer.inputs
                }
                if not connected_items:
                    continue

                # One queue entry is a whole producer batch for this consumer,
                # not one individual item unit.
                output_batch: dict[str, int] = {}
                for stack in producer.outputs:
                    if stack.item.id in connected_items:
                        output_batch[stack.item.id] = (
                            output_batch.get(stack.item.id, 0) + stack.amount
                        )
                self.output_routes[producer_index].append(
                    (consumer_index, output_batch)
                )

                for item_id in connected_items:
                    self.input_requirements[consumer_index][item_id] = sum(
                        stack.amount
                        for stack in consumer.inputs
                        if stack.item.id == item_id
                    )
                    self.input_sources[consumer_index].setdefault(item_id, []).append(
                        producer_index
                    )

    def simulate(self, duration_seconds: float) -> tuple[float, list[MachineState]]:
        """Return root batches per second and one final state per recipe stage."""
        env = simpy.Environment()
        machines = [
            [
                _MachineInstance()
                for _ in range(parameters.multiplicity)
            ]
            for _, _, parameters in self.pairs
        ]

        # Each producer-consumer edge has its own queue of completed batches.
        output_buffers = {
            (producer_index, consumer_index): _OutputBuffer(
                env, self.buffer_capacity
            )
            for producer_index, routes in enumerate(self.output_routes)
            for consumer_index, _ in routes
        }
        completed_root_batches = 0

        def has_inputs(stage_index: int, instance: _MachineInstance) -> bool:
            available = Counter(instance.current_inputs)
            return all(
                available[item_id] >= amount
                for item_id, amount in self.input_requirements[stage_index].items()
            )

        def machine_process(
            stage_index: int,
            machine_index: int,
        ) -> Generator[simpy.events.Event, Any, None]:
            nonlocal completed_root_batches
            instance = machines[stage_index][machine_index]
            _, machine_type, _ = self.pairs[stage_index]
            requirements = self.input_requirements[stage_index]

            while True:
                # Gather missing recipe ingredients from the corresponding
                # producer-to-consumer output queues.
                while not has_inputs(stage_index, instance):
                    instance.state = MachineState.STARVED
                    missing_item = next(
                        item_id
                        for item_id, amount in requirements.items()
                        if instance.current_inputs.get(item_id, 0) < amount
                    )
                    pending_gets = {
                        producer_index: output_buffers[
                            (producer_index, stage_index)
                        ].get()
                        for producer_index in self.input_sources[stage_index][
                            missing_item
                        ]
                    }
                    yield env.any_of(list(pending_gets.values()))
                    for producer_index, get_event in pending_gets.items():
                        if not get_event.triggered:
                            output_buffers[
                                (producer_index, stage_index)
                            ].cancel_get(get_event)
                            continue
                        for item_id, amount in get_event.value.items():
                            instance.current_inputs[item_id] = (
                                instance.current_inputs.get(item_id, 0) + amount
                            )

                # Consume one complete recipe's connected inputs at once.
                for item_id, amount in requirements.items():
                    instance.current_inputs[item_id] -= amount

                instance.state = MachineState.WORKING
                # Simulate the recipe's real processing time. The upstream
                # recipe counts needed per final product are represented by
                # the actual ingredient quantities moving through the buffers.
                if machine_type.processing_time_variance == 0:
                    processing_time = machine_type.processing_time_mean
                else:
                    processing_time = float(
                        self.rng.gamma(machine_type.alpha, 1.0 / machine_type.beta)
                    )
                yield env.timeout(processing_time)

                if stage_index == 0:
                    completed_root_batches += 1

                # A full edge queue blocks this producer until its consumer
                # takes a batch; capacity zero uses direct handoff instead.
                for consumer_index, output_batch in self.output_routes[stage_index]:
                    put_event = output_buffers[
                        (stage_index, consumer_index)
                    ].put(output_batch)
                    if not put_event.triggered:
                        instance.state = MachineState.CONGESTED
                    yield put_event
                    if instance.state is MachineState.CONGESTED:
                        instance.state = MachineState.WORKING

        for stage_index, stage_machines in enumerate(machines):
            for machine_index in range(len(stage_machines)):
                env.process(machine_process(stage_index, machine_index))

        env.run(until=duration_seconds)
        self.clock = env.now

        # Summarize the physical machine states as one state per recipe stage.
        states: list[MachineState] = []
        for stage_machines in machines:
            machine_states = [instance.state for instance in stage_machines]
            if MachineState.CONGESTED in machine_states:
                state = MachineState.CONGESTED
            elif MachineState.WORKING in machine_states:
                state = MachineState.WORKING
            elif MachineState.STARVED in machine_states:
                state = MachineState.STARVED
            else:
                state = MachineState.IDLE
            states.append(state)

        return completed_root_batches / duration_seconds, states
