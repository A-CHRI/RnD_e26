from __future__ import annotations

from typing import Optional

from .Node import Node
from .State import State

class Machine(Node):
    """Node wrapper representing a machine"""

    def __init__(self, 
                id: Optional[str] = None, 
                label: Optional[str] = None,
                duration: Optional[float] = 0.0):

        self.label = label
        super().__init__(id)

        # ------------------------------------------------------------------
        # Machine specs
        # ------------------------------------------------------------------

        # Static specs
        self.duration = duration # TODO: Model as normal distribution?

        # Dynamic specs (Updated through simulation)
        self.state = State.IDLE # Initialize as idle


    def __repr__(self) -> str:
        return f"Task(id={self.id}, label={self.label})"
