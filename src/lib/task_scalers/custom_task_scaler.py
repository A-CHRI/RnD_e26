from lib.modules.assembly_line_graph import AssemblyLineGraph, MachineParameters
from lib.task_scalers.general_task_scaler import TaskScaler
import math 
import time 

from enum import Enum

class Stage2Algorithm(Enum):
    GREEDY = "greedy"
    BNB = "bnb"
    BNB_NO_STAGE_1 = "bnb_no_stage_1"
    COMBINATION = "combination"

class CustomTaskScaler(TaskScaler):
    @classmethod
    def time_solution(
        cls,
        al: AssemblyLineGraph,
        target_throughput: float,
        algorithm: Stage2Algorithm = Stage2Algorithm.GREEDY,
        monte_carlo_sampling: bool = False,
    ):
        start_time = time.perf_counter_ns()
        scaled_assembly_line = cls.scale(
            al, target_throughput, algorithm, monte_carlo_sampling=monte_carlo_sampling
        )
        end_time = time.perf_counter_ns()
        cls.clear_caches()

        return scaled_assembly_line, (end_time - start_time) / 1e9 # ns to s

    @classmethod
    def scale(
        cls,
        al: AssemblyLineGraph,
        target_throughput: float,
        algorithm: Stage2Algorithm = Stage2Algorithm.GREEDY,
        monte_carlo_sampling: bool = False,
    ) -> AssemblyLineGraph:
        if algorithm == Stage2Algorithm.BNB_NO_STAGE_1:
            x = [1] * len(al.recipe_machine_pairs)
            x = cls._stage_2_bnb(x, al, target_throughput, monte_carlo_sampling=monte_carlo_sampling)
        else:
            x_initial_guess = cls._stage_1(al, target_throughput, monte_carlo_sampling=monte_carlo_sampling)
            x = cls._stage_2(
                x_initial_guess, al, target_throughput, algorithm, monte_carlo_sampling=monte_carlo_sampling
            )

        # Create new assembly line using the found x
        new_al = AssemblyLineGraph(al.adj_matrix, [(r, m, MachineParameters(d_coeff=m_info.d_coeff, multiplicity=x_i)) for (r, m, m_info), x_i in zip(al.recipe_machine_pairs, x)])
        return new_al
            

    @classmethod
    def _stage_1(
        cls, al: AssemblyLineGraph, target_throughput: float, monte_carlo_sampling: bool = False
    ) -> list[int]:
        x: list[int] = []
        for i, (recipe, machine, machineInformation) in enumerate(al.recipe_machine_pairs):
            Et_i = machine.expected_processing_time(monte_carlo_sampling=monte_carlo_sampling)
            d_i = machineInformation.d_coeff
            x.append(math.ceil(d_i * Et_i * target_throughput))
        return x

    @classmethod
    def _stage_2(
        cls,
        x: list[int],
        al: AssemblyLineGraph,
        target_throughput: float,
        algorithm: Stage2Algorithm = Stage2Algorithm.GREEDY,
        monte_carlo_sampling: bool = False,
    ) -> list[int]:
        if algorithm == Stage2Algorithm.GREEDY:
            return cls._stage_2_greedy(x, al, target_throughput, monte_carlo_sampling=monte_carlo_sampling)
        elif algorithm == Stage2Algorithm.BNB:
            return cls._stage_2_bnb(x, al, target_throughput, monte_carlo_sampling=monte_carlo_sampling)
        elif algorithm == Stage2Algorithm.COMBINATION:
            x_heuristic = cls._stage_2_greedy(x, al, target_throughput, monte_carlo_sampling=monte_carlo_sampling)
            return cls._stage_2_bnb(x, al, target_throughput, x_heuristic, monte_carlo_sampling=monte_carlo_sampling)
        else:
            raise ValueError("Invalid stage 2 algorithm provided.")
        

    @classmethod
    def _stage_2_greedy(
        cls,
        x: list[int],
        al: AssemblyLineGraph,
        target_throughput: float,
        monte_carlo_sampling: bool = False,
    ) -> list[int]:
        current_throughput = al.compute_throughput(tuple(x), monte_carlo_sampling=monte_carlo_sampling)
        x_opt = x.copy()

        while current_throughput < target_throughput:
            weighted_gains = []
            for i in range(len(x_opt)):
                x_copy = x_opt.copy()
                x_copy[i] += 1
                _, machine, _ = al.recipe_machine_pairs[i]
                weighted_gains.append((al.compute_throughput(tuple(x_copy), monte_carlo_sampling=monte_carlo_sampling) - current_throughput) / machine.cost)

            # Pick machine giving most gain and add to x
            max_gain_index = weighted_gains.index(max(weighted_gains))
            x_opt[max_gain_index] += 1

            current_throughput = al.compute_throughput(tuple(x_opt), monte_carlo_sampling=monte_carlo_sampling)

        return x_opt

    @classmethod
    def _stage_2_bnb(
        cls,
        x: list[int],
        al: AssemblyLineGraph,
        target_throughput: float,
        x_heuristic: list[int] | None = None,
        monte_carlo_sampling: bool = False,
    ) -> list[int]:
        # Model partial solutions as (k, x_low), where k is the number of locked multiplicities: [1 1 2 3 | 1 2 3], k = 4
        # Explore states by creating 2 branches: 
        # 1. incrementing multiplicity indexed k
        # 2. incrementing k

        order = tuple(sorted(
            range(len(x)),
            key=lambda j: al.recipe_machine_pairs[j][2].d_coeff * al.recipe_machine_pairs[j][1].expected_processing_time(monte_carlo_sampling=monte_carlo_sampling) / x[j],
            reverse=True,
        ))
        state_queue: list[(int, list[int], float)] = [(0, x, al.compute_total_cost(x))]

        # Initialize best found solution
        best_x = x_heuristic if x_heuristic is not None else x
        best_cost = al.compute_total_cost(tuple(best_x)) if x_heuristic is not None else math.inf

        # i = 0

        while len(state_queue) > 0:
            k, x_low, cost = state_queue.pop(0)

            # The cost is monotonically increasing, reaching it means x_heuristic is optimal
            if cost >= best_cost:
                break
            
            # If any of the frozen tasks' effective throughput is not above target_throughput, it will never result in a feasible solution
            if al.compute_subset_throughput(order[:k], tuple(x_low[j] for j in order[:k]), monte_carlo_sampling=monte_carlo_sampling) < target_throughput:
                continue

            # Check if the current partial / frozen solution satisfies the target_throughput
            if al.compute_throughput(tuple(x_low), monte_carlo_sampling=monte_carlo_sampling) >= target_throughput:
                best_cost = al.compute_total_cost(tuple(x_low))
                best_x = x_low.copy()
                break
            
            # Increment machine k and add state
            x_low_increment = x_low.copy()
            x_low_increment[order[k]] += 1
            state_queue.append((k, x_low_increment, al.compute_total_cost(x_low_increment)))

            # Increment k if it is not already the maximum value
            if (k+1 < len(x_low)):
                state_queue.append((k + 1, x_low, cost))

            # Sort based on cost to maintain priority queue
            state_queue.sort(key=lambda item: item[2]) 
            # print(f"Iteration {i}")
            # print(x_low)
            # i += 1

        return best_x


        

        
        
        

            
        
        
            
