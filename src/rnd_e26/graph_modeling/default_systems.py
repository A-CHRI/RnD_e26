"""Preset pipeline classmethods for System."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .chest import Chest
from .item import Item
from .machine import Machine
from .pipe import Pipe

if TYPE_CHECKING:
    from .system import System


class DefaultSystemsMixin:
    """Pre-built automation pipeline templates."""

    @classmethod
    def cobblestone_smelter_line(cls: type[System]) -> System:
        """Create a dual-furnace cobblestone smelting pipeline."""
        s = cls()
        s.add_chest(Chest(is_source=True, items=[Item.cobblestone(64)]))
        s.add_chest(Chest(is_source=False))

        s.add_machine(Machine.electric_furnace())
        s.add_machine(Machine.electric_furnace())

        s.connect(Pipe.cobblestone_transport_pipe(), "source_chest_1", "electric_furnace_1")
        s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_1", "sink_chest_1")
        s.connect(Pipe.cobblestone_transport_pipe(), "source_chest_1", "electric_furnace_2")
        s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_2", "sink_chest_1")
        return s

    @classmethod
    def ore_processing_line(cls: type[System]) -> System:
        """Create a Source(Iron Ore) -> Macerator -> Electric Furnace -> Sink pipeline."""
        s = cls()
        source = Chest(items=[Item.iron_ore(10)], is_source=True)
        mac = Machine.macerator()
        furn = Machine.electric_furnace()
        sink = Chest(is_source=False)

        s.add_chest(source)
        s.add_machine(mac)
        s.add_machine(furn)
        s.add_chest(sink)

        s.connect(Pipe.wooden_transport_pipe(), source.id, mac.id)
        s.connect(Pipe.stone_transport_pipe(), mac.id, furn.id)
        s.connect(Pipe.stone_transport_pipe(), furn.id, sink.id)
        return s