"""System class – a simulatable Graph of Machines connected by Pipes."""

from __future__ import annotations

from typing import Any

from .base_graph.graph import Graph
from .chest import Chest
from .item import Item
from .machine import Machine
from .pipe import Pipe
from .default_systems import DefaultSystemsMixin

TICKS_PER_SECOND = 20


class System(Graph, DefaultSystemsMixin):
    """A system of IC2 Machines connected by BuildCraft Pipes.

    Supports discrete-tick simulation via :meth:`simulate`.
    """

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Convenience accessors
    # ------------------------------------------------------------------

    def add_machine(self, machine: Machine) -> None:
        """Add a Machine node to the system."""
        self.add_node(machine)

    def add_chest(self, chest: Chest) -> None:
        """Add a Chest (source or sink) to the system."""
        self.add_node(chest)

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

    @property
    def chests(self) -> list[Chest]:
        """All chests in the system."""
        return [c for c in self.nodes if isinstance(c, Chest)]

    def connect(self, pipe: Pipe, source_id: str, target_id: str) -> None:
        """Wire a Pipe between two nodes already in the system.

        Overwrites the pipe's ``source`` and ``target`` to match the
        given node ids, then adds the edge to the graph.
        """
        pipe.source = source_id
        pipe.target = target_id
        self.add_edge(pipe)

    @property
    def pipes(self) -> list[Pipe]:
        """All pipes in the system."""
        return [p for p in self.edges if isinstance(p, Pipe)]

    # ------------------------------------------------------------------
    # Internal transport helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"System(machines={len(self.machines)}, "
            f"chests={len(self.chests)}, pipes={len(self.pipes)})"
        )

    # ------------------------------------------------------------------
    # Visualization
    # ------------------------------------------------------------------

    def illustrate(
        self,
        save_path: str | Any = None,
        show: bool = True,
        ax: Any = None,
        figsize: tuple[float, float] | None = None,
        title: str | None = None,
        layout: str = "auto",
        node_details: bool = True,
    ) -> Any:
        """Illustrate the system graph using matplotlib.

        Args:
            save_path: Optional file path to save the rendered figure.
            show: Whether to call ``plt.show()``. Defaults to True.
            ax: Optional existing matplotlib Axes to draw onto.
            figsize: Figure size when creating a new plot. If None,
                automatically computed to encompass the system size.
            title: Optional custom plot title.
            layout: Layout algorithm: "auto", "star", "radial", "hierarchical", "spring", or "circular".
            node_details: Whether to display operational details in node boxes.

        Returns:
            The matplotlib Axes containing the illustration.
        """
        from .visualization import draw_system

        return draw_system(
            self,
            save_path=save_path,
            show=show,
            ax=ax,
            figsize=figsize,
            title=title,
            layout=layout,
            node_details=node_details,
        )

    # ------------------------------------------------------------------
    # Compute performance metrics
    # ------------------------------------------------------------------

    def compute_throughput(self, machine_id: str) -> float:
        input = [p for p in self.pipes if p.target == machine_id] # List of inputs

        throughput_in = np.sum([p.throughput for p in input]) # Sum


    # Convenience aliases
    visualize = illustrate
    plot = illustrate
    draw = illustrate