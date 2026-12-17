"""Events, records and the event journal (the Lamport diagram of a run).

Every event belongs to one process (a node ``p0``, ``p1``, ... or a client
``c0``, ``c1``, ...), has its number ``k`` inside that process, a kind
(DO / SEND / RECEIVE) and the value of the Lamport clock. A RECEIVE refers to
the SEND it was caused by (its *trigger*); one SEND may have several
addressees, and every one of their RECEIVE events refers to the same SEND.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import NamedTuple, Optional


def node_name(pid: int) -> str:
    """Display name of node ``pid``: ``p0``, ``p1``, ..."""
    return f"p{pid}"


class EventKind(Enum):
    """The three kinds of events of a process."""

    DO = "DO"            # internal action
    SEND = "SEND"        # sending one message to one or several addressees
    RECEIVE = "RECEIVE"  # receiving one message


class MsgKind(Enum):
    """Kinds of messages that travel through the network."""

    REQUEST = "REQUEST"    # a client's request to write
    WAVE = "WAVE"          # echo wave: the marker (tau, id, d)
    ECHO = "ECHO"          # echo wave: the reply to the parent
    REGISTER = "REGISTER"  # registration of a record (t, tau, id, d)


WaveId = tuple[int, int]
"""Identifier of a wave: ``(tau, id)`` — the request number at the initiator
and the initiator's identifier."""


class Record(NamedTuple):
    """A ledger record ``(t, tau, id, d)``.

    ``t`` is the final mark (the Lamport clock of the wave's termination
    event at the initiator), ``tau`` the request number at the initiator,
    ``origin`` the initiator's identifier, ``data`` the request data.
    """

    t: int
    tau: int
    origin: int
    data: str

    @property
    def key(self) -> tuple[int, int]:
        """The key ``(t, id)``; records are ordered lexicographically by it."""
        return (self.t, self.origin)

    @property
    def wave(self) -> WaveId:
        return (self.tau, self.origin)

    def __str__(self) -> str:  # (13, 0, p0, d0)
        return f"({self.t}, {self.tau}, {node_name(self.origin)}, {self.data})"


def wave_str(wave: WaveId) -> str:
    """``(tau, id)`` with the initiator shown by name, e.g. ``(0, p0)``."""
    return f"({wave[0]}, {node_name(wave[1])})"


@dataclass(frozen=True)
class EventRef:
    """Reference to an event: process name and event number in that process."""

    process: str
    k: int


@dataclass
class Event:
    """One event of one process; the scheduler records it in the journal."""

    step: int                      # scheduler step that produced the event
    process: str                   # "p0", ..., or "c0", ... for clients
    k: int                         # number of the event in its process
    kind: EventKind
    clock: int                     # Lamport clock value of the event
    description: str               # e.g. "p0 receives a request to write d0"
    trigger: Optional[EventRef] = None    # RECEIVE: the SEND event it receives
    receivers: tuple[str, ...] = ()       # SEND: names of the addressees
    msg_kind: Optional[MsgKind] = None    # SEND / RECEIVE: kind of message
    sender: Optional[str] = None          # RECEIVE: name of the sender
    wave: Optional[WaveId] = None         # wave the event belongs to, if any
    record: Optional[Record] = None       # REGISTER messages and DO (decide)
    request: Optional[int] = None         # index of the client request, if any
    data: Optional[str] = None            # REQUEST: the data d of the request
    committed: tuple[Record, ...] = field(default_factory=tuple)

    @property
    def ref(self) -> EventRef:
        return EventRef(self.process, self.k)

    @property
    def is_client(self) -> bool:
        return self.process.startswith("c")


class Journal(list):
    """The event journal: a list of :class:`Event` in the order of the steps.

    Besides the list itself it keeps an index by :class:`EventRef` so that a
    RECEIVE's trigger can be looked up quickly.
    """

    def __init__(self) -> None:
        super().__init__()
        self._by_ref: dict[EventRef, Event] = {}

    def append(self, event: Event) -> None:  # type: ignore[override]
        super().append(event)
        self._by_ref[event.ref] = event

    def get(self, ref: EventRef) -> Event:
        return self._by_ref[ref]

    def events_of(self, process: str) -> list[Event]:
        return [e for e in self if e.process == process]
