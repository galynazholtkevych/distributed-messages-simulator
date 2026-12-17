"""The method: observer checks 1–6 on many topologies, modes, scenarios, seeds."""
from __future__ import annotations

import copy
import csv
import io
import random

import pytest

from simulator import (
    CheckFailed,
    ClientRequest,
    EventKind,
    LedgerNode,
    MsgKind,
    ReceiveMode,
    after_commit_by,
    simulate,
    simultaneous,
)
from simulator.report import event_table_csv, event_table_markdown
from simulator.topologies import (
    acit_fig3,
    complete,
    from_edges,
    random_connected,
    random_tree,
    ring,
    star,
)

SEEDS = range(25)

TOPOLOGIES = {
    "ring": lambda seed: ring(6),
    "star": lambda seed: star(6),
    "tree": lambda seed: random_tree(7, random.Random(1000 + seed)),
    "complete": lambda seed: complete(5),
    "random": lambda seed: random_connected(7, random.Random(2000 + seed)),
}


def _staggered(seed: int) -> list[ClientRequest]:
    """Requests to random nodes at random steps (some overlap, some not)."""
    rng = random.Random(seed)
    return [ClientRequest(node=None, at_step=rng.randrange(60)) for _ in range(4)]


SCENARIOS = {
    "one": lambda seed: simultaneous(0),
    "two at once": lambda seed: simultaneous(0, 1),
    "four at once, one node twice": lambda seed: simultaneous(0, 1, 1, None),
    "staggered": _staggered,
}


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("scenario", SCENARIOS)
@pytest.mark.parametrize("mode", list(ReceiveMode))
@pytest.mark.parametrize("topology", TOPOLOGIES)
def test_checks_hold(topology, mode, scenario, seed):
    graph = TOPOLOGIES[topology](seed)
    requests = SCENARIOS[scenario](seed)
    run = simulate(graph, requests, mode=mode, seed=seed)  # checks 1-4 and 6 after every event
    assert run.scheduler.finished_reason == "idle"
    assert run.observer.violations == []  # check 5 (strict mode would have raised)
    assert run.network.in_flight() == 0
    # all replicas equal, ordered by key, one record per request
    replica = run.nodes[0].replica
    assert all(node.replica == replica for node in run.nodes)
    assert [r.key for r in replica] == sorted(r.key for r in replica)
    assert len(replica) == len(requests)


@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize("mode", list(ReceiveMode))
def test_message_counts(seed, mode):
    graph = random_connected(8, random.Random(seed))
    edges = sum(len(ns) for ns in graph.values()) // 2
    run = simulate(graph, simultaneous(0, 3, 5), mode=mode, seed=seed)
    for m in run.observer.metrics.values():
        assert m.wave_messages == 2 * edges            # echo: one per edge direction
        assert m.registration_messages == 2 * edges - (len(graph) - 1)  # flooding
        assert 0 < m.steps_to_decide < m.steps_to_commit_all


@pytest.mark.parametrize("seed", range(10))
def test_tau_counts_requests_of_each_node(seed):
    run = simulate(acit_fig3(), simultaneous(2, 2, 2, 0), seed=seed)
    waves = sorted(r.wave for r in run.nodes[0].replica)
    assert waves == [(0, 0), (0, 2), (1, 2), (2, 2)]


@pytest.mark.parametrize("seed", range(10))
def test_echo_tree_of_every_wave(seed):
    graph = random_connected(7, random.Random(seed))
    run = simulate(graph, simultaneous(0, 4), mode=ReceiveMode.RANDOM, seed=seed)
    for wave in {(0, 0), (0, 4)}:
        initiator = wave[1]
        for node in run.nodes:
            state = node.waves[wave]
            assert state.finished
            # following the parents leads to the initiator without cycles
            seen, current = set(), node.pid
            while current != initiator:
                assert current not in seen
                seen.add(current)
                current = run.nodes[current].waves[wave].parent
                assert current is not None


def test_same_seed_same_journal():
    def journal(seed):
        run = simulate(acit_fig3(), simultaneous(0, 2), mode=ReceiveMode.RANDOM, seed=seed)
        return [(e.process, e.k, e.kind, e.clock, e.description) for e in run.journal]

    assert journal(7) == journal(7)


# --- the checks catch a broken method -----------------------------------
class EagerNode(LedgerNode):
    """Commits without waiting for the registrations of all its waves."""

    def can_commit(self) -> bool:
        return True


def test_observer_catches_a_broken_commit_rule():
    caught = 0
    for seed in range(40):
        try:
            simulate(complete(5), simultaneous(0, 1, 2, 3), seed=seed, node_cls=EagerNode)
        except CheckFailed:
            caught += 1
    assert caught > 0


def test_observer_collects_violations_when_not_strict():
    for seed in range(40):
        run = simulate(
            complete(5), simultaneous(0, 1, 2, 3), seed=seed,
            node_cls=EagerNode, strict=False,
        )
        if run.observer.violations:
            assert any(v.startswith("check 4") or v.startswith("check 5")
                       for v in run.observer.violations)
            return
    pytest.fail("no violation found")


# --- the tables ----------------------------------------------------------
def test_event_table_format():
    run = simulate(acit_fig3(), simultaneous(0), seed=0)
    markdown = event_table_markdown(run).splitlines()
    assert markdown[0] == "| Подія | Опис | p0 | p1 | p2 | p3 | Зафіксовано |"
    assert markdown[2] == (
        "| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 "
        "| 1 | 0 | 0 | 0 | — |"
    )
    csv_lines = event_table_csv(run).splitlines()
    assert csv_lines[0] == "process,k,description,p0,p1,p2,p3,committed"
    assert csv_lines[1] == "p0,0,p0 receives a request to write d0,1,0,0,0,"
    node_events = [e for e in run.journal if not e.is_client]
    assert len(csv_lines) == 1 + len(node_events)
    rows = list(csv.DictReader(io.StringIO(event_table_csv(run))))
    committed = [row["committed"] for row in rows if row["committed"]]
    assert len(committed) == 4  # p0 and the three other nodes
    assert set(committed) == {str(run.nodes[0].replica[0])}


def test_decide_is_a_do_event_and_registration_follows():
    run = simulate(acit_fig3(), simultaneous(0), seed=0)
    p0 = run.journal.events_of("p0")
    decide = next(i for i, e in enumerate(p0) if e.kind is EventKind.DO)
    register = p0[decide + 1]
    assert register.kind is EventKind.SEND and register.msg_kind is MsgKind.REGISTER
    assert register.record.t == p0[decide].clock
    assert register.committed == (register.record,)


def test_fault_stubs_change_nothing():
    run = simulate(acit_fig3(), simultaneous(0), seed=0)
    s = run.scheduler
    assert s.crash(1) is None and s.recover(1) is None
    assert s.partition([[0, 1], [2, 3]]) is None and s.heal() is None


# --- every check catches a node that breaks it ---------------------------
class SameMarkNode(LedgerNode):
    """Breaks check 1: every wave of the node gets the final mark 0."""

    def final_mark(self) -> int:
        return 0


class FrozenClockNode(LedgerNode):
    """Breaks check 2: a receive takes the sender's value without + 1."""

    def _tick(self, received=None) -> int:
        if received is None:
            return super()._tick()
        self.clock = received if self.clock is None else max(self.clock, received)
        return self.clock


class HastyInitiatorNode(LedgerNode):
    """Breaks check 3: the initiator terminates its wave on the first reply."""

    def _on_wave_message(self, message):
        state = self.waves.get(message.wave)
        if state is not None and state.parent is None and state.received == 0:
            state.received = len(self.neighbors) - 1  # pretend the rest replied
        return super()._on_wave_message(message)


def _violations(node_cls, topology, requests, seed, mode=ReceiveMode.CHANNEL_FIFO):
    run = simulate(topology, requests, mode=mode, seed=seed, node_cls=node_cls, strict=False)
    return run.observer.violations


@pytest.mark.parametrize("seed", range(10))
def test_check_1_catches_equal_keys(seed):
    violations = _violations(SameMarkNode, acit_fig3(), simultaneous(1, 1), seed)
    assert any(v.startswith("check 1") for v in violations)


@pytest.mark.parametrize("seed", range(10))
def test_check_2_catches_a_clock_that_does_not_grow(seed):
    violations = _violations(FrozenClockNode, acit_fig3(), simultaneous(0), seed)
    assert any(v.startswith("check 2") for v in violations)


# p0 with a leaf p1 on one side and a chain p2-p3-p4-p5-p6 on the other
LEAF_AND_CHAIN = from_edges(7, [(0, 1), (0, 2), (2, 3), (3, 4), (4, 5), (5, 6)])


def _hasty_run(seed, mode):
    return simulate(LEAF_AND_CHAIN, simultaneous(0), mode=mode, seed=seed,
                    node_cls=HastyInitiatorNode, strict=False)


@pytest.mark.parametrize("seed", range(30))
@pytest.mark.parametrize("mode", list(ReceiveMode))
def test_check_3_catches_a_hasty_initiator(seed, mode):
    # Whichever reply comes first — the echo of the leaf p1 or the echo of
    # the chain through p2 — the other side's receipt of the marker is not
    # in its causal past, so the termination is always premature.
    violations = _hasty_run(seed, mode).observer.violations
    assert any(v.startswith("check 3") for v in violations)


def test_check_3_is_causal_not_by_steps():
    # In some runs every node did receive the marker at an earlier scheduler
    # step than the hasty termination; a check by steps would pass them.
    by_steps_only = 0
    for seed in range(60):
        run = _hasty_run(seed, ReceiveMode.CHANNEL_FIFO)
        decide = next(e for e in run.journal if e.kind is EventKind.DO)
        receivers = {e.process for e in run.journal[:decide.step]
                     if e.kind is EventKind.RECEIVE and e.msg_kind is MsgKind.WAVE}
        if receivers == {f"p{i}" for i in range(1, 7)}:
            by_steps_only += 1
            assert any(v.startswith("check 3") for v in run.observer.violations)
    assert by_steps_only > 0


# --- at_step: not earlier than the given step ----------------------------
@pytest.mark.parametrize("seed", range(10))
def test_request_is_not_sent_before_its_step(seed):
    run = simulate(acit_fig3(), [ClientRequest(node=0, at_step=0),
                                 ClientRequest(node=3, at_step=10)], seed=seed)
    c1 = next(e for e in run.journal if e.process == "c1")
    assert c1.step == 10  # the first wave is still running at step 10


@pytest.mark.parametrize("seed", range(10))
def test_idle_system_sends_the_earliest_request_first(seed):
    run = simulate(acit_fig3(), [ClientRequest(node=0, at_step=500),
                                 ClientRequest(node=3, at_step=200)], seed=seed)
    clients = [e.process for e in run.journal if e.is_client]
    assert clients == ["c1", "c0"]
    # c0 waits until the wave of c1 is over: nobody can act before it
    c0 = next(e for e in run.journal if e.process == "c0")
    assert all(not e.is_client for e in run.journal[1:c0.step])
    assert c0.step == len(run.journal) // 2


def test_due_requests_go_in_the_order_of_their_steps():
    run = simulate(acit_fig3(), [ClientRequest(node=0, at_step=5),
                                 ClientRequest(node=3, at_step=3),
                                 ClientRequest(node=1, at_step=0)], seed=0)
    clients = [(e.process, e.step) for e in run.journal if e.is_client]
    assert [c for c, _ in clients] == ["c2", "c1", "c0"]
    assert [s for _, s in clients] == [0, 3, 5]


# --- larger graphs -------------------------------------------------------
@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("mode", list(ReceiveMode))
def test_checks_hold_on_larger_graphs(seed, mode):
    rng = random.Random(seed)
    graph = random_connected(20, rng, extra_edge_prob=0.15)
    requests = [ClientRequest(node=None, at_step=rng.randrange(400)) for _ in range(8)]
    run = simulate(graph, requests, mode=mode, seed=seed)
    assert run.scheduler.finished_reason == "idle"
    assert len(run.nodes[0].replica) == 8


# --- metrics -------------------------------------------------------------
def test_metrics_of_an_unfinished_run_are_empty():
    run = simulate(acit_fig3(), simultaneous(0), seed=0, max_steps=25, strict=False)
    m = run.observer.metrics[0]
    assert not m.committed_everywhere
    assert m.all_committed_step is None and m.steps_to_commit_all is None
    assert m.max_wait is None and m.max_pending is None
    assert any(v.startswith("check 5") for v in run.observer.violations)


def test_wait_metrics_of_the_example_runs():
    sequential = simulate(
        acit_fig3(),
        [ClientRequest(node=0), ClientRequest(node=3, at_step=None, after=after_commit_by(0))],
        seed=113,
    )
    assert [m.max_wait for m in sequential.observer.metrics.values()] == [0, 0]
    concurrent = simulate(acit_fig3(), simultaneous(0, 2), seed=205)
    waits = {m.request: m.max_wait for m in concurrent.observer.metrics.values()}
    assert waits == {0: 4, 1: 8}
    assert set(concurrent.observer.max_pending_by_node.values()) == {1}


def test_empty_data_is_a_valid_request():
    run = simulate(acit_fig3(), [ClientRequest(node=0, data="")], seed=0)
    assert run.observer.violations == []
    assert run.nodes[0].replica[0].data == ""


class CheckedNode(LedgerNode):
    """Records every received message before and after the node handles it."""

    changed: list = []

    def on_receive(self, message):
        before = copy.deepcopy(message)
        outcome = super().on_receive(message)
        if message != before:
            CheckedNode.changed.append((before, message))
        return outcome


@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize("mode", list(ReceiveMode))
def test_received_messages_are_not_changed_by_the_node(seed, mode):
    CheckedNode.changed = []
    run = simulate(acit_fig3(), simultaneous(0, 2, 2), mode=mode, seed=seed,
                   node_cls=CheckedNode)
    assert CheckedNode.changed == []
    # the request's wave reaches the journal without touching the message
    requests = [e for e in run.journal
                if e.msg_kind is MsgKind.REQUEST and e.kind is EventKind.RECEIVE]
    assert sorted(e.wave for e in requests) == [(0, 0), (0, 2), (1, 2)]


# --- step 5: the own waves of a node terminate in the order of tau -------
ORDER_TOPOLOGIES = {
    "fig3": lambda seed: acit_fig3(),
    "ring": lambda seed: ring(6),
    "star, leaf initiator": lambda seed: star(6),
    "tree": lambda seed: random_tree(7, random.Random(3000 + seed)),
    "random": lambda seed: random_connected(7, random.Random(4000 + seed)),
}

ORDER_SCENARIOS = {
    "two to one node": lambda: simultaneous(1, 1),
    "three to one node": lambda: simultaneous(1, 1, 1),
    "one node and others": lambda: simultaneous(1, 0, 1, 2, 1),
    "staggered to one node": lambda: [ClientRequest(node=1, at_step=s) for s in (0, 2, 5, 9)],
}


def _tau_order_holds(replica) -> bool:
    by_origin: dict[int, list[int]] = {}
    for record in replica:
        by_origin.setdefault(record.origin, []).append(record.tau)
    return all(taus == list(range(len(taus))) for taus in by_origin.values())


@pytest.mark.parametrize("seed", range(30))
@pytest.mark.parametrize("scenario", ORDER_SCENARIOS)
@pytest.mark.parametrize("mode", list(ReceiveMode))
@pytest.mark.parametrize("topology", ORDER_TOPOLOGIES)
def test_own_waves_terminate_in_the_order_of_tau(topology, mode, scenario, seed):
    run = simulate(ORDER_TOPOLOGIES[topology](seed), ORDER_SCENARIOS[scenario](),
                   mode=mode, seed=seed)  # checks 1-6, strict
    assert run.scheduler.finished_reason == "idle"
    assert _tau_order_holds(run.nodes[0].replica)
    for node in run.nodes:
        decided = [e.wave[0] for e in run.journal.events_of(node.name)
                   if e.kind is EventKind.DO]
        assert decided == list(range(len(decided)))
        assert not node.deferred


def test_terminations_are_deferred_in_some_runs():
    deferred = 0
    for seed in range(60):
        run = simulate(acit_fig3(), simultaneous(0, 0, 0), seed=seed)
        waits = [e for e in run.journal if "termination waits for" in e.description]
        deferred += bool(waits)
        for e in waits:
            # the deferred DO is the next event after the SEND of the
            # registration of the previous own wave
            events = run.journal.events_of(e.process)
            wave = e.wave
            do = next(x for x in events if x.kind is EventKind.DO and x.wave == wave)
            before = events[do.k - 1]
            assert before.kind is EventKind.SEND and before.msg_kind is MsgKind.REGISTER
            assert before.record.origin == int(e.process[1:])
            assert before.record.tau == wave[0] - 1
    assert deferred > 0


def test_the_example_of_inverted_order_is_fixed():
    # Before the rule: (16, 1, p0, d0), (19, 0, p0, d1).
    run = simulate(acit_fig3(), simultaneous(0, 0), mode=ReceiveMode.CHANNEL_FIFO, seed=6)
    assert [r.tau for r in run.nodes[0].replica] == [0, 1]


class UnorderedDecideNode(LedgerNode):
    """Breaks check 6: terminates its own waves as soon as their echo is done."""

    def may_decide(self, tau: int) -> bool:
        return True


def test_check_6_catches_unordered_terminations():
    violations = _violations(UnorderedDecideNode, acit_fig3(), simultaneous(0, 0), seed=6)
    assert any(v.startswith("check 6") for v in violations)
    caught = sum(
        any(v.startswith("check 6") for v in _violations(
            UnorderedDecideNode, random_connected(6, random.Random(seed)),
            simultaneous(2, 2, 2), seed, mode=ReceiveMode.RANDOM))
        for seed in range(40)
    )
    assert caught > 0
