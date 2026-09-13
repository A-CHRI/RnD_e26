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

    # ------------------------------------------------------------------
    # Factory classmethods for common items
    # ------------------------------------------------------------------

    @classmethod
    def cobblestone(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Cobblestone item stack."""
        return cls("cobblestone", amount=amount, max_amount=max_amount)

    @classmethod
    def stone(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Stone item stack."""
        return cls("stone", amount=amount, max_amount=max_amount)

    @classmethod
    def gravel(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gravel item stack."""
        return cls("gravel", amount=amount, max_amount=max_amount)

    @classmethod
    def flint(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Flint item stack."""
        return cls("flint", amount=amount, max_amount=max_amount)

    @classmethod
    def iron_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Ore item stack."""
        return cls("iron_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def iron_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Dust item stack."""
        return cls("iron_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def iron_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Ingot item stack."""
        return cls("iron_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def coal(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Coal item stack."""
        return cls("coal", amount=amount, max_amount=max_amount)

    @classmethod
    def coal_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Coal Dust item stack."""
        return cls("coal_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def coal_ball(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Coal Ball item stack."""
        return cls("coal_ball", amount=amount, max_amount=max_amount)

    @classmethod
    def compressed_coal_ball(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Compressed Coal Ball item stack."""
        return cls("compressed_coal_ball", amount=amount, max_amount=max_amount)

    @classmethod
    def coal_chunk(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Coal Chunk item stack."""
        return cls("coal_chunk", amount=amount, max_amount=max_amount)

    @classmethod
    def industrial_diamond(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Industrial Diamond item stack."""
        return cls("industrial_diamond", amount=amount, max_amount=max_amount)