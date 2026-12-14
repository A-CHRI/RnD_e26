from dataclasses import dataclass

@dataclass
class Item:
    def __init__(self, id: str):
        self.id: str = id

    def __eq__(self, other):
        return self.id == other.id

    @classmethod
    def coal_dust(cls):
        return Item("coal_dust")
        
    @classmethod
    def stone_dust(cls):
        return Item("stone_dust")

    @classmethod
    def gold_dust(cls):
        return Item("gold_dust")

    @classmethod
    def copper_cable(cls):
        return Item("copper_cable")

    @classmethod
    def bronze_item_casing(cls):
        return Item("bronze_item_casing")

    @classmethod
    def advanced_machine_block(cls):
        return Item("advanced_machine_block")

    @classmethod
    def industrial_diamond(cls):
        return Item("industrial_diamond")

    @classmethod
    def low_voltage_solar_array(cls):
        return Item("low_voltage_solar_array")

    @classmethod
    def hv_transformer(cls):
        return Item("hv_transformer")