"""Scheduler — the environment of the simulation.

The scheduler

(a) chooses at random which *ready* node performs the next event — this is
    how asynchrony is modelled; the choice depends only on readiness, never
    on the state of waves or marks;
(b) at the moments given by the scenario creates client requests: it
    records the client's SEND event and puts the request into the mailbox of
    the node;
(c) stops and restarts a node when a crash plan says so
    (:class:`simulator.faults.CrashPlan`); a partition of the network is
    still a stub.

One scheduler step is one event of one process (a node or a client). The
scheduler never reads the state of the nodes to steer the algorithm and never
passes messages around the network. An observer (if given) is called after
every step; it does not influence the run.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable, Optional, Protocol

from simulator.events import Event, EventKind, EventRef, Journal, MsgKind, node_name
from simulator.ledger_node import LedgerNode
from simulator.network import Message, Network
from simulator.scenario import ClientRequest


class StepObserver(Protocol):
    """What the scheduler needs from an observer: one call after every step.

    This is a structural type (``typing.Protocol``): any class with a
    matching ``after_event`` method fits, without inheriting from this one.
    :class:`simulator.observer.Observer` is such a class. The protocol lets
    the scheduler stay independent of the observer module (which itself
    refers to :class:`Scheduler`), so there is no circular import.
    """

    def after_event(self, event: Event, scheduler: "Scheduler") -> None: ...


class CrashPolicy(Protocol):
    """What the scheduler needs from a crash plan (see simulator/faults.py)."""

    #: "A" — when the other nodes are idle, the stopped node restarts before
    #: the next request is sent; "B" — the waiting requests go first
    order: str
    #: the node that is stopped now, or None
    stopped: Optional[int]

    def after_event(self, event: Event, scheduler: "Scheduler") -> None: ...

    def before_step(self, scheduler: "Scheduler") -> None: ...


@dataclass
class FaultRecord:
    """A stop or a restart of a node. Not an event of the Lamport diagram:
    it takes no scheduler step and changes no event number k. ``step`` is
    the number of the scheduler step before which it happened."""

    step: int
    pid: int
    kind: str  # "crash" (the node stops) or "recover" (it restarts)


class Scheduler:
    def __init__(
        self,
        network: Network,
        nodes: Iterable[LedgerNode],
        requests: Iterable[ClientRequest] = (),
        rng: Optional[random.Random] = None,
        observer: Optional[StepObserver] = None,
        max_steps: int = 1_000_000,
        crash_plan: Optional[CrashPolicy] = None,
    ) -> None:
        self.network = network
        self.nodes = list(nodes)
        self.requests = list(requests)
        self.rng = rng if rng is not None else random.Random()
        self.observer = observer
        self.max_steps = max_steps
        self.journal = Journal()
        self.step_no = 0
        self.finished_reason: Optional[str] = None
        self._waiting = list(range(len(self.requests)))  # indices not yet sent
        #: addressee chosen for each sent request
        self.request_node: dict[int, int] = {}
        #: crash plan (None — reliable computation) and the journal of faults
        self.crash_plan = crash_plan
        self.fault_log: list[FaultRecord] = []

    # --- main loop ------------------------------------------------------
    def run(self) -> Journal:
        while self.step_no < self.max_steps:
            self.network.now = self.step_no
            self._apply_faults()
            event = self._client_step() or self._node_step()
            if event is None:
                break
            self.journal.append(event)
            self.step_no += 1
            if self.observer is not None:
                self.observer.after_event(event, self)
            if self.crash_plan is not None:
                self.crash_plan.after_event(event, self)
        else:
            self.finished_reason = "max_steps"
        return self.journal

    def _node_step(self) -> Optional[Event]:
        down = self.network.down
        ready = [n for n in self.nodes if n.pid not in down and n.is_ready()]
        if not ready:
            # Nobody can act, so no step can pass by itself: there is no
            # global time while everyone is idle. The request that would be
            # due first (the smallest at_step) is sent now. A stopped node
            # restarts when the others are idle: before that request (order
            # A) or once no request is left to send (order B).
            stopped = self.crash_plan.stopped if self.crash_plan is not None else None
            if stopped is not None and self.crash_plan.order == "A":
                self.recover(stopped)
                return self._node_step()
            for i in self._by_due_order():
                after = self.requests[i].after
                if after is None or after(self.journal):
                    return self._send_request(i)
            if stopped is not None:
                self.recover(stopped)
                return self._node_step()
            self.finished_reason = (
                "idle" if not self._waiting else "idle, requests never became due"
            )
            return None
        return self.rng.choice(ready).step(self.step_no)

    # --- clients --------------------------------------------------------
    def _by_due_order(self) -> list[int]:
        """Waiting requests ordered by ``at_step``, then by scenario order."""
        return sorted(self._waiting, key=lambda i: (self.requests[i].at_step or 0, i))

    def _client_step(self) -> Optional[Event]:
        for i in self._by_due_order():
            if self.requests[i].is_due(self.step_no, self.journal):
                return self._send_request(i)
        return None

    def _send_request(self, i: int) -> Event:
        self._waiting.remove(i)
        request = self.requests[i]
        node = request.node if request.node is not None else self.rng.choice(
            [n.pid for n in self.nodes]
        )
        self.request_node[i] = node
        data = request.data if request.data is not None else f"d{i}"
        client = f"c{i}"
        ref = EventRef(client, 0)
        self.network.send(Message(
            sender=client, src=None, receiver=node, kind=MsgKind.REQUEST,
            clock=0, send_ref=ref, data=data, request=i,
        ))
        return Event(
            step=self.step_no, process=client, k=0, kind=EventKind.SEND, clock=0,
            description=f"{client} sends a request to write {data} to {node_name(node)}",
            receivers=(node_name(node),), msg_kind=MsgKind.REQUEST, request=i,
            data=data,
        )

    # --- faults ----------------------------------------------------------
    def _apply_faults(self) -> None:
        """Hook called before every step: a timed restart of the crash plan."""
        if self.crash_plan is not None:
            self.crash_plan.before_step(self)

    def crash(self, pid: int) -> None:
        """Stop node ``pid`` before the next step: it performs no events, the
        unread messages of its mailbox are lost and so is every message sent
        to it until it restarts. Its state is kept."""
        self.network.stop(pid, self.step_no)
        self.fault_log.append(FaultRecord(self.step_no, pid, "crash"))

    def recover(self, pid: int) -> None:
        """Restart the stopped node ``pid``; it continues from its kept state."""
        self.network.restart(pid)
        self.fault_log.append(FaultRecord(self.step_no, pid, "recover"))
        if self.crash_plan is not None:
            self.crash_plan.stopped = None
            self.crash_plan.restarted(self.step_no)

    def partition(self, groups: Iterable[Iterable[int]]) -> None:
        """Split the network into ``groups`` (stub: does nothing yet)."""

    def heal(self) -> None:
        """Remove the partition (stub: does nothing yet)."""
