import pytest

def test_naive_proposer():
    from lib import System, Item, NaiveProposer, OptimizationMetrics

    proposer = NaiveProposer()
    simple_system = proposer.recipe_graph.find_subgraph(
        "industrial_diamond"
    ).return_as_system("industrial_diamond")
    assert len(simple_system.machines) == 6
    assert len(simple_system.chests) == 3
    assert len(simple_system.pipes) == 8

    # 1. Base throughput (0.05 items/sec) -> 1 of each machine (6 machines)
    sys_base = proposer(Item.industrial_diamond(), optimization_metrics=OptimizationMetrics(throughput=0.05))
    assert isinstance(sys_base, System)
    assert len(sys_base.machines) == 6
    assert len(sys_base.chests) == 3
    assert len(sys_base.pipes) == 8
    t_base = sys_base.compute_throughput()
    assert abs(t_base - 0.05) < 1e-6

    # 2. Scaled throughput (1.0 items/sec) -> 72 machines meeting throughput >= 1.0
    sys_scaled = proposer(Item.industrial_diamond(), optimization_metrics=OptimizationMetrics(throughput=1.0))
    assert isinstance(sys_scaled, System)
    assert len(sys_scaled.machines) == 72
    t_scaled = sys_scaled.compute_throughput()
    assert t_scaled >= 1.0


def test_bronze_item_casing_no_recursion_error():
    from lib import System, Item, NaiveProposer, OptimizationMetrics

    proposer = NaiveProposer()
    sys = proposer(Item("bronze_item_casing"), optimization_metrics=OptimizationMetrics(throughput=0.1))

    assert isinstance(sys, System)
    assert len(sys.machines) > 0
    t = sys.compute_throughput()
    assert t >= 0.1


def test_recipe_graph_return_as_system_for_raw_item():
    from lib import Item, NaiveProposer

    proposer = NaiveProposer()
    system = proposer.recipe_graph.find_subgraph("iron_ore").return_as_system("iron_ore")

    assert len(system.machines) == 0
    assert len(system.chests) == 2
    assert len(system.pipes) == 1
    assert system.chests[0].items[0].id == Item("iron_ore").id