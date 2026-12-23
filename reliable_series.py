"""A series of checks of the method in reliable computation.

Reliable computation: no faults (the fault stubs do nothing), every node runs
the method correctly. For every combination

    2 mailbox modes (CHANNEL_FIFO, RANDOM)
  × 4 scenarios (SCENARIOS of tests/test_ledger.py)
  × 25 seeds (SEEDS of tests/test_ledger.py: 0..24)

the simulator runs with the observer in strict mode: checks 1-4 and 6 after
every event, checks 5 and 6 at the end of the run; the first failed check
stops the run with CheckFailed. A run counts as a violation if a check
failed or the run did not finish (max_steps).

The scenarios and seeds are imported from the test module, so the series
uses exactly the conditions of the systematic test series.

Two kinds of series:

* one graph for the whole series (by default the graph of table 2.2);
* ``--random-graphs``: a different random connected undirected graph for
  every seed. The graph of seed s is built by ``random.Random(5000 + s)``:
  the number of nodes is drawn from [--min-nodes, --max-nodes]; with
  probability 0.2 the graph is a tree, otherwise the probability of an
  extra edge is drawn from [0.05, 0.6]; then
  ``random_connected`` builds the graph. The same graph serves both modes
  and all 4 scenarios of that seed, so the series has 25 graphs.

Usage::

    python reliable_series.py                              # graph of table 2.2 (fig. 3, ACIT-2025)
    python reliable_series.py --random-graphs              # 25 random connected graphs, 4..12 nodes
    python reliable_series.py --random-graphs --min-nodes 5 --max-nodes 20
    python reliable_series.py --edges "0-1,1-2,2-0,2-3"    # any connected undirected graph
    python reliable_series.py --topology ring --nodes 8
    python reliable_series.py --random-graphs --report results/reliable_series_random.md

Every graph must be connected and undirected (the network rejects any
other graph).
"""
from __future__ import annotations

import argparse
import platform
import random
import subprocess
import sys
from pathlib import Path
from typing import Callable

from simulator import CheckFailed, ReceiveMode, simulate
from simulator.network import validate_topology
from simulator.topologies import (
    acit_fig3,
    complete,
    from_edges,
    random_connected,
    random_tree,
    ring,
    star,
)
from tests.test_ledger import SCENARIOS, SEEDS

ROOT = Path(__file__).parent

Topology = dict[int, list[int]]

MAX_EXTRA_EDGE_PROB = 0.6
TREE_SHARE = 0.2


def edges_of(topology: Topology) -> list[tuple[int, int]]:
    return sorted((p, q) for p, ns in topology.items() for q in ns if p < q)


def edge_list(topology: Topology) -> str:
    return ", ".join(f"p{p}-p{q}" for p, q in edges_of(topology))


def fixed_topology(args: argparse.Namespace) -> tuple[Topology, str]:
    """The graph of a one-graph series and its short name."""
    if args.edges:
        edges = []
        for pair in args.edges.split(","):
            p, q = (int(x) for x in pair.strip().split("-"))
            if p == q:
                sys.exit(f"The graph is not accepted: loop at node {p}")
            edges.append((p, q))
        n = max(max(e) for e in edges) + 1
        return from_edges(n, edges), "graph given by its edges"
    n = args.nodes
    rng = random.Random(args.graph_seed)
    if args.topology == "fig3":
        return acit_fig3(), "acit_fig3 (graph of table 2.2, fig. 3 of ACIT-2025)"
    if args.topology == "ring":
        return ring(n), f"ring, {n} nodes"
    if args.topology == "star":
        return star(n), f"star, {n} nodes"
    if args.topology == "complete":
        return complete(n), f"complete graph, {n} nodes"
    if args.topology == "tree":
        return random_tree(n, rng), f"random tree, {n} nodes, graph seed {args.graph_seed}"
    return (random_connected(n, rng), f"random connected graph, {n} nodes, "
            f"graph seed {args.graph_seed}")


def random_graph(seed: int, min_nodes: int, max_nodes: int) -> tuple[Topology, float]:
    """The random connected graph of ``seed`` and its extra-edge probability."""
    rng = random.Random(5000 + seed)
    n = rng.randint(min_nodes, max_nodes)
    # about one graph in five is a tree (no cycles), the others have cycles
    prob = 0.0 if rng.random() < TREE_SHARE else round(rng.uniform(0.05, MAX_EXTRA_EDGE_PROB), 2)
    return random_connected(n, rng, extra_edge_prob=prob), prob


def git_commit() -> str:
    def git(*cmd: str) -> str:
        return subprocess.run(["git", *cmd], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    try:
        commit = git("rev-parse", "--short", "HEAD")
        dirty = git("status", "--porcelain", "--untracked-files=no")
    except (OSError, subprocess.CalledProcessError):
        return "unknown (not a git checkout)"
    return commit + (" (with uncommitted changes)" if dirty else "")


def run_series(graph_of: Callable[[int], Topology]) -> dict:
    """All runs of the series; ``graph_of(seed)`` is the graph of a seed."""
    runs = events = 0
    violations: list[str] = []
    per_seed: dict[int, dict] = {}
    for mode in ReceiveMode:
        for scenario, make_requests in SCENARIOS.items():
            for seed in SEEDS:
                topology = graph_of(seed)
                row = per_seed.setdefault(seed, {"runs": 0, "events": 0, "violations": 0})
                runs += 1
                row["runs"] += 1
                where = f"{mode.name}, {scenario}, seed {seed}"
                try:
                    run = simulate(topology, make_requests(seed), mode=mode,
                                   seed=seed, strict=True)
                except CheckFailed as failed:
                    violations.append(f"{where}: {failed}")
                    row["violations"] += 1
                    continue
                events += len(run.journal)
                row["events"] += len(run.journal)
                if run.scheduler.finished_reason != "idle":
                    violations.append(f"{where}: did not finish "
                                      f"({run.scheduler.finished_reason})")
                    row["violations"] += 1
    return {"runs": runs, "events": events, "violations": violations,
            "per_seed": per_seed}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topology", default="fig3",
                        choices=["fig3", "ring", "star", "complete", "tree", "random"])
    parser.add_argument("--nodes", type=int, default=6,
                        help="number of nodes for ring, star, complete, tree, random")
    parser.add_argument("--graph-seed", type=int, default=0,
                        help="seed of the generator of a random tree or graph")
    parser.add_argument("--edges", help='edges of any graph, e.g. "0-1,0-2,1-2"')
    parser.add_argument("--random-graphs", action="store_true",
                        help="a different random connected graph for every seed")
    parser.add_argument("--min-nodes", type=int, default=4)
    parser.add_argument("--max-nodes", type=int, default=12)
    parser.add_argument("--report", type=Path,
                        help="also write the output to this Markdown file")
    args = parser.parse_args()

    lines: list[str] = []
    if args.random_graphs:
        if not 2 <= args.min_nodes <= args.max_nodes:
            sys.exit("Need 2 <= --min-nodes <= --max-nodes")
        graphs = {s: random_graph(s, args.min_nodes, args.max_nodes) for s in SEEDS}
        for topology, _ in graphs.values():
            validate_topology(topology)
        result = run_series(lambda s: graphs[s][0])
        sizes = [len(g) for g, _ in graphs.values()]
        degrees = [len(ns) for g, _ in graphs.values() for ns in g.values()]
        trees = sum(len(edges_of(g)) == len(g) - 1 for g, _ in graphs.values())
        lines += [
            f"Graphs:       {len(graphs)} random connected undirected graphs, "
            f"one per seed (random.Random(5000 + seed))",
            f"              {min(sizes)}..{max(sizes)} nodes, node degree "
            f"{min(degrees)}..{max(degrees)}, {trees} of them trees",
        ]
    else:
        topology, name = fixed_topology(args)
        try:
            validate_topology(topology)
        except ValueError as error:
            sys.exit(f"The graph is not accepted: {error}")
        graphs = None
        result = run_series(lambda s: topology)
        lines += [
            f"Graph:        {name}",
            f"              {len(topology)} nodes, {len(edges_of(topology))} edges: "
            + edge_list(topology),
        ]

    lines += [
        f"Modes:        {', '.join(m.name for m in ReceiveMode)}",
        f"Scenarios:    {'; '.join(SCENARIOS)}",
        f"Seeds:        {min(SEEDS)}..{max(SEEDS)} ({len(SEEDS)})",
        "Observer:     strict, checks 1-6",
        f"Runs N:       {result['runs']}",
        f"Events:       {result['events']} (completed runs, client events included)",
        f"Violations:   {len(result['violations'])}",
        *(f"  - {v}" for v in result["violations"]),
        f"Commit:       {git_commit()}",
        f"Python:       {platform.python_version()}",
    ]
    if graphs is not None:
        lines += ["", "| seed | nodes | edges | extra-edge prob. | runs | events "
                  "| violations | edge list |",
                  "|---|---|---|---|---|---|---|---|"]
        for seed, (g, prob) in graphs.items():
            row = result["per_seed"][seed]
            lines.append(f"| {seed} | {len(g)} | {len(edges_of(g))} | {prob} "
                         f"| {row['runs']} | {row['events']} | {row['violations']} "
                         f"| {edge_list(g)} |")

    print("\n".join(lines))
    if args.report:
        command = "python reliable_series.py " + " ".join(sys.argv[1:])
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text("# Series of checks in reliable computation\n\n"
                               f"Command: `{command.strip()}`\n\n```\n"
                               + "\n".join(l for l in lines if not l.startswith("|")).strip()
                               + "\n```\n"
                               + ("\n" + "\n".join(l for l in lines if l.startswith("|")) + "\n"
                                  if graphs is not None else ""),
                               encoding="utf-8")
    sys.exit(1 if result["violations"] else 0)


if __name__ == "__main__":
    main()
