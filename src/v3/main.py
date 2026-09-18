from .lib import System, Machine, Buffer, Plotter

def main() -> None:
    s = System()

    machines = [
        Machine("A"),
        Machine("B")
    ]

    for m in machines:
        s.add_machine(m)

    s.add_buffer(Buffer("A", "B"))

    Plotter(s).plot()
    