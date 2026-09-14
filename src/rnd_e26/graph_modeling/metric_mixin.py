from enum import Enum

class WorkingStatus:
    """Status of how the machine is able to operate"""
    Fine = 0
    Blocked = 1
    Starved = 2


class MetricMixin:
    self.computed_throughput: float = None
    self.computed_utility: float = None
    self.detected_bottleneck: WorkingStatus = None