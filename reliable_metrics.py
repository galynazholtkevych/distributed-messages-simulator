"""The measured quantities of chapter 3 in the series of reliable computation.

The runs are exactly those of the three series of ``reliable_series.py``:

1. the graph of table 2.2 (``acit_fig3``);
2. 25 random connected graphs with 4..12 nodes, the graph of seed s built
   by ``random.Random(5000 + s)`` (``reliable_series.random_graph``);
3. the same with 10..20 nodes;

every series being 2 mailbox modes × 4 sets of requests (SCENARIOS of
tests/test_ledger.py) × 25 seeds (0..24), observer in strict mode
(checks 1-6) — 200 runs per series, 600 in all.

The quantities are computed after every run from its journal by
:func:`simulator.metrics.measure`, which does not influence the run.

Before writing anything the script compares the runs with the reports of
the series (results/reliable_series_*.md): the number of runs, of events
and of violations, and for the random series the graph and the number of
events of every seed. If any number differs, it stops and writes nothing.

Usage::

    python reliable_metrics.py

writes results/reliable_metrics_fig3.md, results/reliable_metrics_random.md,
results/reliable_metrics_random_10_20.md, results/reliable_metrics_runs.csv
and results/reliable_metrics_requests.csv, and prints a summary.
"""
from __future__ import annotations

import csv
import platform
import re
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator, Optional

from simulator import CheckFailed, ReceiveMode, simulate
from simulator.metrics import RunMeasure, measure
from simulator.topologies import acit_fig3
from reliable_series import edge_list, edges_of, git_commit, random_graph
from tests.test_ledger import SCENARIOS, SEEDS

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"

Topology = dict[int, list[int]]
MODES = list(ReceiveMode)


@dataclass(frozen=True)
class Series:
    name: str                          # file name part: fig3, random, random_10_20
    title: str
    report: Path                       # the report of the series
    graph_of: Callable[[int], Topology]
    random_graphs: bool


SERIES = [
    Series("fig3", "the graph of table 2.2 (acit_fig3)",
           RESULTS / "reliable_series_fig3.md", lambda s: acit_fig3(), False),
    Series("random", "25 random connected graphs, 4..12 nodes",
           RESULTS / "reliable_series_random.md",
           lambda s: random_graph(s, 4, 12)[0], True),
    Series("random_10_20", "25 random connected graphs, 10..20 nodes",
           RESULTS / "reliable_series_random_10_20.md",
           lambda s: random_graph(s, 10, 20)[0], True),
]


@dataclass
class RunResult:
    series: str
    mode: ReceiveMode
    scenario: str
    seed: int
    graph: Topology
    measure: RunMeasure


def combinations() -> Iterator[tuple[ReceiveMode, str, int]]:
    """(mode, set of requests, seed) in the order of reliable_series.run_series."""
    for mode in MODES:
        for scenario in SCENARIOS:
            for seed in SEEDS:
                yield mode, scenario, seed


def one_run(series: Series, mode: ReceiveMode, scenario: str, seed: int):
    """The graph and the run; raises :class:`CheckFailed` if a check fails."""
    graph = series.graph_of(seed)
    run = simulate(graph, SCENARIOS[scenario](seed), mode=mode, seed=seed, strict=True)
    return graph, run


def run_series(series: Series) -> tuple[list[RunResult], list[str]]:
    """Runs and measures a series; the second item lists the runs that
    violated a check or did not finish."""
    results, problems = [], []
    for mode, scenario, seed in combinations():
        try:
            graph, run = one_run(series, mode, scenario, seed)
        except CheckFailed as failed:
            problems.append(f"{series.name}, {mode.name}, {scenario}, seed {seed}: {failed}")
            continue
        if run.scheduler.finished_reason != "idle":
            problems.append(f"{series.name}, {mode.name}, {scenario}, seed {seed}: "
                            f"did not finish ({run.scheduler.finished_reason})")
        results.append(RunResult(series.name, mode, scenario, seed, graph,
                                 measure(run.journal, len(graph))))
    return results, problems


# --- the reports of the series -----------------------------------------
def read_series_report(path: Path) -> dict:
    """Runs, events, violations and the per-seed table of a series report."""
    text = path.read_text(encoding="utf-8")

    def number(label: str) -> int:
        return int(re.search(rf"^{label}:\s+(\d+)", text, re.M).group(1))

    per_seed = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0].isdigit():
            seed, nodes, edges, _prob, runs, events, violations, edge_text = cells
            per_seed[int(seed)] = {"nodes": int(nodes), "edges": int(edges),
                                   "runs": int(runs), "events": int(events),
                                   "violations": int(violations), "edge_list": edge_text}
    graph_line = re.search(r"^\s+(\d+) nodes, (\d+) edges: (.*)$", text, re.M)
    return {"runs": number("Runs N"), "events": number("Events"),
            "violations": number("Violations"), "per_seed": per_seed,
            "graph": graph_line.groups() if graph_line else None}


def compare_with_report(series: Series, results: list[RunResult],
                        problems: list[str]) -> list[str]:
    """Differences between the runs and the report of the series."""
    expected = read_series_report(series.report)
    where = series.report.relative_to(ROOT)
    diff = list(problems)
    events = sum(r.measure.events for r in results)
    if len(results) + len(problems) != expected["runs"]:
        diff.append(f"{where}: {expected['runs']} runs, now {len(results) + len(problems)}")
    if events != expected["events"]:
        diff.append(f"{where}: {expected['events']} events, now {events}")
    if expected["violations"] != 0 or problems:
        diff.append(f"{where}: {expected['violations']} violations in the report, "
                    f"{len(problems)} now")
    if series.random_graphs:
        for seed in SEEDS:
            row = expected["per_seed"].get(seed)
            mine = [r for r in results if r.seed == seed]
            graph = series.graph_of(seed)
            now = {"nodes": len(graph), "edges": len(edges_of(graph)),
                   "runs": len(mine), "events": sum(r.measure.events for r in mine),
                   "edge_list": edge_list(graph)}
            if row is None:
                diff.append(f"{where}: no row for seed {seed}")
                continue
            for key, value in now.items():
                if row[key] != value:
                    diff.append(f"{where}, seed {seed}: {key} {row[key]} in the report, "
                                f"now {value}")
    else:
        graph = series.graph_of(0)
        now = (str(len(graph)), str(len(edges_of(graph))), edge_list(graph))
        if expected["graph"] != now:
            diff.append(f"{where}: graph {expected['graph']} in the report, now {now}")
    return diff


# --- statistics ----------------------------------------------------------
def fmt(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return str(int(value)) if value.is_integer() else f"{value:.2f}".rstrip("0").rstrip(".")
    return str(value)


def median_min_max(values: list) -> tuple:
    if not values:
        return (None, None, None)
    return (statistics.median(values), min(values), max(values))


def groups(results: list[RunResult]) -> Iterator[tuple[str, str, list[RunResult]]]:
    """(mode, set of requests, runs): every mode and both together, every
    set of requests and all of them."""
    for mode in [None, *MODES]:
        for scenario in [*SCENARIOS, None]:
            chosen = [r for r in results
                      if (mode is None or r.mode is mode)
                      and (scenario is None or r.scenario == scenario)]
            yield ("both" if mode is None else mode.name,
                   "all" if scenario is None else scenario, chosen)


def requests_of(results: list[RunResult]):
    return [(r, m) for r in results for m in r.measure.requests]


def q1_values(results):
    return [m.steps_to_wave_end for _, m in requests_of(results)
            if m.steps_to_wave_end is not None]


def q2_values(results):
    values = [m.steps_to_commit_all(r.measure.n_nodes) for r, m in requests_of(results)]
    return [v for v in values if v is not None]


def summary_of(results: list[RunResult]) -> dict:
    """The values of all quantities over a group of runs."""
    reqs = requests_of(results)
    gaps = [g for r in results for g in r.measure.key_gaps]
    shared = [m for _, m in reqs if m.records_at_t is not None and m.records_at_t > 1]
    started = sum(r.measure.waves_started for r in results)
    unfinished = sum(r.measure.waves_unfinished for r in results)
    return {
        "runs": len(results),
        "requests": len(reqs),
        "events": sum(r.measure.events for r in results),
        "q1": median_min_max(q1_values(results)),
        "q1_missing": len(reqs) - len(q1_values(results)),
        "q2": median_min_max(q2_values(results)),
        "q2_missing": len(reqs) - len(q2_values(results)),
        "started": started,
        "unfinished": unfinished,
        "unfinished_share": unfinished / started if started else 0.0,
        "q4": (min((r.measure.max_pending for r in results), default=None),
               max((r.measure.max_pending for r in results), default=None)),
        "q5_max": max((r.measure.max_divergent_positions for r in results), default=None),
        "q6": (min((r.measure.max_missing_records for r in results), default=None),
               max((r.measure.max_missing_records for r in results), default=None)),
        "noreg_runs": sum(r.measure.nodes_without_registration > 0 for r in results),
        "noreg_nodes": sum(r.measure.nodes_without_registration for r in results),
        "node_ends": sum(r.measure.n_nodes for r in results),
        "noreg_max_share": max((r.measure.nodes_without_registration_share for r in results),
                               default=None),
        "gap_pairs": len(gaps),
        "gap_zero": sum(g == 0 for g in gaps),
        "gap": median_min_max(gaps),
        "gap_distinct": sum(r.measure.distinct_gap_pairs for r in results),
        "records": sum(m.records_at_t is not None for _, m in reqs),
        "shared_marks": sum(1 for m in shared if m.position_at_t == 1),
        "shared_records": len(shared),
        "shared": shared,
    }


# --- the Markdown report -------------------------------------------------
def table(header: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(header) + " |",
            "|" + "---|" * len(header),
            *("| " + " | ".join(fmt(c) for c in row) + " |" for row in rows)]


def conditions(series: Series, results: list[RunResult], commit: str) -> list[str]:
    all_ = summary_of(results)
    if series.random_graphs:
        graphs = {r.seed: r.graph for r in results}
        sizes = [len(g) for g in graphs.values()]
        degrees = [len(ns) for g in graphs.values() for ns in g.values()]
        trees = sum(len(edges_of(g)) == len(g) - 1 for g in graphs.values())
        graph_lines = [
            f"Graphs:       {len(graphs)} random connected undirected graphs, one per seed "
            "(random.Random(5000 + seed))",
            f"              {min(sizes)}..{max(sizes)} nodes, node degree "
            f"{min(degrees)}..{max(degrees)}, {trees} of them trees; the graph of "
            f"every seed: {series.report.relative_to(ROOT)}",
        ]
    else:
        graph = series.graph_of(0)
        graph_lines = [
            "Graph:        acit_fig3 (graph of table 2.2, fig. 3 of ACIT-2025)",
            f"              {len(graph)} nodes, {len(edges_of(graph))} edges: {edge_list(graph)}",
        ]
    return ["```", *graph_lines,
            f"Modes:        {', '.join(m.name for m in MODES)}",
            f"Request sets: {'; '.join(SCENARIOS)} (SCENARIOS of tests/test_ledger.py)",
            f"Seeds:        {min(SEEDS)}..{max(SEEDS)} ({len(SEEDS)})",
            "Observer:     strict, checks 1-6",
            f"Runs N:       {all_['runs']}",
            f"Events:       {all_['events']} (as in {series.report.relative_to(ROOT)})",
            f"Requests:     {all_['requests']}",
            "Violations:   0",
            f"Commit:       {commit}",
            f"Python:       {platform.python_version()}",
            "```"]


def markdown_report(series: Series, results: list[RunResult], commit: str) -> str:
    lines = [f"# Measured quantities in reliable computation: {series.title}", "",
             "Command: `python reliable_metrics.py`", "",
             *conditions(series, results, commit), "",
             "Time is counted in scheduler steps: one event is one step, client events "
             "included. A request is received at the RECEIVE event of the request in "
             "its node; a wave terminates at the DO event of its initiator. "
             "\"both\" — the two mailbox modes together; \"all\" — all four sets of "
             "requests together. Definitions: `simulator/metrics.py`.", ""]
    rows = list(groups(results))

    s = {(m, sc): summary_of(chosen) for m, sc, chosen in rows}

    lines += [f"## Table 1. Quantities 1 and 2, steps (per request)", "",
              "1 — steps from the receipt of a request to the termination of its wave; "
              "2 — steps from the receipt of a request to the commit of its record in "
              "every replica (the step of the last of those commits).", ""]
    lines += table(
        ["mode", "set of requests", "runs", "requests", "1: median", "1: min", "1: max",
         "2: median", "2: min", "2: max", "requests without 1", "requests without 2"],
        [[m, sc, v["runs"], v["requests"], *v["q1"], *v["q2"], v["q1_missing"], v["q2_missing"]]
         for (m, sc), v in s.items()])

    lines += ["", "## Table 2. Quantities 3–6 and the additional one (per run)", "",
              "3 — waves not terminated / waves started (waves); "
              "4 — the largest number of registered but uncommitted records in a node "
              "over the run (records; min and max over the runs); "
              "5 — positions at which two replicas hold different records at the end of "
              "the run, the largest over all pairs (positions within the shorter "
              "replica; max over the runs); "
              "6 — records a replica misses compared with the longest one at the end of "
              "the run, the largest over the nodes (records; min and max over the runs); "
              "additional — nodes that at the end of the run took part in a wave whose "
              "registration they have not got (nodes).", ""]
    lines += table(
        ["mode", "set of requests", "runs", "requests", "3: waves started",
         "3: not terminated", "3: share", "4: min", "4: max", "5: max", "6: min", "6: max",
         "add.: runs with such nodes", "add.: such nodes / all nodes of all runs",
         "add.: max share in a run"],
        [[m, sc, v["runs"], v["requests"], v["started"], v["unfinished"],
          v["unfinished_share"], *v["q4"], v["q5_max"], *v["q6"], v["noreg_runs"],
          f"{v['noreg_nodes']} / {v['node_ends']}", v["noreg_max_share"]]
         for (m, sc), v in s.items()])

    lines += ["", "## Table 3. Quantity 7, values of the scale ℕ × P (per pair of adjacent "
              "records)", "",
              "7 — the number of values of the scale ℕ × P between the keys of two "
              "adjacent records of a replica: (t2 − t1)·n + (id2 − id1) − 1 for keys "
              "(t1, id1) < (t2, id2), n the number of nodes. Every pair of adjacent "
              "records of every replica is counted, so a pair present in all n replicas "
              "counts n times; \"different pairs\" counts every pair of keys once per "
              "run.", ""]
    lines += table(
        ["mode", "set of requests", "runs", "requests", "pairs", "pairs without a gap (0)",
         "median", "min", "max", "different pairs"],
        [[m, sc, v["runs"], v["requests"], v["gap_pairs"], v["gap_zero"], *v["gap"],
          v["gap_distinct"]] for (m, sc), v in s.items()])

    lines += ["", "## Table 4. Quantity 8, records with the same final mark t", "",
              "8 — the position of a record (from 1, in the order of the key (t, id)) "
              "among the records of the run with the same final mark t; counted over "
              "the records that got a final mark. A mark t \"shared\" — more than one "
              "record of the run has it.", ""]
    lines += table(
        ["mode", "set of requests", "runs", "records", "shared marks t",
         "records under shared marks"],
        [[m, sc, v["runs"], v["records"], v["shared_marks"], v["shared_records"]]
         for (m, sc), v in s.items()])
    lines.append("")
    for mode in ["both", *(m.name for m in MODES)]:
        v = s[(mode, "all")]
        title = (f"### Table 5{'abc'[['both', *(m.name for m in MODES)].index(mode)]}. "
                 f"Quantity 8 by the registering node, mode: {mode}")
        lines += [title, "",
                  f"Records under shared marks t (all sets of requests, {v['runs']} runs, "
                  f"{v['requests']} requests): how many of them the registering node "
                  "(the initiator, id of the key) has at each position.", ""]
        if not v["shared"]:
            lines += ["No mark t is shared by more than one record.", ""]
            continue
        positions = sorted({m.position_at_t for m in v["shared"]})
        count = Counter((m.initiator, m.position_at_t) for m in v["shared"])
        nodes = sorted({m.initiator for m in v["shared"]})
        lines += table(["registering node", "records", *(f"position {p}" for p in positions)],
                       [[f"p{n}", sum(count[(n, p)] for p in positions),
                         *(count[(n, p)] for p in positions)] for n in nodes])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# --- CSV ----------------------------------------------------------------
RUN_COLUMNS = [
    "series", "graph_seed", "nodes", "edges", "mode", "requests_set", "seed", "events",
    "requests", "waves_started", "waves_unfinished", "unfinished_share", "max_pending",
    "max_divergent_positions", "max_missing_records", "gap_pairs", "gap_zero",
    "gap_median", "gap_min", "gap_max", "gap_distinct_pairs",
    "nodes_without_registration", "nodes_without_registration_share",
]
REQUEST_COLUMNS = [
    "series", "graph_seed", "nodes", "mode", "requests_set", "seed", "request",
    "initiator", "tau", "key_t", "key_id", "steps_to_wave_end", "steps_to_commit_all",
    "position_at_t", "records_at_t",
]


def run_row(r: RunResult) -> list:
    m = r.measure
    gap = median_min_max(m.key_gaps)
    return [r.series, r.seed if r.series != "fig3" else "", m.n_nodes,
            len(edges_of(r.graph)), r.mode.name, r.scenario, r.seed, m.events,
            len(m.requests), m.waves_started, m.waves_unfinished, fmt(m.unfinished_share),
            m.max_pending, m.max_divergent_positions, m.max_missing_records,
            len(m.key_gaps), sum(g == 0 for g in m.key_gaps), *(fmt(x) for x in gap),
            m.distinct_gap_pairs, m.nodes_without_registration,
            fmt(m.nodes_without_registration_share)]


def request_rows(r: RunResult) -> Iterator[list]:
    for q in r.measure.requests:
        rec = q.record
        yield [r.series, r.seed if r.series != "fig3" else "", r.measure.n_nodes,
               r.mode.name, r.scenario, r.seed, q.request,
               "" if q.initiator is None else f"p{q.initiator}",
               "" if q.wave is None else q.wave[0],
               "" if rec is None else rec.t, "" if rec is None else f"p{rec.origin}",
               fmt(q.steps_to_wave_end), fmt(q.steps_to_commit_all(r.measure.n_nodes)),
               fmt(q.position_at_t), fmt(q.records_at_t)]


def write_csv(path: Path, header: list[str], rows) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows([["" if c == "—" else c for c in row] for row in rows])


# --- main ------------------------------------------------------------------
def main() -> None:
    all_results: dict[str, list[RunResult]] = {}
    differences: list[str] = []
    for series in SERIES:
        results, problems = run_series(series)
        differences += compare_with_report(series, results, problems)
        all_results[series.name] = results
    if differences:
        print("The runs do not agree with the reports of the series; nothing written:")
        for d in differences:
            print(f"  - {d}")
        sys.exit(1)

    commit = git_commit()
    for series in SERIES:
        path = RESULTS / f"reliable_metrics_{series.name}.md"
        path.write_text(markdown_report(series, all_results[series.name], commit),
                        encoding="utf-8")
    everything = [r for s in SERIES for r in all_results[s.name]]
    write_csv(RESULTS / "reliable_metrics_runs.csv", RUN_COLUMNS, map(run_row, everything))
    write_csv(RESULTS / "reliable_metrics_requests.csv", REQUEST_COLUMNS,
              (row for r in everything for row in request_rows(r)))

    print("Runs agree with the reports of the series (runs, events, violations"
          " and, for the random series, the graph and events of every seed).\n")
    summaries = {s.name: summary_of(all_results[s.name]) for s in SERIES}
    reports = {s.name: read_series_report(s.report) for s in SERIES}
    header = ["", *(s.name for s in SERIES)]
    rows = [
        ["runs N", *(v["runs"] for v in summaries.values())],
        ["events (report of the series)", *(f"{v['events']} ({reports[k]['events']})"
                                            for k, v in summaries.items())],
        ["requests", *(v["requests"] for v in summaries.values())],
        ["1: median / min / max, steps", *(" / ".join(map(fmt, v["q1"]))
                                          for v in summaries.values())],
        ["2: median / min / max, steps", *(" / ".join(map(fmt, v["q2"]))
                                          for v in summaries.values())],
        ["3: not terminated / started", *(f"{v['unfinished']} / {v['started']}"
                                         for v in summaries.values())],
        ["4: min / max, records", *(" / ".join(map(fmt, v["q4"])) for v in summaries.values())],
        ["5: max, positions", *(v["q5_max"] for v in summaries.values())],
        ["6: min / max, records", *(" / ".join(map(fmt, v["q6"])) for v in summaries.values())],
        ["7: pairs / without a gap", *(f"{v['gap_pairs']} / {v['gap_zero']}"
                                      for v in summaries.values())],
        ["7: median / min / max, values", *(" / ".join(map(fmt, v["gap"]))
                                           for v in summaries.values())],
        ["8: shared marks t / records under them",
         *(f"{v['shared_marks']} / {v['shared_records']}" for v in summaries.values())],
        ["add.: runs with a node without registration",
         *(v["noreg_runs"] for v in summaries.values())],
    ]
    print("\n".join(table(header, rows)))
    nonzero = [f"{r.series}, {r.mode.name}, {r.scenario}, seed {r.seed}: "
               f"3 = {r.measure.waves_unfinished}/{r.measure.waves_started}, "
               f"5 = {r.measure.max_divergent_positions}, 6 = {r.measure.max_missing_records}"
               for r in everything
               if r.measure.waves_unfinished or r.measure.max_divergent_positions
               or r.measure.max_missing_records]
    print()
    if nonzero:
        print(f"Quantities 3, 5, 6 are not zero in {len(nonzero)} runs:")
        for line in nonzero:
            print(f"  - {line}")
    else:
        print(f"Quantities 3, 5, 6 are zero in all {len(everything)} runs.")
    print(f"Commit: {commit}; Python {platform.python_version()}")


if __name__ == "__main__":
    main()
