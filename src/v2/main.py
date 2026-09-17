from .lib import Plotter, System, Task

def main() -> None:
    system = System()

    tasks = [
        Task("A", 45),
        Task("B", 25),
        Task("C", 25),
        Task("D", 10)
    ]

    for t in tasks:
        system.add_task(t)

    system.add_precedence("A", "B")
    system.add_precedence("A", "C")

    system.add_precedence("B", "D")
    system.add_precedence("C", "D")

    Plotter(system).plot(title="Precedence Graph")
