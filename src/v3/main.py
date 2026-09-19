from .lib import System, Machine, Buffer, Plotter

def main() -> None:
    s = System()

    machines = [
        Machine("A", label="Source"),
        Machine("B", label="Macerator"),
        Machine("C", label="Macerator"),
        Machine("D", label="Electric Furnace"),
        Machine("E", label="Electric Furnace"),
        Machine("F", label="Electric Furnace"),
        Machine("G", label="Sink")
    ]

    for m in machines:
        s.add_machine(m)

    # Source -> Macerators
    s.add_buffer(Buffer("A", "B"))
    s.add_buffer(Buffer("A", "C"))

    # Macerators -> Electric Furnaces
    s.add_buffer(Buffer("B", "D"))
    s.add_buffer(Buffer("B", "E"))
    s.add_buffer(Buffer("B", "F"))

    s.add_buffer(Buffer("C", "D"))
    s.add_buffer(Buffer("C", "E"))
    s.add_buffer(Buffer("C", "F"))

    # Electric Furnaces -> Sink
    s.add_buffer(Buffer("D", "G"))
    s.add_buffer(Buffer("E", "G"))
    s.add_buffer(Buffer("F", "G"))

    Plotter(s).plot()
    