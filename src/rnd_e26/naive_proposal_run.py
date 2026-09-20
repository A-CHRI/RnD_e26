from line_proposers.naive_proposer.naive_proposer import NaiveProposer
from line_proposers.optimization_metrics import OptimizationMetrics
from rnd_e26.graph_modeling.item import Item

def naive_proposal_run() -> None:
    a = NaiveProposer()
    system = a(Item.bronze_item_casing(), optimization_metrics=OptimizationMetrics(throughput=0.11))
    system.illustrate(layout="hierarchical")
