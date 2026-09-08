import numpy as np

from .node import Node
from .edge import Edge


class Graph:
    def __init__(self) -> None:
        self.adj_matrix: np.ndarray = np.zeros((0, 0), dtype=float)
        self.node_map: dict[str, Node] = {}
        self.edge_map: dict[tuple[str, str], Edge] = {}
        # Internal: ordered list that keeps the matrix-row ↔ node-id mapping.
        self._index: list[str] = []

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _id_to_idx(self, node_id: str) -> int:
        """Return the matrix index for *node_id*."""
        return self._index.index(node_id)

    def _rebuild_matrix(self) -> None:
        """Rebuild the adjacency matrix from the current edge map."""
        n = len(self._index)
        self.adj_matrix = np.zeros((n, n), dtype=float)
        for (src, tgt), edge in self.edge_map.items():
            i = self._id_to_idx(src)
            j = self._id_to_idx(tgt)
            self.adj_matrix[i][j] = edge.weight

    # ------------------------------------------------------------------
    # Node operations
    # ------------------------------------------------------------------

    def add_node(self, node: Node) -> None:
        """Add a node to the graph.

        If a node with the same id already exists it is silently replaced.
        """
        if node.id in self.node_map:
            self.node_map[node.id] = node
            return

        self.node_map[node.id] = node
        self._index.append(node.id)

        # Expand adjacency matrix by one row and one column of zeros.
        n = len(self._index)
        new_matrix = np.zeros((n, n), dtype=float)
        if n > 1:
            new_matrix[:-1, :-1] = self.adj_matrix
        self.adj_matrix = new_matrix

    def remove_node(self, node_id: str) -> Node:
        """Remove a node and all its incident edges. Returns the removed Node."""
        if node_id not in self.node_map:
            raise KeyError(f"Node {node_id!r} not in graph")

        node = self.node_map.pop(node_id)

        # Remove every edge that touches this node.
        to_remove = [
            key
            for key in self.edge_map
            if node_id in key
        ]
        for key in to_remove:
            del self.edge_map[key]

        self._index.remove(node_id)
        self._rebuild_matrix()
        return node

    def get_node(self, node_id: str) -> Node:
        """Return the Node with the given id, or raise KeyError."""
        return self.node_map[node_id]

    @property
    def nodes(self) -> list[Node]:
        """All nodes in insertion order."""
        return [self.node_map[nid] for nid in self._index]

    # ------------------------------------------------------------------
    # Edge operations
    # ------------------------------------------------------------------

    def add_edge(self, edge: Edge) -> None:
        """Add a directed edge to the graph.

        Both *source* and *target* must already be present as nodes.
        If an edge between the same pair already exists it is replaced.
        """
        if edge.source not in self.node_map:
            raise KeyError(f"Source node {edge.source!r} not in graph")
        if edge.target not in self.node_map:
            raise KeyError(f"Target node {edge.target!r} not in graph")

        self.edge_map[(edge.source, edge.target)] = edge

        i = self._id_to_idx(edge.source)
        j = self._id_to_idx(edge.target)
        self.adj_matrix[i][j] = edge.weight

    def remove_edge(self, source_id: str, target_id: str) -> Edge:
        """Remove an edge. Returns the removed Edge."""
        key = (source_id, target_id)
        if key not in self.edge_map:
            raise KeyError(f"Edge {key!r} not in graph")

        edge = self.edge_map.pop(key)
        i = self._id_to_idx(source_id)
        j = self._id_to_idx(target_id)
        self.adj_matrix[i][j] = 0.0
        return edge

    def get_edge(self, source_id: str, target_id: str) -> Edge:
        """Return the Edge between two nodes, or raise KeyError."""
        return self.edge_map[(source_id, target_id)]

    @property
    def edges(self) -> list[Edge]:
        """All edges in the graph."""
        return list(self.edge_map.values())

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def has_node(self, node_id: str) -> bool:
        return node_id in self.node_map

    def has_edge(self, source_id: str, target_id: str) -> bool:
        return (source_id, target_id) in self.edge_map

    def neighbors(self, node_id: str) -> list[Node]:
        """Return the list of nodes reachable in one hop from *node_id*."""
        i = self._id_to_idx(node_id)
        return [
            self.node_map[self._index[j]]
            for j in range(len(self._index))
            if self.adj_matrix[i][j] != 0.0
        ]

    def __len__(self) -> int:
        """Number of nodes."""
        return len(self._index)

    def __repr__(self) -> str:
        return (
            f"Graph(nodes={len(self._index)}, edges={len(self.edge_map)})"
        )