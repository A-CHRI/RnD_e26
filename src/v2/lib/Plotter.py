from __future__ import annotations

from typing import Any


class Plotter:
    """Render a graph-like system as a left-to-right precedence graph."""

    def __init__(self, system: Any) -> None:
        self.system = system

    def plot(
        self,
        save_path: str | None = None,
        show: bool = True,
        ax: Any = None,
        title: str | None = None,
    ) -> Any:
        """Plot the system from predecessors on the left to successors on the right."""
        import matplotlib.pyplot as plt

        node_ids = [node.id for node in self.system.nodes]
        edge_pairs = [(edge.source, edge.target) for edge in self.system.edges]
        if ax is None:
            _, ax = plt.subplots(figsize=(max(6, len(node_ids) * 2), 4))

        if not node_ids:
            ax.text(0.5, 0.5, "Graph has no nodes", ha="center", va="center")
            ax.axis("off")
        else:
            predecessors = {node_id: [] for node_id in node_ids}
            successors = {node_id: [] for node_id in node_ids}
            for source, target in edge_pairs:
                predecessors[target].append(source)
                successors[source].append(target)

            remaining = {node_id: len(predecessors[node_id]) for node_id in node_ids}
            ready = [node_id for node_id in node_ids if remaining[node_id] == 0]
            layers: dict[str, int] = {node_id: 0 for node_id in ready}
            while ready:
                source = ready.pop(0)
                for target in successors[source]:
                    remaining[target] -= 1
                    layers[target] = max(layers.get(target, 0), layers[source] + 1)
                    if remaining[target] == 0:
                        ready.append(target)

            for node_id in node_ids:
                layers.setdefault(node_id, 0)

            layer_nodes: dict[int, list[str]] = {}
            for node_id in node_ids:
                layer_nodes.setdefault(layers[node_id], []).append(node_id)
            positions: dict[str, tuple[float, float]] = {}
            for layer, ids in layer_nodes.items():
                offset = (len(ids) - 1) / 2
                for index, node_id in enumerate(ids):
                    positions[node_id] = (float(layer), offset - index)

            for source, target in edge_pairs:
                start = positions[source]
                end = positions[target]
                ax.arrow(
                    start[0],
                    start[1],
                    end[0] - start[0],
                    end[1] - start[1],
                    length_includes_head=True,
                    head_width=0.12,
                    head_length=0.18,
                    color="#52606D",
                    linewidth=1.5,
                    zorder=1,
                )

            for node in self.system.nodes:
                label = getattr(node, "label", None) or node.id
                if hasattr(node, "duration"):
                    label = f"{label}\n({node.duration:g})"
                x, y = positions[node.id]
                ax.scatter(
                    [x],
                    [y],
                    s=1800,
                    color="#D9EAF7",
                    edgecolor="#1F4E79",
                    zorder=2,
                )
                ax.text(x, y, label, ha="center", va="center", zorder=3)

            ax.set_xlim(-0.7, max(layers.values()) + 0.7)
            max_width = max((len(ids) for ids in layer_nodes.values()), default=1)
            ax.set_ylim(-max_width / 2 - 0.7, max_width / 2 + 0.7)
            ax.axis("off")

        if title is not None:
            ax.set_title(title)
        if save_path is not None:
            ax.figure.savefig(save_path, bbox_inches="tight")
        if show:
            plt.show()
        return ax
