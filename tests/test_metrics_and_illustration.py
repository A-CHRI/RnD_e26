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

    # Check that working status is computed
    assert s.flag_working_status
    for m in s.machines:
        assert m.working_status is not None
        assert m.detected_bottleneck is not None

    for p in s.pipes:
        assert p.working_status is not None


def test_illustrate_status_color_modes():
    s = System.coal_to_diamond_line()
    # Test card color mode
    ax_card = s.illustrate(show=False, status_color_mode="card")
    assert ax_card is not None
    assert s.flag_working_status

    # Test border color mode
    ax_border = s.illustrate(show=False, status_color_mode="border")
    assert ax_border is not None


def test_working_status_handles_zero_duration():
    s = System.coal_to_diamond_line()
    s.compute_throughput()
    s.compute_utilization()
    # Shouldn't raise ZeroDivisionError for auto_workbench (duration_ticks=0)
    s.compute_working_status()
    assert s.flag_working_status
    from rnd_e26.graph_modeling.metric_mixin import WorkingStatus
    statuses = {m.id.split("_")[0]: m.working_status for m in s.machines}
    assert any(m.working_status == WorkingStatus.Congested for m in s.machines)
    assert any(m.working_status == WorkingStatus.Starved for m in s.machines)
    assert any(m.working_status == WorkingStatus.Fine for m in s.machines)


def test_layered_ore_processing_line():
    s = System.layered_ore_processing_line()
    assert len(s.machines) == 7
    assert len(s.chests) == 2
    assert len(s.pipes) == 17

    macerators = [m for m in s.machines if "macerator" in m.id]
    furnaces = [m for m in s.machines if "electric_furnace" in m.id]
    assert len(macerators) == 5
    assert len(furnaces) == 2

    # Test illustrate and metrics
    ax = s.illustrate(show=False)
    assert ax is not None
    assert s.flag_working_status
    assert s.flag_throughput
    assert s.flag_utilization
