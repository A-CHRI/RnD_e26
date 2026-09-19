from line_proposers.line_proposer import LineProposer

from ..naive_proposer.recipe_graph import RecipeGraph
from rnd_e26.graph_modeling.item import Item
from ..optimization_metrics import OptimizationMetrics

class NaiveProposer(LineProposer):
    def __init__(self):
        self.recipe_graph = RecipeGraph.from_all_machines()

    def __call__(self, wanted_output_item: Item, optimization_metrics: OptimizationMetrics):
        # Find the needed path through recipes
        compound_recipe = self.recipe_graph.find_subgraph(wanted_output_item.id)

        # Determine how many of each machine is needed to fulfill the optimization metrics
        # THROUGHPUT:
        
        compound_recipe.illustrate()
