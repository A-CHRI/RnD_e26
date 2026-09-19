from __future__ import annotations

from rnd_e26.graph_modeling import Item, System
from .optimization_metrics import OptimizationMetrics

class LineProposer:
    def __init__(self):
        raise Exception("__init__ not implemented")

    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics) -> System:
        raise Exception("__call__ not implemented")