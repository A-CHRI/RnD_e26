
from .system import System
from resources.config import TICKS_PER_SECOND


class Simulation:
    """
    Simulation wrapper class, allowing for full system simulations
    """
    def __init__(self, seconds: int, system: System):
        self.seconds = seconds
        self.system = system

    def simulate(self) -> dict[str, any]:
        """Run the system for *seconds* of game time (20 ticks/s).

        Returns a summary dict with keys:

        - ``ticks`` – total ticks simulated.
        - ``seconds`` – wall-clock seconds simulated.
        - ``sinks`` – ``{chest_id: [Item, …]}`` for every sink chest.
        - ``machines`` – per-machine snapshot of buffer contents.
        """
        total_ticks = int(self.seconds * TICKS_PER_SECOND)

        for _ in range(total_ticks):
            self._sim_tick()

        # Build result summary
        sinks: dict[str, list[Item]] = {}
        for chest in self.system.chests:
            if not chest.is_source:
                sinks[chest.id] = list(chest.items)

        machine_snapshots: dict[str, dict[str, Any]] = {}
        for m in self.system.machines:
            machine_snapshots[m.id] = {
                "input_buffer": list(m.input_buffer),
                "output_buffer": list(m.output_buffer),
                "input_slots": m.num_input_slots,
                "output_slots": m.num_output_slots,
                "processing": m._processing_ticks_remaining > 0,
            }

        return {
            "ticks": total_ticks,
            "seconds": self.seconds,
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
        for pipe in list(self.system.pipes):
            src = self.system.get_node(pipe.source)
            tgt = self.system.get_node(pipe.target)
            if pipe.transport(src, tgt):
                key = (pipe.source, pipe.target)
                if key in self.system.edge_map:
                    self.system.edge_map[key] = self.system.edge_map.pop(key)

        # Phase 2: Tick every machine
        for machine in self.system.machines:
            machine.tick()


