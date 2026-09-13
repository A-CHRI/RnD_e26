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
}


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
) -> dict[str, tuple[float, float]]:
    """Assign 2D positions placing sources on the left and downstream targets on the right."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.5, 0.5)}

    in_deg = {nid: 0 for nid in nodes}
    adj: dict[str, list[str]] = defaultdict(list)
    for src, tgt in edges:
        if src in in_deg and tgt in in_deg:
            in_deg[tgt] += 1
            adj[src].append(tgt)

    sources = set(source_nodes or set())
    zero_in = [nid for nid in nodes if in_deg[nid] == 0 or nid in sources]
    if not zero_in:
        zero_in = [nodes[0]]

    layers = {nid: 0 for nid in zero_in}
    for _ in range(n):
        changed = False
        for u in list(layers.keys()):
            for v in adj[u]:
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

    pos: dict[str, tuple[float, float]] = {}
    sorted_layer_keys = sorted(layers_dict.keys())
    num_layers = len(sorted_layer_keys)

    for l_idx, layer_k in enumerate(sorted_layer_keys):
        x = 0.12 + 0.76 * (l_idx / (num_layers - 1)) if num_layers > 1 else 0.5
        nodes_in_l = layers_dict[layer_k]
        m = len(nodes_in_l)
        for i, nid in enumerate(nodes_in_l):
            y = 0.5 if m == 1 else 0.82 - 0.64 * (i / (m - 1))
            pos[nid] = (x, y)

    return pos


def circular_layout(nodes: list[str]) -> dict[str, tuple[float, float]]:
    """Place nodes along a circle."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.5, 0.5)}

    angles = np.linspace(np.pi / 2, 2 * np.pi + np.pi / 2, n, endpoint=False)
    radius = 0.38
    return {
        nid: (0.5 + radius * float(np.cos(ang)), 0.5 + radius * float(np.sin(ang)))
        for nid, ang in zip(nodes, angles)
    }


def spring_layout(
    nodes: list[str],
    edges: list[tuple[str, str]],
    iterations: int = 60,
    seed: int = 42,
) -> dict[str, tuple[float, float]]:
    """Fruchterman-Reingold force-directed layout."""
    n = len(nodes)
    if n == 0:
        return {}
    if n == 1:
        return {nodes[0]: (0.5, 0.5)}

    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pos = np.column_stack([np.cos(angles), np.sin(angles)]) * 0.45 + 0.5
    node_idx = {nid: i for i, nid in enumerate(nodes)}

    k = 1.0 / np.sqrt(n)
    temp = 0.15

    for _ in range(iterations):
        disp = np.zeros_like(pos)
        # Repulsion
        for i in range(n):
            for j in range(i + 1, n):
                delta = pos[i] - pos[j]
                dist = np.linalg.norm(delta) + 1e-6
                force = (k * k) / dist
                d = (delta / dist) * force
                disp[i] += d
                disp[j] -= d
        # Attraction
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

    # Normalize into [0.12, 0.88]
    min_c = pos.min(axis=0)
    max_c = pos.max(axis=0)
    diff = max_c - min_c
    diff[diff == 0] = 1.0
    pos = 0.12 + 0.76 * (pos - min_c) / diff

    return {nodes[i]: (float(pos[i, 0]), float(pos[i, 1])) for i in range(n)}


def draw_system(
    system: System,
    save_path: str | Path | None = None,
    show: bool = True,
    ax: Any = None,
    figsize: tuple[float, float] = (13, 7),
    title: str | None = None,
    layout: str = "auto",
    node_details: bool = True,
) -> Any:
    """Illustrate a System graph using matplotlib.

    Args:
        system: The System instance containing machines, chests, and pipes.
        save_path: Optional file path to save the rendered figure (e.g. "system.png").
        show: If True, calls ``plt.show()``.
        ax: An existing matplotlib Axes to draw on. If None, a new figure is created.
        figsize: Size of the figure when creating a new plot.
        title: Optional plot title. Defaults to an overview summary.
        layout: "auto", "hierarchical", "spring", or "circular".
        node_details: If True, includes extra details (duration, buffer/slot status).

    Returns:
        The matplotlib Axes object containing the illustration.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch

    from .chest import Chest
    from .machine import Machine

    # Setup figure and axis
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize)
    else:
        fig = ax.figure

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    node_ids = [n.id for n in system.nodes]
    edge_pairs = [(e.source, e.target) for e in system.edges]

    if not node_ids:
        ax.text(0.5, 0.5, "System has no nodes to display", ha="center", va="center", fontsize=12)
        if show:
            plt.show()
        return ax

    # Determine layout
    source_ids = {c.id for c in system.chests if c.is_source}
    chosen_layout = layout.lower()
    if chosen_layout == "auto":
        chosen_layout = "hierarchical" if _is_dag(node_ids, edge_pairs) else "spring"

    if chosen_layout == "hierarchical":
        pos = hierarchical_layout(node_ids, edge_pairs, source_nodes=source_ids)
    elif chosen_layout == "circular":
        pos = circular_layout(node_ids)
    elif chosen_layout == "spring":
        pos = spring_layout(node_ids, edge_pairs)
    else:
        pos = hierarchical_layout(node_ids, edge_pairs, source_nodes=source_ids)

    # 1. Draw Edges (Pipes)
    for edge in system.edges:
        if edge.source not in pos or edge.target not in pos:
            continue

        x1, y1 = pos[edge.source]
        x2, y2 = pos[edge.target]

        # Determine pipe color
        pipe_id = getattr(edge, "pipe_id", "")
        pipe_color = "#607D8B"
        for key, color in PIPE_COLORS.items():
            if pipe_id.startswith(key):
                pipe_color = color
                break

        arrow = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=18,
            shrinkA=68,
            shrinkB=68,
            linewidth=2.4,
            color=pipe_color,
            zorder=2,
        )
        ax.add_patch(arrow)

        # Label along the edge
        dx, dy = x2 - x1, y2 - y1
        dist = np.hypot(dx, dy)
        if dist > 1e-4:
            angle = np.degrees(np.arctan2(dy, dx))
            if angle > 90:
                angle -= 180
            elif angle < -90:
                angle += 180

            offset = 0.052
            nx, ny = -dy / dist, dx / dist
            lx = (x1 + x2) / 2 + nx * offset
            ly = (y1 + y2) / 2 + ny * offset

            pipe_label = getattr(edge, "name", "Pipe").replace(" Transport Pipe", " Pipe")
            ax.text(
                lx,
                ly,
                pipe_label,
                ha="center",
                va="center",
                rotation=angle,
                fontsize=8,
                color="#37474F",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CFD8DC", alpha=0.92),
                zorder=3,
            )

    # 2. Draw Nodes
    for node in system.nodes:
        x, y = pos[node.id]

        if isinstance(node, Chest):
            if node.is_source:
                fc, ec, tc = "#E8F5E9", "#2E7D32", "#1B5E20"
                first_item = node.items[0] if node.items else None
                item_info = f" ({first_item.id})" if first_item else ""
                sub = f"Source (Infinite{item_info})"
            else:
                fc, ec, tc = "#E3F2FD", "#1565C0", "#0D47A1"
                occupied = len([s for s in node.slots if not s.is_empty])
                sub = f"Sink ({occupied}/27 slots)"
        elif isinstance(node, Machine):
            base_type = getattr(node, "id", "").split("_")[0]
            ec = MACHINE_BORDER_COLORS.get(base_type, "#7B1FA2")
            fc, tc = "#F3E5F5", "#4A148C"
            sub = (
                f"{node.duration_ticks}t ({node.duration_ticks / 20:.1f}s) | "
                f"In:{len(node.input_buffer)}/{node.num_input_slots} "
                f"Out:{len(node.output_buffer)}/{node.num_output_slots}"
            )
        else:
            fc, ec, tc = "#ECEFF1", "#455A64", "#263238"
            sub = ""

        txt = f"{node.label}\n[{node.id}]"
        if node_details and sub:
            txt += f"\n{sub}"

        ax.text(
            x,
            y,
            txt,
            ha="center",
            va="center",
            fontsize=8.5,
            color=tc,
            weight="bold",
            bbox=dict(boxstyle="round,pad=0.5", facecolor=fc, edgecolor=ec, lw=1.8),
            zorder=4,
        )

    # Title
    if title is None:
        title = f"Minecraft Automation System ({len(system.machines)} machines, {len(system.chests)} chests, {len(system.pipes)} pipes)"

    ax.set_title(title, fontsize=13, weight="bold", pad=15)

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")

    if show:
        plt.show()

    return ax
