"""Ready-made connected undirected graphs ``{node: [neighbors]}``.

The simulator accepts any connected undirected graph; these generators are
used by the tests and the example run.
"""
from __future__ import annotations

import random

Topology = dict[int, list[int]]


def from_edges(n: int, edges) -> Topology:
    graph: Topology = {p: [] for p in range(n)}
    for p, q in edges:
        graph[p].append(q)
        graph[q].append(p)
    return {p: sorted(ns) for p, ns in graph.items()}


def acit_fig3() -> Topology:
    """The graph of fig. 3 of the ACIT-2025 paper: p0–p1, p0–p2, p0–p3, p1–p3, p2–p3."""
    return from_edges(4, [(0, 1), (0, 2), (0, 3), (1, 3), (2, 3)])


def ring(n: int) -> Topology:
    return from_edges(n, [(i, (i + 1) % n) for i in range(n)] if n > 2 else [(0, 1)])


def star(n: int) -> Topology:
    """Node 0 in the centre."""
    return from_edges(n, [(0, i) for i in range(1, n)])


def complete(n: int) -> Topology:
    return from_edges(n, [(p, q) for p in range(n) for q in range(p + 1, n)])


def random_tree(n: int, rng: random.Random) -> Topology:
    """A random tree: every node ``i > 0`` is attached to a node ``< i``."""
    return from_edges(n, [(rng.randrange(i), i) for i in range(1, n)])


def random_connected(n: int, rng: random.Random, extra_edge_prob: float = 0.3) -> Topology:
    """A random tree plus every other edge with probability ``extra_edge_prob``."""
    edges = {(rng.randrange(i), i) for i in range(1, n)}
    for p in range(n):
        for q in range(p + 1, n):
            if (p, q) not in edges and rng.random() < extra_edge_prob:
                edges.add((p, q))
    return from_edges(n, sorted(edges))
