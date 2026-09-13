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
    # Simulation
    # ------------------------------------------------------------------

    def simulate(self, seconds: float) -> dict[str, Any]:
        """Run the system for *seconds* of game time (20 ticks/s).

        Returns a summary dict with keys:

        - ``ticks`` – total ticks simulated.
        - ``seconds`` – wall-clock seconds simulated.
        - ``sinks`` – ``{chest_id: [Item, …]}`` for every sink chest.
        - ``machines`` – per-machine snapshot of buffer contents.
        """
        total_ticks = int(seconds * TICKS_PER_SECOND)

        for _ in range(total_ticks):
            self._sim_tick()

        # Build result summary
        sinks: dict[str, list[Item]] = {}
        for chest in self.chests:
            if not chest.is_source:
                sinks[chest.id] = list(chest.items)

        machine_snapshots: dict[str, dict[str, Any]] = {}
        for m in self.machines:
            machine_snapshots[m.id] = {
                "input_buffer": list(m.input_buffer),
                "output_buffer": list(m.output_buffer),
                "input_slots": m.num_input_slots,
                "output_slots": m.num_output_slots,
                "processing": m._processing_ticks_remaining > 0,
            }

        return {
            "ticks": total_ticks,
            "seconds": seconds,
            "sinks": sinks,
            "machines": machine_snapshots,
        }

    def _sim_tick(self) -> None:
        """Execute a single simulation tick.

        Order of operations:

        1. **Transport** – each pipe moves one item from its source's
           output to its target's input. Successfully transporting pipes
           are moved to the back of the edge map for round-robin distribution.
        2. **Process** – each machine ticks its internal state.
        """
        # Phase 1: Transport items through pipes (snapshot copy to allow reordering)
        for pipe in list(self.pipes):
            src = self.get_node(pipe.source)
            tgt = self.get_node(pipe.target)
            if pipe.transport(src, tgt):
                key = (pipe.source, pipe.target)
                if key in self.edge_map:
                    self.edge_map[key] = self.edge_map.pop(key)

        # Phase 2: Tick every machine
        for machine in self.machines:
            machine.tick()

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

    # Convenience aliases
    visualize = illustrate
    plot = illustrate
    draw = illustrate