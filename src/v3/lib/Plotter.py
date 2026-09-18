from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt

from .System import System


class Plotter:
    """Plot a system's directed flow graph."""

    def __init__(self, system: System):
        self.system = system

    def plot(
        self,
        save_path: str | None = None,
        show: bool = True,
        ax: Any = None,
        title: str | None = None,
    ) -> Any:
        """Draw nodes and directed edges from the system graph."""
        nodes = self.system.nodes
        if ax is None:
            _, ax = plt.subplots(figsize=(max(6, len(nodes) * 2), 3))

        if nodes is None:
            raise ValueError("No nodes in graph")

        positions = {node.id: (index, 0) for index, node in enumerate(nodes)}
        for edge in self.system.edges:
            ax.annotate(
                "",
                xy=positions[edge.target],
                xytext=positions[edge.source],
                arrowprops={"arrowstyle": "->", "color": "#1F4E79"},
                zorder=1,
            )

        ax.scatter(
            [positions[node.id][0] for node in nodes],
            [0] * len(nodes),
            s=1800,
            color="#D9EAF7",
            edgecolor="#1F4E79",
            zorder=2,
        )
        for node in nodes:
            label = getattr(node, "label", None) or node.id
            ax.text(*positions[node.id], label, ha="center", va="center", zorder=3)
        ax.set_xlim(-1, len(nodes))
        ax.set_ylim(-1, 1)
        ax.axis("off")

        if title is not None:
            ax.set_title(title)
        if save_path is not None:
            ax.figure.savefig(save_path, bbox_inches="tight")
        if show:
            plt.show()
        return ax