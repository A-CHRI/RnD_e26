from .graph_modeling import System, Machine, Pipe, Chest

def main() -> None:
    s = System()
    s.add_chest(Chest(is_source=True))
    s.add_machine(Machine.electric_furnace())
    s.add_chest(Chest(is_source=False))
    s.connect(Pipe.cobblestone_transport_pipe(), "source_chest_1", "electric_furnace_1")
    s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_1", "sink_chest_1")

    print(s.simulate(10))
    print(s.illustrate())

