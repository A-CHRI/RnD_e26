"""Pipe class – a graph Edge representing a BuildCraft transport pipe."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .base_graph.edge import Edge

# Directory containing the pipe JSON data files.
_DATA_DIR = Path(__file__).resolve().parent.parent / "minecraft_data" / "buildcraft_pipes"


class Pipe(Edge):
    """A BuildCraft transport pipe modeled as a graph Edge.

    In addition to the base ``Edge`` attributes (``source``, ``target``,
    ``weight``), a Pipe carries the data loaded from its JSON spec.

    Each factory classmethod auto-generates a unique pipe_id (e.g.
    ``"stone_transport_pipe_1"``) unless an explicit *id* is provided.

    Attributes:
        pipe_id: Unique identifier for this pipe instance.
        name: Human-readable pipe name.
        pipe_type: Transport category (e.g. ``"item_transport"``).
        role: Functional role (e.g. ``"conduit"``, ``"extraction"``).
        speed: Item travel speed in blocks / tick.
        raw: The full raw JSON dict.
    """

    # Per-type instance counter for generating unique ids.
    _counters: dict[str, int] = {}

    def __init__(
        self,
        data: dict[str, Any],
        source: str = "",
        target: str = "",
        id: str | None = None,
    ) -> None:
        # Use travel speed as the edge weight (lower = slower).
        speed = data.get("item_travel_speed_blocks_per_tick", 0.01)
        super().__init__(source=source, target=target, weight=speed)

        base_id = data["id"]
        if id is None:
            Pipe._counters[base_id] = Pipe._counters.get(base_id, 0) + 1
            id = f"{base_id}_{Pipe._counters[base_id]}"

        self.pipe_id: str = id
        self.name: str = data["name"]
        self.pipe_type: str = data.get("type", "")
        self.role: str = data.get("role", "")
        self.speed: float = speed
        self.raw: dict[str, Any] = data

    def __repr__(self) -> str:
        return (
            f"Pipe(pipe_id={self.pipe_id!r}, "
            f"source={self.source!r}, target={self.target!r}, "
            f"speed={self.speed})"
        )

    # ------------------------------------------------------------------
    # Transport
    # ------------------------------------------------------------------

    def transport(self, src: Any, tgt: Any) -> bool:
        """Move one item from *src* to *tgt* along this pipe, respecting slots and max stack size.

        Args:
            src: The source Node (e.g. Chest or Machine).
            tgt: The target Node (e.g. Chest or Machine).

        Returns:
            True if an item was successfully transported, False otherwise.
        """
        from .chest import Chest
        from .item import Item
        from .machine import Machine

        # 1. Determine candidate item from source
        item_candidate: Item | None = None
        src_slot = None

        if isinstance(src, Chest):
            for slot in src.slots:
                if not slot.is_empty and slot.item is not None:
                    src_slot = slot
                    item_candidate = Item(slot.item.id, 1, slot.item.max_amount)
                    break

        elif isinstance(src, Machine):
            for slot in src.output_slots:
                if not slot.is_empty and slot.item is not None:
                    src_slot = slot
                    item_candidate = Item(slot.item.id, 1, slot.item.max_amount)
                    break

        if item_candidate is None or src_slot is None:
            return False

        # 2. Try to deliver to target
        accepted = False
        if isinstance(tgt, Machine):
            if tgt.can_accept_input(item_candidate):
                tgt.add_input(item_candidate)
                accepted = True
        elif isinstance(tgt, Chest):
            if tgt.can_accept(item_candidate):
                tgt.add_item(item_candidate)
                accepted = True

        # 3. Consume from source if delivered and not an infinite source
        if accepted:
            if isinstance(src, Chest) and src.is_source:
                pass  # Infinite source does not deplete
            else:
                src_slot.take(1)
            return True

        return False

    _transport = transport

    # ------------------------------------------------------------------
    # Generic loader
    # ------------------------------------------------------------------

    @classmethod
    def _load(
        cls,
        filename: str,
        source: str = "",
        target: str = "",
        id: str | None = None,
    ) -> Pipe:
        """Load a Pipe from a JSON file in the data directory."""
        path = _DATA_DIR / filename
        with open(path) as f:
            return cls(json.load(f), source=source, target=target, id=id)

    # ------------------------------------------------------------------
    # Factory classmethods – one per pipe JSON file
    # ------------------------------------------------------------------

    @classmethod
    def wooden_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create a Wooden Transport Pipe."""
        return cls._load(
            "ic2_pipes_wooden_transport_pipe.json", source, target, id
        )

    @classmethod
    def cobblestone_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create a Cobblestone Transport Pipe."""
        return cls._load(
            "ic2_pipes_cobblestone_transport_pipe.json", source, target, id
        )

    @classmethod
    def stone_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create a Stone Transport Pipe."""
        return cls._load(
            "ic2_pipes_stone_transport_pipe.json", source, target, id
        )

    @classmethod
    def iron_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create an Iron Transport Pipe."""
        return cls._load(
            "ic2_pipes_iron_transport_pipe.json", source, target, id
        )

    @classmethod
    def golden_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create a Golden Transport Pipe."""
        return cls._load(
            "ic2_pipes_golden_transport_pipe.json", source, target, id
        )

    @classmethod
    def diamond_transport_pipe(
        cls, source: str = "", target: str = "", id: str | None = None
    ) -> Pipe:
        """Create a Diamond Transport Pipe."""
        return cls._load(
            "ic2_pipes_diamond_transport_pipe.json", source, target, id
        )