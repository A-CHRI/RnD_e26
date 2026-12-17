from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import Patch
import numpy as np

from lib.modules.assembly_line_graph import AssemblyLineGraph
from lib.modules.simulation import MachineState

MACHINE_COLORS: dict[str, str] = {
    "macerator": "#7B1FA2",
    "electric_furnace": "#D84315",
    "induction_furnace": "#C2185B",
    "compressor": "#303F9F",
    "extractor": "#00796B",
    "ore_washing_plant": "#0288D1",
    "thermal_centrifuge": "#F57F17",
    "metal_former": "#2E7D32",
    "canning_machine": "#6D4C41",
    "auto_workbench": "#E65100",
}
DEFAULT_COLOR = "#546E7A"
STATE_COLORS: dict[MachineState, str] = {
    MachineState.IDLE: "#CFD8DC",
    MachineState.STARVED: "#FFCA28",
    MachineState.CONGESTED: "#EF5350",
    MachineState.WORKING: "#66BB6A",
}


def _tree_layout(adj: np.ndarray) -> dict[int, tuple[float, float]]:
    n = adj.shape[0]
    if n == 0:
        return {}

    children: list[list[int]] = [np.flatnonzero(adj[:, v]).tolist() for v in range(n)]
    roots = [i for i in range(n) if np.count_nonzero(adj[i, :]) == 0] or [0]

    depths: dict[int, int] = {}
    y_coords: dict[int, float] = {}
    next_y = 0.0

    def assign(node: int, depth: int) -> float:
        nonlocal next_y
        depths[node] = depth
        if not children[node]:
            y = next_y
            next_y += 1.0
        else:
            child_ys = [assign(c, depth + 1) for c in children[node]]
            y = sum(child_ys) / len(child_ys)
        y_coords[node] = y
        return y

    for root in roots:
        assign(root, 0)

    max_depth = max(depths.values(), default=0)
    return {i: (float(max_depth - depths[i]), y_coords[i]) for i in range(n)}


def illustrate_assembly_line(
    graph: AssemblyLineGraph,
    save_path: Path | str | None = None,
    show: bool = True,
    machine_states: Sequence[MachineState] | None = None,
    simulated_throughput: float | None = None,
) -> Figure:
    """Render an AssemblyLineGraph as a left-to-right directed tree using matplotlib."""
    adj = graph.adj_matrix
    pos = _tree_layout(adj)

    if pos:
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        x_span = max_x - min_x + 1.0
        y_span = max_y - min_y + 1.0
    else:
        min_x = max_x = min_y = max_y = 0.0
        x_span, y_span = 1.0, 1.0

    fig, ax = plt.subplots(figsize=(max(8.0, x_span * 2.6), max(4.5, y_span * 1.3)))

    for u, v in zip(*np.nonzero(adj)):
        x1, y1 = pos[int(u)]
        x2, y2 = pos[int(v)]
        w = float(adj[u, v])

        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color="#455A64", lw=1.6, shrinkA=36, shrinkB=36, mutation_scale=14),
            zorder=1,
        )
        ax.text(
            (x1 + x2) / 2.0,
            (y1 + y2) / 2.0,
            f"×{w:g}",
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#263238",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85),
            zorder=2,
        )

    for idx, (recipe, machine, params) in enumerate(graph.recipe_machine_pairs):
        x, y = pos[idx]
        color = MACHINE_COLORS.get(machine.id, DEFAULT_COLOR)
        fill_color = (
            STATE_COLORS[machine_states[idx]]
            if machine_states is not None
            else "white"
        )
        outputs = ", \n".join(s.item.id.replace("_", " ") for s in recipe.outputs)
        label = f"{machine.id.replace('_', ' ').title()}\n→ {outputs}\nd = {params.d_coeff:g}\nmultiplicity = {params.multiplicity}"

        ax.text(
            x,
            y,
            label,
            ha="center",
            va="center",
            fontsize=8.5,
            color="#212121",
            bbox=dict(boxstyle="round,pad=0.5", fc=fill_color, ec=color, lw=2.0),
            zorder=3,
        )

    root_idx = next((i for i in range(adj.shape[0]) if np.count_nonzero(adj[i, :]) == 0), 0)
    if graph.recipe_machine_pairs:
        target = ", ".join(s.item.id.replace("_", " ").title() for s in graph.recipe_machine_pairs[root_idx][0].outputs)
        title = "Simulated Assembly Line" if machine_states is not None else "Assembly Line"
        ax.set_title(f"{title}: {target}", fontsize=13, fontweight="bold", pad=12)

        if simulated_throughput is None:
            throughput_label = (
                f"Throughput (theoretical): {graph.compute_throughput(monte_carlo_sampling=False):.4f} items/s"
            )
        else:
            throughput_label = (
                f"Throughput (simulated): {simulated_throughput:.4f} batches/s"
            )
        ax.text(
            0.99,
            0.98,
            f"{throughput_label}\nTotal cost: {graph.compute_total_cost():.4f}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=9.5,
            fontweight="bold",
            color="#263238",
            bbox=dict(boxstyle="round,pad=0.45", fc="#F5F5F5", ec="#90A4AE", lw=1.2),
            zorder=4,
        )

    if machine_states is not None:
        legend_handles = [
            Patch(
                facecolor=STATE_COLORS[state],
                edgecolor="#455A64",
                label=state.value.upper(),
            )
            for state in MachineState
        ]
        ax.legend(
            handles=legend_handles,
            title="Machine state",
            loc="upper left",
            bbox_to_anchor=(1.01, 1.0),
            borderaxespad=0,
        )

    ax.set_xlim(min_x - 0.7, max_x + 0.7)
    ax.set_ylim(min_y - 0.7, max_y + 0.7)
    ax.axis("off")
    if machine_states is None:
        fig.tight_layout()
    else:
        fig.tight_layout(rect=(0, 0, 0.82, 1))

    if save_path is not None:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    if show:
        plt.show()

    return fig
