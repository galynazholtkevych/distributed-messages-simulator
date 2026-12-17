"""Base class of a node: Lamport clock, event numbering, readiness.

A node is ready when it has a pending action (DO or SEND) or a non-empty
mailbox; when it has both, it performs the pending action first. One call of
:meth:`Process.step` is one event of the node.

Lamport clock (the value of the clock *in an event*):

- the first event of the process, if it is not a receive, — 0;
- an event that is not a receive — the value of the previous event + 1;
- a receive — ``max(previous, value in the sending event) + 1``; the first
  receive of the process — the value in the sending event + 1.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from typing import NamedTuple, Optional

from simulator.events import (
    Event,
    EventKind,
    EventRef,
    MsgKind,
    Record,
    WaveId,
    node_name,
)
from simulator.network import Message, Network


@dataclass
class Action:
    """A pending action of a node: an internal action (DO) or a SEND.

    A SEND puts copies of one message into the mailboxes of all
    ``receivers`` in a single event.
    """

    kind: EventKind
    msg_kind: Optional[MsgKind] = None
    receivers: tuple[int, ...] = ()
    wave: Optional[WaveId] = None
    data: Optional[str] = None
    record: Optional[Record] = None


class Outcome(NamedTuple):
    """What the local algorithm reports about the event it has just handled.

    ``wave`` names the wave the event belongs to when the message itself does
    not carry it (a client request starts a new wave).
    """

    description: str
    committed: tuple[Record, ...] = ()
    wave: Optional[WaveId] = None


class Process(ABC):
    """A node of the network that runs its own local algorithm.

    The node sees only its own memory and the messages it receives; it
    talks to the rest of the system only through :class:`Network`.
    """

    def __init__(self, pid: int, network: Network) -> None:
        self.pid = pid
        self.name = node_name(pid)
        self.network = network
        self.neighbors: list[int] = network.neighbors(pid)
        self.clock: Optional[int] = None  # Lamport clock; None — no events yet
        self.k = 0                        # number of the next event
        self.actions: deque[Action] = deque()

    # --- readiness ------------------------------------------------------
    def is_ready(self) -> bool:
        return bool(self.actions) or self.network.has_messages(self.pid)

    # --- Lamport clock --------------------------------------------------
    def _tick(self, received: Optional[int] = None) -> int:
        if received is None:
            self.clock = 0 if self.clock is None else self.clock + 1
        elif self.clock is None:
            self.clock = received + 1
        else:
            self.clock = max(self.clock, received) + 1
        return self.clock

    # --- one event ------------------------------------------------------
    def step(self, step_no: int) -> Event:
        """Performs one event of the node and returns it for the journal."""
        if self.actions:
            action = self.actions.popleft()
            if action.kind is EventKind.SEND:
                event = self._send(action, step_no)
            else:
                self._tick()
                outcome = self.on_do(action)
                event = self._event(
                    step_no, EventKind.DO, outcome.description,
                    wave=action.wave, record=action.record,
                    committed=outcome.committed,
                )
        else:
            message = self.network.receive(self.pid)
            self._tick(message.clock)
            outcome = self.on_receive(message)
            event = self._event(
                step_no, EventKind.RECEIVE, outcome.description,
                trigger=message.send_ref, msg_kind=message.kind,
                sender=message.sender, wave=outcome.wave or message.wave,
                record=message.record, request=message.request,
                data=message.data if message.kind is MsgKind.REQUEST else None,
                committed=outcome.committed,
            )
        self.k += 1
        return event

    def _send(self, action: Action, step_no: int) -> Event:
        clock = self._tick()
        ref = EventRef(self.name, self.k)
        for receiver in action.receivers:
            self.network.send(Message(
                sender=self.name, src=self.pid, receiver=receiver,
                kind=action.msg_kind, clock=clock, send_ref=ref,
                wave=action.wave, data=action.data, record=action.record,
            ))
        outcome = self.on_sent(action)
        return self._event(
            step_no, EventKind.SEND, outcome.description,
            receivers=tuple(node_name(r) for r in action.receivers),
            msg_kind=action.msg_kind, wave=action.wave,
            record=action.record, committed=outcome.committed,
        )

    def _event(self, step_no: int, kind: EventKind, description: str, **fields) -> Event:
        return Event(
            step=step_no, process=self.name, k=self.k, kind=kind,
            clock=self.clock, description=description, **fields,
        )

    # --- the local algorithm (implemented by subclasses) ---------------
    @abstractmethod
    def on_receive(self, message: Message) -> Outcome:
        """Handles a received message (the message itself is not changed)."""

    @abstractmethod
    def on_do(self, action: Action) -> Outcome:
        """Performs an internal action."""

    @abstractmethod
    def on_sent(self, action: Action) -> Outcome:
        """Called after the copies were sent."""
