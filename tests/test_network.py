"""Network: mailbox reading modes, topology validation, fault stubs."""
from __future__ import annotations

import random

import pytest

from simulator.events import EventRef, MsgKind
from simulator.network import FaultModel, Message, Network, ReceiveMode
from simulator.topologies import star

TOPOLOGY = star(4)  # p0 in the centre, p1..p3 around


def _msg(sender: int, receiver: int, n: int) -> Message:
    return Message(
        sender=f"p{sender}", src=sender, receiver=receiver, kind=MsgKind.WAVE,
        clock=n, send_ref=EventRef(f"p{sender}", n),
    )


def _fill(net: Network) -> None:
    for n in range(5):
        for sender in (1, 2, 3):
            net.send(_msg(sender, 0, n))


@pytest.mark.parametrize("seed", range(50))
def test_channel_fifo_keeps_order_of_each_sender(seed):
    net = Network(TOPOLOGY, ReceiveMode.CHANNEL_FIFO, random.Random(seed))
    _fill(net)
    got = [net.receive(0) for _ in range(15)]
    for sender in ("p1", "p2", "p3"):
        assert [m.clock for m in got if m.sender == sender] == list(range(5))
    assert not net.has_messages(0)


def test_channel_fifo_interleaves_senders_at_random():
    orders = set()
    for seed in range(50):
        net = Network(TOPOLOGY, ReceiveMode.CHANNEL_FIFO, random.Random(seed))
        _fill(net)
        orders.add(tuple(net.receive(0).sender for _ in range(15)))
    assert len(orders) > 1


def test_random_mode_overtakes_inside_a_channel():
    overtaken = False
    for seed in range(50):
        net = Network(TOPOLOGY, ReceiveMode.RANDOM, random.Random(seed))
        _fill(net)
        got = [net.receive(0) for _ in range(15)]
        clocks = [m.clock for m in got if m.sender == "p1"]
        overtaken |= clocks != sorted(clocks)
    assert overtaken


def test_global_fifo_mode_is_gone():
    assert {m.name for m in ReceiveMode} == {"CHANNEL_FIFO", "RANDOM"}


@pytest.mark.parametrize("bad", [
    {0: [1], 1: []},                    # directed edge
    {0: [1], 1: [0], 2: [3], 3: [2]},   # not connected
    {0: [0, 1], 1: [0]},                # loop
    {0: []},                            # a single node
])
def test_bad_topologies_are_rejected(bad):
    with pytest.raises(ValueError):
        Network(bad)


def test_only_neighbors_can_send():
    net = Network(TOPOLOGY)
    with pytest.raises(ValueError):
        net.send(_msg(1, 2, 0))  # p1 and p2 are not neighbors in the star


def test_fault_stubs_lose_and_delay_nothing():
    faults = FaultModel()
    net = Network(TOPOLOGY, faults=faults)
    message = _msg(1, 0, 0)
    assert faults.is_lost(message) is False
    assert faults.delay(message) == 0
    net.send(message)
    assert net.mailbox_size(0) == 1
