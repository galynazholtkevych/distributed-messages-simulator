"""Network: the graph of nodes and their mailboxes.

A message is put into the addressee's mailbox at the moment it is sent; the
order in which a node reads its mailbox models the network delays. Two
reading modes (both asynchronous: delays are unbounded, there is no global
time) are available; the mode is a parameter of the run, the same for all
nodes:

- ``CHANNEL_FIFO`` — messages of each sender are read in the order they were
  sent; which sender goes next is chosen at random (a network of TCP
  connections between pairs of nodes);
- ``RANDOM`` — any message of the mailbox may be read next, overtaking inside
  one channel included (a network without any ordering guarantees).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

from simulator.events import EventRef, MsgKind, Record, WaveId


class ReceiveMode(Enum):
    """How a node takes the next message out of its mailbox."""

    CHANNEL_FIFO = auto()
    RANDOM = auto()


@dataclass
class Message:
    """A message in flight.

    Attributes:
        sender: name of the sender (``"p1"`` or ``"c0"`` for a client);
        src: identifier of the sending node, ``None`` for a client;
        receiver: identifier of the addressee node;
        kind: kind of the message;
        clock: Lamport clock value of the sending event;
        send_ref: the sending event (the trigger of the receiving event);
        wave: ``(tau, id)`` for WAVE / ECHO messages;
        data: the request data (REQUEST and WAVE messages);
        record: the record ``(t, tau, id, d)`` of a REGISTER message;
        request: index of the client request (REQUEST messages).
    """

    sender: str
    src: Optional[int]
    receiver: int
    kind: MsgKind
    clock: int
    send_ref: EventRef
    wave: Optional[WaveId] = None
    data: Optional[str] = None
    record: Optional[Record] = None
    request: Optional[int] = None


@dataclass
class LostMessage:
    """A message lost because its addressee was stopped.

    ``step`` is the scheduler step at which it was lost: the step of the
    sending event, or, for a message that lay in the mailbox when the node
    stopped, the step before which the node stopped; ``at_stop`` tells the
    two cases apart.
    """

    step: int
    message: Message
    at_stop: bool


class FaultModel:
    """Interface for network faults (message loss and delay).

    A stub for now: nothing is lost and nothing is delayed. The next stage
    replaces these methods; :class:`Network` already calls them.
    """

    def is_lost(self, message: Message) -> bool:
        """Whether ``message`` is lost on the way (never: stub)."""
        return False

    def delay(self, message: Message) -> int:
        """Extra delay of ``message`` in scheduler steps (none: stub)."""
        return 0


def validate_topology(topology: dict[int, list[int]]) -> None:
    """Checks that the graph is undirected, without loops and connected."""
    if len(topology) < 2:
        raise ValueError("the graph must have at least two nodes")
    for p, neighbors in topology.items():
        if len(set(neighbors)) != len(neighbors):
            raise ValueError(f"duplicate neighbors of node {p}")
        for q in neighbors:
            if q == p:
                raise ValueError(f"loop at node {p}")
            if q not in topology or p not in topology[q]:
                raise ValueError(f"edge {p}-{q} is not undirected")
    start = next(iter(topology))
    seen = {start}
    stack = [start]
    while stack:
        for q in topology[stack.pop()]:
            if q not in seen:
                seen.add(q)
                stack.append(q)
    if len(seen) != len(topology):
        raise ValueError("the graph is not connected")


class Network:
    """The undirected connected graph of nodes together with their mailboxes.

    Nodes are identified by integers ``0 .. n-1`` (shown as ``p0 .. p{n-1}``).
    The network itself fills the mailboxes (:meth:`send`); the owner takes
    messages out through :meth:`receive` in the mode of the run.
    """

    def __init__(
        self,
        topology: dict[int, list[int]],
        mode: ReceiveMode = ReceiveMode.CHANNEL_FIFO,
        rng: Optional[random.Random] = None,
        faults: Optional[FaultModel] = None,
    ) -> None:
        validate_topology(topology)
        self.mode = mode
        self.rng = rng if rng is not None else random.Random()
        self.faults = faults if faults is not None else FaultModel()
        self._neighbors = {p: sorted(ns) for p, ns in sorted(topology.items())}
        self._mailbox: dict[int, list[Message]] = {p: [] for p in self._neighbors}
        #: stopped nodes: a message to one of them is lost (crash model)
        self.down: set[int] = set()
        #: messages lost because their addressee was stopped
        self.lost: list[LostMessage] = []
        #: the current scheduler step (set by the scheduler before each step)
        self.now = 0

    # --- structure ------------------------------------------------------
    def pids(self) -> list[int]:
        return list(self._neighbors)

    def neighbors(self, pid: int) -> list[int]:
        return list(self._neighbors[pid])

    def edges(self) -> list[tuple[int, int]]:
        return [(p, q) for p, ns in self._neighbors.items() for q in ns if p < q]

    # --- mailboxes ------------------------------------------------------
    def send(self, message: Message) -> None:
        """Puts ``message`` at the tail of the addressee's mailbox."""
        if message.src is not None and message.receiver not in self._neighbors[message.src]:
            raise ValueError(f"{message.sender} is not a neighbor of p{message.receiver}")
        if message.receiver in self.down:
            self.lost.append(LostMessage(self.now, message, at_stop=False))
            return
        if self.faults.is_lost(message):
            return
        if self.faults.delay(message):
            raise NotImplementedError("message delays are the next stage")
        self._mailbox[message.receiver].append(message)

    def stop(self, pid: int, step: int) -> None:
        """Node ``pid`` stops: the unread messages of its mailbox are lost,
        and so is every message sent to it until :meth:`restart`."""
        self.down.add(pid)
        for message in self._mailbox[pid]:
            self.lost.append(LostMessage(step, message, at_stop=True))
        self._mailbox[pid] = []

    def restart(self, pid: int) -> None:
        """Node ``pid`` works again: messages reach its mailbox again."""
        self.down.discard(pid)

    def has_messages(self, pid: int) -> bool:
        return bool(self._mailbox[pid])

    def mailbox_size(self, pid: int) -> int:
        return len(self._mailbox[pid])

    def in_flight(self) -> int:
        """Total number of messages in all mailboxes."""
        return sum(len(m) for m in self._mailbox.values())

    def receive(self, pid: int) -> Message:
        """Takes one message out of the mailbox of ``pid`` in the run's mode."""
        mailbox = self._mailbox[pid]
        if not mailbox:
            raise IndexError(f"mailbox of p{pid} is empty")
        if self.mode is ReceiveMode.RANDOM:
            return mailbox.pop(self.rng.randrange(len(mailbox)))
        # CHANNEL_FIFO: a random sender, then the oldest message of that sender
        senders = list(dict.fromkeys(m.sender for m in mailbox))
        chosen = self.rng.choice(senders)
        index = next(i for i, m in enumerate(mailbox) if m.sender == chosen)
        return mailbox.pop(index)


__all__ = ["FaultModel", "LostMessage", "Message", "Network", "ReceiveMode",
           "validate_topology"]
