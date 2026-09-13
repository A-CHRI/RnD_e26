from .graph_modeling import System, Machine, Pipe, Chest, Item

def main() -> None:
    s = System()
    in_chest = Chest(is_source=True)
    in_chest.add_item(Item.cobblestone(64))
    s.add_chest(in_chest)
    s.add_machine(Machine.electric_furnace())
    s.add_machine(Machine.electric_furnace())
    s.add_chest(Chest(is_source=False))
    s.connect(Pipe.cobblestone_transport_pipe(), "source_chest_1", "electric_furnace_1")
    s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_1", "sink_chest_1")
    s.connect(Pipe.cobblestone_transport_pipe(), "source_chest_1", "electric_furnace_2")
    s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_2", "sink_chest_1")

    print(s.simulate(30))
    print(s.illustrate())

