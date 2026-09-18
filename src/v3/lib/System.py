from __future__ import annotations

from .Graph import Graph
from .Machine import Machine
from .Buffer import Buffer

class System(Graph):
    """A system representation"""

    def __init__(self):
        super().__init__()

    # ------------------------------------------------------------------
    # Machine operations
    # ------------------------------------------------------------------

    def add_machine(self, machine: Machine) -> None:
        """Add a machine to the system"""
        self.add_node(machine)

    def remove_machine(self, machine_id: str) -> Machine:
        """Remove a machine from the system"""
        return self.remove_node(machine_id)

    def get_machine(self, machine_id: str) -> Machine:
        """Return a machine from the system"""
        return self.get_node(machine_id)

    @property
    def machines(self) -> list[Machine]:
        """Return a list of all tasks in the system"""
        return list(self.nodes)

    # ------------------------------------------------------------------
    # Buffer operations
    # ------------------------------------------------------------------

    def add_buffer(self, buffer: Buffer) -> None:
        """Add a buffer between two machines"""
        self.add_edge(buffer)

    def remove_buffer(self, source_id: str, target_id: str) -> Buffer:
        """Remove the buffer between two machines"""
        return self.remove_edge(source_id, target_id)

    @property
    def buffers(self) -> list[Buffer]:
        """Return all buffers in the system"""
        return list(self.edges)