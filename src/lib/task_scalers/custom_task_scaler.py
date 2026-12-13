from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
from lib.task_scalers.general_task_scaler import TaskScaler
import numpy as np

class CustomTaskScaler(TaskScaler):
    @classmethod
    def scale(cls, al: AssemblyLineGraph, target_throughput: float) -> AssemblyLineGraph:
        x_initial_guess = cls._stage_1(al, target_throughput)
        
        x = x_initial_guess

        # Create new assembly line using the found x
        new_al = AssemblyLineGraph(al.adj_matrix, [(r, m, MachineParameters(d_coeff=m_info.d_coeff, multiplicity=int(x_i.item()))) for (r, m, m_info), x_i in zip(al.recipe_machine_pairs, x)])
        return new_al
            

    @classmethod
    def _stage_1(cls, al: AssemblyLineGraph, target_throughput: float) -> np.ndarray:
        x = np.zeros((len(al.recipe_machine_pairs), 1))
        for i, (recipe, machine, machineInformation) in enumerate(al.recipe_machine_pairs):
            Et_i = machine.expected_processing_time()
            d_i = machineInformation.d_coeff
            x[i] = np.ceil(d_i * Et_i * target_throughput)
        return x
        
            
