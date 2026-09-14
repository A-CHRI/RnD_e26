import pytest
from rnd_e26.graph_modeling import System

def test_illustrate_computes_metrics():
    s = System.cobblestone_smelter_line()
    # Before illustrate, metrics are not yet computed
    assert not s.flag_throughput

    # Running illustrate with show=False
    ax = s.illustrate(show=False)
    assert ax is not None
    assert s.flag_throughput

    # Check that machines have throughput and utilization
    for m in s.machines:
        assert m.computed_throughput is not None
        assert m.computed_utilization is not None
        assert 0.0 <= m.computed_utilization <= 1.0

    # Check that pipes have throughput and utilization
    for p in s.pipes:
        assert p.computed_throughput is not None
        assert p.computed_utilization is not None
        assert 0.0 <= p.computed_utilization <= 1.0

    # Check that sink chest has throughput
    sink = [c for c in s.chests if not c.is_source][0]
    assert sink.computed_throughput is not None
    assert sink.computed_throughput > 0.0
