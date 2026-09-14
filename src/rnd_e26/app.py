from .graph_modeling import System, Machine, Pipe, Chest, Item

def main() -> None:
    s = System.coal_to_diamond_line()

    print(s.simulate(20000))
    print(s.illustrate())
