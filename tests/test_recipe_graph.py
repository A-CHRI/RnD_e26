import pytest
from pathlib import Path
from line_proposers.naive_proposer import RecipeGraph, illustrate, NoPathFoundError


def test_recipe_graph_construction():
    rg = RecipeGraph.from_all_machines()

    # Graph should have items and recipe transformations
    assert len(rg.items) > 100
    assert len(rg.edges) > 150

    # Ensure iron_ore leads to crushed_iron_ore
    succs = rg.successors("iron_ore")
    assert "crushed_iron_ore" in succs
    # In IC2 Experimental, iron_ore does NOT directly produce iron_dust
    assert "iron_dust" not in succs

    # Ensure crushed_iron_ore can lead to purified_crushed_iron_ore and iron_ingot
    crushed_succs = rg.successors("crushed_iron_ore")
    assert "purified_crushed_iron_ore" in crushed_succs
    assert "iron_ingot" in crushed_succs

    # Test predecessors
    ingot_preds = rg.predecessors("iron_ingot")
    assert "iron_dust" in ingot_preds
    assert "crushed_iron_ore" in ingot_preds

    # Machines for edge
    machines = rg.machines_for_edge("iron_ore", "crushed_iron_ore")
    assert "Macerator" in machines


def test_find_connected_components():
    rg = RecipeGraph.from_all_machines()
    components = rg.find_connected_components()
    assert len(components) > 1
    # Main component should contain the vast majority of items (> 100)
    assert len(components[0]) > 100
    # Smallest components are 2 or 3 items (e.g. bone -> bone meal)
    assert len(components[-1]) in (2, 3)


def test_recipe_graph_illustration(tmp_path: Path):
    rg = RecipeGraph.from_all_machines()

    # Test default method illustrate (flow layout, connected_only=True)
    out_file = tmp_path / "test_graph_flow.png"
    ax = rg.illustrate(save_path=out_file, show=False)
    assert ax is not None
    assert out_file.exists()
    assert out_file.stat().st_size > 0

    # Test with standalone recipe sidebar (connected_only=False)
    out_file_side = tmp_path / "test_graph_side.png"
    ax_side = rg.illustrate(save_path=out_file_side, show=False, connected_only=False)
    assert ax_side is not None
    assert out_file_side.exists()
    assert out_file_side.stat().st_size > 0

    # Test spring layout
    out_file_spring = tmp_path / "test_graph_spring.png"
    ax_spring = rg.illustrate(save_path=out_file_spring, show=False, layout="spring")
    assert ax_spring is not None
    assert out_file_spring.exists()
    assert out_file_spring.stat().st_size > 0

    # Test standalone illustrate function
    out_file_func = tmp_path / "test_func.png"
    ax2 = illustrate(rg, save_path=out_file_func, show=False)
    assert ax2 is not None
    assert out_file_func.exists()
    assert out_file_func.stat().st_size > 0


def test_recipe_records_and_co_inputs():
    rg = RecipeGraph.from_all_machines()

    # Verify recipes are tracked
    assert len(rg.recipes) > 140

    # Test multi-input composite recipe: bronze_dust from copper_dust + tin_dust
    bronze_recipes = rg.get_recipes_producing("bronze_dust")
    wb_bronze = [r for r in bronze_recipes if r.machine == "Auto Workbench"]
    assert len(wb_bronze) == 1
    r = wb_bronze[0]
    assert r.is_composite
    assert r.inputs == {"copper_dust": 3, "tin_dust": 1}
    assert r.outputs == {"bronze_dust": 4}

    # Test co-inputs query
    co_inps_copper = rg.get_co_inputs("copper_dust", "bronze_dust")
    assert {"tin_dust": 1} in co_inps_copper

    co_inps_tin = rg.get_co_inputs("tin_dust", "bronze_dust")
    assert {"copper_dust": 3} in co_inps_tin

    # Test edge is_composite flag
    assert rg.is_composite_edge("copper_dust", "bronze_dust")
    assert not rg.is_composite_edge("iron_ore", "crushed_iron_ore")

    # Test 3-ingredient composite recipe: electronic_circuit
    circuit_recipes = rg.get_recipes_producing("electronic_circuit")
    assert len(circuit_recipes) >= 1
    c_rec = circuit_recipes[0]
    assert c_rec.is_composite
    assert c_rec.inputs == {
        "insulated_copper_cable": 6,
        "redstone": 2,
        "refined_iron": 1,
    }
    assert c_rec.outputs == {"electronic_circuit": 1}
    assert c_rec.co_inputs("redstone") == {
        "insulated_copper_cable": 6,
        "refined_iron": 1,
    }

    # Test get_ingredient_combinations
    combos = rg.get_ingredient_combinations("solar_panel")
    assert len(combos) >= 1
    assert combos[0] == {
        "coal_dust": 3,
        "glass": 3,
        "electronic_circuit": 2,
        "generator": 1,
    }


def test_find_subgraph():
    rg = RecipeGraph.from_all_machines()

    # 1. Output iron_ingot without input_items -> path from basic component (iron_ore)
    sub = rg.find_subgraph("iron_ingot")
    assert sub.has_node("iron_ore")
    assert sub.has_node("iron_ingot")
    assert sub.path[0] == "iron_ore"
    assert sub.path[-1] == "iron_ingot"
    # Ensure every step in the path exists as an edge in the subgraph
    for u, v in zip(sub.path[:-1], sub.path[1:]):
        assert sub.has_edge(u, v)

    # 2. Output iron_ingot with specific intermediate input_items
    sub_inter = rg.find_subgraph("iron_ingot", input_items={"crushed_iron_ore"})
    assert sub_inter.path == ["crushed_iron_ore", "iron_ingot"]
    assert len(sub_inter.nodes) == 2
    assert len(sub_inter.edges) == 1

    # 3. No path exists -> raises NoPathFoundError (which subclasses ValueError)
    with pytest.raises(NoPathFoundError):
        rg.find_subgraph("iron_ingot", input_items={"gold_ore"})

    # 4. Unknown output item -> raises NoPathFoundError
    with pytest.raises(NoPathFoundError):
        rg.find_subgraph("nonexistent_item_xyz")

    # 5. Output is already a basic component
    sub_raw = rg.find_subgraph("iron_ore")
    assert sub_raw.path == ["iron_ore"]
    assert len(sub_raw.nodes) == 1
    assert len(sub_raw.edges) == 0

    # 6. Output is already in input_items
    sub_same = rg.find_subgraph("iron_ingot", input_items={"iron_ingot"})
    assert sub_same.path == ["iron_ingot"]
    assert len(sub_same.nodes) == 1
    assert len(sub_same.edges) == 0

    # 7. Subgraph can be illustrated and behaves as both Graph and RecipeGraph
    assert hasattr(sub, "illustrate")
    ax = sub.illustrate(show=False)
    assert ax is not None

    # 8. Composite multi-input recipe: industrial_diamond requires coal and gravel (via flint)
    sub_diamond = rg.find_subgraph("industrial_diamond")
    assert sub_diamond.has_node("industrial_diamond")
    assert sub_diamond.has_node("coal_chunk")
    assert sub_diamond.has_node("compressed_coal_ball")
    assert sub_diamond.has_node("coal_ball")
    assert sub_diamond.has_node("coal_dust")
    assert sub_diamond.has_node("coal")
    assert sub_diamond.has_node("flint")
    assert sub_diamond.has_node("gravel")
    assert sub_diamond.has_edge("gravel", "flint")
    assert sub_diamond.has_edge("flint", "coal_ball")
    assert sub_diamond.has_edge("coal", "coal_dust")
    assert sub_diamond.has_edge("coal_dust", "coal_ball")
    # Verify connected edges are recorded on multi-input edges
    edge_flint = sub_diamond.graph.get_edge("flint", "coal_ball")
    assert hasattr(edge_flint, "connected_edges")
    assert len(edge_flint.connected_edges) > 1


