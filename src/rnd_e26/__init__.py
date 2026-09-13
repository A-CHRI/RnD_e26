from .graph_modeling import System, Machine, Pipe, Chest, Item

def main() -> None:
    s = System.cobblestone_smelter_line()
    s = System.ore_processing_line()

    print(s.simulate(30))
    print(s.illustrate())

