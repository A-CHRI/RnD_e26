from lib.modules.machine import Machine
from lib.modules.assembly_line_graph import AssemblyLineGraph
from abc import ABC, abstractmethod
import time

class TaskScaler(ABC):
    @classmethod
    def time_solution(cls, al: AssemblyLineGraph, target_throughput: float):
        start_time = time.perf_counter_ns()
        scaled_assembly_line = cls.scale(al, target_throughput)
        end_time = time.perf_counter_ns()
        cls.clear_caches()

        return scaled_assembly_line, (end_time - start_time) / 1e9 # ns to s

    @classmethod
    @abstractmethod
    def scale(cls, al: AssemblyLineGraph, target_throughput: float) -> AssemblyLineGraph:
        pass

    @classmethod
    def clear_caches(cls) -> None:
        AssemblyLineGraph.compute_subset_throughput.cache_clear()
        Machine.expected_processing_time.cache_clear()