from .graph_modeling import System, Simulation, Machine, Pipe, Chest, Item

def main() -> None:
    s = System.hv_solar_array_assembly_line()
    simulation = Simulation(1000, s)

    print(simulation.simulate())
    print(s.illustrate())
    print(s.compute_throughput())

    s.compute_utilization()
