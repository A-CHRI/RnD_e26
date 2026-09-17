from __future__ import annotations

from .Edge import Edge
from .Node import Node


class Graph:
    """Sparse directed graph storing nodes and edges by identifier."""

    def __init__(self) -> None:
        self.node_map: dict[str, Node] = {}
        self.edge_map: dict[tuple[str, str], Edge] = {}
        self._index: list[str] = []

    def add_node(self, node: Node) -> None:
        """Add a node, replacing an existing node with the same id."""
        if node.id not in self.node_map:
            self._index.append(node.id)
        self.node_map[node.id] = node

    def remove_node(self, node_id: str) -> Node:
        """Remove a node and all incident edges."""
        if node_id not in self.node_map:
            raise KeyError(f"Node {node_id!r} not found in graph")

        node = self.node_map.pop(node_id)
        for key in [key for key in self.edge_map if node_id in key]:
            del self.edge_map[key]
        self._index.remove(node_id)
        return node

    def get_node(self, node_id: str) -> Node:
        return self.node_map[node_id]

    @property
    def nodes(self) -> list[Node]:
        return [self.node_map[node_id] for node_id in self._index]

    def add_edge(self, edge: Edge) -> None:
        """Add a directed edge, replacing an existing edge between the pair."""
        if edge.source not in self.node_map:
            raise KeyError(f"Source node {edge.source!r} not found in graph")
        if edge.target not in self.node_map:
            raise KeyError(f"Target node {edge.target!r} not found in graph")
        self.edge_map[(edge.source, edge.target)] = edge

    def remove_edge(self, source_id: str, target_id: str) -> Edge:
        key = (source_id, target_id)
        if key not in self.edge_map:
            raise KeyError(f"Edge {key!r} not found in graph")
        return self.edge_map.pop(key)

    def get_edge(self, source_id: str, target_id: str) -> Edge:
        return self.edge_map[(source_id, target_id)]

    def has_node(self, node_id: str) -> bool:
        return node_id in self.node_map

    def has_edge(self, source_id: str, target_id: str) -> bool:
        return (source_id, target_id) in self.edge_map

    def predecessors(self, node_id: str) -> list[Node]:
        self.get_node(node_id)
        return [
            self.node_map[source]
            for source, target in self.edge_map
            if target == node_id
        ]

    def successors(self, node_id: str) -> list[Node]:
        self.get_node(node_id)
        return [
            self.node_map[target]
            for source, target in self.edge_map
            if source == node_id
        ]

    @property
    def edges(self) -> list[Edge]:
        return list(self.edge_map.values())

