from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt

from .System import System


class Plotter:
    """Plot a system's directed flow graph."""

    def __init__(self, system: System):
        self.system = system

    def _layer_nodes(self) -> dict[str, int]:
        """Return the topological layer for each node."""
        nodes = self.system.nodes
        node_ids = [node.id for node in nodes]
        successors = {node_id: [] for node_id in node_ids}
        indegree = {node_id: 0 for node_id in node_ids}

        for edge in self.system.edges:
            successors[edge.source].append(edge.target)
            indegree[edge.target] += 1

        layers = {node_id: 0 for node_id in node_ids}
        ready = [node_id for node_id in node_ids if indegree[node_id] == 0]
        processed: set[str] = set()

        while ready:
            source = ready.pop(0)
            processed.add(source)
            for target in successors[source]:
                layers[target] = max(layers[target], layers[source] + 1)
                indegree[target] -= 1
                if indegree[target] == 0:
                    ready.append(target)

        if len(processed) < len(node_ids):
            next_layer = max(layers.values(), default=-1) + 1
            for node_id in node_ids:
                if node_id not in processed:
                    layers[node_id] = next_layer

        return layers

    def _positions(self) -> dict[str, tuple[float, float]]:
        """Place nodes in columns by layer and rows within each layer."""
        layers = self._layer_nodes()
        nodes_by_layer: dict[int, list[str]] = {}
        for node in self.system.nodes:
            nodes_by_layer.setdefault(layers[node.id], []).append(node.id)

        positions: dict[str, tuple[float, float]] = {}
        for layer, node_ids in nodes_by_layer.items():
            center = (len(node_ids) - 1) / 2
            for row, node_id in enumerate(node_ids):
                positions[node_id] = (float(layer), center - row)
        return positions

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

        positions = self._positions()
        labels = [getattr(node, "label", None) or node.id for node in nodes]
        label_fontsize = 9
        max_label_width = max(len(label) for label in labels) * label_fontsize * 0.55 + 16
        node_size = max(1800, max_label_width**2)
        for edge in self.system.edges:
            ax.annotate(
                "",
                xy=positions[edge.target],
                xytext=positions[edge.source],
                arrowprops={"arrowstyle": "wedge", "color": "#1F4E79"},
                zorder=1,
            )

        ax.scatter(
            [positions[node.id][0] for node in nodes],
            [positions[node.id][1] for node in nodes],
            s=node_size,
            color="#D9EAF7",
            edgecolor="#1F4E79",
            zorder=2,
        )
        for node, label in zip(nodes, labels):
            ax.text(
                *positions[node.id],
                label,
                ha="center",
                va="center",
                fontsize=label_fontsize,
                zorder=3,
            )
        max_layer = max(position[0] for position in positions.values())
        max_row = max(abs(position[1]) for position in positions.values())
        ax.set_xlim(-1, max_layer + 1)
        ax.set_ylim(-max_row - 1, max_row + 1)
        ax.axis("off")

        if title is not None:
            ax.set_title(title)
        if save_path is not None:
            ax.figure.savefig(save_path, bbox_inches="tight")
        if show:
            plt.show()
        return ax