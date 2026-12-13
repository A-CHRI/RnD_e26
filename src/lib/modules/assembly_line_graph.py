from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from lib.modules.machine import Machine
import numpy as np

if TYPE_CHECKING:
    from lib.modules.recipe_graph import Recipe

@dataclass
class MachineParameters:
    d_coeff: float
    

class AssemblyLineGraph:
    def __init__(self, adj_matrix: np.ndarray, recipe_machine_pairs: list[tuple[Recipe, Machine, MachineParameters]]):
        self.adj_matrix: np.ndarray = adj_matrix
        
        self.recipe_machine_pairs: list[tuple[Recipe, Machine, MachineParameters]] = recipe_machine_pairs
        