"""Visualization utilities for Minecraft IC2/BuildCraft graphs using matplotlib."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any, TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .system import System

# Visual styling for nodes and pipes
PIPE_COLORS: dict[str, str] = {
    "wooden_transport_pipe": "#8D6E63",       # Wood brown
    "cobblestone_transport_pipe": "#78909C",  # Cobble gray
    "stone_transport_pipe": "#607D8B",        # Stone slate
    "iron_transport_pipe": "#455A64",         # Dark iron
    "golden_transport_pipe": "#FFA000",       # Gold
    "diamond_transport_pipe": "#00ACC1",      # Diamond cyan
}

MACHINE_BORDER_COLORS: dict[str, str] = {
    "macerator": "#7B1FA2",
    "electric_furnace": "#D84315",
    "compressor": "#303F9F",
    "extractor": "#00796B",
    "induction_furnace": "#C2185B",
    "mass_fabricator": "#AA00FF",
    "recycler": "#33691E",
    "auto_workbench": "#E65100",
}

MACHINE_COLORS: dict[str, dict[str, str]] = {
    "macerator": {"ec": "#7B1FA2", "fc": "#F3E5F5", "tc": "#4A148C"},          # Purple
    "electric_furnace": {"ec": "#D84315", "fc": "#FBE9E7", "tc": "#BF360C"},   # Deep orange
    "induction_furnace": {"ec": "#C2185B", "fc": "#FCE4EC", "tc": "#880E4F"},  # Pink/magenta
    "compressor": {"ec": "#303F9F", "fc": "#E8EAF6", "tc": "#1A237E"},         # Indigo
    "extractor": {"ec": "#00796B", "fc": "#E0F2F1", "tc": "#004D40"},          # Teal
    "mass_fabricator": {"ec": "#AA00FF", "fc": "#F3E5F5", "tc": "#4A148C"},    # Electric purple
    "recycler": {"ec": "#33691E", "fc": "#F1F8E9", "tc": "#1B5E20"},           # Green
    "auto_workbench": {"ec": "#E65100", "fc": "#FFF3E0", "tc": "#BF360C"},     # Amber/Wood
}

DEFAULT_MACHINE_COLOR: dict[str, str] = {
    "ec": "#546E7A",
    "fc": "#ECEFF1",
    "tc": "#263238",
}

try:
    from ..minecraft_data import TICKS_PER_SECOND
except ImportError:
    TICKS_PER_SECOND = 20

try:
    from .metric_mixin import WorkingStatus
except ImportError:
    WorkingStatus = None  # type: ignore[assignment]

WORKING_STATUS_STYLES: dict[Any, dict[str, str]] = {}
if WorkingStatus is not None:
    WORKING_STATUS_STYLES = {
        WorkingStatus.Fine: {
            "ec": "#2E7D32",       # Forest green
            "fc": "#E8F5E9",       # Soft green
            "tc": "#1B5E20",
            "label": "Fine",
        },
        WorkingStatus.Congested: {
            "ec": "#C62828",       # Crimson red
            "fc": "#FFEBEE",       # Soft red
            "tc": "#B71C1C",
            "label": "Congested",
        },
        WorkingStatus.Starved: {
            "ec": "#EF6C00",       # Amber orange
            "fc": "#FFF3E0",       # Soft orange
            "tc": "#E65100",
            "label": "Starved",
        },
    }


def _shorten_pipe_label(name: str) -> str:
    """Return a compact, readable label for a transport pipe."""
    s = name.replace(" Transport Pipe", " Pipe")
    s = s.replace("Cobblestone", "Cobble")
    return s


def _format_pipe_label(edge: Any) -> str:
    """Return a compact label for a pipe including throughput and utilization if computed."""
    name = getattr(edge, "name", "Pipe")
    base = _shorten_pipe_label(name)
    metric_parts = []
    tp = getattr(edge, "computed_throughput", None)
    if tp is not None:
        tp_s = tp * TICKS_PER_SECOND
        metric_parts.append(f"TP: {tp_s:.2f}/s" if tp_s >= 0.01 else f"TP: {tp_s:.3g}/s")
    ut = getattr(edge, "computed_utilization", None)
    if ut is not None:
        metric_parts.append(f"Util: {ut * 100:.0f}%")
    st = getattr(edge, "working_status", None)
    if st is not None and hasattr(st, "name") and st.name != "Fine":
        metric_parts.append(f"Status: {st.name}")

    if metric_parts:
        return f"{base}\n" + " | ".join(metric_parts)
    return base


def _intersect_box(
    cx: float, cy: float, hw: float, hh: float, target_x: float, target_y: float
) -> tuple[float, float]:
    """Find the intersection point of a ray from box center (cx, cy) to (target_x, target_y) with box boundary."""
    dx = target_x - cx
    dy = target_y - cy
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return cx, cy
    t_x = (hw / abs(dx)) if abs(dx) > 1e-9 else 1e9
    t_y = (hh / abs(dy)) if abs(dy) > 1e-9 else 1e9
    t = min(t_x, t_y)
    return cx + t * dx, cy + t * dy


def _is_dag(nodes: list[str], edges: list[tuple[str, str]]) -> bool:
    """Return True if the directed graph has no cycles."""
    in_deg = {nid: 0 for nid in nodes}
    adj: dict[str, list[str]] = defaultdict(list)
    for src, tgt in edges:
        if src in in_deg and tgt in in_deg:
            in_deg[tgt] += 1
            adj[src].append(tgt)

    queue = [nid for nid in nodes if in_deg[nid] == 0]
    visited_count = 0
    while queue:
        curr = queue.pop(0)
        visited_count += 1
        for neighbor in adj[curr]:
            in_deg[neighbor] -= 1
            if in_deg[neighbor] == 0:
                queue.append(neighbor)

    return visited_count == len(nodes)


def hierarchical_layout(
    nodes: list[str],
    edges: list[tuple[str, str]],
    source_nodes: set[str] | None = None,
    dx: float = 4.4,
    dy: float = 2.4,
    return_meta: bool = False,
) -> Any:
    """Assign 2D positions placing sources on the left and downstream targets on the right.

    Encompasses arbitrary graph sizes with cycle-aware layering and predecessor-guided
    vertical ordering to minimize edge crossings.

    Args:
        nodes: List of node IDs.
        edges: List of (source_id, target_id) pairs.
        source_nodes: Optional set of node IDs to force as root layer nodes.
        dx: Horizontal distance between consecutive layers.
        dy: Vertical distance between adjacent nodes in the same layer.
        return_meta: If True, returns (pos, back_edges, num_layers, max_layer_size).
            If False, returns just pos.

    Returns:
        dict mapping node_id to (x, y) coordinates (or tuple with metadata if return_meta is True).
    """
    n = len(nodes)
    if n == 0:
        return ({}, set(), 0, 0) if return_meta else {}
    if n == 1:
        pos = {nodes[0]: (0.0, 0.0)}
        return (pos, set(), 1, 1) if return_meta else pos

    sources = set(source_nodes or set())
    adj: dict[str, list[str]] = defaultdict(list)
    rev_adj: dict[str, list[str]] = defaultdict(list)
    for src, tgt in edges:
        adj[src].append(tgt)
        rev_adj[tgt].append(src)

    in_deg = {nid: 0 for nid in nodes}
    for src, tgt in edges:
        if src in in_deg and tgt in in_deg:
            in_deg[tgt] += 1

    zero_in = [nid for nid in nodes if in_deg[nid] == 0 or nid in sources]
    if not zero_in and nodes:
        zero_in = [nodes[0]]

    # Detect back-edges (cycles) via DFS
    visited: dict[str, int] = {}
    back_edges: set[tuple[str, str]] = set()

    def dfs(u: str) -> None:
        visited[u] = 1
        for v in adj[u]:
            if v not in visited:
                dfs(v)
            elif visited[v] == 1:
                back_edges.add((u, v))
        visited[u] = 2

    for start in zero_in:
        if start not in visited:
            dfs(start)
    for nid in nodes:
        if nid not in visited:
            dfs(nid)

    # Compute layers on DAG
    dag_adj: dict[str, list[str]] = defaultdict(list)
    for src, tgt in edges:
        if (src, tgt) not in back_edges:
            dag_adj[src].append(tgt)

    layers = {nid: 0 for nid in zero_in}
    for _ in range(len(nodes)):
        changed = False
        for u in list(layers.keys()):
            for v in dag_adj[u]:
                if v not in layers or layers[v] < layers[u] + 1:
                    layers[v] = layers[u] + 1
                    changed = True
        if not changed:
            break

    for nid in nodes:
        if nid not in layers:
            layers[nid] = 0

    layers_dict: dict[int, list[str]] = defaultdict(list)
    for nid in nodes:
        layers_dict[layers[nid]].append(nid)

    sorted_layers = sorted(layers_dict.keys())
    num_layers = len(sorted_layers)
    max_layer_size = max((len(nodes_in_l) for nodes_in_l in layers_dict.values()), default=1)

    pos: dict[str, tuple[float, float]] = {}
    for l_idx, layer_k in enumerate(sorted_layers):
        nodes_in_l = layers_dict[layer_k]
        if l_idx > 0:
            def pred_y(nid: str) -> float:
                preds = [p for p in rev_adj[nid] if (p, nid) not in back_edges]
                y_vals = [pos[p][1] for p in preds if p in pos]
                return sum(y_vals) / len(y_vals) if y_vals else 0.0
            nodes_in_l.sort(key=pred_y, reverse=True)

        m = len(nodes_in_l)
        x = l_idx * dx
        for i, nid in enumerate(nodes_in_l):
            y = 0.0 if m == 1 else ((m - 1) / 2.0 - i) * dy
            pos[nid] = (x, y)

    if return_meta:
        return pos, back_edges, num_layers, max_layer_size
    return pos


def circular_layout(nodes: list[str]) -> dict[str, tuple[float, float]]:
    """Place nodes along a circle with adaptive radius."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.0, 0.0)}

    radius = max(3.5, (n * 3.8) / (2 * np.pi))
    angles = np.linspace(np.pi / 2, 2 * np.pi + np.pi / 2, n, endpoint=False)
    return {
        nid: (radius * float(np.cos(ang)), radius * float(np.sin(ang)))
        for nid, ang in zip(nodes, angles)
    }


def spring_layout(
    nodes: list[str],
    edges: list[tuple[str, str]],
    iterations: int = 60,
    seed: int = 42,
) -> dict[str, tuple[float, float]]:
    """Fruchterman-Reingold force-directed layout with adaptive dimensions."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.0, 0.0)}

    np.random.seed(seed)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    radius = max(3.0, np.sqrt(n) * 2.5)
    pos = np.column_stack([np.cos(angles), np.sin(angles)]) * radius
    node_idx = {nid: i for i, nid in enumerate(nodes)}

    k = max(2.5, np.sqrt(radius * radius / n))
    temp = radius * 0.2

    for _ in range(iterations):
        disp = np.zeros_like(pos)
        for i in range(n):
            for j in range(i + 1, n):
                delta = pos[i] - pos[j]
                dist = np.linalg.norm(delta) + 1e-6
                force = (k * k) / dist
                d = (delta / dist) * force
                disp[i] += d
                disp[j] -= d
        for src, tgt in edges:
            if src in node_idx and tgt in node_idx:
                i, j = node_idx[src], node_idx[tgt]
                delta = pos[i] - pos[j]
                dist = np.linalg.norm(delta) + 1e-6
                force = (dist * dist) / k
                d = (delta / dist) * force
                disp[i] -= d
                disp[j] += d

        length = np.linalg.norm(disp, axis=1, keepdims=True) + 1e-6
        pos += (disp / length) * np.minimum(length, temp)
        temp *= 0.95

    return {nodes[i]: (float(pos[i, 0]), float(pos[i, 1])) for i in range(n)}


def star_layout(
    nodes: list[str],
    edges: list[tuple[str, str]],
    sink_node: str | None = None,
    min_radius: float = 9.0,
    radius_step: float = 8.5,
    return_meta: bool = False,
) -> Any:
    """Assign 2D positions in a star / radial topology centered on the sink node.

    Upstream factory branches radiate outward in all directions, with raw material
    sources placed on the outer ring and intermediate machines processing inward toward
    the central sink.

    Args:
        nodes: List of node IDs.
        edges: List of (source_id, target_id) pairs.
        sink_node: Optional node ID to place at the center (0, 0). If None,
            automatically detected as a node with out-degree 0.
        min_radius: Radius for the first ring around the center node.
        radius_step: Radial distance between consecutive topological rings.
        return_meta: If True, returns (pos, center_node, max_radius, angles).
            If False, returns just pos.

    Returns:
        dict mapping node_id to (x, y) coordinates, or tuple with metadata if return_meta is True.
    """
    n = len(nodes)
    if n == 0:
        return ({}, None, 0.0, {}) if return_meta else {}
    if n == 1:
        pos = {nodes[0]: (0.0, 0.0)}
        return (pos, nodes[0], 0.0, {nodes[0]: 0.0}) if return_meta else pos

    if sink_node is not None and sink_node in nodes:
        center_node = sink_node
    else:
        out_deg = {nid: 0 for nid in nodes}
        for src, tgt in edges:
            if src in out_deg:
                out_deg[src] += 1
        sinks = [nid for nid in nodes if out_deg[nid] == 0]
        center_node = sinks[0] if sinks else nodes[-1]

    adj: dict[str, list[str]] = defaultdict(list)
    rev_adj: dict[str, list[str]] = defaultdict(list)
    for src, tgt in edges:
        if src in nodes and tgt in nodes:
            adj[src].append(tgt)
            rev_adj[tgt].append(src)

    # 1. Reverse topological layering from center_node
    rings = {center_node: 0}
    for _ in range(len(nodes)):
        changed = False
        for u in nodes:
            if u == center_node:
                continue
            targets = [t for t in adj[u] if t in rings]
            if targets:
                new_r = max(rings[t] for t in targets) + 1
                if u not in rings or rings[u] != new_r:
                    rings[u] = new_r
                    changed = True
        if not changed:
            break

    max_r = max(rings.values(), default=0)
    for u in nodes:
        if u not in rings:
            rings[u] = max_r + 1

    # 2. Reverse BFS / DFS spanning tree from center_node
    children_tree: dict[str, list[str]] = defaultdict(list)
    visited = {center_node}
    queue = [center_node]
    while queue:
        curr = queue.pop(0)
        preds = sorted(rev_adj[curr], key=lambda x: -rings[x])
        for p in preds:
            if p not in visited:
                visited.add(p)
                children_tree[curr].append(p)
                queue.append(p)

    for u in nodes:
        if u not in visited:
            children_tree[center_node].append(u)
            visited.add(u)

    # 3. Leaf weight calculation for angular sector allocation
    def count_leaves(u: str) -> int:
        if not children_tree[u]:
            return 1
        return sum(count_leaves(c) for c in children_tree[u])

    angles: dict[str, float] = {center_node: 0.0}

    def assign_wedges(u: str, theta_start: float, theta_end: float) -> None:
        kids = children_tree[u]
        if not kids:
            return
        total_w = sum(count_leaves(k) for k in kids)
        curr_t = theta_start
        span = theta_end - theta_start
        for k in kids:
            k_w = count_leaves(k)
            k_span = span * (k_w / total_w)
            mid_t = curr_t + k_span / 2.0
            angles[k] = mid_t
            assign_wedges(k, curr_t, curr_t + k_span)
            curr_t += k_span

    assign_wedges(center_node, 0.0, 2.0 * np.pi)

    # 4. Enforce minimum angular separation within the same ring
    ring_nodes: dict[int, list[str]] = defaultdict(list)
    for u in nodes:
        if u != center_node:
            ring_nodes[rings[u]].append(u)

    for r_idx, r_list in ring_nodes.items():
        if len(r_list) <= 1:
            continue
        r_list.sort(key=lambda x: angles[x])
        r = min_radius + (r_idx - 1) * radius_step
        min_arc = 5.0
        min_dtheta = min_arc / r
        for i in range(len(r_list) - 1):
            u1, u2 = r_list[i], r_list[i + 1]
            diff = angles[u2] - angles[u1]
            if diff < min_dtheta:
                shift = (min_dtheta - diff) / 2.0
                angles[u1] -= shift
                angles[u2] += shift

    # 5. Convert polar coordinates to Cartesian (x, y) with aspect adjustment
    pos: dict[str, tuple[float, float]] = {center_node: (0.0, 0.0)}
    max_radius_val = 0.0
    x_scale = 1.35
    for u in nodes:
        if u == center_node:
            continue
        r = min_radius + (rings[u] - 1) * radius_step
        th = angles[u]
        x_val = float(r * x_scale * np.cos(th))
        y_val = float(r * np.sin(th))
        pos[u] = (x_val, y_val)
        if r > max_radius_val:
            max_radius_val = r

    if return_meta:
        return pos, center_node, max_radius_val, angles
    return pos


def draw_system(
    system: System,
    save_path: str | Path | None = None,
    show: bool = True,
    ax: Any = None,
    figsize: tuple[float, float] | None = None,
    title: str | None = None,
    layout: str = "auto",
    node_details: bool = True,
    status_legend: bool = True,
    status_color_mode: str = "card",
) -> Any:
    """Illustrate a System graph using matplotlib with automatic scaling for arbitrary system sizes.

    Args:
        system: The System instance containing machines, chests, and pipes.
        save_path: Optional file path to save the rendered figure (e.g. "system.png").
        show: If True, calls ``plt.show()``.
        ax: An existing matplotlib Axes to draw on. If None, a new figure is created.
        figsize: Size of the figure when creating a new plot. If None, dynamically
            computed to encompass the system scale cleanly without overlaps.
        title: Optional plot title. Defaults to an overview summary.
        layout: "auto", "star", "radial", "hierarchical", "spring", or "circular".
        node_details: If True, includes operational details (duration, buffer/slot status).
        status_legend: Whether to display a legend explaining working status colors.
        status_color_mode: How working status colors are applied: "card" (background & border) or "border" (border only).

    Returns:
        The matplotlib Axes object containing the illustration.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch

    from .chest import Chest
    from .machine import Machine

    if not getattr(system, "flag_working_status", False) and hasattr(system, "compute_working_status") and getattr(system, "flag_throughput", False):
        system.compute_working_status()

    node_ids = [n.id for n in system.nodes]
    edge_pairs = [(e.source, e.target) for e in system.edges]

    if not node_ids:
        if ax is None:
            fig, ax = plt.subplots(figsize=figsize or (8, 4))
        ax.text(0.5, 0.5, "System has no nodes to display", ha="center", va="center", fontsize=12)
        ax.axis("off")
        if save_path:
            ax.figure.savefig(save_path, dpi=150, bbox_inches="tight")
        if show:
            plt.show()
        return ax

    source_ids = {c.id for c in system.chests if c.is_source}
    chosen_layout = layout.lower()
    if chosen_layout == "auto":
        sink_chests = [c for c in system.chests if not c.is_source]
        if sink_chests and len(system.nodes) > 12:
            chosen_layout = "star"
        else:
            chosen_layout = "hierarchical"

    dx = 4.8
    dy = 2.4
    back_edges: set[tuple[str, str]] = set()
    num_layers = 1
    max_layer_size = 1
    angles: dict[str, float] = {}

    if chosen_layout in ("star", "radial"):
        sink_ids = [c.id for c in system.chests if not c.is_source]
        sink_node = sink_ids[0] if sink_ids else None
        pos, center_node, max_radius, angles = star_layout(
            node_ids, edge_pairs, sink_node=sink_node, radius_step=8.5, min_radius=9.0, return_meta=True
        )
    elif chosen_layout == "hierarchical":
        pos, back_edges, num_layers, max_layer_size = hierarchical_layout(
            node_ids, edge_pairs, source_nodes=source_ids, dx=dx, dy=dy, return_meta=True
        )
    elif chosen_layout == "circular":
        pos = circular_layout(node_ids)
    elif chosen_layout == "spring":
        pos = spring_layout(node_ids, edge_pairs)
    else:
        pos, back_edges, num_layers, max_layer_size = hierarchical_layout(
            node_ids, edge_pairs, source_nodes=source_ids, dx=dx, dy=dy, return_meta=True
        )

    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    if chosen_layout in ("star", "radial"):
        margin = 6.0
        x_lim = (min_x - margin, max_x + margin)
        y_lim = (min_y - margin, max_y + margin)
        if figsize is None:
            span = max(max_x - min_x, max_y - min_y)
            size = max(18.0, min(36.0, span * 0.18 + 6.0))
            figsize = (size, size)
    else:
        margin_x = 2.2
        margin_y = 1.4
        x_lim = (min_x - margin_x, max_x + margin_x)
        y_lim = (min_y - margin_y, max_y + margin_y)

        if figsize is None:
            if chosen_layout == "hierarchical":
                fig_w = max(12.0, min(42.0, (num_layers * 3.4) + 2.0))
                fig_h = max(6.0, min(24.0, (max_layer_size * 2.2) + 2.5))
            else:
                fig_w = max(12.0, min(36.0, (max_x - min_x) * 1.1 + 4.0))
                fig_h = max(8.0, min(28.0, (max_y - min_y) * 1.1 + 4.0))
            figsize = (fig_w, fig_h)

    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure

    ax.set_xlim(x_lim)
    ax.set_ylim(y_lim)
    ax.axis("off")

    if chosen_layout in ("star", "radial"):
        ax.set_aspect("equal")
        from matplotlib.patches import Ellipse
        max_r = max(np.hypot(p[0] / 1.35, p[1]) for p in pos.values()) if pos else 10.0
        for r_guide in np.linspace(9.0, max_r, 8):
            ellipse = Ellipse((0, 0), width=2.0 * r_guide * 1.35, height=2.0 * r_guide, color="#ECEFF1", fill=False, lw=1.2, ls=":", zorder=1)
            ax.add_patch(ellipse)

    # 1. Draw Nodes first
    node_artists: dict[str, Any] = {}
    for node in system.nodes:
        x, y = pos[node.id]

        lw = 1.8
        if isinstance(node, Chest):
            if node.is_source:
                fc, ec, tc = "#E8F5E9", "#2E7D32", "#1B5E20"
                first_item = node.items[0] if node.items else None
                item_info = f" ({first_item.id})" if first_item else ""
                sub = f"Source{item_info}"
            else:
                fc, ec, tc = "#E3F2FD", "#1565C0", "#0D47A1"
                occupied = len([s for s in node.slots if not s.is_empty])
                sub = f"Sink ({occupied}/27 slots)"
                tp = getattr(node, "computed_throughput", None)
                if tp is not None:
                    tp_s = tp * TICKS_PER_SECOND
                    tp_str = f"{tp_s:.2f}/s" if tp_s >= 0.01 else f"{tp_s:.3g}/s"
                    sub += f"\nThroughput: {tp_str}"
        elif isinstance(node, Machine):
            node_id_parts = getattr(node, "id", "").rsplit("_", 1)
            base_type = node_id_parts[0] if len(node_id_parts) > 1 else node.id
            if base_type not in MACHINE_COLORS and hasattr(node, "raw") and isinstance(node.raw, dict) and "id" in node.raw:
                base_type = node.raw["id"]

            colors = MACHINE_COLORS.get(base_type, DEFAULT_MACHINE_COLOR)
            ec = colors["ec"]
            fc = colors["fc"]
            tc = colors["tc"]

            sub = (
                f"{node.duration_ticks}t ({node.duration_ticks / TICKS_PER_SECOND:.1f}s)\n"
                f"In:{len(node.input_buffer)}/{node.num_input_slots} "
                f"Out:{len(node.output_buffer)}/{node.num_output_slots}"
            )
            metric_parts = []
            tp = getattr(node, "computed_throughput", None)
            if tp is not None:
                tp_s = tp * TICKS_PER_SECOND
                metric_parts.append(f"TP: {tp_s:.2f}/s" if tp_s >= 0.01 else f"TP: {tp_s:.3g}/s")
            ut = getattr(node, "computed_utilization", None)
            if ut is not None:
                metric_parts.append(f"Util: {ut * 100:.1f}%")

            if metric_parts:
                sub += f"\n" + " | ".join(metric_parts)

            status = getattr(node, "working_status", None)
            if status is not None and status in WORKING_STATUS_STYLES:
                st_info = WORKING_STATUS_STYLES[status]
                sub += f"\nStatus: {st_info['label']}"
                if status_color_mode == "border":
                    ec = st_info["ec"]
                    lw = 2.6
                else:  # "card" (default)
                    ec = st_info["ec"]
                    fc = st_info["fc"]
                    tc = "#212121"
                    lw = 2.4
        else:
            fc, ec, tc = "#ECEFF1", "#455A64", "#263238"
            sub = ""

        txt = f"{node.label}\n[{node.id}]"
        if node_details and sub:
            txt += f"\n{sub}"

        t_art = ax.text(
            x,
            y,
            txt,
            ha="center",
            va="center",
            fontsize=8.5,
            color=tc,
            weight="bold",
            bbox=dict(boxstyle="round,pad=0.45", facecolor=fc, edgecolor=ec, lw=lw),
            zorder=4,
        )
        node_artists[node.id] = t_art

    # Compute bounding boxes in data coordinates
    try:
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
    except Exception:
        renderer = None

    node_half_dims: dict[str, tuple[float, float]] = {}
    for nid, t_art in node_artists.items():
        if renderer is not None:
            bb = t_art.get_window_extent(renderer=renderer)
            data_bb = bb.transformed(ax.transData.inverted())
            node_half_dims[nid] = (data_bb.width / 2.0, data_bb.height / 2.0)
        else:
            node_half_dims[nid] = (0.9, 0.45)

    # 2. Draw Edges (Pipes)
    edge_counts: dict[tuple[str, str], int] = defaultdict(int)
    for edge in system.edges:
        edge_counts[(edge.source, edge.target)] += 1

    edge_occurrences: dict[tuple[str, str], int] = defaultdict(int)

    for edge in system.edges:
        if edge.source not in pos or edge.target not in pos:
            continue

        x1, y1 = pos[edge.source]
        x2, y2 = pos[edge.target]
        hw1, hh1 = node_half_dims.get(edge.source, (0.9, 0.45))
        hw2, hh2 = node_half_dims.get(edge.target, (0.9, 0.45))

        start_x, start_y = _intersect_box(x1, y1, hw1, hh1, x2, y2)
        end_x, end_y = _intersect_box(x2, y2, hw2, hh2, x1, y1)

        pipe_id = getattr(edge, "pipe_id", "")
        pipe_color = "#607D8B"
        for key, color in PIPE_COLORS.items():
            if pipe_id.startswith(key):
                pipe_color = color
                break

        pipe_status = getattr(edge, "working_status", None)
        if pipe_status is not None and pipe_status in WORKING_STATUS_STYLES:
            if getattr(pipe_status, "name", "") == "Congested":
                pipe_color = WORKING_STATUS_STYLES[pipe_status]["ec"]

        is_back = (edge.source, edge.target) in back_edges or (end_x <= start_x)
        idx_occurrence = edge_occurrences[(edge.source, edge.target)]
        edge_occurrences[(edge.source, edge.target)] += 1
        total_for_pair = edge_counts[(edge.source, edge.target)]

        pipe_label = _format_pipe_label(edge)

        if chosen_layout in ("star", "radial"):
            th1 = angles.get(edge.source, 0.0)
            th2 = angles.get(edge.target, 0.0)
            dth = abs(th1 - th2)
            if dth > np.pi:
                dth = 2.0 * np.pi - dth

            if dth > 0.45:
                arc_rad = 0.22 if th1 < th2 else -0.22
            else:
                arc_rad = 0.0

            if total_for_pair > 1:
                arc_rad += (idx_occurrence - (total_for_pair - 1) / 2.0) * 0.15

            conn_style = f"arc3,rad={arc_rad}" if abs(arc_rad) > 1e-4 else "arc3,rad=0"
            arrow = FancyArrowPatch(
                (start_x, start_y),
                (end_x, end_y),
                connectionstyle=conn_style,
                arrowstyle="-|>",
                mutation_scale=15,
                shrinkA=2,
                shrinkB=3,
                linewidth=2.4,
                color=pipe_color,
                zorder=2,
            )
            ax.add_patch(arrow)

            mx = (start_x + end_x) / 2.0
            my = (start_y + end_y) / 2.0
            edx = end_x - start_x
            edy = end_y - start_y
            edge_len = np.hypot(edx, edy)

            if abs(arc_rad) > 1e-4:
                perp_x, perp_y = -edy, edx
                norm = np.hypot(perp_x, perp_y)
                if norm > 1e-6:
                    mx += (perp_x / norm) * arc_rad * 1.5
                    my += (perp_y / norm) * arc_rad * 1.5
                rot_angle = 0.0
            else:
                if edge_len > 1e-6:
                    rot_angle = np.degrees(np.arctan2(edy, edx))
                    if rot_angle > 90:
                        rot_angle -= 180
                    elif rot_angle < -90:
                        rot_angle += 180
                else:
                    rot_angle = 0.0

            ax.text(
                mx,
                my,
                pipe_label,
                ha="center",
                va="center",
                rotation=rot_angle,
                fontsize=7.0,
                color="#37474F",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#CFD8DC", alpha=0.92),
                zorder=3,
            )
        elif is_back:
            arc_rad = -0.35 if (start_x >= end_x) else 0.35
            if total_for_pair > 1:
                arc_rad += (idx_occurrence - (total_for_pair - 1) / 2.0) * 0.15

            arrow = FancyArrowPatch(
                (start_x, start_y),
                (end_x, end_y),
                connectionstyle=f"arc3,rad={arc_rad}",
                arrowstyle="-|>",
                mutation_scale=16,
                shrinkA=3,
                shrinkB=3,
                linewidth=2.2,
                color=pipe_color,
                linestyle="--",
                zorder=2,
            )
            ax.add_patch(arrow)

            mx = (start_x + end_x) / 2.0
            my = min(start_y, end_y) - 0.55 if arc_rad < 0 else max(start_y, end_y) + 0.55
            ax.text(
                mx,
                my,
                pipe_label,
                ha="center",
                va="center",
                fontsize=7.5,
                color="#37474F",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CFD8DC", alpha=0.92),
                zorder=3,
            )
        else:
            edx = end_x - start_x
            edy = end_y - start_y
            edge_len = np.hypot(edx, edy)

            if edge_len > 0.05:
                conn_style = "arc3,rad=0"
                if total_for_pair > 1:
                    rad = (idx_occurrence - (total_for_pair - 1) / 2.0) * 0.2
                    conn_style = f"arc3,rad={rad}"

                arrow = FancyArrowPatch(
                    (start_x, start_y),
                    (end_x, end_y),
                    connectionstyle=conn_style,
                    arrowstyle="-|>",
                    mutation_scale=16,
                    shrinkA=2,
                    shrinkB=3,
                    linewidth=2.4,
                    color=pipe_color,
                    zorder=2,
                )
                ax.add_patch(arrow)

                angle = np.degrees(np.arctan2(edy, edx))
                if angle > 90:
                    angle -= 180
                elif angle < -90:
                    angle += 180

                mx = (start_x + end_x) / 2.0
                my = (start_y + end_y) / 2.0
                perp_offset = 0.22
                nx, ny = -edy / edge_len, edx / edge_len
                lx = mx + nx * perp_offset
                ly = my + ny * perp_offset

                ax.text(
                    lx,
                    ly,
                    pipe_label,
                    ha="center",
                    va="center",
                    rotation=angle,
                    fontsize=7.5,
                    color="#37474F",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CFD8DC", alpha=0.92),
                    zorder=3,
                )

    # Status Legend
    if status_legend and any(getattr(n, "working_status", None) is not None for n in system.nodes):
        from matplotlib.patches import Patch

        legend_elements = [
            Patch(facecolor="#E8F5E9", edgecolor="#2E7D32", linewidth=2.0, label="Fine (Balanced)"),
            Patch(facecolor="#FFEBEE", edgecolor="#C62828", linewidth=2.0, label="Congested (Bottleneck)"),
            Patch(facecolor="#FFF3E0", edgecolor="#EF6C00", linewidth=2.0, label="Starved (Underutilized)"),
        ]
        ax.legend(
            handles=legend_elements,
            loc="upper right",
            framealpha=0.92,
            fontsize=8.5,
            title="Working Status",
            title_fontsize=9.5,
        )

    # Title
    if title is None:
        sink_nodes = [c for c in system.chests if not c.is_source]
        sink_str = ""
        if sink_nodes:
            tp = getattr(sink_nodes[0], "computed_throughput", None)
            if tp is not None:
                tp_s = tp * TICKS_PER_SECOND
                tp_str = f"{tp_s:.2f}/s" if tp_s >= 0.01 else f"{tp_s:.3g}/s"
                sink_str = f"\nSink Throughput: {tp_str} ({tp:.4f} items/tick)"
        title = f"Minecraft Automation System ({len(system.machines)} machines, {len(system.chests)} chests, {len(system.pipes)} pipes){sink_str}"

    ax.set_title(title, fontsize=13, weight="bold", pad=15)

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")

    if show:
        plt.show()

    return ax
