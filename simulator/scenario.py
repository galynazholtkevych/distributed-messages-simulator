"""Scenarios: when the clients send their requests and to which nodes.

Every request is sent by a separate client ``c0``, ``c1``, ...; sending is
the client's only event (Lamport clock 0). A request becomes *due*

- not earlier than a scheduler step (``at_step``), and/or
- once a condition on the event journal holds (``after``), e.g. "after p0
  committed a record". The condition reads only the public journal, never
  the state of the nodes.

One scheduler step is one event, so steps pass only while some process acts.
If every node is idle and a request is still waiting for its step, no step
can come by itself: the scheduler sends the waiting request with the
smallest ``at_step`` at once. Requests that are due together are sent in the
order of ``at_step``, then in the order of the scenario.

The addressee is a given node or, if ``node`` is ``None``, a node chosen at
random by the scheduler.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

from simulator.events import Journal, node_name

Condition = Callable[[Journal], bool]


@dataclass
class ClientRequest:
    """One request to write.

    Attributes:
        node: identifier of the addressee node; ``None`` — chosen at random;
        at_step: the request is due not earlier than this scheduler step;
        after: the request is due once this condition on the journal holds;
        data: the data ``d``; by default ``d<i>`` where ``i`` is the index
            of the request in the scenario.
    """

    node: Optional[int] = None
    at_step: Optional[int] = 0
    after: Optional[Condition] = None
    data: Optional[str] = None

    def is_due(self, step: int, journal: Journal) -> bool:
        if self.after is not None and not self.after(journal):
            return False
        return self.at_step is None or step >= self.at_step


class after_commit_by:
    """Condition: node ``pid`` has committed at least one record.

    It reads only the events added to the journal since its previous call,
    so checking it after every step stays cheap in long runs.
    """

    def __init__(self, pid: int) -> None:
        self.name = node_name(pid)
        self._journal: Optional[Journal] = None
        self._seen = 0
        self._holds = False

    def __call__(self, journal: Journal) -> bool:
        if journal is not self._journal:  # a new run: start over
            self._journal, self._seen, self._holds = journal, 0, False
        if not self._holds:
            new = journal[self._seen:]
            self._seen = len(journal)
            self._holds = any(e.process == self.name and e.committed for e in new)
        return self._holds


def simultaneous(*nodes: Optional[int]) -> list[ClientRequest]:
    """Requests to the given nodes, all due at step 0."""
    return [ClientRequest(node=n, at_step=0) for n in nodes]
