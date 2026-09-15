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

    @classmethod
    def layered_ore_processing_line(cls: type[System]) -> System:
        """Create a layered pipeline: Source -> 5 Macerators -> 2 Electric Furnaces -> Sink.

        The machines are arranged in layers with all-to-all connections between consecutive layers:
        - Layer 1: Source Chest (Iron Ore)
        - Layer 2: 5 Macerators (macerator_1, macerator_2, macerator_3, macerator_4, macerator_5)
        - Layer 3: 2 Electric Furnaces (electric_furnace_1, electric_furnace_2)
        - Layer 4: Sink Chest
        """
        s = cls()
        source = Chest(items=[Item.iron_ore(64)] * 500, is_source=True)
        mac1 = Machine.macerator()
        mac2 = Machine.macerator()
        mac3 = Machine.macerator()
        mac4 = Machine.macerator()
        mac5 = Machine.macerator()
        furn1 = Machine.electric_furnace()
        furn2 = Machine.electric_furnace()
        sink = Chest(is_source=False)

        s.add_chest(source)
        s.add_machine(mac1)
        s.add_machine(mac2)
        s.add_machine(mac3)
        s.add_machine(mac4)
        s.add_machine(mac5)
        s.add_machine(furn1)
        s.add_machine(furn2)
        s.add_chest(sink)

        # Layer 1 -> Layer 2: Source to all 5 Macerators
        s.connect(Pipe.cobblestone_transport_pipe(), source.id, mac1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), source.id, mac2.id)
        s.connect(Pipe.cobblestone_transport_pipe(), source.id, mac3.id)
        s.connect(Pipe.cobblestone_transport_pipe(), source.id, mac4.id)
        s.connect(Pipe.cobblestone_transport_pipe(), source.id, mac5.id)

        # Layer 2 -> Layer 3: Macerators to Furnaces (all-to-all: 5 x 2 = 10 connections)
        s.connect(Pipe.cobblestone_transport_pipe(), mac1.id, furn1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac1.id, furn2.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac2.id, furn1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac2.id, furn2.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac3.id, furn1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac3.id, furn2.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac4.id, furn1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac4.id, furn2.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac5.id, furn1.id)
        s.connect(Pipe.cobblestone_transport_pipe(), mac5.id, furn2.id)

        # Layer 3 -> Layer 4: Furnaces to Sink
        s.connect(Pipe.cobblestone_transport_pipe(), furn1.id, sink.id)
        s.connect(Pipe.cobblestone_transport_pipe(), furn2.id, sink.id)

        return s

    # Convenient alias
    layered_macerator_furnace_line = layered_ore_processing_line

    @classmethod
    def coal_to_diamond_line(cls: type[System]) -> System:
        """Create a Coal -> Diamond processing line"""
        s = cls()
        coal_source = Chest(items=[Item.coal(64)]*500, is_source=True)
        gravel_source = Chest(items=[Item.gravel(64)]*500, is_source=True)

        coal_mac = Machine.macerator()
        gravel_mac = Machine.macerator()

        coal_ball_workbench = Machine.auto_workbench()

        coal_ball_compressor = Machine.compressor()

        coal_chunk_workbench = Machine.auto_workbench()

        diamond_compressor = Machine.compressor()

        diamond_sink = Chest(is_source=False)

        s.add_chest(coal_source)
        s.add_machine(coal_mac)
        s.connect(Pipe.cobblestone_transport_pipe(), coal_source.id, coal_mac.id)

        s.add_chest(gravel_source)
        s.add_machine(gravel_mac)
        s.connect(Pipe.cobblestone_transport_pipe(), gravel_source.id, gravel_mac.id)

        s.add_machine(coal_ball_workbench)
        s.connect(Pipe.cobblestone_transport_pipe(), coal_mac.id, coal_ball_workbench.id)
        s.connect(Pipe.cobblestone_transport_pipe(), gravel_mac.id, coal_ball_workbench.id)

        s.add_machine(coal_ball_compressor)
        s.connect(Pipe.cobblestone_transport_pipe(), coal_ball_workbench.id, coal_ball_compressor.id)

        s.add_machine(coal_chunk_workbench)
        s.connect(Pipe.cobblestone_transport_pipe(), coal_ball_compressor.id, coal_chunk_workbench.id)

        s.add_machine(diamond_compressor)
        s.connect(Pipe.cobblestone_transport_pipe(), coal_chunk_workbench.id, diamond_compressor.id)

        s.add_chest(diamond_sink)
        s.connect(Pipe.cobblestone_transport_pipe(), diamond_compressor.id, diamond_sink.id)

        return s

    @classmethod
    def hv_solar_array_assembly_line(cls: type[System]) -> System:
        """Create the HV Solar Array assembly line.

        A complex multi-branch converging pipeline representing the
        longest practical automation line in classic Tekkit using IC2
        and BuildCraft machines.

        Branches:
            A: Cobblestone → Sand → Glass → Glass Pane
            B: Copper Ore → Cable + Sticky Resin → Rubber → Insulated Cable
            C: Iron Ore → Iron Ingot → Refined Iron + Insulated Cable → Circuit
            D: Coal → Coal Dust + Glass + Circuit + Generator → Solar Panel
            E: Tin/Gold Ore → RE-Battery, Machine Block, Cables, Transformers

        Final Assembly:
            Solar Panel + LV Xformer → LV Solar Array
            LV Solar Array + MV Xformer → MV Solar Array
            MV Solar Array + HV Xformer → HV Solar Array
        """
        s = cls()

        # ==============================================================
        # Source Chests (all infinite supply)
        # ==============================================================
        cobble_src = Chest(items=[Item.cobblestone(64)] * 500, is_source=True)
        copper_ore_src = Chest(items=[Item.copper_ore(64)] * 500, is_source=True)
        sticky_resin_src = Chest(items=[Item.sticky_resin(64)] * 500, is_source=True)
        iron_ore_src = Chest(items=[Item.iron_ore(64)] * 500, is_source=True)
        redstone_src = Chest(items=[Item.redstone(64)] * 500, is_source=True)
        coal_src = Chest(items=[Item.coal(64)] * 500, is_source=True)
        tin_ore_src = Chest(items=[Item.tin_ore(64)] * 500, is_source=True)
        gold_ore_src = Chest(items=[Item.gold_ore(64)] * 500, is_source=True)
        wood_src = Chest(items=[Item.wood_planks(64)] * 500, is_source=True)

        for chest in [cobble_src, copper_ore_src, sticky_resin_src,
                      iron_ore_src, redstone_src, coal_src,
                      tin_ore_src, gold_ore_src, wood_src]:
            s.add_chest(chest)

        # Sink chest for final product
        hv_sink = Chest(is_source=False)
        s.add_chest(hv_sink)

        # ==============================================================
        # Branch A: Glass Production
        # Cobblestone → Macerator → Sand → Furnace → Glass
        # ==============================================================
        mac_cobble = Machine.macerator()       # cobblestone → sand
        furn_glass = Machine.electric_furnace()  # sand → glass

        s.add_machine(mac_cobble)
        s.add_machine(furn_glass)

        s.connect(Pipe.cobblestone_transport_pipe(), cobble_src.id, mac_cobble.id)
        s.connect(Pipe.stone_transport_pipe(), mac_cobble.id, furn_glass.id)

        # ==============================================================
        # Branch B: Copper Wiring
        # Copper Ore → Macerator → Furnace → Copper Ingot
        # → Workbench → Copper Cable
        # Sticky Resin → Extractor → Rubber
        # Copper Cable + Rubber → Workbench → Insulated Copper Cable
        # ==============================================================
        mac_copper = Machine.macerator()            # copper_ore → copper_dust
        furn_copper = Machine.electric_furnace()     # copper_dust → copper_ingot
        wb_cable = Machine.auto_workbench().select_wanted_output("copper_cable")

        ext_rubber = Machine.extractor()             # sticky_resin → rubber
        wb_insulate = Machine.auto_workbench().select_wanted_output("insulated_copper_cable")

        s.add_machine(mac_copper)
        s.add_machine(furn_copper)
        s.add_machine(wb_cable)
        s.add_machine(ext_rubber)
        s.add_machine(wb_insulate)

        s.connect(Pipe.cobblestone_transport_pipe(), copper_ore_src.id, mac_copper.id)
        s.connect(Pipe.stone_transport_pipe(), mac_copper.id, furn_copper.id)
        s.connect(Pipe.stone_transport_pipe(), furn_copper.id, wb_cable.id)

        s.connect(Pipe.cobblestone_transport_pipe(), sticky_resin_src.id, ext_rubber.id)

        s.connect(Pipe.stone_transport_pipe(), wb_cable.id, wb_insulate.id)
        s.connect(Pipe.stone_transport_pipe(), ext_rubber.id, wb_insulate.id)

        # ==============================================================
        # Branch C: Circuit Fabrication
        # Iron Ore → Macerator → Furnace (ingot) → Furnace (refined)
        # Refined Iron + Insulated Cable + Redstone → Circuit
        # ==============================================================
        mac_iron = Machine.macerator()               # iron_ore → iron_dust
        furn_iron = Machine.electric_furnace()       # iron_dust → iron_ingot
        furn_refine = Machine.electric_furnace()     # iron_ingot → refined_iron
        wb_circuit = Machine.auto_workbench().select_wanted_output("electronic_circuit")

        s.add_machine(mac_iron)
        s.add_machine(furn_iron)
        s.add_machine(furn_refine)
        s.add_machine(wb_circuit)

        s.connect(Pipe.cobblestone_transport_pipe(), iron_ore_src.id, mac_iron.id)
        s.connect(Pipe.stone_transport_pipe(), mac_iron.id, furn_iron.id)
        s.connect(Pipe.stone_transport_pipe(), furn_iron.id, furn_refine.id)
        s.connect(Pipe.stone_transport_pipe(), furn_refine.id, wb_circuit.id)
        s.connect(Pipe.stone_transport_pipe(), wb_insulate.id, wb_circuit.id)
        s.connect(Pipe.stone_transport_pipe(), redstone_src.id, wb_circuit.id)

        # ==============================================================
        # Branch E (part 1): Tin Processing + RE-Battery
        # Tin Ore → Macerator → Furnace → Tin Ingot
        # Tin Ingot + Insulated Cable + Redstone → RE-Battery
        # ==============================================================
        mac_tin = Machine.macerator()                # tin_ore → tin_dust
        furn_tin = Machine.electric_furnace()        # tin_dust → tin_ingot
        wb_battery = Machine.auto_workbench().select_wanted_output("re_battery")

        s.add_machine(mac_tin)
        s.add_machine(furn_tin)
        s.add_machine(wb_battery)

        s.connect(Pipe.cobblestone_transport_pipe(), tin_ore_src.id, mac_tin.id)
        s.connect(Pipe.stone_transport_pipe(), mac_tin.id, furn_tin.id)
        s.connect(Pipe.stone_transport_pipe(), furn_tin.id, wb_battery.id)
        s.connect(Pipe.stone_transport_pipe(), wb_insulate.id, wb_battery.id)
        s.connect(Pipe.stone_transport_pipe(), redstone_src.id, wb_battery.id)

        # ==============================================================
        # Branch E (part 2): Machine Block
        # Refined Iron → Workbench → Machine Block
        # ==============================================================
        wb_machine_block = Machine.auto_workbench().select_wanted_output("machine_block")

        s.add_machine(wb_machine_block)

        s.connect(Pipe.stone_transport_pipe(), furn_refine.id, wb_machine_block.id)

        # ==============================================================
        # Branch E (part 3): Generator
        # RE-Battery + Machine Block → Generator
        # ==============================================================
        wb_generator = Machine.auto_workbench().select_wanted_output("generator")

        s.add_machine(wb_generator)

        s.connect(Pipe.stone_transport_pipe(), wb_battery.id, wb_generator.id)
        s.connect(Pipe.stone_transport_pipe(), wb_machine_block.id, wb_generator.id)

        # ==============================================================
        # Branch D: Solar Panel
        # Coal → Macerator → Coal Dust
        # Coal Dust + Glass + Electronic Circuit + Generator → Solar Panel
        # ==============================================================
        mac_coal = Machine.macerator()               # coal → coal_dust
        wb_solar = Machine.auto_workbench().select_wanted_output("solar_panel")

        s.add_machine(mac_coal)
        s.add_machine(wb_solar)

        s.connect(Pipe.cobblestone_transport_pipe(), coal_src.id, mac_coal.id)
        s.connect(Pipe.stone_transport_pipe(), mac_coal.id, wb_solar.id)
        s.connect(Pipe.stone_transport_pipe(), furn_glass.id, wb_solar.id)
        s.connect(Pipe.stone_transport_pipe(), wb_circuit.id, wb_solar.id)
        s.connect(Pipe.stone_transport_pipe(), wb_generator.id, wb_solar.id)

        # ==============================================================
        # Branch E (part 4): Gold Processing → Gold Cable
        # ==============================================================
        mac_gold = Machine.macerator()               # gold_ore → gold_dust
        furn_gold = Machine.electric_furnace()       # gold_dust → gold_ingot
        wb_gold_cable = Machine.auto_workbench().select_wanted_output("gold_cable")

        s.add_machine(mac_gold)
        s.add_machine(furn_gold)
        s.add_machine(wb_gold_cable)

        s.connect(Pipe.cobblestone_transport_pipe(), gold_ore_src.id, mac_gold.id)
        s.connect(Pipe.stone_transport_pipe(), mac_gold.id, furn_gold.id)
        s.connect(Pipe.stone_transport_pipe(), furn_gold.id, wb_gold_cable.id)

        # ==============================================================
        # Branch E (part 5): HV Cable
        # Refined Iron → HV Cable
        # ==============================================================
        wb_hv_cable = Machine.auto_workbench().select_wanted_output("hv_cable")

        s.add_machine(wb_hv_cable)

        s.connect(Pipe.stone_transport_pipe(), furn_refine.id, wb_hv_cable.id)

        # ==============================================================
        # Branch E (part 6): Transformer Chain
        # LV: copper_cable + re_battery + wood_planks → lv_transformer
        # MV: gold_cable + lv_transformer + machine_block → mv_transformer
        # HV: hv_cable + mv_transformer + machine_block → hv_transformer
        # ==============================================================
        wb_lv_xformer = Machine.auto_workbench().select_wanted_output("lv_transformer")
        wb_mv_xformer = Machine.auto_workbench().select_wanted_output("mv_transformer")
        wb_hv_xformer = Machine.auto_workbench().select_wanted_output("hv_transformer")

        s.add_machine(wb_lv_xformer)
        s.add_machine(wb_mv_xformer)
        s.add_machine(wb_hv_xformer)

        # LV Transformer wiring
        s.connect(Pipe.stone_transport_pipe(), wb_cable.id, wb_lv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wb_battery.id, wb_lv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wood_src.id, wb_lv_xformer.id)

        # MV Transformer wiring
        s.connect(Pipe.stone_transport_pipe(), wb_gold_cable.id, wb_mv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wb_lv_xformer.id, wb_mv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wb_machine_block.id, wb_mv_xformer.id)

        # HV Transformer wiring
        s.connect(Pipe.stone_transport_pipe(), wb_hv_cable.id, wb_hv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wb_mv_xformer.id, wb_hv_xformer.id)
        s.connect(Pipe.stone_transport_pipe(), wb_machine_block.id, wb_hv_xformer.id)

        # ==============================================================
        # Final Assembly: Solar Array Tiering
        # 8 solar_panel + lv_transformer → low_voltage_solar_array
        # 8 lv_solar_array + mv_transformer → medium_voltage_solar_array
        # 8 mv_solar_array + hv_transformer → hv_solar_array
        # ==============================================================
        wb_lv_array = Machine.auto_workbench().select_wanted_output("low_voltage_solar_array")
        wb_mv_array = Machine.auto_workbench().select_wanted_output("medium_voltage_solar_array")
        wb_hv_array = Machine.auto_workbench().select_wanted_output("hv_solar_array")

        s.add_machine(wb_lv_array)
        s.add_machine(wb_mv_array)
        s.add_machine(wb_hv_array)

        # LV Solar Array assembly
        s.connect(Pipe.stone_transport_pipe(), wb_solar.id, wb_lv_array.id)
        s.connect(Pipe.stone_transport_pipe(), wb_lv_xformer.id, wb_lv_array.id)

        # MV Solar Array assembly
        s.connect(Pipe.stone_transport_pipe(), wb_lv_array.id, wb_mv_array.id)
        s.connect(Pipe.stone_transport_pipe(), wb_mv_xformer.id, wb_mv_array.id)

        # HV Solar Array assembly
        s.connect(Pipe.stone_transport_pipe(), wb_mv_array.id, wb_hv_array.id)
        s.connect(Pipe.stone_transport_pipe(), wb_hv_xformer.id, wb_hv_array.id)

        # Final output to sink
        s.connect(Pipe.golden_transport_pipe(), wb_hv_array.id, hv_sink.id)

        return s
