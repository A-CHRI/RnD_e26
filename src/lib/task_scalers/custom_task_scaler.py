from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
from lib.task_scalers.general_task_scaler import TaskScaler
import math 

class CustomTaskScaler(TaskScaler):
    @classmethod
    def scale(cls, al: AssemblyLineGraph, target_throughput: float) -> AssemblyLineGraph:
        x_initial_guess = cls._stage_1(al, target_throughput)
        
        x = cls._stage_2(x_initial_guess, al, target_throughput)

        # Create new assembly line using the found x
        new_al = AssemblyLineGraph(al.adj_matrix, [(r, m, MachineParameters(d_coeff=m_info.d_coeff, multiplicity=x_i)) for (r, m, m_info), x_i in zip(al.recipe_machine_pairs, x)])
        return new_al
            

    @classmethod
    def _stage_1(cls, al: AssemblyLineGraph, target_throughput: float) -> list[int]:
        x: list[int] = []
        for i, (recipe, machine, machineInformation) in enumerate(al.recipe_machine_pairs):
            Et_i = machine.expected_processing_time()
            d_i = machineInformation.d_coeff
            x.append(math.ceil(d_i * Et_i * target_throughput))
        return x

    @classmethod
    def _stage_2(cls, x: list[int], al: AssemblyLineGraph, target_throughput: float) -> list[int]:
        current_throughput = al.compute_throughput(tuple(x))
        while current_throughput < target_throughput:
            weighted_gains = []
            for i in range(len(x)):
                x_copy = x.copy()
                x_copy[i] += 1
                _, machine, _ = al.recipe_machine_pairs[i]
                weighted_gains.append((al.compute_throughput(tuple(x_copy)) - current_throughput) / machine.cost)

            # Pick machine giving most gain and add to x
            max_gain_index = weighted_gains.index(max(weighted_gains))
            x[max_gain_index] += 1

            current_throughput = al.compute_throughput(tuple(x))

        return x

            
        
        
            
