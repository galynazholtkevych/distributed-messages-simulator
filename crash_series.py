"""Series of runs with one stopped node (chapter 3, subsection 3.2).

The runs have the conditions of series 2 and 3 of reliable computation
(``reliable_series.py``): the same 50 random connected graphs (the graph of
seed s built by ``random.Random(5000 + s)``, 4..12 and 10..20 nodes), the 4
sets of requests (SCENARIOS of tests/test_ledger.py), both mailbox modes,
seeds 0..24 — but one node stops once in every run (simulator/faults.py):

* З1 — requests after the restart (the main series): variants 1-6, the node
  restarts when the other nodes have no ready event, order A;
* З2 — requests while the node is stopped: the same with order B, only for
  the set "staggered" (in the other sets all requests are sent at the very
  start, so the order changes nothing);
* З3 — a short stop: variants 1-6, the node restarts after 5 scheduler
  steps (earlier if the others are idle), order A.

The node v is chosen by ``random.Random(9000 + seed)``. The observer is not
strict: violations are recorded and do not stop the run. The quantities come
from simulator/metrics.py, as in reliable_metrics.py.

Reliable computation is the basis of comparison and nothing new is created
for it: its rows are taken from the existing reports. The values those
reports do not hold (the uncommitted records at the end of a run, the
violations of every check) are computed by the same code on the same runs;
before anything is written the script checks that every run of the basis
gives exactly the rows of results/reliable_metrics_runs.csv and
results/reliable_metrics_requests.csv, and stops otherwise.

Usage::

    python crash_series.py

writes results/crash_series_random.md, results/crash_series_random_10_20.md,
results/crash_series_runs.csv, results/crash_series_requests.csv and the
traces results/crash_trace_variant2.md, _variant4.md, _variant5.md.
"""
from __future__ import annotations

import csv
import platform
import re
import statistics
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

from reliable_metrics import (
    MODES,
    RESULTS,
    ROOT,
    SERIES as RELIABLE_SERIES,
    RunResult,
    Series,
    fmt,
    median_min_max,
    request_rows,
    run_row,
    table,
    write_csv,
)
from reliable_series import edge_list, edges_of, git_commit
from simulator import simulate
from simulator.events import EventKind, MsgKind
from simulator.faults import VARIANTS, CrashPlan
from simulator.metrics import PHASES, RunMeasure, measure, request_phases
from simulator.report import _md_escape
from tests.test_ledger import SCENARIOS, SEEDS

GROUPS = [s for s in RELIABLE_SERIES if s.random_graphs]   # 4..12 and 10..20 nodes
V_SEED = 9000
SHORT_STOP = 5


@dataclass(frozen=True)
class CrashSeries:
    name: str                     # З1, З2, З3
    title: str
    duration: Optional[int]       # None — until the other nodes are idle
    order: str                    # A or B
    scenarios: tuple[str, ...]


CRASH_SERIES = [
    CrashSeries("З1", "requests after the restart", None, "A", tuple(SCENARIOS)),
    CrashSeries("З2", "requests while the node is stopped", None, "B", ("staggered",)),
    CrashSeries("З3", f"a short stop ({SHORT_STOP} steps)", SHORT_STOP, "A", tuple(SCENARIOS)),
]

CHECKS = range(1, 7)
CHECK_NAMES = {
    1: "keys of records distinct",
    2: "Lamport clock grows along the edges",
    3: "every node got the marker before the termination",
    4: "the shorter replica is a prefix of the longer",
    5: "at the end replicas equal and hold all records",
    6: "records of one node in the order of requests",
}


@dataclass
class CrashRun:
    series: str                   # З1..З3, or "reliable"
    group: str                    # random, random_10_20
    variant: Optional[int]        # None for reliable computation
    mode: object
    scenario: str
    seed: int
    graph: dict
    measure: RunMeasure
    occurred: bool = True
    i: Optional[int] = None
    v: Optional[int] = None
    node: Optional[int] = None
    stop_step: Optional[int] = None
    restart_step: Optional[int] = None
    lost: Counter = field(default_factory=Counter)  # wave, registration, request
    lost_at_stop: int = 0
    lost_while_stopped: int = 0
    checks: Counter = field(default_factory=Counter)  # violations of every check
    phases: dict = field(default_factory=dict)

    @property
    def down_steps(self) -> Optional[int]:
        if self.stop_step is None or self.restart_step is None:
            return None
        return self.restart_step - self.stop_step


def lost_kind(kind: MsgKind) -> str:
    if kind in (MsgKind.WAVE, MsgKind.ECHO):
        return "wave"
    return "registration" if kind is MsgKind.REGISTER else "request"


def violated_checks(violations: list[str]) -> Counter:
    return Counter(int(m.group(1)) for v in violations
                   if (m := re.match(r"check (\d)", v)))


def crash_run(cs: CrashSeries, group: Series, variant: int, mode, scenario: str,
              seed: int):
    """One run with a stop; returns the CrashRun and the Run."""
    graph = group.graph_of(seed)
    plan = CrashPlan(variant, duration=cs.duration, order=cs.order, v_seed=V_SEED + seed)
    run = simulate(graph, SCENARIOS[scenario](seed), mode=mode, seed=seed,
                   strict=False, crash=plan)
    m = measure(run.journal, len(graph))
    lost = run.network.lost
    result = CrashRun(
        cs.name, group.name, variant, mode, scenario, seed, graph, m,
        occurred=plan.occurred, i=plan.i, v=plan.v, node=plan.node,
        stop_step=plan.stop_step, restart_step=plan.restart_step,
        lost=Counter(lost_kind(x.message.kind) for x in lost),
        lost_at_stop=sum(x.at_stop for x in lost),
        lost_while_stopped=sum(not x.at_stop for x in lost),
        checks=violated_checks(run.observer.violations),
        phases=request_phases(m, plan.stop_step, plan.restart_step),
    )
    return result, run


def crash_runs() -> Iterator[CrashRun]:
    for cs in CRASH_SERIES:
        for group in GROUPS:
            for variant in VARIANTS:
                for mode in MODES:
                    for scenario in cs.scenarios:
                        for seed in SEEDS:
                            yield crash_run(cs, group, variant, mode, scenario, seed)[0]


# --- the basis: reliable computation -----------------------------------
def read_csv(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def as_csv(row) -> list[str]:
    return ["" if c == "—" else str(c) for c in row]


def reliable_runs() -> tuple[list[CrashRun], list[str]]:
    """The runs of series 2 and 3 of reliable computation, checked against
    results/reliable_metrics_runs.csv and _requests.csv."""
    expected_runs = read_csv(RESULTS / "reliable_metrics_runs.csv")
    expected_requests = read_csv(RESULTS / "reliable_metrics_requests.csv")
    got_runs, got_requests, result = [], [], []
    for group in GROUPS:
        for mode in MODES:
            for scenario in SCENARIOS:
                for seed in SEEDS:
                    graph = group.graph_of(seed)
                    run = simulate(graph, SCENARIOS[scenario](seed), mode=mode, seed=seed,
                                   strict=True)
                    m = measure(run.journal, len(graph))
                    r = RunResult(group.name, mode, scenario, seed, graph, m)
                    got_runs.append(as_csv(run_row(r)))
                    got_requests += [as_csv(x) for x in request_rows(r)]
                    result.append(CrashRun(
                        "reliable", group.name, None, mode, scenario, seed, graph, m,
                        checks=violated_checks(run.observer.violations),
                        phases=request_phases(m, None, None)))
    problems = []
    names = {g.name for g in GROUPS}
    want_runs = [r for r in expected_runs if r[0] in names]
    want_requests = [r for r in expected_requests if r[0] in names]
    if got_runs != want_runs:
        bad = sum(a != b for a, b in zip(got_runs, want_runs)) + abs(len(got_runs) - len(want_runs))
        problems.append(f"reliable_metrics_runs.csv: {bad} rows differ")
    if got_requests != want_requests:
        bad = sum(a != b for a, b in zip(got_requests, want_requests)) \
            + abs(len(got_requests) - len(want_requests))
        problems.append(f"reliable_metrics_requests.csv: {bad} rows differ")
    return result, problems


# --- tables ------------------------------------------------------------
def span(values: list) -> Optional[str]:
    return f"{min(values)}–{max(values)}" if values else None


def group_a(runs: list[CrashRun], reliable: bool) -> dict:
    """The state of the ledger (group A) over the runs where the stop
    happened (all runs for reliable computation)."""
    done = runs if reliable else [r for r in runs if r.occurred]
    ms = [r.measure for r in done]
    total = lambda key, ph: sum(r.phases[ph][key] for r in done)
    return {
        "runs": f"{len(done)}" if reliable else f"{len(done)} / {len(runs)}",
        "requests": sum(len(m.requests) for m in ms),
        "waves": f"{sum(m.waves_unfinished for m in ms)} / {sum(m.waves_started for m in ms)}",
        "not_everywhere": f"{sum(m.requests_not_committed_everywhere() for m in ms)} / "
                          f"{sum(len(m.requests) for m in ms)}",
        "pending_end": span([m.pending_at_end for m in ms]),
        "pending_end_runs": sum(m.pending_at_end > 0 for m in ms),
        "q5": max((m.max_divergent_positions for m in ms), default=None),
        "q6": span([m.max_missing_records for m in ms]),
        "q6_runs": sum(m.max_missing_records > 0 for m in ms),
        "noreg": f"{sum(m.nodes_without_registration for m in ms)} / "
                 f"{sum(m.n_nodes for m in ms)}",
        "during": None if reliable else
        f"{total('sent', 'during')} / {total('committed_everywhere', 'during')}",
        "after": None if reliable else
        f"{total('sent', 'after')} / {total('committed_everywhere', 'after')}",
        "lost": sum(r.lost["request"] for r in done),
        "nothing_lost": None if reliable else sum(sum(r.lost.values()) == 0 for r in done),
        "checks": [sum(r.checks[c] > 0 for r in done) for c in CHECKS],
    }


def row_groups(cs: CrashSeries, crash: list[CrashRun], basis: list[CrashRun],
               group: str, mode) -> Iterator[tuple[str, str, list[CrashRun], bool]]:
    """(set of requests, row label, runs, reliable?) in the order of the tables."""
    def pick(runs, scenario):
        return [r for r in runs if r.group == group
                and (mode is None or r.mode is mode)
                and r.scenario in cs.scenarios
                and (scenario is None or r.scenario == scenario)]
    scenarios = list(cs.scenarios) + ([None] if len(cs.scenarios) > 1 else [])
    for scenario in scenarios:
        label = "all" if scenario is None else scenario
        yield label, "reliable computation", pick(basis, scenario), True
        mine = [r for r in pick(crash, scenario) if r.series == cs.name]
        for variant in VARIANTS:
            yield (label, f"variant {variant} ({VARIANTS[variant]})",
                   [r for r in mine if r.variant == variant], False)


TABLE1_HEADER = [
    "set of requests", "runs", "runs (stop happened / all)", "requests",
    "waves not terminated / all waves", "requests not committed everywhere / all requests",
    "uncommitted records at the end (min–max)", "runs with uncommitted records at the end",
    "5 (max)", "6 (min–max)", "runs with 6 ≠ 0", "nodes with a wave without registration / all nodes",
    "requests sent while stopped / committed everywhere",
    "requests sent after the restart / committed everywhere", "lost requests",
    "runs in which nothing was lost",
]
TABLE2_HEADER = ["set of requests", "runs", "runs (stop happened / all)",
                 *(f"check {c}" for c in CHECKS)]


def tables_for(cs: CrashSeries, crash, basis, group: str) -> list[str]:
    lines = [f"## Series {cs.name}: {cs.title}", "",
             f"Restart: {'when the other nodes have no ready event' if cs.duration is None else f'after {cs.duration} scheduler steps or earlier, when the other nodes have no ready event'}; "
             f"order {cs.order} ({'the node restarts before the next request is sent' if cs.order == 'A' else 'the waiting requests are sent first, the node restarts once none is left'}). "
             f"Sets of requests: {', '.join(cs.scenarios)}.", ""]
    for mode in [None, *MODES]:
        mode_name = "both modes" if mode is None else mode.name
        rows = list(row_groups(cs, crash, basis, group, mode))
        values = [(sc, lab, group_a(runs, rel)) for sc, lab, runs, rel in rows]
        lines += [f"### Table 1 ({cs.name}, {mode_name}). The state of the ledger (group A)", "",
                  "Per run at its end, over the runs where the stop happened. Units: runs, "
                  "requests, waves, records, positions, nodes. 5 — positions at which two "
                  "replicas differ (within the shorter one); 6 — records a replica misses "
                  "compared with the longest one. A request is \"sent while stopped\" or "
                  "\"after the restart\" by the step of the client's SEND; \"lost\" — no node "
                  "received it (its addressee was stopped), so no wave started; requests "
                  "not committed everywhere are counted among the received ones. \"Runs in "
                  "which nothing was lost\": no message and no request was lost, so the stop "
                  "only delayed the run. In "
                  "reliable computation (the existing reports) every value of this table "
                  "except the counts is 0.", ""]
        lines += table(TABLE1_HEADER[:1] + ["row"] + TABLE1_HEADER[2:], [
            [sc, lab, v["runs"], v["requests"], v["waves"], v["not_everywhere"],
             v["pending_end"], v["pending_end_runs"], v["q5"], v["q6"], v["q6_runs"],
             v["noreg"], v["during"], v["after"], v["lost"], v["nothing_lost"]]
            for sc, lab, v in values])
        lines += ["", f"### Table 2 ({cs.name}, {mode_name}). Runs with a violation of each "
                  "check of the observer", "",
                  "Runs (where the stop happened) in which the check failed at least once. "
                  + "; ".join(f"{c} — {CHECK_NAMES[c]}" for c in CHECKS) + ".", ""]
        lines += table(["set of requests", "row", "runs", *(f"check {c}" for c in CHECKS)],
                       [[sc, lab, v["runs"], *v["checks"]] for sc, lab, v in values])
        lines.append("")
    return lines


def technical(cs: CrashSeries, crash: list[CrashRun], group: str) -> list[str]:
    mine = [r for r in crash if r.series == cs.name and r.group == group and r.occurred]
    rows = []
    for scenario in [*cs.scenarios, None]:
        if scenario is None and len(cs.scenarios) == 1:
            continue
        for variant in VARIANTS:
            runs = [r for r in mine if r.variant == variant
                    and (scenario is None or r.scenario == scenario)]
            q1 = [q.steps_to_wave_end for r in runs for q in r.measure.requests
                  if q.steps_to_wave_end is not None]
            q2 = [q.steps_to_commit_all(r.measure.n_nodes) for r in runs
                  for q in r.measure.requests]
            q2 = [x for x in q2 if x is not None]
            gaps = [g for r in runs for g in r.measure.key_gaps]
            shared = [q for r in runs for q in r.measure.requests
                      if q.records_at_t is not None and q.records_at_t > 1]
            down = [r.down_steps for r in runs]
            rows.append([
                "all" if scenario is None else scenario, f"variant {variant}", len(runs),
                sum(len(r.measure.requests) for r in runs),
                len(q1), *median_min_max(q1), len(q2), *median_min_max(q2),
                span([r.measure.max_pending for r in runs]),
                *median_min_max(down),
                sum(r.lost["wave"] for r in runs), sum(r.lost["registration"] for r in runs),
                sum(r.lost["request"] for r in runs),
                len(gaps), sum(g == 0 for g in gaps), *median_min_max(gaps),
                sum(q.position_at_t == 1 for q in shared), len(shared),
            ])
    lines = [f"### Table 3 ({cs.name}, both modes). Technical metrics (group B)", "",
             "Over the runs where the stop happened. 1 — steps from the receipt of a "
             "request to the termination of its wave; 2 — steps from the receipt of a "
             "request to the commit of its record in every replica (both over the "
             "requests for which they exist; \"requests for 1/2\" gives their number); "
             "max_pending — the largest number of registered but uncommitted records in "
             "a node over the run (records); stopped — scheduler steps that passed while "
             "the node was stopped; lost — messages lost because their addressee was "
             "stopped (wave: WAVE and ECHO; registration; client requests); 7 — values "
             "of the scale ℕ × P between the keys of adjacent records of every replica; "
             "8 — marks t shared by more than one record, and the records under them. "
             "Per mode: results/crash_series_runs.csv.", ""]
    lines += table(
        ["set of requests", "row", "runs", "requests", "requests for 1", "1: median",
         "1: min", "1: max", "requests for 2", "2: median", "2: min", "2: max",
         "max_pending (min–max)", "stopped: median", "stopped: min", "stopped: max",
         "lost wave", "lost registration", "lost requests", "7: pairs",
         "7: pairs without a gap (0)", "7: median", "7: min", "7: max",
         "8: shared marks t", "8: records under them"], rows)
    shared = [q for r in mine for q in r.measure.requests
              if q.records_at_t is not None and q.records_at_t > 1]
    lines += ["", f"### Table 4 ({cs.name}, both modes). Quantity 8 by the registering node", "",
              "Records under shared marks t (all variants and sets of requests): how many "
              "of them the registering node (the initiator, id of the key) has at each "
              "position (from 1, in the order of the key).", ""]
    if not shared:
        lines += ["No mark t is shared by more than one record.", ""]
    else:
        positions = sorted({q.position_at_t for q in shared})
        count = Counter((q.initiator, q.position_at_t) for q in shared)
        nodes = sorted({q.initiator for q in shared})
        lines += table(["registering node", "records", *(f"position {p}" for p in positions)],
                       [[f"p{n}", sum(count[(n, p)] for p in positions),
                         *(count[(n, p)] for p in positions)] for n in nodes])
        lines += ["", f"The largest number of records under one mark t: "
                  f"{max(q.records_at_t for q in shared)}.", ""]
    return lines


def summary_block(crash: list[CrashRun], group: Series, commit: str) -> list[str]:
    graphs = {s: group.graph_of(s) for s in SEEDS}
    sizes = [len(g) for g in graphs.values()]
    lines = ["```",
             f"Graphs:       {len(graphs)} random connected undirected graphs, one per seed "
             "(random.Random(5000 + seed)),",
             f"              {min(sizes)}..{max(sizes)} nodes, as in "
             f"{group.report.relative_to(ROOT)}",
             f"Modes:        {', '.join(m.name for m in MODES)}",
             f"Scenarios:    {'; '.join(SCENARIOS)} (SCENARIOS of tests/test_ledger.py)",
             f"Seeds:        {min(SEEDS)}..{max(SEEDS)} ({len(SEEDS)})",
             f"Node v:       random.Random({V_SEED} + seed), among the nodes other than i "
             "with at least two neighbors",
             "Observer:     not strict (violations are recorded), checks 1-6"]
    for cs in CRASH_SERIES:
        runs = [r for r in crash if r.series == cs.name and r.group == group.name]
        happened = [r for r in runs if r.occurred]
        lines += [
            f"{cs.name}:           runs {len(runs)}, stop happened in {len(happened)}, "
            f"events {sum(r.measure.events for r in runs)}",
            f"              lost messages: wave {sum(r.lost['wave'] for r in runs)}, "
            f"registration {sum(r.lost['registration'] for r in runs)}, "
            f"client requests {sum(r.lost['request'] for r in runs)}",
            "              runs with a violation of check 1..6: "
            + ", ".join(str(sum(r.checks[c] > 0 for r in runs)) for c in CHECKS),
        ]
    lines += [f"Commit:       {commit}", f"Python:       {platform.python_version()}", "```"]
    return lines


def markdown_report(group: Series, crash, basis, commit: str) -> str:
    lines = [f"# Runs with a stopped node: {group.title}", "",
             "Command: `python crash_series.py`", "",
             *summary_block(crash, group, commit), "",
             "One node stops once in every run (simulator/faults.py). i — the node that "
             "is the first to receive a client request (the initiator of the wave (0, i)); "
             "v — another node. Variants: 1 — v stops right after i sent the marker; "
             "2 — v stops right after its first receipt of a message of the wave, when not "
             "every neighbor's message has come; 3 — v stops right after it got a message "
             "of the wave from every neighbor, before replying to its parent; 4 — i stops "
             "right after sending the marker; 5 — v stops right after i sent its "
             "registration; 6 — i stops right after sending its registration. While "
             "stopped, a node performs no events; the unread messages of its mailbox are "
             "lost at the stop, and so is every message sent to it; its state is kept. "
             "\"Reliable computation\" rows: the same graphs, sets of requests, modes and "
             "seeds without a stop (results/reliable_metrics_*.md, "
             "results/reliable_series_*.md). Time is counted in scheduler steps.", ""]
    for cs in CRASH_SERIES:
        lines += tables_for(cs, crash, basis, group.name)
    lines += ["## Technical metrics (group B)", ""]
    for cs in CRASH_SERIES:
        lines += technical(cs, crash, group.name)
    return "\n".join(lines).rstrip() + "\n"


# --- CSV -------------------------------------------------------------------
RUN_COLUMNS = [
    "series", "group", "graph_seed", "nodes", "edges", "variant", "order", "stop_duration",
    "mode", "requests_set", "seed", "i", "v", "stopped_node", "stop_happened",
    "stop_before_step", "restart_before_step", "stopped_steps", "events", "requests",
    "lost_requests", "lost_wave_messages", "lost_registration_messages", "lost_at_stop",
    "lost_while_stopped", "waves_started", "waves_unfinished", "unfinished_share",
    "requests_not_committed_everywhere", "pending_at_end", "max_pending",
    "max_divergent_positions", "max_missing_records", "gap_pairs", "gap_zero",
    "gap_median", "gap_min", "gap_max", "gap_distinct_pairs", "nodes_without_registration",
    "nodes_without_registration_share",
    *(f"{k}_{p}" for p in PHASES
      for k in ("sent", "lost", "received", "terminated", "committed_everywhere")),
    *(f"check{c}_violations" for c in CHECKS),
]
REQUEST_COLUMNS = [
    "series", "group", "graph_seed", "nodes", "variant", "mode", "requests_set", "seed",
    "request", "sent_step", "phase", "lost", "initiator", "tau", "key_t", "key_id",
    "steps_to_wave_end", "steps_to_commit_all", "position_at_t", "records_at_t",
]


def node(p: Optional[int]) -> str:
    return "" if p is None else f"p{p}"


def crash_row(r: CrashRun, cs: CrashSeries) -> list:
    m = r.measure
    gap = median_min_max(m.key_gaps)
    return as_csv([
        r.series, r.group, r.seed, m.n_nodes, len(edges_of(r.graph)), r.variant, cs.order,
        cs.duration if cs.duration is not None else "", r.mode.name, r.scenario, r.seed,
        node(r.i), node(r.v), node(r.node), int(r.occurred), fmt(r.stop_step),
        fmt(r.restart_step), fmt(r.down_steps), m.events, len(m.requests), r.lost["request"],
        r.lost["wave"], r.lost["registration"], r.lost_at_stop, r.lost_while_stopped,
        m.waves_started, m.waves_unfinished, fmt(m.unfinished_share),
        m.requests_not_committed_everywhere(), m.pending_at_end, m.max_pending,
        m.max_divergent_positions, m.max_missing_records, len(m.key_gaps),
        sum(g == 0 for g in m.key_gaps), *(fmt(x) for x in gap), m.distinct_gap_pairs,
        m.nodes_without_registration, fmt(m.nodes_without_registration_share),
        *(r.phases[p][k] for p in PHASES
          for k in ("sent", "lost", "received", "terminated", "committed_everywhere")),
        *(r.checks[c] for c in CHECKS),
    ])


def crash_request_rows(r: CrashRun) -> Iterator[list]:
    from simulator.metrics import phase
    for q in r.measure.requests:
        rec = q.record
        yield as_csv([
            r.series, r.group, r.seed, r.measure.n_nodes, r.variant, r.mode.name, r.scenario,
            r.seed, q.request, fmt(q.sent_step),
            phase(q.sent_step, r.stop_step, r.restart_step) if q.sent_step is not None else "",
            int(q.lost), node(q.initiator), "" if q.wave is None else q.wave[0],
            "" if rec is None else rec.t, "" if rec is None else f"p{rec.origin}",
            fmt(q.steps_to_wave_end), fmt(q.steps_to_commit_all(r.measure.n_nodes)),
            fmt(q.position_at_t), fmt(q.records_at_t),
        ])


# --- traces ----------------------------------------------------------------
TRACE_VARIANTS = (2, 4, 5)


def pick_trace(crash: list[CrashRun], variant: int) -> Optional[CrashRun]:
    """The shortest run of З1 in CHANNEL_FIFO with this variant where the stop
    happened and at least one message was lost (ties: the first in the order
    of groups, sets of requests and seeds)."""
    from simulator import ReceiveMode
    candidates = [r for r in crash if r.series == "З1" and r.variant == variant
                  and r.mode is ReceiveMode.CHANNEL_FIFO and r.occurred
                  and sum(r.lost.values()) > 0]
    return min(candidates, key=lambda r: r.measure.events, default=None)


def trace_markdown(r: CrashRun) -> str:
    cs = CRASH_SERIES[0]
    group = next(g for g in GROUPS if g.name == r.group)
    _, run = crash_run(cs, group, r.variant, r.mode, r.scenario, r.seed)
    names = [n.name for n in run.nodes]
    lost_by_step: dict[int, list] = {}
    for x in run.network.lost:
        if not x.at_stop:
            lost_by_step.setdefault(x.step, []).append(x)
    at_stop = [x for x in run.network.lost if x.at_stop]
    stopped = f"p{r.node}"

    def what(message) -> str:
        if message.kind is MsgKind.REQUEST:
            return f"the request {message.data} from {message.sender}"
        if message.kind is MsgKind.REGISTER:
            return f"the registration {message.record} from {message.sender}"
        kind = "marker" if message.kind is MsgKind.WAVE else "echo"
        return f"the {kind} ({message.wave[0]}, p{message.wave[1]}) from {message.sender}"

    def marker_row(text: str) -> str:
        return "| — | " + _md_escape(text) + " | " + " | ".join("" for _ in names) + " | — |"

    def fault_rows(step: int) -> list[str]:
        rows = []
        for f in run.scheduler.fault_log:
            if f.step != step:
                continue
            if f.kind == "crash":
                lost = "; ".join(what(x.message) for x in at_stop) or "nothing"
                rows.append(marker_row(f"**{stopped} stops** (before step {step}); lost from "
                                       f"its mailbox: {lost}"))
            else:
                rows.append(marker_row(f"**{stopped} restarts** (before step {step})"))
        return rows

    lines = [f"## Variant {r.variant}: {stopped} stops "
             f"({'v' if VARIANTS[r.variant] == 'v' else 'i'}), series З1", "",
             f"Graph ({len(r.graph)} nodes, {len(edges_of(r.graph))} edges): "
             f"{edge_list(r.graph)}. Group of graphs: {group.title}, graph seed {r.seed}. "
             f"Set of requests: {r.scenario}; mode {r.mode.name}; seed {r.seed}. "
             f"i = p{r.i}, v = p{r.v}. Events: {len(run.journal)} (client events: "
             f"{sum(e.is_client for e in run.journal)}). The node stopped before step "
             f"{r.stop_step} and restarted before step {r.restart_step} "
             f"({r.down_steps} steps). Lost messages: wave {r.lost['wave']}, registration "
             f"{r.lost['registration']}, client requests {r.lost['request']}. Observer "
             f"(not strict): {len(run.observer.violations)} violations.", "",
             "Rows \"—\" mark the stop and the restart (they are not events). A sending "
             "event whose message to the stopped node was lost is marked; client events "
             "are shown only when their request was lost.", "",
             "| Подія | Опис | " + " | ".join(names) + " | Зафіксовано |",
             "|---|---|" + "---|" * len(names) + "---|"]
    clocks = {name: 0 for name in names}
    for event in run.journal:
        lines += fault_rows(event.step)
        lost_here = lost_by_step.get(event.step, [])
        if event.is_client:
            if lost_here:
                lines.append(marker_row(f"{event.description} — lost ({stopped} is stopped)"))
            continue
        clocks[event.process] = event.clock
        description = event.description
        if lost_here:
            description += f" — lost for {stopped} (stopped)"
        committed = "; ".join(str(x) for x in event.committed) or "—"
        lines.append(f"| *e*<sub>{event.k}</sub><sup>{event.process[1:]}</sup> | "
                     + _md_escape(description) + " | "
                     + " | ".join(str(clocks[n]) for n in names) + f" | {committed} |")
    lines += fault_rows(len(run.journal))
    lines += ["", "Replicas at the end:", ""]
    lines += [f"- {n.name}: " + (", ".join(str(x) for x in n.replica) or "empty")
              + (f"; registered but uncommitted: {', '.join(str(x) for x in sorted(n.pending))}"
                 if n.pending else "") for n in run.nodes]
    lines += ["", "Violations recorded by the observer:", ""]
    lines += [f"- {v}" for v in run.observer.violations] or ["- none"]
    return "\n".join(lines) + "\n"


# --- main --------------------------------------------------------------------
def main() -> None:
    basis, problems = reliable_runs()
    if problems:
        print("Reliable computation does not give the rows of its reports; nothing written:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    crash = list(crash_runs())
    commit = git_commit()
    for group in GROUPS:
        path = RESULTS / f"crash_series_{group.name}.md"
        path.write_text(markdown_report(group, crash, basis, commit), encoding="utf-8")
    by_name = {cs.name: cs for cs in CRASH_SERIES}
    write_csv(RESULTS / "crash_series_runs.csv", RUN_COLUMNS,
              (crash_row(r, by_name[r.series]) for r in crash))
    write_csv(RESULTS / "crash_series_requests.csv", REQUEST_COLUMNS,
              (row for r in crash for row in crash_request_rows(r)))
    for variant in TRACE_VARIANTS:
        chosen = pick_trace(crash, variant)
        path = RESULTS / f"crash_trace_variant{variant}.md"
        text = trace_markdown(chosen) if chosen else (
            f"## Variant {variant}\n\nNo run of З1 in CHANNEL_FIFO had a stop with a lost "
            "message.\n")
        path.write_text(text, encoding="utf-8")

    print("Reliable computation gives exactly the rows of results/reliable_metrics_*.csv.\n")
    for cs in CRASH_SERIES:
        runs = [r for r in crash if r.series == cs.name]
        print(f"{cs.name} ({cs.title}): runs {len(runs)}, stop happened in "
              f"{sum(r.occurred for r in runs)}, events {sum(r.measure.events for r in runs)}, "
              f"lost: wave {sum(r.lost['wave'] for r in runs)}, registration "
              f"{sum(r.lost['registration'] for r in runs)}, requests "
              f"{sum(r.lost['request'] for r in runs)}")
    print(f"Commit: {commit}; Python {platform.python_version()}")


if __name__ == "__main__":
    main()
