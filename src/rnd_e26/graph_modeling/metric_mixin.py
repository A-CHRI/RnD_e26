from enum import Enum

class WorkingStatus(Enum):
    """Status of how the machine is able to operate"""
    Fine = 0
    Congested = 1
    Starved = 2


class MetricMixin:
    computed_throughput: float | None = None
    computed_utilization: float | None = None
    detected_bottleneck: WorkingStatus | None = None
    working_status: WorkingStatus | None = None

    def __init__(self) -> None:
        self.computed_throughput = None
        self.computed_utilization = None
        self.detected_bottleneck = None
        self.working_status = None