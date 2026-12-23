"""A series of checks of the method in reliable computation on one graph.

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

Usage::

    python reliable_series.py                              # graph of table 2.2 (fig. 3, ACIT-2025)
    python reliable_series.py --edges "0-1,1-2,2-0,2-3"    # any connected undirected graph
    python reliable_series.py --topology ring --nodes 8
    python reliable_series.py --topology random --nodes 10 --graph-seed 3

The graph is the same for the whole series; it must be connected and
undirected (the network rejects any other graph).
"""
from __future__ import annotations

import argparse
import platform
import random
import subprocess
import sys
from pathlib import Path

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


def build_topology(args: argparse.Namespace) -> tuple[dict[int, list[int]], str]:
    """The graph of the series and its short name."""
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


def git_commit() -> str:
    def git(*cmd: str) -> str:
        return subprocess.run(["git", *cmd], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    try:
        commit = git("rev-parse", "--short", "HEAD")
        dirty = git("status", "--porcelain")
    except (OSError, subprocess.CalledProcessError):
        return "unknown (not a git checkout)"
    return commit + (" (with uncommitted changes)" if dirty else "")


def run_series(topology: dict[int, list[int]]) -> dict:
    runs = events = 0
    violations: list[str] = []
    for mode in ReceiveMode:
        for scenario, make_requests in SCENARIOS.items():
            for seed in SEEDS:
                runs += 1
                where = f"{mode.name}, {scenario}, seed {seed}"
                try:
                    run = simulate(topology, make_requests(seed), mode=mode,
                                   seed=seed, strict=True)
                except CheckFailed as failed:
                    violations.append(f"{where}: {failed}")
                    continue
                events += len(run.journal)
                if run.scheduler.finished_reason != "idle":
                    violations.append(f"{where}: did not finish "
                                      f"({run.scheduler.finished_reason})")
    return {"runs": runs, "events": events, "violations": violations}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--topology", default="fig3",
                        choices=["fig3", "ring", "star", "complete", "tree", "random"])
    parser.add_argument("--nodes", type=int, default=6,
                        help="number of nodes for ring, star, complete, tree, random")
    parser.add_argument("--graph-seed", type=int, default=0,
                        help="seed of the generator of a random tree or graph")
    parser.add_argument("--edges", help='edges of any graph, e.g. "0-1,0-2,1-2"')
    args = parser.parse_args()

    topology, name = build_topology(args)
    try:
        validate_topology(topology)
    except ValueError as error:
        sys.exit(f"The graph is not accepted: {error}")

    result = run_series(topology)
    edges = sorted((p, q) for p, ns in topology.items() for q in ns if p < q)
    print(f"Graph:        {name}")
    print(f"              {len(topology)} nodes, {len(edges)} edges: "
          + ", ".join(f"p{p}-p{q}" for p, q in edges))
    print(f"Modes:        {', '.join(m.name for m in ReceiveMode)}")
    print(f"Scenarios:    {'; '.join(SCENARIOS)}")
    print(f"Seeds:        {min(SEEDS)}..{max(SEEDS)} ({len(SEEDS)})")
    print("Observer:     strict, checks 1-6")
    print(f"Runs N:       {result['runs']}")
    print(f"Events:       {result['events']} (completed runs, client events included)")
    print(f"Violations:   {len(result['violations'])}")
    for violation in result["violations"]:
        print(f"  - {violation}")
    print(f"Commit:       {git_commit()}")
    print(f"Python:       {platform.python_version()}")
    sys.exit(1 if result["violations"] else 0)


if __name__ == "__main__":
    main()
