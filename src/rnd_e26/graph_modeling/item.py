from __future__ import annotations

from typing import Any


class Item:
    """A Minecraft item stack.

    Attributes:
        id: Internal item identifier (e.g. ``"iron_ore"``).
        amount: Stack size / quantity.
    """

    def __init__(self, id: str, amount: int = 1, max_amount: int = 64) -> None:
        self.id = id
        self.amount = amount
        self.max_amount = max_amount

    def __repr__(self) -> str:
        return f"Item(id={self.id!r}, amount={self.amount})"

    @property
    def is_full(self) -> bool:
        """Check if this item stack has reached its maximum amount."""
        return self.amount >= self.max_amount

    @property
    def space(self) -> int:
        """Available space remaining in this stack before reaching max_amount."""
        return max(0, self.max_amount - self.amount)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return self.id == other.id and self.amount == other.amount

    def __hash__(self) -> int:
        return hash((self.id, self.amount))