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

    @classmethod
    def sand(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Sand item stack."""
        return cls("sand", amount=amount, max_amount=max_amount)

    @classmethod
    def glass(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Glass item stack."""
        return cls("glass", amount=amount, max_amount=max_amount)

    @classmethod
    def glass_pane(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Glass Pane item stack."""
        return cls("glass_pane", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Ore item stack."""
        return cls("copper_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Dust item stack."""
        return cls("copper_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Ingot item stack."""
        return cls("copper_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_cable(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Cable item stack."""
        return cls("copper_cable", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Ore item stack."""
        return cls("tin_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Dust item stack."""
        return cls("tin_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Ingot item stack."""
        return cls("tin_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def gold_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gold Ore item stack."""
        return cls("gold_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def gold_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gold Dust item stack."""
        return cls("gold_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def gold_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gold Ingot item stack."""
        return cls("gold_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def gold_cable(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gold Cable item stack."""
        return cls("gold_cable", amount=amount, max_amount=max_amount)

    @classmethod
    def sticky_resin(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Sticky Resin item stack."""
        return cls("sticky_resin", amount=amount, max_amount=max_amount)

    @classmethod
    def rubber(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Rubber item stack."""
        return cls("rubber", amount=amount, max_amount=max_amount)

    @classmethod
    def insulated_copper_cable(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Insulated Copper Cable item stack."""
        return cls("insulated_copper_cable", amount=amount, max_amount=max_amount)

    @classmethod
    def refined_iron(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Refined Iron item stack."""
        return cls("refined_iron", amount=amount, max_amount=max_amount)

    @classmethod
    def redstone(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Redstone item stack."""
        return cls("redstone", amount=amount, max_amount=max_amount)

    @classmethod
    def electronic_circuit(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Electronic Circuit item stack."""
        return cls("electronic_circuit", amount=amount, max_amount=max_amount)

    @classmethod
    def re_battery(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a RE Battery item stack."""
        return cls("re_battery", amount=amount, max_amount=max_amount)

    @classmethod
    def machine_block(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Machine Block item stack."""
        return cls("machine_block", amount=amount, max_amount=max_amount)

    @classmethod
    def generator(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Generator item stack."""
        return cls("generator", amount=amount, max_amount=max_amount)

    @classmethod
    def solar_panel(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Solar Panel item stack."""
        return cls("solar_panel", amount=amount, max_amount=max_amount)

    @classmethod
    def wood_planks(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Wood Planks item stack."""
        return cls("wood_planks", amount=amount, max_amount=max_amount)

    @classmethod
    def hv_cable(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an HV Cable item stack."""
        return cls("hv_cable", amount=amount, max_amount=max_amount)

    @classmethod
    def lv_transformer(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an LV Transformer item stack."""
        return cls("lv_transformer", amount=amount, max_amount=max_amount)

    @classmethod
    def mv_transformer(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an MV Transformer item stack."""
        return cls("mv_transformer", amount=amount, max_amount=max_amount)

    @classmethod
    def hv_transformer(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an HV Transformer item stack."""
        return cls("hv_transformer", amount=amount, max_amount=max_amount)

    @classmethod
    def low_voltage_solar_array(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Low Voltage Solar Array item stack."""
        return cls("low_voltage_solar_array", amount=amount, max_amount=max_amount)

    @classmethod
    def medium_voltage_solar_array(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Medium Voltage Solar Array item stack."""
        return cls("medium_voltage_solar_array", amount=amount, max_amount=max_amount)

    @classmethod
    def hv_solar_array(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an HV Solar Array item stack."""
        return cls("hv_solar_array", amount=amount, max_amount=max_amount)