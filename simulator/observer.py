"""Observer: checks after every event and collects the metrics.

The observer reads the journal and the state of the nodes after each step;
it never changes anything, so it does not influence the run.

Checks (after every event):

1. the keys of all records are distinct;
2. along every edge of the diagram (previous event of a process -> next
   event; send -> receive) the Lamport clock strictly increases;
3. before the termination event of every wave each other node has already
   received its marker — "before" in the causal sense (happened-before): the
   receipt lies in the causal past of the termination event. There is no
   global time in the model, so the order of scheduler steps is not enough.
   The causal past is tracked with vector clocks that only the observer
   computes from the journal; the nodes know nothing about them;
4. of any two replicas the shorter one is a prefix of the longer one;
6. records of the same initiator follow each other in the order of their
   ``tau``: the order of the keys ``(t, id)`` agrees with the order of
   ``tau`` (after every event that commits something);

and at the end of the run:

5. all replicas are equal, ordered by key and contain all requests;
6. check 6 once more, on the final replica.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Optional

from simulator.events import Event, EventKind, EventRef, MsgKind, Record, WaveId, wave_str

if TYPE_CHECKING:
    from simulator.scheduler import Scheduler


class CheckFailed(AssertionError):
    """A check of the observer failed."""


@dataclass
class RequestMetrics:
    """Metrics of one client request (steps are scheduler step numbers).

    The step counts start at the step at which the client sent the request:
    the request is in the node's mailbox from that moment on.
    """

    request: int
    n_nodes: int
    node: Optional[int] = None
    data: Optional[str] = None
    wave: Optional[WaveId] = None
    record: Optional[Record] = None
    sent_step: Optional[int] = None        # the client's SEND
    received_step: Optional[int] = None    # the node's RECEIVE of the request
    decide_step: Optional[int] = None      # the termination (DO) of the wave
    #: step at which each node registered the record (received its
    #: registration for the first time; for the initiator — sent it)
    registered_steps: dict[str, int] = field(default_factory=dict)
    #: step at which each node committed the record
    committed_steps: dict[str, int] = field(default_factory=dict)
    wave_messages: int = 0                 # copies of WAVE and ECHO
    registration_messages: int = 0         # copies of REGISTER
    #: the largest number of registered but uncommitted records in a node,
    #: over all nodes and all steps from sending the request to its commit
    #: in all nodes (counted after each event); None if not committed in all
    max_pending: Optional[int] = None

    @property
    def committed_everywhere(self) -> bool:
        return len(self.committed_steps) == self.n_nodes

    @property
    def all_committed_step(self) -> Optional[int]:
        """Step of the last commit; None unless every node committed it."""
        if not self.committed_everywhere:
            return None
        return max(self.committed_steps.values())

    @property
    def steps_to_decide(self) -> Optional[int]:
        if self.decide_step is None or self.sent_step is None:
            return None
        return self.decide_step - self.sent_step

    @property
    def steps_to_commit_all(self) -> Optional[int]:
        last = self.all_committed_step
        if last is None or self.sent_step is None:
            return None
        return last - self.sent_step

    @property
    def max_wait(self) -> Optional[int]:
        """How long this record waited for its commit (step 7) in the worst
        node: the largest number of steps between its registration and its
        commit in one node. 0 — every node committed it at once."""
        if not self.committed_everywhere:
            return None
        return max(
            self.committed_steps[name] - self.registered_steps[name]
            for name in self.committed_steps
        )


class Observer:
    """Runs checks 1–4 and 6 after each event, checks 5 and 6 in :meth:`finish`.

    With ``strict=True`` (default) a failed check raises
    :class:`CheckFailed` at once; otherwise it is appended to
    :attr:`violations`.
    """

    def __init__(self, strict: bool = True) -> None:
        self.strict = strict
        self.violations: list[str] = []
        self._keys: dict[tuple[int, int], WaveId] = {}
        self._last_clock: dict[str, int] = {}
        #: vector clock of the latest event of every process, and of every
        #: SEND (needed when its messages are received)
        self._vc: dict[str, dict[str, int]] = {}
        self._send_vc: dict[EventRef, dict[str, int]] = {}
        #: number k of the first receipt of the marker of a wave, per node
        self._first_marker: dict[WaveId, dict[str, int]] = defaultdict(dict)
        self._wave_request: dict[WaveId, int] = {}
        self.metrics: dict[int, RequestMetrics] = {}
        #: after each step: the largest number of registered but uncommitted
        #: records over all nodes
        self.max_pending_by_step: list[int] = []
        #: the largest number of registered but uncommitted records per node
        self.max_pending_by_node: dict[str, int] = defaultdict(int)

    def _fail(self, message: str) -> None:
        if self.strict:
            raise CheckFailed(message)
        self.violations.append(message)

    # --- after every event ---------------------------------------------
    def after_event(self, event: Event, scheduler: "Scheduler") -> None:
        journal = scheduler.journal
        where = f"step {event.step}, {event.process} k={event.k}"

        # check 2: the clock strictly increases along every edge
        previous = self._last_clock.get(event.process)
        if previous is not None and not previous < event.clock:
            self._fail(f"check 2 ({where}): clock {event.clock} after {previous}")
        if event.kind is EventKind.RECEIVE:
            send = journal.get(event.trigger)
            if not send.clock < event.clock:
                self._fail(
                    f"check 2 ({where}): clock {event.clock} of the receive "
                    f"is not greater than {send.clock} of the send"
                )
        self._last_clock[event.process] = event.clock

        vc = self._vector_clock(event)

        if event.kind is EventKind.RECEIVE and event.msg_kind is MsgKind.WAVE:
            self._first_marker[event.wave].setdefault(event.process, event.k)

        if event.kind is EventKind.DO and event.record is not None:
            wave = event.wave
            # check 3: every other node's receipt of the marker causally
            # precedes the termination event
            missing = []
            for node in scheduler.nodes:
                if node.name == event.process:
                    continue
                k = self._first_marker[wave].get(node.name)
                if k is None or vc.get(node.name, 0) <= k:
                    missing.append(node.name)
            if missing:
                self._fail(
                    f"check 3 ({where}): wave {wave_str(wave)} terminates but the "
                    f"marker receipt of {', '.join(missing)} does not precede it"
                )
            # check 1: the keys of all records are distinct
            key = event.record.key
            if key in self._keys and self._keys[key] != wave:
                self._fail(f"check 1 ({where}): key {key} is used twice")
            self._keys[key] = wave

        # check 4: the replica of the node that acted vs all others (only
        # an event that commits something changes a replica)
        actor = next((n for n in scheduler.nodes if n.name == event.process), None)
        if actor is not None and event.committed:
            for other in scheduler.nodes:
                if other is actor:
                    continue
                a, b = actor.replica, other.replica
                shorter = min(len(a), len(b))
                if a[:shorter] != b[:shorter]:
                    self._fail(
                        f"check 4 ({where}): replicas of {actor.name} and "
                        f"{other.name} diverge"
                    )
            # check 6: the records of one initiator are in the order of tau
            self._check_tau_order(actor.replica, f"check 6 ({where}), {actor.name}")

        self._collect(event, scheduler)

    def _check_tau_order(self, replica: list[Record], where: str) -> None:
        last_tau: dict[int, int] = {}
        for record in replica:
            previous = last_tau.get(record.origin)
            if previous is not None and not previous < record.tau:
                self._fail(
                    f"{where}: record {record} follows a record of the same "
                    f"initiator with tau = {previous}"
                )
                return
            last_tau[record.origin] = record.tau

    def _vector_clock(self, event: Event) -> dict[str, int]:
        """Vector clock of ``event``: for every process, how many of its
        events lie in the causal past of ``event`` (``event`` included)."""
        vc = dict(self._vc.get(event.process, {}))
        if event.kind is EventKind.RECEIVE:
            for process, count in self._send_vc[event.trigger].items():
                if vc.get(process, 0) < count:
                    vc[process] = count
        vc[event.process] = event.k + 1
        self._vc[event.process] = vc
        if event.kind is EventKind.SEND:
            self._send_vc[event.ref] = vc
        return vc

    # --- metrics ---------------------------------------------------------
    def _metrics(self, request: int, scheduler: "Scheduler") -> RequestMetrics:
        if request not in self.metrics:
            self.metrics[request] = RequestMetrics(request, len(scheduler.nodes))
        return self.metrics[request]

    def _collect(self, event: Event, scheduler: "Scheduler") -> None:
        if event.is_client:
            m = self._metrics(event.request, scheduler)
            m.sent_step = event.step
            m.node = scheduler.request_node[event.request]
            m.data = event.data
        elif event.kind is EventKind.RECEIVE and event.msg_kind is MsgKind.REQUEST:
            m = self._metrics(event.request, scheduler)
            m.received_step = event.step
            m.wave = event.wave
            self._wave_request[event.wave] = event.request
        elif event.kind is EventKind.DO and event.wave in self._wave_request:
            m = self._metrics(self._wave_request[event.wave], scheduler)
            m.decide_step = event.step
            m.record = event.record
        if event.msg_kind is MsgKind.REGISTER and event.wave in self._wave_request:
            m = self._metrics(self._wave_request[event.wave], scheduler)
            # the first registration event of a node is when it registers
            # the record: its first receipt, or the initiator's own SEND
            m.registered_steps.setdefault(event.process, event.step)
            if event.kind is EventKind.SEND:
                m.registration_messages += len(event.receivers)
        if event.kind is EventKind.SEND and event.msg_kind in (MsgKind.WAVE, MsgKind.ECHO) \
                and event.wave in self._wave_request:
            m = self._metrics(self._wave_request[event.wave], scheduler)
            m.wave_messages += len(event.receivers)
        for record in event.committed:
            if record.wave in self._wave_request:
                m = self._metrics(self._wave_request[record.wave], scheduler)
                m.committed_steps[event.process] = event.step
        step_max = 0
        for node in scheduler.nodes:
            pending = len(node.pending)
            step_max = max(step_max, pending)
            self.max_pending_by_node[node.name] = max(
                self.max_pending_by_node[node.name], pending
            )
        self.max_pending_by_step.append(step_max)

    # --- the end of the run --------------------------------------------
    def finish(self, scheduler: "Scheduler") -> None:
        """Checks 5 and 6 at the end of the run and the final metrics."""
        nodes = scheduler.nodes
        n_requests = len(scheduler.requests)
        reference = nodes[0].replica
        for node in nodes:
            if node.replica != reference:
                self._fail(
                    f"check 5: replica of {node.name} differs from that of {nodes[0].name}"
                )
            if node.pending:
                self._fail(f"check 5: {node.name} has uncommitted records")
        keys = [r.key for r in reference]
        if keys != sorted(keys):
            self._fail("check 5: the replica is not ordered by keys")
        requested = {(m.wave, m.data) for m in self.metrics.values()}
        if len(reference) != n_requests or {(r.wave, r.data) for r in reference} != requested:
            self._fail(
                f"check 5: the replica holds {len(reference)} records "
                f"for {n_requests} requests"
            )
        self._check_tau_order(reference, "check 6 (end of the run)")
        for m in self.metrics.values():
            last = m.all_committed_step
            if m.sent_step is not None and last is not None:
                m.max_pending = max(self.max_pending_by_step[m.sent_step:last + 1])
