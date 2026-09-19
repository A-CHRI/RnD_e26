from line_proposers import RecipeGraph

a = RecipeGraph.from_all_machines()
# a.illustrate()
a.find_subgraph("industrial_diamond").illustrate()