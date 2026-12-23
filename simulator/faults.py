"""A crash plan: one node stops once in a run and later restarts.

The stop is done by the environment (scheduler and network); the node's
algorithm knows nothing about it. While a node is stopped:

* it performs no events;
* the unread messages of its mailbox, client requests included, were lost
  at the moment it stopped, and every message sent to it is lost;
* the messages it sent before it stopped reach their addressees;
* its state is kept (clock, replica, registered records, wave states,
  planned actions); after the restart it continues from the same place;
* nobody sends a lost message again.

A stop and a restart are not events of the Lamport diagram: they take no
scheduler step, change no event number k and go to a separate journal of
faults (``Scheduler.fault_log``: ``crash`` and ``recover``).

Notation: ``i`` — the node that is the first to receive a client request in
the run (the initiator of the first wave, the wave ``(0, i)``); ``v`` — another
node. The moment of the stop is a condition on the events of the first wave:

=====  ====  ==================================================================
 var.  who   when
=====  ====  ==================================================================
 1     v     right after ``i`` sent the marker (v has not read it)
 2     v     right after v's first receipt of a message of the wave, when not
             every neighbor's message has come yet
 3     v     right after v got a message of the wave from every neighbor,
             before it replies to its parent
 4     i     right after sending the marker
 5     v     right after ``i`` sent its registration
 6     i     right after sending its registration
=====  ====  ==================================================================

``v`` is chosen by a generator of its own (``random.Random(v_seed)``), at
random among the nodes other than ``i`` with at least two neighbors, once
``i`` is known. The generator of the run is not used: up to the stop the run
is exactly the run without faults.

Restart: when the other nodes have no ready event (``duration=None``) or
after ``duration`` scheduler steps, or earlier if the others are idle. When
the others are idle and requests are still waiting to be sent, ``order``
decides: "A" — the node restarts first and the request comes after the
restart; "B" — the waiting requests are sent first (a request to the stopped
node is lost), the node restarts once none is left.
"""
from __future__ import annotations

import random
from typing import TYPE_CHECKING, Optional

from simulator.events import Event, EventKind, MsgKind, WaveId

if TYPE_CHECKING:
    from simulator.scheduler import Scheduler

#: who stops in each variant: "v" or "i"
VARIANTS = {1: "v", 2: "v", 3: "v", 4: "i", 5: "v", 6: "i"}


class CrashPlan:
    """Stops one node once, at the moment of ``variant``, and restarts it."""

    def __init__(self, variant: int, duration: Optional[int] = None,
                 order: str = "A", v_seed: int = 0) -> None:
        if variant not in VARIANTS:
            raise ValueError(f"unknown variant {variant}")
        if order not in ("A", "B"):
            raise ValueError(f"unknown order {order}")
        self.variant = variant
        self.duration = duration
        self.order = order
        self.v_seed = v_seed
        self.i: Optional[int] = None
        self.v: Optional[int] = None
        #: the node that stops (i or v), once the condition holds
        self.node: Optional[int] = None
        #: the node that is stopped now (the scheduler reads it)
        self.stopped: Optional[int] = None
        #: scheduler steps before which the node stopped and restarted
        self.stop_step: Optional[int] = None
        self.restart_step: Optional[int] = None
        self._v_received = 0  # messages of the wave (0, i) received by v

    @property
    def occurred(self) -> bool:
        return self.stop_step is not None

    @property
    def first_wave(self) -> Optional[WaveId]:
        return None if self.i is None else (0, self.i)

    @property
    def down_steps(self) -> Optional[int]:
        """Scheduler steps that passed while the node was stopped."""
        if self.stop_step is None or self.restart_step is None:
            return None
        return self.restart_step - self.stop_step

    # --- the scheduler's hooks -----------------------------------------
    def after_event(self, event: Event, scheduler: "Scheduler") -> None:
        if self.occurred or event.is_client:
            return
        pid = int(event.process[1:])
        if self.i is None:
            if event.kind is EventKind.RECEIVE and event.msg_kind is MsgKind.REQUEST:
                self._choose(pid, scheduler)
            return
        if self._condition(event, pid):
            self.node = self.v if VARIANTS[self.variant] == "v" else self.i
            if self.node is None:
                return
            self.stop_step = scheduler.step_no
            self.stopped = self.node
            scheduler.crash(self.node)

    def before_step(self, scheduler: "Scheduler") -> None:
        if (self.stopped is not None and self.duration is not None
                and scheduler.step_no >= self.stop_step + self.duration):
            scheduler.recover(self.stopped)

    def restarted(self, step: int) -> None:
        self.restart_step = step

    # --- internals -----------------------------------------------------
    def _choose(self, i: int, scheduler: "Scheduler") -> None:
        self.i = i
        network = scheduler.network
        candidates = [p for p in network.pids() if p != i and len(network.neighbors(p)) >= 2]
        self.v = random.Random(self.v_seed).choice(candidates) if candidates else None
        self._v_degree = len(network.neighbors(self.v)) if self.v is not None else 0

    def _condition(self, event: Event, pid: int) -> bool:
        wave = self.first_wave
        if event.wave != wave:
            return False
        if self.variant in (1, 4):
            return pid == self.i and event.kind is EventKind.SEND \
                and event.msg_kind is MsgKind.WAVE
        if self.variant in (5, 6):
            return pid == self.i and event.kind is EventKind.SEND \
                and event.msg_kind is MsgKind.REGISTER and event.record.origin == self.i
        # variants 2 and 3: the receipts of the wave's messages by v
        if pid != self.v or event.kind is not EventKind.RECEIVE \
                or event.msg_kind not in (MsgKind.WAVE, MsgKind.ECHO):
            return False
        self._v_received += 1
        if self.variant == 2:
            return self._v_received == 1 and self._v_received < self._v_degree
        return self._v_received == self._v_degree


__all__ = ["CrashPlan", "VARIANTS"]
