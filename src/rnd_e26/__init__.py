from .graph_modeling import System, Machine, Pipe, Chest, Item

def main() -> None:
    s = System.hv_solar_array_assembly_line()

    print(s.simulate(200000))
    print(s.illustrate())

