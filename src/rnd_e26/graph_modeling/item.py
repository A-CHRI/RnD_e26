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

    # ------------------------------------------------------------------
    # Crushed Ores (IC2 Experimental ore processing chain)
    # ------------------------------------------------------------------

    @classmethod
    def crushed_iron_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Iron Ore item stack."""
        return cls("crushed_iron_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def crushed_copper_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Copper Ore item stack."""
        return cls("crushed_copper_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def crushed_tin_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Tin Ore item stack."""
        return cls("crushed_tin_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def crushed_gold_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Gold Ore item stack."""
        return cls("crushed_gold_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def crushed_lead_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Lead Ore item stack."""
        return cls("crushed_lead_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def crushed_uranium_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Crushed Uranium Ore item stack."""
        return cls("crushed_uranium_ore", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Purified Crushed Ores
    # ------------------------------------------------------------------

    @classmethod
    def purified_crushed_iron_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Iron Ore item stack."""
        return cls("purified_crushed_iron_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def purified_crushed_copper_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Copper Ore item stack."""
        return cls("purified_crushed_copper_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def purified_crushed_tin_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Tin Ore item stack."""
        return cls("purified_crushed_tin_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def purified_crushed_gold_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Gold Ore item stack."""
        return cls("purified_crushed_gold_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def purified_crushed_lead_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Lead Ore item stack."""
        return cls("purified_crushed_lead_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def purified_crushed_uranium_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Purified Crushed Uranium Ore item stack."""
        return cls("purified_crushed_uranium_ore", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Tiny Dust Piles
    # ------------------------------------------------------------------

    @classmethod
    def tiny_pile_iron_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Iron Dust item stack."""
        return cls("tiny_pile_iron_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_copper_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Copper Dust item stack."""
        return cls("tiny_pile_copper_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_tin_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Tin Dust item stack."""
        return cls("tiny_pile_tin_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_gold_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Gold Dust item stack."""
        return cls("tiny_pile_gold_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_lead_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Lead Dust item stack."""
        return cls("tiny_pile_lead_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_silver_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Silver Dust item stack."""
        return cls("tiny_pile_silver_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_uranium_235(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Uranium 235 item stack."""
        return cls("tiny_pile_uranium_235", amount=amount, max_amount=max_amount)

    @classmethod
    def tiny_pile_uranium_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tiny Pile of Uranium Dust item stack."""
        return cls("tiny_pile_uranium_dust", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # New Metals & Dusts (Lead, Bronze, Silver, Uranium)
    # ------------------------------------------------------------------

    @classmethod
    def lead_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lead Ore item stack."""
        return cls("lead_ore", amount=amount, max_amount=max_amount)

    @classmethod
    def lead_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lead Dust item stack."""
        return cls("lead_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def lead_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lead Ingot item stack."""
        return cls("lead_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def bronze_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bronze Dust item stack."""
        return cls("bronze_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def bronze_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bronze Ingot item stack."""
        return cls("bronze_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def silver_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Silver Dust item stack."""
        return cls("silver_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def silver_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Silver Ingot item stack."""
        return cls("silver_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def uranium_ore(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Uranium Ore item stack."""
        return cls("uranium_ore", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Plates
    # ------------------------------------------------------------------

    @classmethod
    def iron_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Plate item stack."""
        return cls("iron_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Plate item stack."""
        return cls("copper_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Plate item stack."""
        return cls("tin_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def gold_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Gold Plate item stack."""
        return cls("gold_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def bronze_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bronze Plate item stack."""
        return cls("bronze_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def lead_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lead Plate item stack."""
        return cls("lead_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def refined_iron_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Refined Iron Plate item stack."""
        return cls("refined_iron_plate", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Item Casings
    # ------------------------------------------------------------------

    @classmethod
    def iron_item_casing(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Item Casing item stack."""
        return cls("iron_item_casing", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_item_casing(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Item Casing item stack."""
        return cls("tin_item_casing", amount=amount, max_amount=max_amount)

    @classmethod
    def copper_item_casing(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Copper Item Casing item stack."""
        return cls("copper_item_casing", amount=amount, max_amount=max_amount)

    @classmethod
    def bronze_item_casing(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bronze Item Casing item stack."""
        return cls("bronze_item_casing", amount=amount, max_amount=max_amount)

    @classmethod
    def lead_item_casing(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lead Item Casing item stack."""
        return cls("lead_item_casing", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Nuclear Materials
    # ------------------------------------------------------------------

    @classmethod
    def uranium_235(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Uranium 235 item stack."""
        return cls("uranium_235", amount=amount, max_amount=max_amount)

    @classmethod
    def uranium_238(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Uranium 238 item stack."""
        return cls("uranium_238", amount=amount, max_amount=max_amount)

    @classmethod
    def empty_fuel_rod(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Empty Fuel Rod item stack."""
        return cls("empty_fuel_rod", amount=amount, max_amount=max_amount)

    @classmethod
    def fuel_rod_uranium(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Fuel Rod (Uranium) item stack."""
        return cls("fuel_rod_uranium", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Advanced Materials
    # ------------------------------------------------------------------

    @classmethod
    def carbon_fiber(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Carbon Fiber item stack."""
        return cls("carbon_fiber", amount=amount, max_amount=max_amount)

    @classmethod
    def carbon_mesh(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Carbon Mesh item stack."""
        return cls("carbon_mesh", amount=amount, max_amount=max_amount)

    @classmethod
    def carbon_plate(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Carbon Plate item stack."""
        return cls("carbon_plate", amount=amount, max_amount=max_amount)

    @classmethod
    def mixed_metal_ingot(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Mixed Metal Ingot item stack."""
        return cls("mixed_metal_ingot", amount=amount, max_amount=max_amount)

    @classmethod
    def advanced_alloy(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Advanced Alloy item stack."""
        return cls("advanced_alloy", amount=amount, max_amount=max_amount)

    @classmethod
    def advanced_machine_block(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Advanced Machine Block item stack."""
        return cls("advanced_machine_block", amount=amount, max_amount=max_amount)

    @classmethod
    def composite_armor(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Composite Armor item stack."""
        return cls("composite_armor", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Food & Canning
    # ------------------------------------------------------------------

    @classmethod
    def tin_can(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Can item stack."""
        return cls("tin_can", amount=amount, max_amount=max_amount)

    @classmethod
    def canned_food(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Canned Food item stack."""
        return cls("canned_food", amount=amount, max_amount=max_amount)

    @classmethod
    def filled_tin_can(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Filled Tin Can item stack."""
        return cls("filled_tin_can", amount=amount, max_amount=max_amount)

    @classmethod
    def cooked_beef(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Cooked Beef item stack."""
        return cls("cooked_beef", amount=amount, max_amount=max_amount)

    @classmethod
    def cooked_porkchop(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Cooked Porkchop item stack."""
        return cls("cooked_porkchop", amount=amount, max_amount=max_amount)

    @classmethod
    def bread(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bread item stack."""
        return cls("bread", amount=amount, max_amount=max_amount)

    @classmethod
    def cooked_chicken(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Cooked Chicken item stack."""
        return cls("cooked_chicken", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Cells & Fluids
    # ------------------------------------------------------------------

    @classmethod
    def empty_cell(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Empty Cell item stack."""
        return cls("empty_cell", amount=amount, max_amount=max_amount)

    @classmethod
    def coolant_cell(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Coolant Cell item stack."""
        return cls("coolant_cell", amount=amount, max_amount=max_amount)

    @classmethod
    def lapis_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Lapis Dust item stack."""
        return cls("lapis_dust", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Construction & Misc
    # ------------------------------------------------------------------

    @classmethod
    def cf_powder(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a CF Powder item stack."""
        return cls("cf_powder", amount=amount, max_amount=max_amount)

    @classmethod
    def cf_sprayer(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a CF Sprayer item stack."""
        return cls("cf_sprayer", amount=amount, max_amount=max_amount)

    @classmethod
    def cf_sprayer_loaded(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a CF Sprayer (Loaded) item stack."""
        return cls("cf_sprayer_loaded", amount=amount, max_amount=max_amount)

    @classmethod
    def rubber_sheet(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Rubber Sheet item stack."""
        return cls("rubber_sheet", amount=amount, max_amount=max_amount)

    @classmethod
    def iron_fence(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Iron Fence item stack."""
        return cls("iron_fence", amount=amount, max_amount=max_amount)

    @classmethod
    def stone_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Stone Dust item stack."""
        return cls("stone_dust", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Scrap & Recycling
    # ------------------------------------------------------------------

    @classmethod
    def scrap(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Scrap item stack."""
        return cls("scrap", amount=amount, max_amount=max_amount)

    @classmethod
    def scrap_box(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Scrap Box item stack."""
        return cls("scrap_box", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Biomass & Organic
    # ------------------------------------------------------------------

    @classmethod
    def plantball(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Plantball item stack."""
        return cls("plantball", amount=amount, max_amount=max_amount)

    @classmethod
    def bio_chaff(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bio Chaff item stack."""
        return cls("bio_chaff", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Building Materials & Natural
    # ------------------------------------------------------------------

    @classmethod
    def sandstone(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Sandstone item stack."""
        return cls("sandstone", amount=amount, max_amount=max_amount)

    @classmethod
    def obsidian(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Obsidian item stack."""
        return cls("obsidian", amount=amount, max_amount=max_amount)

    @classmethod
    def obsidian_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Obsidian Dust item stack."""
        return cls("obsidian_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def clay_block(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Clay Block item stack."""
        return cls("clay_block", amount=amount, max_amount=max_amount)

    @classmethod
    def clay_dust(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Clay Dust item stack."""
        return cls("clay_dust", amount=amount, max_amount=max_amount)

    @classmethod
    def clay_ball(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Clay Ball item stack."""
        return cls("clay_ball", amount=amount, max_amount=max_amount)

    @classmethod
    def brick(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Brick item stack."""
        return cls("brick", amount=amount, max_amount=max_amount)

    @classmethod
    def snowball(cls, amount: int = 1, max_amount: int = 16) -> Item:
        """Create a Snowball item stack."""
        return cls("snowball", amount=amount, max_amount=max_amount)

    @classmethod
    def ice(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an Ice item stack."""
        return cls("ice", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Vanilla Items (used in recipes but previously missing)
    # ------------------------------------------------------------------

    @classmethod
    def bone(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bone item stack."""
        return cls("bone", amount=amount, max_amount=max_amount)

    @classmethod
    def bone_meal(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Bone Meal item stack."""
        return cls("bone_meal", amount=amount, max_amount=max_amount)

    @classmethod
    def blaze_rod(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Blaze Rod item stack."""
        return cls("blaze_rod", amount=amount, max_amount=max_amount)

    @classmethod
    def blaze_powder(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Blaze Powder item stack."""
        return cls("blaze_powder", amount=amount, max_amount=max_amount)

    @classmethod
    def piston(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Piston item stack."""
        return cls("piston", amount=amount, max_amount=max_amount)

    @classmethod
    def sticky_piston(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Sticky Piston item stack."""
        return cls("sticky_piston", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # IC2 Misc Items
    # ------------------------------------------------------------------

    @classmethod
    def rubber_wood(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Rubber Wood item stack."""
        return cls("rubber_wood", amount=amount, max_amount=max_amount)

    @classmethod
    def rubber_sapling(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Rubber Sapling item stack."""
        return cls("rubber_sapling", amount=amount, max_amount=max_amount)

    @classmethod
    def rubber_boots(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Rubber Boots item stack."""
        return cls("rubber_boots", amount=amount, max_amount=max_amount)

    @classmethod
    def fuel_can(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Fuel Can item stack."""
        return cls("fuel_can", amount=amount, max_amount=max_amount)

    @classmethod
    def biofuel_can(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Biofuel Can item stack."""
        return cls("biofuel_can", amount=amount, max_amount=max_amount)

    # ------------------------------------------------------------------
    # Energy Storage & Tools
    # ------------------------------------------------------------------

    @classmethod
    def batbox(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a BatBox item stack."""
        return cls("batbox", amount=amount, max_amount=max_amount)

    @classmethod
    def mfsu(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create an MFSU item stack."""
        return cls("mfsu", amount=amount, max_amount=max_amount)

    @classmethod
    def mining_drill(cls, amount: int = 1, max_amount: int = 1) -> Item:
        """Create a Mining Drill item stack."""
        return cls("mining_drill", amount=amount, max_amount=max_amount)

    @classmethod
    def tin_cable(cls, amount: int = 1, max_amount: int = 64) -> Item:
        """Create a Tin Cable item stack."""
        return cls("tin_cable", amount=amount, max_amount=max_amount)