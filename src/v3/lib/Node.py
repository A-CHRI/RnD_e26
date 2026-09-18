
from __future__ import annotations

from typing import Optional

class Node:

    _counter: int = 0

    def __init__(self, id: Optional[str] = None):
        if id is None:
            id = f"Node {Node._counter}"
            Node._counter += 1
        self.id = id

    def __repr__(self) -> str:
        return f"Node(id={self.id})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
