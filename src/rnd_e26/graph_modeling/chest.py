"""Chest class – a source or sink inventory node with 27 item slots."""

from __future__ import annotations

from .base_graph.node import Node
from .item import Item
from .item_slot import ItemSlot
from .metric_mixin import MetricMixin


class Chest(Node, MetricMixin):
    """An inventory node that acts as a source or sink in a System.

    A Minecraft chest contains exactly 27 item slots.

    A **source** chest provides a supply of items.
    items (like a creative-mode chest). A **sink** chest simply
    accumulates items across its 27 slots.

    Attributes:
        slots: List of exactly 27 ItemSlot objects.
        is_source: ``True`` for a supply source, ``False``
            for a collection sink.
    """

    _source_counter: int = 0
    _sink_counter: int = 0

    def __init__(
        self,
        items: list[Item] | None = None,
        is_source: bool = True,
        id: str | None = None,
    ) -> None:
        if id is None:
            if is_source:
                Chest._source_counter += 1
                id = f"source_chest_{Chest._source_counter}"
            else:
                Chest._sink_counter += 1
                id = f"sink_chest_{Chest._sink_counter}"

        label = "Source Chest" if is_source else "Sink Chest"
        super().__init__(id=id, label=label)

        self.slots: list[ItemSlot] = [ItemSlot() for _ in range(500)]
        self.is_source: bool = is_source

        if items:
            for it in items:
                self.add_item(Item(it.id, it.amount, it.max_amount))

    @property
    def items(self) -> list[Item]:
        """All non-empty Item stacks currently stored in this chest."""
        return [slot.item for slot in self.slots if not slot.is_empty and slot.item is not None]

    @property
    def input_slots(self) -> list[ItemSlot]:
        """All inventory slots accessible for input."""
        return self.slots

    @property
    def output_slots(self) -> list[ItemSlot]:
        """All inventory slots accessible for extraction."""
        return self.slots

    def can_accept(self, item: Item) -> bool:
        """Check if any slot in the chest can accept this item."""
        return any(slot.can_accept(item) for slot in self.slots)

    def can_accept_input(self, item: Item) -> bool:
        """Alias for can_accept."""
        return self.can_accept(item)

    def add_input(self, item: Item) -> int:
        """Alias for add_item."""
        return self.add_item(item)

    def add_item(self, item: Item) -> int:
        """Add item to this chest across its 27 slots, stacking into existing stacks first.

        Returns the number of items successfully added.
        """
        initial_amount = item.amount

        # 1. Try to stack with existing matching slots
        for slot in self.slots:
            if not slot.is_empty and slot.item is not None and slot.item.id == item.id:
                slot.add(item)
                if item.amount <= 0:
                    return initial_amount

        # 2. Place into empty slots
        for slot in self.slots:
            if slot.is_empty:
                slot.add(item)
                if item.amount <= 0:
                    return initial_amount

        return initial_amount - item.amount

    def __repr__(self) -> str:
        return f"Chest(id={self.id!r}, is_source={self.is_source}, items={len(self.items)})"

