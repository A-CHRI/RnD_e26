
from __future__ import annotations

class Edge:
    def __init__(self, source: str, target: str, weight: float = 0.0):
        self.source: str = source
        self.target: str = target
        self.weight: float = weight

    def __repr__(self) -> str:
        return (
            f"Edge(source={self.source!r}, target={self.target!r}, "
            f"weight={self.weight})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Edge):
            return NotImplemented
        return (self.source == other.source and
                self.target == other.target and
                self.weight == other.weight)

    def __hash__(self) -> int:
        return hash((self.source, self.target))
