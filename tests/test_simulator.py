"""Tests for the distributed computation simulator (pytest)."""
from __future__ import annotations

import random

from simulator.algorithms.echo import EchoProcess
from simulator.algorithms.flooding import FloodingProcess
from simulator.network import Message, Network, ReceiveMode
from simulator.process import Process, ProcessStep
from simulator.scheduler import Scheduler

# A simple connected line topology.
LINE: dict[str, list[str]] = {
    "p1": ["p2"],
    "p2": ["p1", "p3"],
    "p3": ["p2"],
}
# A connected undirected graph of four processes.
GRAPH: dict[str, list[str]] = {
    "p1": ["p2", "p3"],
    "p2": ["p1", "p3", "p4"],
    "p3": ["p1", "p2"],
    "p4": ["p2"],
}


def _build(process_cls, topology, initiator, rng, receive_mode=ReceiveMode.FIFO):
    """Helper factory: network + list of processes + scheduler."""
    network = Network(topology, rng=rng)
    processes = [
        process_cls(pid, network, is_initiator=(pid == initiator), receive_mode=receive_mode)
        for pid in network.pids()
    ]
    scheduler = Scheduler(processes, network, rng=rng)
    return network, processes, scheduler


# --- 1. Network -------------------------------------------------------
def test_send_appends_to_tail_and_fifo_pops_head():
    net = Network({"a": ["b"], "b": ["a"]})
    net.send(Message("a", "b", "M", payload=1))
    net.send(Message("a", "b", "M", payload=2))
    assert net.mailbox_size("b") == 2
    # FIFO takes from the head — payload=1 comes first
    assert net.receive("b", ReceiveMode.FIFO).payload == 1
    assert net.receive("b", ReceiveMode.FIFO).payload == 2
    assert net.mailbox_size("b") == 0


def test_receive_random_returns_existing_and_shrinks():
    net = Network({"a": ["b"], "b": ["a"]}, rng=random.Random(0))
    for i in range(5):
        net.send(Message("a", "b", "M", payload=i))
    got = net.receive("b", ReceiveMode.RANDOM)
    assert got.payload in {0, 1, 2, 3, 4}
    assert net.mailbox_size("b") == 4  # the mailbox shrank by exactly 1


def test_are_messages_for_me():
    net = Network({"a": ["b"], "b": ["a"]})
    assert net.are_messages_for_me("b") is False
    net.send(Message("a", "b", "M"))
    assert net.are_messages_for_me("b") is True


# --- 2. Process statuses ----------------------------------------------
def test_non_initiator_unready_until_mail_arrives():
    net = Network(LINE)
    p2 = FloodingProcess("p2", net, is_initiator=False)
    p2.refresh_status()
    assert p2.ready is False           # empty mailbox -> unready
    net.send(Message("p1", "p2", "FLOOD"))
    p2.refresh_status()
    assert p2.ready is True            # a message arrived -> ready


def test_initiator_starts_ready():
    net = Network(LINE)
    p1 = FloodingProcess("p1", net, is_initiator=True)
    assert p1.ready is True


# --- 3. Scheduler -----------------------------------------------------
def test_scheduler_stops_when_all_unready():
    rng = random.Random(1)
    _net, procs, sched = _build(FloodingProcess, GRAPH, "p1", rng)
    sched.run()
    assert sched.finished_reason == "all_unready"
    assert all(not p.ready for p in procs)


def test_scheduler_max_steps_is_a_safeguard():
    class Spinner(Process):
        """An artificial process: always ready, internal actions only (never stops)."""

        def next_step_kind(self):
            return ProcessStep.INTERNAL

        def _run_step(self):
            return self._event(ProcessStep.INTERNAL, "spin")

    net = Network({"x": []})
    sched = Scheduler([Spinner("x", net, is_initiator=True)], net, max_steps=5)
    sched.run()
    assert sched.finished_reason == "max_steps"
    assert len(sched.event_log) == 5


# --- 4. Flooding ------------------------------------------------------
def test_flooding_informs_everyone():
    for mode in (ReceiveMode.FIFO, ReceiveMode.RANDOM):
        rng = random.Random(7)
        _net, procs, sched = _build(FloodingProcess, GRAPH, "p1", rng, mode)
        sched.run()
        assert sched.finished_reason == "all_unready"
        assert all(p.informed for p in procs)  # connected graph -> everyone informed


# --- 5. Echo ----------------------------------------------------------
def test_echo_decides_and_builds_acyclic_parent_tree():
    rng = random.Random(3)
    net = Network(GRAPH, rng=rng)
    procs = {
        pid: EchoProcess(pid, net, is_initiator=(pid == "p1"))
        for pid in net.pids()
    }
    sched = Scheduler(list(procs.values()), net, rng=rng)
    sched.run()

    # the initiator performed the internal decide action
    assert procs["p1"].done is True
    assert any(e["pid"] == "p1" and e["action"] == "internal" for e in sched.event_log)

    # every non-initiator has a parent assigned
    for pid, proc in procs.items():
        if pid != "p1":
            assert proc.parent is not None

    # the parent tree has no cycles and leads to the initiator
    for pid in procs:
        if pid == "p1":
            continue
        seen: set[str] = set()
        cur = pid
        while cur != "p1":
            assert cur not in seen, "a cycle was detected in the parent tree"
            seen.add(cur)
            cur = procs[cur].parent


# --- 6. Reproducibility -----------------------------------------------
def test_same_seed_gives_identical_event_log():
    def run(seed: int) -> list[dict]:
        rng = random.Random(seed)
        _net, _procs, sched = _build(EchoProcess, GRAPH, "p1", rng, ReceiveMode.RANDOM)
        return sched.run()

    assert run(123) == run(123)
