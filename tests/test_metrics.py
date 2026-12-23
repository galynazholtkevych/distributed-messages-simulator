"""Tests of the measured quantities (simulator/metrics.py, reliable_metrics.py)."""
import copy

import pytest

from reliable_metrics import SERIES, RunResult, combinations, compare_with_report, one_run
from simulator import ReceiveMode, simulate
from simulator.events import Event, EventKind, MsgKind, Record
from simulator.metrics import (
    key_gap,
    key_gaps,
    max_divergent_positions,
    max_missing_records,
    measure,
    positions_at_t,
)
from simulator.scenario import simultaneous
from simulator.topologies import acit_fig3, from_edges, ring

TWO_NODES = from_edges(2, [(0, 1)])


# --- a run worked out by hand ------------------------------------------
# One request to p0 on the graph p0-p1. The run has no choices, so it is
# the same for every seed:
#   step 0  c0 SEND the request
#   step 1  p0 RECEIVE the request            (the wave (0, p0) starts)
#   step 2  p0 SEND WAVE to p1
#   step 3  p1 RECEIVE WAVE
#   step 4  p1 SEND ECHO to p0
#   step 5  p0 RECEIVE ECHO
#   step 6  p0 DO: t = 6                       (the wave terminates)
#   step 7  p0 SEND the registration, commits (6, 0, p0, d0)
#   step 8  p1 RECEIVE the registration, commits it
def test_two_nodes_by_hand():
    run = simulate(TWO_NODES, simultaneous(0))
    m = measure(run.journal, 2)
    (q,) = m.requests
    assert (q.received_step, q.decide_step) == (1, 6)
    assert q.steps_to_wave_end == 6 - 1                       # quantity 1
    assert q.steps_to_commit_all(2) == 8 - 1                  # quantity 2
    assert (m.waves_started, m.waves_unfinished) == (1, 0)    # quantity 3
    assert m.max_pending == 0          # 4: registered and committed in one event
    assert m.max_divergent_positions == 0                     # quantity 5
    assert m.max_missing_records == 0                         # quantity 6
    assert m.key_gaps == []            # 7: one record, no pairs
    assert (q.position_at_t, q.records_at_t) == (1, 1)        # quantity 8
    assert m.nodes_without_registration == 0
    assert m.events == 9


def test_cut_before_the_termination():
    # steps 0..5 only: the echo is back, but the DO of step 6 never happens
    run = simulate(TWO_NODES, simultaneous(0), strict=False, max_steps=6)
    m = measure(run.journal, 2)
    (q,) = m.requests
    assert q.steps_to_wave_end is None and q.steps_to_commit_all(2) is None
    assert (m.waves_started, m.waves_unfinished) == (1, 1)
    assert m.unfinished_share == 1
    assert (q.position_at_t, q.records_at_t) == (None, None)
    # both nodes took part in the wave and neither has its registration
    assert m.nodes_without_registration == 2
    assert m.nodes_without_registration_share == 1


def test_cut_before_the_commit_in_p1():
    # steps 0..7: p0 committed the record, p1 has not got the registration
    run = simulate(TWO_NODES, simultaneous(0), strict=False, max_steps=8)
    m = measure(run.journal, 2)
    (q,) = m.requests
    assert q.steps_to_wave_end == 5
    assert q.steps_to_commit_all(2) is None
    assert m.waves_unfinished == 0
    assert m.max_missing_records == 1     # p1 misses the record of p0
    assert m.max_divergent_positions == 0  # nothing to compare within p1's empty replica
    assert m.nodes_without_registration == 1


# --- quantity 4 on a journal written by hand ---------------------------
A = Record(3, 0, 1, "d0")
B = Record(3, 0, 2, "d1")
C = Record(5, 1, 1, "d2")


def _register(step, process, record, committed=()):
    return Event(step=step, process=process, k=step, kind=EventKind.RECEIVE, clock=step,
                 description="", msg_kind=MsgKind.REGISTER, wave=record.wave,
                 record=record, committed=tuple(committed))


def test_quantity_4_by_hand():
    journal = [
        _register(0, "p0", A),               # p0: 1 uncommitted
        _register(1, "p0", B),               # p0: 2
        _register(2, "p0", A),               # repeated: still 2
        _register(3, "p1", A, [A]),          # p1: registered and committed
        _register(4, "p0", C, [A, B, C]),    # p0: 3 at once committed -> 0
    ]
    m = measure(journal, 3)
    assert m.max_pending_by_node == {0: 2, 1: 0, 2: 0}
    assert m.max_pending == 2
    assert m.replicas == {0: [A, B, C], 1: [A], 2: []}
    assert m.max_missing_records == 3          # p2 misses all three
    assert m.max_divergent_positions == 0      # [A] and [] are prefixes of [A, B, C]


# --- quantities 5-8 on data written by hand ----------------------------
def test_quantity_5_by_hand():
    D = Record(6, 0, 0, "d3")
    # [A, B, C] vs [A, C, B, D]: positions 1 and 2 differ (D is beyond the shorter)
    assert max_divergent_positions([[A, B, C], [A, C, B, D]]) == 2
    assert max_divergent_positions([[A, B, C], [A, B], [B, A, C]]) == 2
    assert max_divergent_positions([[A], [A]]) == 0


def test_quantity_6_by_hand():
    assert max_missing_records([[A, B, C], [A], [A, B]]) == 2
    assert max_missing_records([[A], [A]]) == 0


def test_quantity_7_by_hand():
    n = 4
    # between (3, p1) and (3, p2) there is no value of N x P
    assert key_gap((3, 1), (3, 2), n) == 0
    # between (3, p2) and (5, p0): (3, p3), (4, p0..p3) -> 5 values
    assert key_gap((3, 2), (5, 0), n) == 2 * 4 + (0 - 2) - 1 == 5
    # between (5, p1) and (5, p3): only (5, p2)
    assert key_gap((5, 1), (5, 3), n) == 1
    assert key_gaps([A, B, C], n) == [0, (5 - 3) * 4 + (1 - 2) - 1]


def test_quantity_8_by_hand():
    first = Record(7, 0, 1, "d0")     # t = 7, registered by p1
    second = Record(7, 0, 3, "d1")    # t = 7, registered by p3
    alone = Record(9, 1, 1, "d2")
    assert positions_at_t([second, alone, first]) == {
        first: (1, 2), second: (2, 2), alone: (1, 1),
    }


# --- the measurement does not change the run ---------------------------
@pytest.mark.parametrize("graph, requests, mode, seed", [
    (acit_fig3(), simultaneous(0, 1, 1, None), ReceiveMode.CHANNEL_FIFO, 6),
    (acit_fig3(), simultaneous(0, 2), ReceiveMode.RANDOM, 3),
    (ring(6), simultaneous(0, 3, 3), ReceiveMode.RANDOM, 11),
])
def test_measurement_does_not_change_the_run(graph, requests, mode, seed):
    measured = simulate(graph, requests, mode=mode, seed=seed)
    before = copy.deepcopy(list(measured.journal))
    measure(measured.journal, len(graph))
    assert list(measured.journal) == before
    plain = simulate(graph, requests, mode=mode, seed=seed)
    assert list(plain.journal) == list(measured.journal)


# --- the three series: the runs of the reports, the nodes' own state ---
@pytest.mark.parametrize("series", SERIES, ids=[s.name for s in SERIES])
def test_series_agree_with_their_reports_and_with_the_nodes(series):
    results = []
    for mode, scenario, seed in combinations():
        graph, run = one_run(series, mode, scenario, seed)
        assert run.scheduler.finished_reason == "idle"
        m = measure(run.journal, len(graph))
        # what the journal gives equals the nodes' own state
        assert m.replicas == {node.pid: node.replica for node in run.nodes}
        assert m.participated == {node.pid: node.participated for node in run.nodes}
        assert m.registered == {node.pid: node.registered for node in run.nodes}
        assert {f"p{p}": v for p, v in m.max_pending_by_node.items()} == \
            dict(run.observer.max_pending_by_node)
        # and the steps agree with the observer's metrics
        for q in m.requests:
            o = run.observer.metrics[q.request]
            assert q.steps_to_wave_end == o.decide_step - o.received_step
            assert q.steps_to_commit_all(len(graph)) == o.all_committed_step - o.received_step
        results.append(RunResult(series.name, mode, scenario, seed, graph, m))
    assert compare_with_report(series, results, []) == []
