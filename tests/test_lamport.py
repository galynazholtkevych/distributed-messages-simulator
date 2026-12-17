"""Event model and Lamport clocks: the journal is a correct Lamport diagram."""
from __future__ import annotations

import pytest

from simulator import ClientRequest, EventKind, ReceiveMode, after_commit_by, simulate, simultaneous
from simulator.topologies import acit_fig3, random_connected


def _expected_clocks(journal):
    """Recomputes every clock value from the rules of the method."""
    last: dict[str, int] = {}
    expected = {}
    for e in journal:
        previous = last.get(e.process)
        if e.kind is EventKind.RECEIVE:
            sent = expected[e.trigger]
            value = sent + 1 if previous is None else max(previous, sent) + 1
        else:
            value = 0 if previous is None else previous + 1
        expected[e.ref] = value
        last[e.process] = value
    return expected


@pytest.mark.parametrize("mode", list(ReceiveMode))
@pytest.mark.parametrize("seed", range(20))
def test_clock_values_follow_the_rules(mode, seed):
    import random
    topology = random_connected(6, random.Random(seed))
    run = simulate(topology, simultaneous(None, None, None), mode=mode, seed=seed)
    expected = _expected_clocks(run.journal)
    for e in run.journal:
        assert e.clock == expected[e.ref], e


@pytest.mark.parametrize("seed", range(10))
def test_event_numbers_and_triggers(seed):
    run = simulate(acit_fig3(), simultaneous(0, 2), seed=seed)
    journal = run.journal
    by_process: dict[str, list[int]] = {}
    for e in journal:
        by_process.setdefault(e.process, []).append(e.k)
    for ks in by_process.values():
        assert ks == list(range(len(ks)))  # k = 0, 1, 2, ... in every process
    for e in journal:
        if e.kind is EventKind.RECEIVE:
            send = journal.get(e.trigger)
            assert send.kind is EventKind.SEND
            assert e.process in send.receivers
            assert send.step < e.step


@pytest.mark.parametrize("seed", range(10))
def test_one_send_event_per_multicast(seed):
    run = simulate(acit_fig3(), simultaneous(0), seed=seed)
    journal = run.journal
    first = next(e for e in journal if e.process == "p0" and e.kind is EventKind.SEND)
    assert first.receivers == ("p1", "p2", "p3")
    receives = [e for e in journal if e.trigger == first.ref]
    assert sorted(e.process for e in receives) == ["p1", "p2", "p3"]


def test_clients_send_once_with_clock_zero():
    run = simulate(acit_fig3(), simultaneous(0, 2), seed=0)
    clients = [e for e in run.journal if e.is_client]
    assert [(e.process, e.k, e.kind, e.clock) for e in clients] == [
        ("c0", 0, EventKind.SEND, 0), ("c1", 0, EventKind.SEND, 0),
    ]
    first_of_p0 = run.journal.events_of("p0")[0]
    assert first_of_p0.description == "p0 receives a request to write d0"
    assert first_of_p0.clock == 1


def test_request_after_commit_is_sent_after_that_commit():
    run = simulate(
        acit_fig3(),
        [ClientRequest(node=0), ClientRequest(node=3, after=after_commit_by(0))],
        seed=0,
    )
    commit = next(e for e in run.journal if e.process == "p0" and e.committed)
    second = next(e for e in run.journal if e.process == "c1")
    assert second.step == commit.step + 1
