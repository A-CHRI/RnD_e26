from __future__ import annotations

from .Task import Task
from .Graph import Graph
from .Edge import Edge

class System(Graph):
    """A precedence graph system"""

    def __init__(self):
        super().__init__()

    # ------------------------------------------------------------------
    # Task operations
    # ------------------------------------------------------------------

    def add_task(self, task: Task) -> None:
        """Add a task to the system"""
        self.add_node(task)

    def remove_task(self, task_id: str) -> Task:
        """Remove a task from the system"""
        return self.remove_node(task_id)

    def get_task(self, task_id: str) -> Task:
        """Return a task from the system"""
        return self.get_node(task_id)

    @property
    def tasks(self) -> list[Task]:
        """Return a list of all tasks in the system"""
        return list(self.nodes)

    # ------------------------------------------------------------------
    # Precedence operations
    # ------------------------------------------------------------------

    def add_precedence(self, predecessor_id: str, successor_id: str) -> None:
        """Add a precedence constraint to the system"""
        self.get_task(predecessor_id)
        self.get_task(successor_id)
        if predecessor_id == successor_id:
            raise ValueError("A task cannot precede itself")
        self.add_edge(Edge(predecessor_id, successor_id))
        if not self.is_acyclic():
            self.remove_precedence(predecessor_id, successor_id)
            raise ValueError("Precedence constraints must form a DAG")

    def remove_precedence(self, predecessor_id: str, successor_id: str) -> Edge:
        """Remove a precedence constraint from the system"""
        return self.remove_edge(predecessor_id, successor_id)

    def get_predecessors(self, task_id: str) -> list[Task]:
        """Return immediate predecessors of a task"""
        return self.predecessors(task_id)

    def get_successors(self, task_id: str) -> list[Task]:
        """Return immediate successors of a task"""
        return self.successors(task_id)

    def topological_order(self) -> list[Task]:
        """Return tasks in precedence order, or raise if a cycle exists."""
        remaining = {
            task.id: len(self.get_predecessors(task.id)) for task in self.tasks
        }
        ready = [task.id for task in self.tasks if remaining[task.id] == 0]
        order: list[Task] = []
        while ready:
            task_id = ready.pop(0)
            task = self.get_task(task_id)
            order.append(task)
            for successor in self.get_successors(task_id):
                remaining[successor.id] -= 1
                if remaining[successor.id] == 0:
                    ready.append(successor.id)
        if len(order) != len(self.tasks):
            raise ValueError("Precedence constraints must form a DAG")
        return order

    def is_acyclic(self) -> bool:
        try:
            self.topological_order()
        except ValueError:
            return False
        return True

    def schedule(self) -> dict[str, dict[str, float]]:
        """Compute earliest/latest times and slack for every task."""
        order = self.topological_order()
        earliest_start: dict[str, float] = {}
        earliest_finish: dict[str, float] = {}
        for task in order:
            start = max(
                (earliest_finish[p.id] for p in self.get_predecessors(task.id)),
                default=0.0,
            )
            earliest_start[task.id] = start
            earliest_finish[task.id] = start + task.duration

        project_duration = max(earliest_finish.values(), default=0.0)
        latest_finish: dict[str, float] = {}
        latest_start: dict[str, float] = {}
        for task in reversed(order):
            finish = min(
                (latest_start[s.id] for s in self.get_successors(task.id)),
                default=project_duration,
            )
            latest_finish[task.id] = finish
            latest_start[task.id] = finish - task.duration

        return {
            task.id: {
                "earliest_start": earliest_start[task.id],
                "earliest_finish": earliest_finish[task.id],
                "latest_start": latest_start[task.id],
                "latest_finish": latest_finish[task.id],
                "slack": latest_start[task.id] - earliest_start[task.id],
            }
            for task in order
        }

    def critical_tasks(self) -> list[Task]:
        """Return tasks with zero scheduling slack."""
        schedule = self.schedule()
        return [task for task in self.tasks if schedule[task.id]["slack"] == 0]



