from __future__ import annotations

from .base_graph.graph import Graph
from .machine import Machine
from .pipe import Pipe


class System(Graph):
    """A system of IC2 Machines connected by BuildCraft Pipes.

    This is a thin convenience wrapper around ``Graph`` that narrows the
    type signatures to ``Machine`` and ``Pipe``.
    """

    def __init__(self) -> None:
        super().__init__()

    def add_machine(self, machine: Machine) -> None:
        """Add a Machine node to the system."""
        self.add_node(machine)

    def remove_machine(self, machine_id: str) -> Machine:
        """Remove a Machine node (and its incident pipes) from the system."""
        return self.remove_node(machine_id)  # type: ignore[return-value]

    def get_machine(self, machine_id: str) -> Machine:
        """Retrieve a Machine by its id."""
        return self.get_node(machine_id)  # type: ignore[return-value]

    @property
    def machines(self) -> list[Machine]:
        """All machines in the system."""
        return [m for m in self.nodes if isinstance(m, Machine)]

    def connect(self, pipe: Pipe, source_id: str, target_id: str) -> None:
        """Wire a Pipe between two machines already in the system.

        Overwrites the pipe's ``source`` and ``target`` to match the given
        machine ids, then adds the edge to the graph.
        """
        pipe.source = source_id
        pipe.target = target_id
        self.add_edge(pipe)

    @property
    def pipes(self) -> list[Pipe]:
        """All pipes in the system."""
        return [p for p in self.edges if isinstance(p, Pipe)]

    def __repr__(self) -> str:
        return (
            f"System(machines={len(self.machines)}, pipes={len(self.pipes)})"
        )