from __future__ import annotations
from typing import Any


class Edge:
    def __init__(
        self, source: str, target: str, weight: float = 1.0, **data: Any
    ) -> None:
        self.source = source
        self.target = target
        self.weight = weight
        self.data: dict[str, Any] = data

    def __repr__(self) -> str:
        return (
            f"Edge(source={self.source!r}, target={self.target!r}, "
            f"weight={self.weight})"
        )

    # TODO: HOW SHOULD EQUALITY BE HANDLED?
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Edge):
            return NotImplemented
        return self.source == other.source and self.target == other.target

    def __hash__(self) -> int:
        return hash((self.source, self.target))