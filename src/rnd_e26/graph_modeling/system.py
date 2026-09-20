"""System class – a simulatable Graph of Machines connected by Pipes."""

from __future__ import annotations

from typing import Any

from .base_graph.graph import Graph
from .chest import Chest
from .item import Item
from .machine import Machine
from .metric_mixin import WorkingStatus
from .pipe import Pipe
from .default_systems import DefaultSystemsMixin
from ..minecraft_data import TICKS_PER_SECOND


class System(Graph, DefaultSystemsMixin):
    """A system of IC2 Machines connected by BuildCraft Pipes.

    Supports discrete-tick simulation via :meth:`simulate`.
    """

    def __init__(self, bottleneck_threshold: float = 0.05) -> None:
        self.flag_throughput = False
        self.flag_utilization = False
        self.flag_working_status = False
        self.bottleneck_threshold = bottleneck_threshold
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
        status_legend: bool = True,
        status_color_mode: str = "card",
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
            status_legend: Whether to display a legend explaining working status colors.
            status_color_mode: How working status colors are applied: "card" (background & border) or "border" (border only).

        Returns:
            The matplotlib Axes containing the illustration.
        """
        self.compute_throughput()
        self.compute_utilization()
        self.compute_working_status()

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
            status_legend=status_legend,
            status_color_mode=status_color_mode,
        )

    # ------------------------------------------------------------------
    # Compute performance metrics
    # ------------------------------------------------------------------

    def compute_throughput(self, object: Pipe | Machine | Chest | None = None) -> float:
        """
        Compute the throughput of the system. This done by recursively computing the throughput for the sink chest
        """
        if object is None:
            for node in self.nodes:
                node.computed_throughput = None
            for edge in self.edges:
                edge.computed_throughput = None
            sink = [c for c in self.chests if not c.is_source][0]
            object = sink

        if isinstance(object, Chest):
            # If the chest is a source, return 1 item/tick
            if object.is_source:
                return float("inf") # infinity

            else:
                inputs = [p for p in self.pipes if p.target == object.id]
                items_per_tick = sum([self.compute_throughput(p) for p in inputs])
                self.flag_throughput = True
                object.computed_throughput = items_per_tick
                self.computed_throughput = TICKS_PER_SECOND * items_per_tick
                return TICKS_PER_SECOND * items_per_tick

        if object.computed_throughput is not None:
            return object.computed_throughput

        if isinstance(object, Pipe):
            input = [m for m in self.machines + self.chests if object.source == m.id][0]
            outgoing_pipes = [p for p in self.pipes if p.source == input.id]
            object_throughput = min(self.compute_throughput(input) / len(outgoing_pipes), 1)
            object.computed_throughput = object_throughput
            return object_throughput

        if isinstance(object, Machine):
            input = [p for p in self.pipes if p.target == object.id]
            theoretical_max = 1 if object.duration_ticks == 0 else 1 / object.duration_ticks
            object_throughput = min(theoretical_max, sum([self.compute_throughput(p) for p in input]))
            object.computed_throughput = object_throughput
            return object_throughput

        raise Exception(f"Object {object} is not a Pipe, Machine or Chest.")

    def compute_utilization(self) -> None:
        if not self.flag_throughput:
            raise Exception(f"System has not computed throughput yet.")

        for m in self.machines:
            t_max = 1 if m.duration_ticks == 0 else 1 / m.duration_ticks
            utilization = m.computed_throughput / t_max
            m.computed_utilization = utilization

        for p in self.pipes:
            p.computed_utilization = p.computed_throughput / 1.0

        self.flag_utilization = True

    def compute_working_status(self) -> None:
        if not self.flag_throughput:
            raise Exception(f"System has not computed throughput yet.")

        for m in self.machines:
            inputs = [p for p in self.pipes if p.target == m.id]
            t_input = sum([p.computed_throughput or 0.0 for p in inputs])

            max_throughput = 1.0 if m.duration_ticks == 0 else 1.0 / m.duration_ticks
            diff = max_throughput - t_input

            # Check for flow abnormality
            if abs(diff) > self.bottleneck_threshold * t_input:
                if diff < 0:  # Congestion
                    m.working_status = WorkingStatus.Congested

                elif diff > 0:  # Starvation
                    m.working_status = WorkingStatus.Starved

            else:
                m.working_status = WorkingStatus.Fine

            m.detected_bottleneck = m.working_status

        for p in self.pipes:
            p.working_status = WorkingStatus.Fine
            p.detected_bottleneck = WorkingStatus.Fine

        self.flag_working_status = True






