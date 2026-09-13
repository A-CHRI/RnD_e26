"""ItemSlot class – represents an inventory slot holding an Item stack."""

from __future__ import annotations

from typing import Any
from .item import Item


class ItemSlot:
    """An inventory slot that can hold at most one Item stack up to its max_amount.

    Attributes:
        item: The Item stack currently in this slot, or None if empty.
    """

    def __init__(self, item: Item | None = None) -> None:
        self.item: Item | None = item

    @property
    def is_empty(self) -> bool:
        """Whether this slot is empty."""
        return self.item is None or self.item.amount <= 0

    @property
    def is_full(self) -> bool:
        """Whether this slot has reached the maximum stack size for its item."""
        if self.is_empty or self.item is None:
            return False
        return self.item.amount >= self.item.max_amount

    @property
    def space(self) -> int:
        """Available space remaining in this slot."""
        if self.is_empty or self.item is None:
            return 64
        return max(0, self.item.max_amount - self.item.amount)

    def can_accept(self, item: Item) -> bool:
        """Check if this slot can accept at least 1 count of the given item."""
        if item.amount < 0:
            return False
        if self.is_empty or self.item is None:
            return True
        return self.item.id == item.id and not self.is_full

    def add(self, item: Item) -> int:
        """Add as much of item as possible into this slot.

        Returns the number of items successfully added, and decrements item.amount.
        """
        if item.amount <= 0:
            return 0

        if self.is_empty:
            to_add = min(item.amount, item.max_amount)
            self.item = Item(item.id, to_add, item.max_amount)
            item.amount -= to_add
            return to_add

        if self.item.id == item.id:
            available = self.item.max_amount - self.item.amount
            if available <= 0:
                return 0
            to_add = min(item.amount, available)
            self.item.amount += to_add
            item.amount -= to_add
            return to_add

        return 0

    def take(self, amount: int = 1) -> Item | None:
        """Take up to amount items from this slot.

        Returns a new Item stack with the taken amount, or None if empty.
        """
        if self.is_empty or self.item is None or amount <= 0:
            return None

        taken_amount = min(self.item.amount, amount)
        taken_item = Item(self.item.id, taken_amount, self.item.max_amount)
        self.item.amount -= taken_amount

        if self.item.amount <= 0:
            self.item = None

        return taken_item

    def clear(self) -> None:
        """Empty this slot."""
        self.item = None

    def __repr__(self) -> str:
        if self.is_empty:
            return "ItemSlot(empty)"
        return f"ItemSlot({self.item})"

    def __bool__(self) -> bool:
        return not self.is_empty
