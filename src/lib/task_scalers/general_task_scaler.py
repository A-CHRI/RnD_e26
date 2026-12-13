from lib.modules.assembly_line_graph import AssemblyLineGraph
from abc import ABC, abstractmethod

class TaskScaler(ABC):
    @classmethod
    def __call__(cls, al: AssemblyLineGraph, target_throughput: float):
        return cls.scale(al, target_throughput)

    @classmethod
    @abstractmethod
    def scale(cls, al: AssemblyLineGraph, target_throughput: float) -> AssemblyLineGraph:
        pass