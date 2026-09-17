from __future__ import annotations

from typing import Optional

from .Node import Node


class Task(Node):
    """Task in a precedence graph."""

    def __init__(self, id: Optional[str] = None, duration: float = 0.0, label: Optional[str] = None):
        if duration < 0:
            raise ValueError("Task duration cannot be negative")
        self.label = label
        self.duration = duration
        super().__init__(id)

    def __repr__(self) -> str:
        return f"Task(id={self.id}, label={self.label}, duration={self.duration})"



