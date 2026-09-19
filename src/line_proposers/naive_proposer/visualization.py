"""Visualization utilities for RecipeGraph using matplotlib."""

from __future__ import annotations

from collections import defaultdict, deque
from pathlib import Path
from typing import Any, TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .recipe_graph import RecipeGraph
    from rnd_e26.graph_modeling.base_graph import Node, Edge


MACHINE_COLORS: dict[str, str] = {
    "Macerator": "#7B1FA2",          # Purple
    "Electric Furnace": "#D84315",   # Deep orange
    "Induction Furnace": "#C2185B",  # Pink
    "Compressor": "#303F9F",         # Indigo
    "Extractor": "#00796B",          # Teal
    "Ore Washing Plant": "#0288D1",  # Light blue
    "Thermal Centrifuge": "#F57F17", # Amber
    "Metal Former": "#2E7D32",       # Green
    "Canning Machine": "#6D4C41",    # Brown
    "Auto Workbench": "#E65100",     # Dark amber
}


def _find_connected_components(rg: Any, all_nodes: list[Any], all_edges: list[Any]) -> list[list[str]]:
    if hasattr(rg, "find_connected_components"):
        try:
            return rg.find_connected_components()
        except Exception:
            pass

    adj: dict[str, set[str]] = defaultdict(set)
    for e in all_edges:
        adj[e.source].add(e.target)
        adj[e.target].add(e.source)

    visited: set[str] = set()
    components: list[list[str]] = []
    for n in all_nodes:
        nid = n.id if hasattr(n, "id") else str(n)
        if nid in visited:
            continue
        comp: list[str] = []
        q = deque([nid])
        visited.add(nid)
        while q:
            curr = q.popleft()
            comp.append(curr)
            for neighbor in adj[curr]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    q.append(neighbor)
        components.append(comp)
    components.sort(key=len, reverse=True)
    return components


def _get_predecessors(rg: Any, nid: str, all_edges: list[Any]) -> list[str]:
    if hasattr(rg, "predecessors"):
        try:
            return rg.predecessors(nid)
        except Exception:
            pass
    return [e.source for e in all_edges if e.target == nid]


def _get_successors(rg: Any, nid: str, all_edges: list[Any]) -> list[str]:
    if hasattr(rg, "successors"):
        try:
            return rg.successors(nid)
        except Exception:
            pass
    return [e.target for e in all_edges if e.source == nid]


def _machines_for_edge(rg: Any, source_id: str, target_id: str, edge: Any = None) -> list[str]:
    if hasattr(rg, "machines_for_edge"):
        try:
            return rg.machines_for_edge(source_id, target_id)
        except Exception:
            pass
    if edge is not None and hasattr(edge, "data") and isinstance(edge.data, dict):
        return edge.data.get("machines", [])
    return []


def _flow_layout(
    nodes: list[Any],
    edges: list[Any],
    rg: Any,
    active_ids: set[str],
) -> dict[str, tuple[float, float]]:
    """Arrange items in left-to-right production tiers with vertical anti-collision."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        nid = getattr(nodes[0], "id", str(nodes[0]))
        return {nid: (0.5, 0.5)}

    id_to_idx = {getattr(node, "id", str(node)): i for i, node in enumerate(nodes)}

    # 1. Compute shortest path rank from raw materials
    in_degs = {nid: sum(1 for p in _get_predecessors(rg, nid, edges) if p in active_ids) for nid in active_ids}
    sources = [nid for nid, d in in_degs.items() if d == 0]

    shortest_dist: dict[str, int] = {}
    q = deque([(s, 0) for s in sources])
    for s in sources:
        shortest_dist[s] = 0

    while q:
        curr, d = q.popleft()
        for succ in _get_successors(rg, curr, edges):
            if succ in active_ids and succ not in shortest_dist:
                shortest_dist[succ] = d + 1
                q.append((succ, d + 1))

    for nid in active_ids:
        if nid not in shortest_dist:
            shortest_dist[nid] = 2

    max_rank = max(shortest_dist.values()) if shortest_dist else 1
    if max_rank == 0:
        max_rank = 1

    # 2. Initial placement: X by rank, Y spaced evenly within rank
    pos = np.zeros((n, 2))
    for r in range(max_rank + 1):
        r_indices = [i for i, node in enumerate(nodes) if shortest_dist.get(getattr(node, "id", str(node)), 0) == r]
        count = len(r_indices)
        if count > 0:
            ys = np.linspace(-0.85, 0.85, count) if count > 1 else np.array([0.0])
            for idx, y in zip(r_indices, ys):
                pos[idx, 0] = r / max_rank
                pos[idx, 1] = y

    # 3. Relaxation with soft rank anchoring and repulsion
    iterations = 250
    temp = 0.4
    cooling = temp / (iterations + 1)
    k = 0.9 / np.sqrt(max(n, 1))

    for _ in range(iterations):
        delta = pos[:, np.newaxis, :] - pos[np.newaxis, :, :]
        dist = np.linalg.norm(delta, axis=2, keepdims=True)
        dist = np.where(dist < 0.0001, 0.0001, dist)
        rep = (k * k / (dist * dist)) * delta
        np.fill_diagonal(rep[:, :, 0], 0)
        np.fill_diagonal(rep[:, :, 1], 0)
        disp = rep.sum(axis=1)

        for e in edges:
            src = getattr(e, "source", None)
            tgt = getattr(e, "target", None)
            if src not in id_to_idx or tgt not in id_to_idx:
                continue
            i = id_to_idx[src]
            j = id_to_idx[tgt]
            d = pos[j] - pos[i]
            dn = np.linalg.norm(d)
            if dn < 0.0001:
                continue
            force = (dn / k) * d
            disp[i] += force
            disp[j] -= force

        # Anchor X tightly to rank
        for i, node in enumerate(nodes):
            nid = getattr(node, "id", str(node))
            target_x = shortest_dist.get(nid, 0) / max_rank
            disp[i, 0] += 3.0 * (target_x - pos[i, 0])

        disp_norm = np.linalg.norm(disp, axis=1, keepdims=True)
        disp_norm = np.where(disp_norm < 0.0001, 0.0001, disp_norm)
        pos += (disp / disp_norm) * np.minimum(disp_norm, temp)
        temp -= cooling

    # 4. Anti-collision passes along Y
    min_y = 0.042
    for _ in range(35):
        for i in range(n):
            for j in range(i + 1, n):
                if abs(pos[i, 0] - pos[j, 0]) < 0.09 and abs(pos[i, 1] - pos[j, 1]) < min_y:
                    dy = pos[i, 1] - pos[j, 1]
                    push = 0.5 * (min_y - abs(dy))
                    sign = 1 if dy >= 0 else -1
                    pos[i, 1] += sign * push
                    pos[j, 1] -= sign * push

    # Normalize to [0.03, 0.97]
    mins = pos.min(axis=0)
    maxs = pos.max(axis=0)
    span = np.where(maxs - mins < 0.001, 1.0, maxs - mins)
    pos = 0.03 + 0.94 * (pos - mins) / span

    return {getattr(nodes[i], "id", str(nodes[i])): (pos[i, 0], pos[i, 1]) for i in range(n)}


def _spring_layout(
    nodes: list[Any],
    edges: list[Any],
    iterations: int = 400,
    seed: int = 42,
) -> dict[str, tuple[float, float]]:
    """Fruchterman-Reingold spring layout with proper attraction scaling."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        nid = getattr(nodes[0], "id", str(nodes[0]))
        return {nid: (0.5, 0.5)}

    rng = np.random.default_rng(seed)
    pos = rng.uniform(-1, 1, size=(n, 2))
    id_to_idx = {getattr(node, "id", str(node)): i for i, node in enumerate(nodes)}

    k = 1.3 / np.sqrt(max(n, 1))
    temp = 1.0
    cooling = temp / (iterations + 1)

    for _ in range(iterations):
        delta = pos[:, np.newaxis, :] - pos[np.newaxis, :, :]
        dist = np.linalg.norm(delta, axis=2, keepdims=True)
        dist = np.where(dist < 0.001, 0.001, dist)
        rep = (k * k / (dist * dist)) * delta
        np.fill_diagonal(rep[:, :, 0], 0)
        np.fill_diagonal(rep[:, :, 1], 0)
        disp = rep.sum(axis=1)

        for edge in edges:
            src = getattr(edge, "source", None)
            tgt = getattr(edge, "target", None)
            if src not in id_to_idx or tgt not in id_to_idx:
                continue
            i = id_to_idx[src]
            j = id_to_idx[tgt]
            d = pos[j] - pos[i]
            dn = np.linalg.norm(d)
            if dn < 0.001:
                continue
            force = (dn / k) * d
            disp[i] += force
            disp[j] -= force

        disp_norm = np.linalg.norm(disp, axis=1, keepdims=True)
        disp_norm = np.where(disp_norm < 0.001, 0.001, disp_norm)
        pos += (disp / disp_norm) * np.minimum(disp_norm, temp)
        temp -= cooling

    # Anti-collision pass
    min_dist = 0.035
    for _ in range(30):
        delta = pos[:, np.newaxis, :] - pos[np.newaxis, :, :]
        dist = np.linalg.norm(delta, axis=2)
        np.fill_diagonal(dist, 999)
        too_close = dist < min_dist
        if not np.any(too_close):
            break
        for i in range(n):
            close_j = np.where(too_close[i])[0]
            for j in close_j:
                d = pos[i] - pos[j]
                dn = np.linalg.norm(d)
                push = (d / dn) * (min_dist - dn) * 0.5 if dn >= 0.0001 else rng.uniform(-0.01, 0.01, size=2)
                pos[i] += push
                pos[j] -= push

    mins = pos.min(axis=0)
    maxs = pos.max(axis=0)
    span = np.where(maxs - mins < 0.001, 1.0, maxs - mins)
    pos = 0.03 + 0.94 * (pos - mins) / span

    return {getattr(nodes[i], "id", str(nodes[i])): (pos[i, 0], pos[i, 1]) for i in range(n)}


def _draw_standalone_sidebar(
    ax: Any,
    satellites: list[list[str]],
    node_map: dict[str, Any],
    machine_colors: dict[str, str],
    rg: Any,
    all_edges: list[Any],
) -> None:
    """Render small independent recipes in a clean, legible side panel."""
    ax.axis("off")
    ax.set_title("Standalone Recipes", fontsize=11, fontweight="bold", pad=8, color="#212121")

    n_sat = len(satellites)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, max(n_sat, 1))

    for row_idx, comp in enumerate(satellites):
        y = n_sat - 1 - row_idx
        inputs = [nid for nid in comp if len(_get_predecessors(rg, nid, all_edges)) == 0]
        outputs = [nid for nid in comp if len(_get_successors(rg, nid, all_edges)) == 0]

        ax.fill_between(
            [0.02, 0.98], [y - 0.42, y - 0.42], [y + 0.42, y + 0.42],
            color="#FAFAFA", edgecolor="#E0E0E0", lw=0.8, zorder=1
        )

        edge_machines: list[str] = []
        for i_id in inputs:
            for o_id in outputs:
                m = _machines_for_edge(rg, i_id, o_id)
                if m:
                    edge_machines.extend(m)

        m_name = edge_machines[0] if edge_machines else "Recipe"
        m_color = machine_colors.get(m_name, "#757575")

        def _label_of(item_id: str) -> str:
            n = node_map.get(item_id)
            if n is not None and hasattr(n, "label") and n.label:
                return n.label
            return item_id.replace("_", " ").title()

        if len(inputs) == 1 and len(outputs) == 1:
            in_label = _label_of(inputs[0])
            out_label = _label_of(outputs[0])

            ax.text(
                0.22, y, in_label,
                ha="center", va="center", fontsize=6.8, fontweight="bold",
                color="#1B5E20",
                bbox=dict(boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#81C784", lw=0.8),
                zorder=3,
            )
            ax.annotate(
                "", xy=(0.74, y), xytext=(0.38, y),
                arrowprops=dict(
                    arrowstyle="-|>", color=m_color, lw=1.2, shrinkA=4, shrinkB=4
                ),
                zorder=2,
            )
            ax.text(
                0.56, y + 0.16, m_name,
                ha="center", va="bottom", fontsize=5.8, color=m_color, fontweight="bold",
                zorder=4,
            )
            ax.text(
                0.86, y, out_label,
                ha="center", va="center", fontsize=6.8, fontweight="bold",
                color="#1A237E",
                bbox=dict(boxstyle="round,pad=0.2", fc="#E8EAF6", ec="#9FA8DA", lw=0.8),
                zorder=3,
            )
        else:
            in_labels = " + ".join(_label_of(i) for i in inputs)
            out_labels = " + ".join(_label_of(o) for o in outputs)
            ax.text(
                0.28, y, in_labels,
                ha="center", va="center", fontsize=6.0, fontweight="bold",
                color="#1B5E20",
                bbox=dict(boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#81C784", lw=0.8),
                zorder=3,
            )
            ax.annotate(
                "", xy=(0.76, y), xytext=(0.54, y),
                arrowprops=dict(
                    arrowstyle="-|>", color=m_color, lw=1.2, shrinkA=4, shrinkB=4
                ),
                zorder=2,
            )
            ax.text(
                0.65, y + 0.16, m_name,
                ha="center", va="bottom", fontsize=5.8, color=m_color, fontweight="bold",
                zorder=4,
            )
            ax.text(
                0.88, y, out_labels,
                ha="center", va="center", fontsize=6.0, fontweight="bold",
                color="#1A237E",
                bbox=dict(boxstyle="round,pad=0.2", fc="#E8EAF6", ec="#9FA8DA", lw=0.8),
                zorder=3,
            )


def illustrate(
    recipe_graph: Any = None,
    save_path: str | Path | None = None,
    show: bool = True,
    figsize: tuple[float, float] | None = None,
    title: str | None = None,
    connected_only: bool = True,
    layout: str = "flow",
    ax: Any = None,
    **kwargs: Any,
) -> Any:
    """Draw the recipe graph with clear readable badges, flow layout, and component handling.

    Can be called as:
      - a method: `rg.illustrate(save_path=..., show=False)`
      - a standalone function: `illustrate(rg, save_path=..., show=False)`
      - or with no arguments: `illustrate()` (constructs from all machines)
    """
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.lines import Line2D

    if recipe_graph is None:
        from .recipe_graph import RecipeGraph
        recipe_graph = RecipeGraph.from_all_machines()

    rg = recipe_graph

    # Extract nodes and edges
    if hasattr(rg, "graph") and rg.graph is not None:
        all_nodes = list(rg.graph.nodes)
        all_edges = list(rg.graph.edges)
    elif hasattr(rg, "nodes"):
        all_nodes = list(rg.nodes)
        all_edges = list(getattr(rg, "edges", []))
    elif hasattr(rg, "items"):
        from rnd_e26.graph_modeling.base_graph import Node
        all_nodes = [Node(id=i, label=i.replace("_", " ").title()) for i in rg.items]
        all_edges = []
    else:
        all_nodes = []
        all_edges = []

    if not all_nodes:
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize or (8, 4))
        ax.text(0.5, 0.5, "No items in recipe graph", ha="center", va="center", fontsize=12)
        ax.axis("off")
        if save_path:
            out_path = Path(save_path)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            ax.figure.savefig(out_path, dpi=160, bbox_inches="tight")
        if show:
            plt.show()
        return ax

    # ── Group components ─────────────────────────────────────────
    components = _find_connected_components(rg, all_nodes, all_edges)
    main_comp_ids = set(components[0]) if components else set()
    satellite_comps = components[1:] if len(components) > 1 else []

    if connected_only or not satellite_comps:
        active_ids = main_comp_ids
        satellites_to_draw: list[list[str]] = []
    else:
        active_ids = main_comp_ids
        satellites_to_draw = satellite_comps

    display_nodes = [n for n in all_nodes if getattr(n, "id", str(n)) in active_ids]
    display_edges = [
        e for e in all_edges
        if getattr(e, "source", None) in active_ids and getattr(e, "target", None) in active_ids
    ]
    node_map = {getattr(n, "id", str(n)): n for n in all_nodes}

    # ── Categorise item roles ────────────────────────────────────
    raw_materials: set[str] = set()
    end_products: set[str] = set()
    intermediates: set[str] = set()

    for nid in active_ids:
        has_pred = any(src in active_ids for src in _get_predecessors(rg, nid, all_edges))
        has_succ = any(tgt in active_ids for tgt in _get_successors(rg, nid, all_edges))
        if has_pred and has_succ:
            intermediates.add(nid)
        elif has_pred:
            end_products.add(nid)
        else:
            raw_materials.add(nid)

    # ── Compute layout ───────────────────────────────────────────
    if str(layout).lower() == "spring":
        pos = _spring_layout(display_nodes, display_edges)
    else:
        pos = _flow_layout(display_nodes, display_edges, rg, active_ids)

    # ── Setup Figure & Axes ──────────────────────────────────────
    has_sidebar = bool(satellites_to_draw and not connected_only)
    if ax is not None and not has_sidebar:
        ax_main = ax
        fig = ax_main.figure
    else:
        default_figsize = (24, 14) if has_sidebar else (20, 13)
        use_figsize = figsize or default_figsize
        if has_sidebar:
            fig, (ax_main, ax_side) = plt.subplots(
                1, 2, figsize=use_figsize, gridspec_kw={"width_ratios": [3.6, 1.0]}
            )
        else:
            fig, ax_main = plt.subplots(figsize=use_figsize)
            ax_side = None

    # ── Main Graph Title & Subtitle ──────────────────────────────
    main_title = title or "IndustrialCraft 2 — Recipe Transformation Graph"
    ax_main.text(
        0.5, 1.02, main_title,
        transform=ax_main.transAxes, ha="center", va="bottom",
        fontsize=15, fontweight="bold", color="#212121",
    )
    sub_text = (
        f"Connected Manufacturing Network: {len(display_nodes)} items, {len(display_edges)} recipe transformations"
    )
    if connected_only and satellite_comps:
        sub_text += f" | {len(satellite_comps)} standalone recipes omitted (use connected_only=False to show sidebar)"
    ax_main.text(
        0.5, 1.002, sub_text,
        transform=ax_main.transAxes, ha="center", va="bottom",
        fontsize=9.5, color="#616161",
    )

    ax_main.set_xlim(-0.04, 1.04)
    ax_main.set_ylim(-0.04, 1.04)
    ax_main.axis("off")

    # ── Draw Edges ───────────────────────────────────────────────
    has_any_composite_edges = False
    edge_set = {(getattr(e, "source", None), getattr(e, "target", None)) for e in display_edges}

    for edge in display_edges:
        src = getattr(edge, "source", None)
        tgt = getattr(edge, "target", None)
        if src not in pos or tgt not in pos:
            continue
        sx, sy = pos[src]
        tx, ty = pos[tgt]

        machines = _machines_for_edge(rg, src, tgt, edge)
        color = MACHINE_COLORS.get(machines[0], "#757575") if machines else "#757575"

        is_comp = False
        if hasattr(rg, "is_composite_edge"):
            try:
                is_comp = rg.is_composite_edge(src, tgt)
            except Exception:
                pass
        if not is_comp and hasattr(edge, "data") and isinstance(edge.data, dict):
            is_comp = edge.data.get("is_composite", False)

        if is_comp:
            has_any_composite_edges = True

        is_bidirectional = (tgt, src) in edge_set
        arc_rad = 0.12 if is_bidirectional else 0.05
        linestyle = "--" if is_comp else "-"

        ax_main.annotate(
            "",
            xy=(tx, ty), xytext=(sx, sy),
            arrowprops=dict(
                arrowstyle="-|>",
                mutation_scale=11,
                color=color,
                lw=1.1 if not is_comp else 1.3,
                linestyle=linestyle,
                alpha=0.6,
                shrinkA=15,
                shrinkB=15,
                connectionstyle=f"arc3,rad={arc_rad}",
            ),
            zorder=2,
        )

    # ── Draw Nodes ───────────────────────────────────────────────
    for nid in active_ids:
        if nid not in pos:
            continue
        x, y = pos[nid]
        node = node_map.get(nid)
        requires_comp = False
        if node is not None and hasattr(node, "data") and isinstance(node.data, dict):
            requires_comp = node.data.get("requires_composite", False)

        if nid in raw_materials:
            fc, ec, tc = "#E8F5E9", "#2E7D32", "#1B5E20"  # Raw: Green
        elif nid in end_products:
            fc, ec, tc = "#E8EAF6", "#3F51B5", "#1A237E"  # End: Indigo
        else:
            fc, ec = "#FFF8E1", "#F57F17"                 # Intermediate: Amber
            tc = "#4E342E"

        label = getattr(node, "label", None) or nid.replace("_", " ").title()
        if requires_comp and nid not in raw_materials:
            label_text = f"{label} *"
        else:
            label_text = label

        ax_main.text(
            x, y, label_text,
            ha="center", va="center",
            fontsize=7.5,
            fontweight="bold",
            color=tc,
            bbox=dict(
                boxstyle="round,pad=0.25,rounding_size=0.15",
                fc=fc,
                ec=ec,
                lw=1.2,
                alpha=0.96,
            ),
            zorder=5,
        )

    # ── Main Legend ──────────────────────────────────────────────
    legend_handles = []
    present_machines = sorted({
        m for e in display_edges
        for m in _machines_for_edge(rg, getattr(e, "source", None), getattr(e, "target", None), e)
    })
    for name in present_machines:
        c = MACHINE_COLORS.get(name, "#757575")
        legend_handles.append(mpatches.Patch(color=c, label=name))

    # Node roles
    legend_handles.append(mpatches.Patch(facecolor="#E8F5E9", edgecolor="#2E7D32", label="Raw Material"))
    legend_handles.append(mpatches.Patch(facecolor="#FFF8E1", edgecolor="#F57F17", label="Intermediate"))
    legend_handles.append(mpatches.Patch(facecolor="#E8EAF6", edgecolor="#3F51B5", label="End Product"))

    # Recipe structure edge legend
    legend_handles.append(Line2D([0], [0], color="#616161", lw=1.2, label="Single Input"))
    if has_any_composite_edges:
        legend_handles.append(Line2D([0], [0], color="#616161", lw=1.3, linestyle="--", label="Requires Co-Inputs (A + B)"))

    ax_main.legend(
        handles=legend_handles,
        loc="upper left",
        bbox_to_anchor=(0.0, 0.98),
        fontsize=7.5,
        framealpha=0.92,
        title="Machines, Roles & Recipes (* = multi-ingredient)",
        title_fontsize=8.5,
        ncol=2,
    )

    # ── Standalone Recipes Sidebar ───────────────────────────────
    if has_sidebar and ax_side is not None:
        _draw_standalone_sidebar(ax_side, satellites_to_draw, node_map, MACHINE_COLORS, rg, all_edges)

    plt.tight_layout()

    if save_path:
        out_path = Path(save_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=160, bbox_inches="tight")

    if show:
        plt.show()

    return ax_main


illustrate_recipe_graph = illustrate
