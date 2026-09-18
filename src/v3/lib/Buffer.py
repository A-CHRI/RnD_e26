from __future__ import annotations

from typing import Optional

from .Edge import Edge

class Buffer(Edge):
    def __init__(self,
                 source_id: str,
                 target_id: str,
                 delay: float = 0.0,
                 capacity: Optional[int] = 1):

        super().__init__(source_id, target_id, delay)

        # ------------------------------------------------------------------
        # Buffer specs
        # ------------------------------------------------------------------

        # Static specs
        self.capacity = capacity

        # Dynamic specs (Updated through simulation)
        self.queue = []