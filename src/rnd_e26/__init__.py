from .graph_modeling import System, Machine, Pipe

def main() -> None:
    s = System()
    s.add_machine(Machine.electric_furnace())
    s.add_machine(Machine.electric_furnace())
    s.connect(Pipe.cobblestone_transport_pipe(), "electric_furnace_1", "electric_furnace_2")
    print(s.pipes)
    print(s.machines)
