from lib import Application, NaiveProposer, NonDeterministicProposer, MINLPProposer, Item, OptimizationMetrics, System, BruteforceProposer
from lib.line_proposers import RecipeGraph

def app() -> None:
    app = Application()
    app.run()

def bruteforce_proposer() -> None:
    bruteProposer = BruteforceProposer()
    system = bruteProposer(
        Item.bronze_ingot(),
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def naive_proposer() -> None:
    naiveProposer = NaiveProposer()
    system = naiveProposer(
        Item.bronze_ingot(), 
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def nd_proposer() -> None:
    nd_proposer = NonDeterministicProposer()
    system, _ = nd_proposer(
        Item.bronze_ingot(), 
        OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")

def minlp_proposer() -> None:
    minlp_p = MINLPProposer()
    system = minlp_p(
        Item.bronze_ingot(),
        OptimizationMetrics(throughput=0.11),
    )
    system.illustrate(layout="hierarchical")

def list_recipes() -> None:
    recipe_graph = RecipeGraph.from_all_machines()
    output_item_ids = {output.id for recipe in recipe_graph.recipes for output in recipe.outputs}
    recipes_by_stages = [
        (
            len(
                recipe_graph.find_subgraph(output_item_id)
                .return_as_system(output_item_id)
                .machines
            ),
            output_item_id,
        )
        for output_item_id in output_item_ids
    ]

    for stages, output_item_id in sorted(recipes_by_stages):
        print(f"{stages:>3} stages: {output_item_id}")

def main() -> None:
    s = System.coal_to_diamond_line()

    print(s.illustrate())
    print(s.compute_throughput())

    s.compute_utilization()