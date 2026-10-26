from __future__ import annotations

from ...graph import Item, System
from .optimization_metrics import OptimizationMetrics

from abc import ABC, abstractmethod

class LineProposer(ABC):
    @abstractmethod
    def __init__(self):
        raise Exception("__init__ not implemented")

    @abstractmethod
    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        raise Exception("__call__ not implemented")