"""Tests of a stopped node (simulator/faults.py, crash_series.py)."""
import copy
import subprocess
import sys
from pathlib import Path

import pytest

import crash_series
import reliable_metrics
import run_example
from crash_series import CRASH_SERIES, GROUPS, V_SEED, crash_run
from simulator import ClientRequest, ReceiveMode, simulate, simultaneous
from simulator.events import EventKind, MsgKind
from simulator.faults import VARIANTS, CrashPlan
from simulator.metrics import measure, request_phases
from simulator.report import event_table_csv, journal_csv, metrics_csv, pending_by_node_csv
from simulator.scheduler import Scheduler
from simulator.topologies import from_edges
from tests.test_ledger import SCENARIOS

ROOT = Path(__file__).resolve().parent.parent
PATH3 = from_edges(3, [(0, 1), (1, 2)])   # p0 - p1 - p2: v can only be p1


def crashed(graph, requests, variant, duration=None, order="A", seed=0, mode=ReceiveMode.CHANNEL_FIFO):
    plan = CrashPlan(variant, duration=duration, order=order, v_seed=V_SEED + seed)
    run = simulate(graph, requests, mode=mode, seed=seed, strict=False, crash=plan)
    return run, plan


# --- runs worked out by hand ---------------------------------------------
# One request to p0 on p0 - p1 - p2 (no choices, the same for every seed):
#   0 c0 SEND the request; 1 p0 RECEIVE it; 2 p0 SEND the marker to p1; ...
def test_variant_1_by_hand():
    # p1 stops before step 3: the marker in its mailbox is lost. p0 and p2
    # have nothing to do, so p1 restarts at once (before step 3) with an
    # empty mailbox, and the run ends.
    run, plan = crashed(PATH3, simultaneous(0), 1)
    assert (plan.i, plan.v, plan.node) == (0, 1, 1)
    assert (plan.stop_step, plan.restart_step, plan.down_steps) == (3, 3, 0)
    assert len(run.journal) == 3
    [lost] = run.network.lost
    assert lost.at_stop and lost.message.kind is MsgKind.WAVE and lost.step == 3
    m = measure(run.journal, 3)
    assert (m.waves_started, m.waves_unfinished) == (1, 1)
    assert m.requests_not_committed_everywhere() == 1
    assert m.pending_at_end == 0
    assert (m.max_divergent_positions, m.max_missing_records) == (0, 0)
    assert m.nodes_without_registration == 1          # p0 took part in its wave
    phases = request_phases(m, plan.stop_step, plan.restart_step)
    assert phases["before"] == {"sent": 1, "lost": 0, "received": 1, "terminated": 0,
                                "committed_everywhere": 0}
    assert [v.split(":")[0] for v in run.observer.violations] == ["check 5"]


def test_variant_4_by_hand():
    # p0 (i) stops before step 3, right after sending the marker:
    #   3 p1 RECEIVE marker; 4 p1 SEND marker to p2; 5 p2 RECEIVE;
    #   6 p2 SEND echo to p1; 7 p1 RECEIVE echo; 8 p1 SEND echo to p0 — lost.
    # Nobody else can act, p0 restarts before step 9 and has nothing to do.
    run, plan = crashed(PATH3, simultaneous(0), 4)
    assert (plan.node, plan.stop_step, plan.restart_step, plan.down_steps) == (0, 3, 9, 6)
    assert [e.process for e in run.journal][3:] == ["p1", "p1", "p2", "p2", "p1", "p1"]
    [lost] = run.network.lost
    assert not lost.at_stop and lost.step == 8 and lost.message.kind is MsgKind.ECHO
    m = measure(run.journal, 3)
    assert (m.waves_started, m.waves_unfinished) == (1, 1)
    assert m.nodes_without_registration == 3


def test_short_stop_by_hand():
    # As above, but p0 restarts after 5 steps (before step 8): the echo of
    # step 8 reaches it and the wave terminates; nothing is lost.
    run, plan = crashed(PATH3, simultaneous(0), 4, duration=5)
    assert (plan.stop_step, plan.restart_step) == (3, 8)
    assert run.network.lost == []
    m = measure(run.journal, 3)
    assert m.waves_unfinished == 0 and m.requests_not_committed_everywhere() == 0
    assert run.observer.violations == []


STAGGERED_TWO = [ClientRequest(node=0, at_step=0), ClientRequest(node=1, at_step=50)]


def test_order_a_restart_comes_before_the_request():
    # Variant 1: p1 stops before step 3, the marker of (0, p0) is lost. The
    # others are idle and a request to p1 waits: order A restarts p1 first,
    # then the request comes (step 3) and p1 runs its own wave (0, p1).
    run, plan = crashed(PATH3, STAGGERED_TWO, 1, order="A")
    assert (plan.stop_step, plan.restart_step) == (3, 3)
    assert run.journal[3].process == "c1"
    assert [x.message.kind for x in run.network.lost] == [MsgKind.WAVE]
    m = measure(run.journal, 3)
    phases = request_phases(m, plan.stop_step, plan.restart_step)
    assert phases["before"] == {"sent": 1, "lost": 0, "received": 1, "terminated": 0,
                                "committed_everywhere": 0}
    assert phases["after"] == {"sent": 1, "lost": 0, "received": 1, "terminated": 1,
                               "committed_everywhere": 0}
    # p0 took part in (0, p0), whose registration never comes: it cannot
    # commit the record of (0, p1); p1 and p2 never took part in (0, p0)
    assert m.pending_at_end_by_node == {0: 1, 1: 0, 2: 0}
    assert [len(r) for r in m.replicas.values()] == [0, 1, 1]
    assert (m.waves_started, m.waves_unfinished) == (2, 1)
    assert m.requests_not_committed_everywhere() == 2
    assert (m.max_missing_records, m.max_divergent_positions) == (1, 0)
    assert m.nodes_without_registration == 1


def test_order_b_the_request_comes_while_stopped():
    # Order B: the waiting request is sent first (step 3) and is lost; p1
    # restarts before step 4 once no request is left; the run ends.
    run, plan = crashed(PATH3, STAGGERED_TWO, 1, order="B")
    assert run.journal[3].process == "c1" and len(run.journal) == 4
    assert (plan.stop_step, plan.restart_step) == (3, 4)
    assert [(x.message.kind, x.at_stop) for x in run.network.lost] == [
        (MsgKind.WAVE, True), (MsgKind.REQUEST, False)]
    m = measure(run.journal, 3)
    phases = request_phases(m, plan.stop_step, plan.restart_step)
    assert phases["during"] == {"sent": 1, "lost": 1, "received": 0, "terminated": 0,
                                "committed_everywhere": 0}
    assert m.waves_started == 1   # no wave for the lost request
    assert [(f.kind, f.step) for f in run.scheduler.fault_log] == [("crash", 3), ("recover", 4)]


# --- the model on many runs ----------------------------------------------
def sample():
    """Runs of the three series: every variant, both groups and modes, all
    sets of requests, seeds 0..3."""
    for cs in CRASH_SERIES:
        for group in GROUPS:
            for variant in VARIANTS:
                for mode in ReceiveMode:
                    for scenario in cs.scenarios:
                        for seed in range(4):
                            yield cs, group, variant, mode, scenario, seed


SAMPLE = list(sample())


@pytest.fixture(scope="module")
def sample_runs():
    return [(key, *crash_run(*key)) for key in SAMPLE]


def test_the_stopped_node_has_no_events(sample_runs):
    for key, r, run in sample_runs:
        assert r.occurred, key
        name = f"p{r.node}"
        assert not [e for e in run.journal
                    if e.process == name and r.stop_step <= e.step < r.restart_step], key


def test_messages_are_lost_only_for_the_stopped_node(sample_runs):
    for key, r, run in sample_runs:
        sent = sum(len(e.receivers) for e in run.journal if e.kind is EventKind.SEND)
        received = sum(1 for e in run.journal if e.kind is EventKind.RECEIVE)
        lost = run.network.lost
        # nothing is duplicated or sent again, nothing else disappears
        assert sent == received + len(lost), key
        for x in lost:
            assert x.message.receiver == r.node, key
            if x.at_stop:
                assert x.step == r.stop_step, key
            else:
                assert r.stop_step <= x.step < r.restart_step, key
        assert run.network.in_flight() == 0


def test_stop_and_restart_are_not_events(sample_runs):
    for key, r, run in sample_runs:
        assert [e.step for e in run.journal] == list(range(len(run.journal))), key
        for node in run.nodes:
            ks = [e.k for e in run.journal if e.process == node.name]
            assert ks == list(range(len(ks))), key
        assert [(f.kind, f.pid) for f in run.scheduler.fault_log] == [
            ("crash", r.node), ("recover", r.node)], key


class SnapshotPlan(CrashPlan):
    """Records the state of the stopped node at the stop and at the restart."""

    def _state(self, scheduler):
        node = scheduler.nodes[self.node]
        return copy.deepcopy((node.clock, node.k, node.replica, node.pending,
                              node.participated, node.registered, node.deferred,
                              node.next_tau, node.next_decide,
                              {w: vars(s) for w, s in node.waves.items()},
                              [vars(a) for a in node.actions]))

    def after_event(self, event, scheduler):
        happened = self.occurred
        super().after_event(event, scheduler)
        if self.occurred and not happened:
            self.at_stop = self._state(scheduler)
            self._scheduler = scheduler

    def restarted(self, step):
        super().restarted(step)
        self.at_restart = self._state(self._scheduler)


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_state_of_the_stopped_node_is_kept(variant):
    group = GROUPS[0]
    for scenario in SCENARIOS:
        for seed in range(5):
            plan = SnapshotPlan(variant, v_seed=V_SEED + seed)
            simulate(group.graph_of(seed), SCENARIOS[scenario](seed), seed=seed,
                     strict=False, crash=plan)
            assert plan.at_stop == plan.at_restart


def _condition_holds(variant, event, i, v, degree_v, received_before):
    wave = (0, i)
    if event.wave != wave:
        return False
    pid = int(event.process[1:])
    if variant in (1, 4):
        return pid == i and event.kind is EventKind.SEND and event.msg_kind is MsgKind.WAVE
    if variant in (5, 6):
        return (pid == i and event.kind is EventKind.SEND
                and event.msg_kind is MsgKind.REGISTER and event.record.origin == i)
    if pid != v or event.kind is not EventKind.RECEIVE \
            or event.msg_kind not in (MsgKind.WAVE, MsgKind.ECHO):
        return False
    count = received_before + 1
    return count == 1 < degree_v if variant == 2 else count == degree_v


def test_every_variant_stops_at_its_moment(sample_runs):
    for key, r, run in sample_runs:
        cs, group, variant, mode, scenario, seed = key
        graph = group.graph_of(seed)
        first = next(e for e in run.journal
                     if e.kind is EventKind.RECEIVE and e.msg_kind is MsgKind.REQUEST)
        i = int(first.process[1:])
        assert r.i == i
        assert r.v != i and len(graph[r.v]) >= 2
        assert r.node == (r.v if VARIANTS[variant] == "v" else i)
        received = 0
        moment = None
        for e in run.journal:
            if _condition_holds(variant, e, i, r.v, len(graph[r.v]), received):
                moment = e.step
                break
            if (e.process == f"p{r.v}" and e.kind is EventKind.RECEIVE and e.wave == (0, i)
                    and e.msg_kind in (MsgKind.WAVE, MsgKind.ECHO)):
                received += 1
        assert r.stop_step == moment + 1, key   # right after that event


def test_before_the_stop_the_run_is_the_run_of_reliable_computation(sample_runs):
    v_of = {}
    for key, r, run in sample_runs:
        cs, group, variant, mode, scenario, seed = key
        reliable = simulate(group.graph_of(seed), SCENARIOS[scenario](seed), mode=mode,
                            seed=seed)
        assert list(run.journal)[:r.stop_step] == list(reliable.journal)[:r.stop_step], key
        # v is the same for a graph, set of requests and mode in every variant
        assert v_of.setdefault((group.name, scenario, mode, seed), r.v) == r.v


def test_without_a_stop_the_run_is_the_run_of_reliable_computation():
    # two nodes: no node other than i has two neighbors, so v does not exist
    # and the variants of v never stop anything
    graph = from_edges(2, [(0, 1)])
    for variant in (1, 2, 3, 5):
        run, plan = crashed(graph, simultaneous(0, 1), variant, seed=3)
        assert not plan.occurred and plan.v is None
        assert list(run.journal) == list(simulate(graph, simultaneous(0, 1), seed=3).journal)
        assert run.scheduler.fault_log == [] and run.network.lost == []


# --- reliable computation is unchanged --------------------------------------
def test_scenario_results_are_unchanged():
    results = ROOT / "results"
    for scenario in run_example.SCENARIOS:
        run = run_example.run_scenario(scenario)
        expected = {
            f"{scenario.name}.md": run_example.report(scenario, run),
            f"{scenario.name}_events.csv": event_table_csv(run),
            f"{scenario.name}_journal.csv": journal_csv(run.journal),
            f"{scenario.name}_metrics.csv": metrics_csv(run),
            f"{scenario.name}_pending_by_node.csv": pending_by_node_csv(run),
        }
        for name, text in expected.items():
            assert (results / name).read_text(encoding="utf-8") == text, name


def _without_commit(text: str) -> list[str]:
    return [line for line in text.replace("\r\n", "\n").splitlines()
            if not line.startswith("Commit:")]


@pytest.mark.parametrize("args, report", [
    ([], "reliable_series_fig3.md"),
    (["--random-graphs"], "reliable_series_random.md"),
    (["--random-graphs", "--min-nodes", "10", "--max-nodes", "20"],
     "reliable_series_random_10_20.md"),
])
def test_series_reports_are_unchanged(tmp_path, args, report):
    out = tmp_path / report
    subprocess.run([sys.executable, "reliable_series.py", *args, "--report", str(out)],
                   cwd=ROOT, check=True, capture_output=True)
    expected = (ROOT / "results" / report).read_text(encoding="utf-8")
    got = out.read_text(encoding="utf-8").replace(str(out), f"results/{report}")
    assert _without_commit(got) == _without_commit(expected)


def test_reliable_metrics_reports_are_unchanged():
    everything = []
    for series in reliable_metrics.SERIES:
        results, problems = reliable_metrics.run_series(series)
        assert problems == []
        everything += results
        text = reliable_metrics.markdown_report(series, results, "x")
        expected = (ROOT / "results" / f"reliable_metrics_{series.name}.md").read_text(
            encoding="utf-8")
        assert _without_commit(text) == _without_commit(expected), series.name
    runs = crash_series.read_csv(ROOT / "results" / "reliable_metrics_runs.csv")
    assert [crash_series.as_csv(reliable_metrics.run_row(r)) for r in everything] == runs
    requests = crash_series.read_csv(ROOT / "results" / "reliable_metrics_requests.csv")
    assert [crash_series.as_csv(x) for r in everything
            for x in reliable_metrics.request_rows(r)] == requests


def test_scheduler_without_a_plan_has_no_faults():
    run = simulate(from_edges(3, [(0, 1), (1, 2)]), simultaneous(0, 2), seed=1)
    assert isinstance(run.scheduler, Scheduler)
    assert run.scheduler.fault_log == [] and run.network.lost == []
    assert run.network.down == set()
