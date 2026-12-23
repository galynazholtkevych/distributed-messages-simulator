"""Measured quantities of a run, computed from its event journal alone.

The measurement only observes: it is called after the run, reads the
journal and never touches the nodes, the network, the scheduler or the
random generator, so it cannot change the run. Everything is rebuilt from
the events, so the same code serves runs with faults, where the state of a
stopped node may be lost but its events stay in the journal.

Time is counted in scheduler steps: one event — one step, client events
included. ``step`` below is the number of the scheduler step of an event.

What the journal gives:

* a wave starts with the RECEIVE of a client request at its initiator
  (step 3 of the method);
* a wave terminates with the DO event of its initiator that carries the
  record with the final mark ``t`` (step 5);
* a node takes part in a wave from its first RECEIVE of a message of the
  wave (WAVE or ECHO) or, for the initiator, from the request;
* a node registers a record at its first REGISTER event for the wave: the
  first receipt or, for the initiator, the SEND of its own registration;
* commits are the ``committed`` records of the events, in order; the
  replica of a node is the sequence of its commits.

Quantities (numbers as in the task of the experiments, chapter 3):

1. steps from the receipt of the request to the termination of its wave
   (per request);
2. steps from the receipt of the request to the commit of its record in
   every replica — the step of the last of those commits (per request);
3. waves not terminated / waves started;
4. the largest number of registered but uncommitted records in a node over
   the run (counted after every event);
5. the number of positions at which two replicas hold different records, at
   the end of the run, the largest over all pairs; positions are compared
   within the shorter replica (the difference of lengths is quantity 6);
6. the number of records a replica misses compared with the longest one, at
   the end of the run, the largest over the nodes;
7. the number of values of the scale ℕ × P between the keys of adjacent
   records of a replica: for keys (t1, id1) < (t2, id2) it is
   (t2 − t1)·n + (id2 − id1) − 1, where id is the node number 0..n − 1 (for
   every pair of adjacent records of every replica);
8. the position of a record among the records with the same final mark t
   (positions from 1 in the order of the key, i.e. of id), over all records
   that got a final mark (DO events), committed or not.

Additionally: the nodes that at the end of the run took part in a wave whose
registration they have not got (they cannot commit, step 7).

For runs with a stopped node (simulator/faults.py) also: the registered but
uncommitted records at the end of the run (the largest number in a node
after the last event), and the requests grouped by the moment the client
sent them — before the stop, while the node was stopped, after its restart
(:func:`request_phases`). A request the client sent but no node received
was lost (its addressee was stopped); no wave started for it.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from typing import Iterable, Optional, Sequence

from simulator.events import Event, EventKind, MsgKind, Record, WaveId


@dataclass
class RequestMeasure:
    """Quantities 1, 2 and 8 of one client request."""

    request: int                       # index of the client request
    sent_step: Optional[int] = None    # the client's SEND
    initiator: Optional[int] = None    # node that received it
    wave: Optional[WaveId] = None
    record: Optional[Record] = None    # None — the wave did not terminate
    received_step: Optional[int] = None
    decide_step: Optional[int] = None
    #: step of the commit of the record, per node
    commit_steps: dict[int, int] = field(default_factory=dict)
    #: quantity 8: position (from 1) among the records with the same t and
    #: the number of those records; None — no final mark
    position_at_t: Optional[int] = None
    records_at_t: Optional[int] = None

    @property
    def lost(self) -> bool:
        """The client sent the request, but no node received it."""
        return self.sent_step is not None and self.received_step is None

    @property
    def steps_to_wave_end(self) -> Optional[int]:
        """Quantity 1; None if the wave did not terminate."""
        if self.received_step is None or self.decide_step is None:
            return None
        return self.decide_step - self.received_step

    def steps_to_commit_all(self, n_nodes: int) -> Optional[int]:
        """Quantity 2; None unless every one of ``n_nodes`` committed it."""
        if self.received_step is None or len(self.commit_steps) < n_nodes:
            return None
        return max(self.commit_steps.values()) - self.received_step


@dataclass
class RunMeasure:
    """All quantities of one run."""

    n_nodes: int
    events: int
    requests: list[RequestMeasure]
    waves_started: int                 # quantity 3
    waves_unfinished: int              # quantity 3
    max_pending: int                   # quantity 4
    max_divergent_positions: int       # quantity 5
    max_missing_records: int           # quantity 6
    key_gaps: list[int]                # quantity 7, every pair of every replica
    distinct_gap_pairs: int            # quantity 7: different pairs of keys
    nodes_without_registration: int    # additional
    #: rebuilt from the journal (for cross-checks with the nodes' state)
    replicas: dict[int, list[Record]]
    participated: dict[int, set[WaveId]]
    registered: dict[int, set[WaveId]]
    max_pending_by_node: dict[int, int]
    #: registered but uncommitted records of every node after the last event
    pending_at_end_by_node: dict[int, int]

    @property
    def pending_at_end(self) -> int:
        """The largest number of registered but uncommitted records in a
        node at the end of the run."""
        return max(self.pending_at_end_by_node.values(), default=0)

    def requests_not_committed_everywhere(self) -> int:
        """Received requests whose record is not committed in every replica."""
        return sum(1 for q in self.requests
                   if q.received_step is not None
                   and q.steps_to_commit_all(self.n_nodes) is None)

    @property
    def unfinished_share(self) -> float:
        return self.waves_unfinished / self.waves_started if self.waves_started else 0.0

    @property
    def nodes_without_registration_share(self) -> float:
        return self.nodes_without_registration / self.n_nodes


# --- quantities 5-8 on given data ---------------------------------------
def divergent_positions(a: Sequence[Record], b: Sequence[Record]) -> int:
    """Positions (within the shorter replica) where ``a`` and ``b`` differ."""
    return sum(1 for x, y in zip(a, b) if x != y)


def max_divergent_positions(replicas: Iterable[Sequence[Record]]) -> int:
    """Quantity 5: the largest :func:`divergent_positions` over all pairs."""
    return max((divergent_positions(a, b) for a, b in combinations(list(replicas), 2)),
               default=0)


def max_missing_records(replicas: Iterable[Sequence[Record]]) -> int:
    """Quantity 6: how many records the shortest replica misses compared
    with the longest one."""
    lengths = [len(r) for r in replicas]
    return max(lengths) - min(lengths) if lengths else 0


def key_gap(first: tuple[int, int], second: tuple[int, int], n: int) -> int:
    """Quantity 7 for two keys: values of ℕ × P strictly between them."""
    (t1, id1), (t2, id2) = first, second
    return (t2 - t1) * n + (id2 - id1) - 1


def key_gaps(replica: Sequence[Record], n: int) -> list[int]:
    """Quantity 7 for every pair of adjacent records of ``replica``."""
    return [key_gap(a.key, b.key, n) for a, b in zip(replica, replica[1:])]


def positions_at_t(records: Iterable[Record]) -> dict[Record, tuple[int, int]]:
    """Quantity 8: for every record, its position (from 1, in the order of
    the key) among the records with the same t, and their number."""
    by_t: dict[int, list[Record]] = defaultdict(list)
    for record in records:
        by_t[record.t].append(record)
    result = {}
    for same in by_t.values():
        same.sort(key=lambda r: r.key)
        for position, record in enumerate(same, start=1):
            result[record] = (position, len(same))
    return result


# --- the whole run ------------------------------------------------------
def _pid(event: Event) -> int:
    return int(event.process[1:])


def measure(journal: Sequence[Event], n_nodes: int) -> RunMeasure:
    """Computes all quantities of a run from its journal.

    ``n_nodes`` is the number of nodes of the graph (ids 0..n − 1).
    """
    requests: dict[int, RequestMeasure] = {}
    by_wave: dict[WaveId, RequestMeasure] = {}
    replicas: dict[int, list[Record]] = {p: [] for p in range(n_nodes)}
    participated: dict[int, set[WaveId]] = {p: set() for p in range(n_nodes)}
    registered: dict[int, set[WaveId]] = {p: set() for p in range(n_nodes)}
    pending: dict[int, set[Record]] = {p: set() for p in range(n_nodes)}
    max_pending_by_node = {p: 0 for p in range(n_nodes)}
    decided: list[Record] = []

    for event in journal:
        if event.is_client:
            requests.setdefault(event.request, RequestMeasure(event.request)).sent_step = event.step
            continue
        p = _pid(event)
        if event.kind is EventKind.RECEIVE and event.msg_kind is MsgKind.REQUEST:
            m = requests.setdefault(event.request, RequestMeasure(event.request))
            m.initiator, m.wave, m.received_step = p, event.wave, event.step
            by_wave[event.wave] = m
            participated[p].add(event.wave)
        elif event.kind is EventKind.RECEIVE and event.msg_kind in (MsgKind.WAVE, MsgKind.ECHO):
            participated[p].add(event.wave)
        elif event.kind is EventKind.DO and event.record is not None:
            decided.append(event.record)
            m = by_wave.get(event.wave)
            if m is not None:
                m.record, m.decide_step = event.record, event.step
        if event.msg_kind is MsgKind.REGISTER and event.record.wave not in registered[p]:
            registered[p].add(event.record.wave)
            pending[p].add(event.record)
        for record in event.committed:
            pending[p].discard(record)
            replicas[p].append(record)
            m = by_wave.get(record.wave)
            if m is not None:
                m.commit_steps[p] = event.step
        max_pending_by_node[p] = max(max_pending_by_node[p], len(pending[p]))

    for record, (position, count) in positions_at_t(decided).items():
        m = by_wave.get(record.wave)
        if m is not None:
            m.position_at_t, m.records_at_t = position, count

    gaps: list[int] = []
    pairs: set[tuple[tuple[int, int], tuple[int, int]]] = set()
    for replica in replicas.values():
        gaps += key_gaps(replica, n_nodes)
        pairs.update((a.key, b.key) for a, b in zip(replica, replica[1:]))

    started = len(by_wave)
    return RunMeasure(
        n_nodes=n_nodes,
        events=len(journal),
        requests=[requests[i] for i in sorted(requests)],
        waves_started=started,
        waves_unfinished=started - sum(m.decide_step is not None for m in by_wave.values()),
        max_pending=max(max_pending_by_node.values(), default=0),
        max_divergent_positions=max_divergent_positions(replicas.values()),
        max_missing_records=max_missing_records(replicas.values()),
        key_gaps=gaps,
        distinct_gap_pairs=len(pairs),
        nodes_without_registration=sum(
            1 for p in range(n_nodes) if participated[p] - registered[p]
        ),
        replicas=replicas,
        participated=participated,
        registered=registered,
        max_pending_by_node=max_pending_by_node,
        pending_at_end_by_node={p: len(pending[p]) for p in range(n_nodes)},
    )


PHASES = ("before", "during", "after")


def phase(step: int, stop_step: Optional[int], restart_step: Optional[int]) -> str:
    """When a step lies relative to a stop: "before" it, "during" it (the
    node was stopped) or "after" the restart. ``stop_step`` and
    ``restart_step`` are the steps before which the node stopped and
    restarted; no stop — "before"."""
    if stop_step is None or step < stop_step:
        return "before"
    if restart_step is None or step < restart_step:
        return "during"
    return "after"


def request_phases(m: RunMeasure, stop_step: Optional[int],
                   restart_step: Optional[int]) -> dict[str, dict[str, int]]:
    """Requests by the moment the client sent them: for every phase, how
    many were sent, lost, received by a node, how many of their waves
    terminated and how many records were committed in every replica."""
    result = {p: {"sent": 0, "lost": 0, "received": 0, "terminated": 0,
                  "committed_everywhere": 0} for p in PHASES}
    for q in m.requests:
        if q.sent_step is None:
            continue
        row = result[phase(q.sent_step, stop_step, restart_step)]
        row["sent"] += 1
        row["lost"] += q.lost
        row["received"] += q.received_step is not None
        row["terminated"] += q.decide_step is not None
        row["committed_everywhere"] += q.steps_to_commit_all(m.n_nodes) is not None
    return result


__all__ = [
    "RequestMeasure", "RunMeasure", "divergent_positions", "key_gap", "key_gaps",
    "max_divergent_positions", "max_missing_records", "measure", "phase",
    "positions_at_t", "request_phases", "PHASES",
]
