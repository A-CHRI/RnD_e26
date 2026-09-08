"""Base Node class for graph modeling."""

from __future__ import annotations
from typing import Any


class Node:
    def __init__(self, id: str, label: str = "", **data: Any) -> None:
        self.id = id
        self.label = label or id
        self.data: dict[str, Any] = data

    def __repr__(self) -> str:
        return f"Node(id={self.id!r}, label={self.label!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)