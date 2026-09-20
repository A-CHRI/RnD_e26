import pytest

def test_pytest():
    assert 1 == 1


def test_naive_proposer():
    from line_proposers.naive_proposer.naive_proposer import NaiveProposer
    from line_proposers.optimization_metrics import OptimizationMetrics
    from rnd_e26.graph_modeling.item import Item
    from rnd_e26.graph_modeling import System

    proposer = NaiveProposer()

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
    from line_proposers.naive_proposer.naive_proposer import NaiveProposer
    from line_proposers.optimization_metrics import OptimizationMetrics
    from rnd_e26.graph_modeling.item import Item
    from rnd_e26.graph_modeling import System

    proposer = NaiveProposer()
    sys = proposer(Item("bronze_item_casing"), optimization_metrics=OptimizationMetrics(throughput=0.1))

    assert isinstance(sys, System)
    assert len(sys.machines) > 0
    t = sys.compute_throughput()
    assert t >= 0.1