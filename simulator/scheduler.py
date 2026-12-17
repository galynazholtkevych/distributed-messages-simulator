"""Scheduler — the environment of the simulation.

The scheduler

(a) chooses at random which *ready* node performs the next event — this is
    how asynchrony is modelled; the choice depends only on readiness, never
    on the state of waves or marks;
(b) at the moments given by the scenario creates client requests: it
    records the client's SEND event and puts the request into the mailbox of
    the node;
(c) will inject faults later (stubs only for now).

One scheduler step is one event of one process (a node or a client). The
scheduler never reads the state of the nodes to steer the algorithm and never
passes messages around the network. An observer (if given) is called after
every step; it does not influence the run.
"""
from __future__ import annotations

import random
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


class Scheduler:
    def __init__(
        self,
        network: Network,
        nodes: Iterable[LedgerNode],
        requests: Iterable[ClientRequest] = (),
        rng: Optional[random.Random] = None,
        observer: Optional[StepObserver] = None,
        max_steps: int = 1_000_000,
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

    # --- main loop ------------------------------------------------------
    def run(self) -> Journal:
        while self.step_no < self.max_steps:
            self._apply_faults()
            event = self._client_step() or self._node_step()
            if event is None:
                break
            self.journal.append(event)
            self.step_no += 1
            if self.observer is not None:
                self.observer.after_event(event, self)
        else:
            self.finished_reason = "max_steps"
        return self.journal

    def _node_step(self) -> Optional[Event]:
        ready = [n for n in self.nodes if n.is_ready()]
        if not ready:
            # Nobody can act, so no step can pass by itself: there is no
            # global time while everyone is idle. The request that would be
            # due first (the smallest at_step) is sent now.
            for i in self._by_due_order():
                after = self.requests[i].after
                if after is None or after(self.journal):
                    return self._send_request(i)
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

    # --- faults (stubs: the next stage) ---------------------------------
    def _apply_faults(self) -> None:
        """Hook called before every step; will apply a fault plan."""

    def crash(self, pid: int) -> None:
        """Stop node ``pid`` (stub: does nothing yet)."""

    def recover(self, pid: int) -> None:
        """Restart a stopped node ``pid`` (stub: does nothing yet)."""

    def partition(self, groups: Iterable[Iterable[int]]) -> None:
        """Split the network into ``groups`` (stub: does nothing yet)."""

    def heal(self) -> None:
        """Remove the partition (stub: does nothing yet)."""
