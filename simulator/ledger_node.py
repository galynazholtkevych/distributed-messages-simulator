"""A node of the distributed ledger: the local algorithm of the method.

Notation: ``tau`` — the number of a request among the requests that came to
this node (0, 1, 2, ... without gaps); ``id`` — the initiator's identifier;
``d`` — the request data. The wave marker is ``(tau, id, d)``, the wave
identifier is ``(tau, id)``. A ledger record is ``(t, tau, id, d)``; its key
is ``(t, id)``, ordered lexicographically.

Steps of the local algorithm of node ``q``:

1. wait for the next event;
2. dispatch: a client request — step 3; a wave message (WAVE or ECHO) —
   step 4; the initiator got a message of its wave (WAVE or ECHO) from
   every neighbor — step 5; a registration message — step 6;
3. start an echo wave with the marker ``(tau, q, d)``: the next event is one
   SEND of WAVE to all neighbors; add the wave to the waves it took part in;
4. echo wave (separately for every wave; Tel, 2000, algorithm 6.5): the
   first message of a wave defines the parent, the node joins the wave and
   its next event sends WAVE to all neighbors except the parent (if any);
   once a message of the wave came from every neighbor, the node sends ECHO
   to the parent;
5. the termination of the wave is a separate DO event of the initiator; the
   final mark ``t`` is the Lamport clock of that event. The next event (SEND)
   sends the registration ``(t, tau, q, d)`` to all neighbors; the record is
   registered and step 7 is performed (as part of that SEND event).
   The terminations of the node's own waves happen in the order of ``tau``:
   the DO of wave ``tau`` comes not earlier than the DO of wave ``tau - 1``.
   If the echo of wave ``tau`` is complete while wave ``tau - 1`` has not
   terminated yet, the termination is deferred (a deferred termination does
   not make the node ready); right after the SEND of the registration of
   wave ``tau - 1`` the next event of the node is the DO of wave ``tau``.
   So the keys of the node's records grow with ``tau``;
6. a registration message received for the first time: register the record,
   forward it with the next event to all neighbors except the sender
   (flooding), perform step 7; a repeated one — nothing (the RECEIVE event
   is still journaled);
7. commit: while the node has received or sent the registration of every
   wave it took part in and has registered but uncommitted records — commit
   the one with the smallest key. Commit is part of the current event.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from simulator.events import EventKind, MsgKind, Record, WaveId, node_name, wave_str
from simulator.network import Message, Network
from simulator.process import Action, Outcome, Process


@dataclass
class EchoState:
    """State of the echo algorithm of one node in one wave."""

    parent: Optional[int]   # None for the initiator
    received: int = 0       # messages of the wave received so far
    finished: bool = False  # ECHO sent (or, for the initiator, decided)


def _names(pids) -> str:
    return ", ".join(node_name(p) for p in pids)


class LedgerNode(Process):
    """A node: Lamport clock, a replica of the ledger and the method's steps."""

    def __init__(self, pid: int, network: Network) -> None:
        super().__init__(pid, network)
        self.next_tau = 0
        #: tau of the own wave whose termination comes next (step 5)
        self.next_decide = 0
        #: own waves (by tau) whose echo is complete but whose termination
        #: waits for the termination of the previous own wave
        self.deferred: set[int] = set()
        #: the replica: committed records in the order of commit
        self.replica: list[Record] = []
        #: registered but not yet committed records
        self.pending: set[Record] = set()
        #: waves the node took part in (its own included)
        self.participated: set[WaveId] = set()
        #: echo state of every wave, by (tau, id)
        self.waves: dict[WaveId, EchoState] = {}
        #: data of every wave the node took part in (from the marker)
        self.wave_data: dict[WaveId, str] = {}
        #: waves whose registration the node has already received or sent;
        #: a received one is added in the RECEIVE event itself, before it is
        #: forwarded (the forward, if any, is the node's next event)
        self.registered: set[WaveId] = set()

    # --- step 2: dispatch of a received message ------------------------
    def on_receive(self, message: Message) -> Outcome:
        if message.kind is MsgKind.REQUEST:
            return self._on_request(message)
        if message.kind in (MsgKind.WAVE, MsgKind.ECHO):
            return Outcome(self._on_wave_message(message))
        if message.kind is MsgKind.REGISTER:
            return self._on_registration(message)
        raise ValueError(f"unknown message kind {message.kind}")

    # --- step 3: a client request ---------------------------------------
    def _on_request(self, message: Message) -> Outcome:
        wave = (self.next_tau, self.pid)
        self.next_tau += 1
        self.participated.add(wave)
        self.waves[wave] = EchoState(parent=None)
        self.wave_data[wave] = message.data
        self.actions.append(Action(
            EventKind.SEND, MsgKind.WAVE, tuple(self.neighbors),
            wave=wave, data=message.data,
        ))
        return Outcome(f"{self.name} receives a request to write {message.data}", wave=wave)

    # --- step 4: echo wave ----------------------------------------------
    def _on_wave_message(self, message: Message) -> str:
        wave = message.wave
        what = "the marker" if message.kind is MsgKind.WAVE else "the echo"
        description = f"{self.name} receives {what} {wave_str(wave)} from {message.sender}"
        state = self.waves.get(wave)
        if state is None:
            # the first message of the wave defines the parent
            state = EchoState(parent=message.src)
            self.waves[wave] = state
            self.participated.add(wave)
            self.wave_data[wave] = message.data
            others = tuple(n for n in self.neighbors if n != message.src)
            if others:
                self.actions.append(Action(
                    EventKind.SEND, MsgKind.WAVE, others,
                    wave=wave, data=message.data,
                ))
        state.received += 1
        if state.received == len(self.neighbors):
            # ``finished`` is set when the queued action is performed
            if state.parent is None:
                # step 5 follows: the initiator decides in a separate DO event,
                # but only after the termination of its previous wave
                if self.may_decide(wave[0]):
                    self.actions.append(Action(EventKind.DO, wave=wave))
                else:
                    self.deferred.add(wave[0])
                    previous = wave_str((self.next_decide, self.pid))
                    description += f" (termination waits for {previous})"
            else:
                self.actions.append(Action(
                    EventKind.SEND, MsgKind.ECHO, (state.parent,), wave=wave,
                ))
        return description

    # --- step 5: termination of the own wave ---------------------------
    def may_decide(self, tau: int) -> bool:
        """Whether own wave ``tau`` may terminate now: all own waves with a
        smaller ``tau`` have terminated."""
        return tau == self.next_decide

    def final_mark(self) -> int:
        """The final mark t: the Lamport clock of the termination event."""
        return self.clock

    def on_do(self, action: Action) -> Outcome:
        wave = action.wave
        self.waves[wave].finished = True
        self.next_decide = max(self.next_decide, wave[0] + 1)
        record = Record(self.final_mark(), wave[0], self.pid, self.wave_data[wave])
        action.record = record
        self.actions.append(Action(
            EventKind.SEND, MsgKind.REGISTER, tuple(self.neighbors),
            wave=wave, record=record,
        ))
        return Outcome(f"{self.name} decides: t = {record.t} for {wave_str(wave)}")

    def on_sent(self, action: Action) -> Outcome:
        to = _names(action.receivers)
        committed: tuple[Record, ...] = ()
        if action.msg_kind is MsgKind.WAVE:
            description = f"{self.name} sends the marker {wave_str(action.wave)} to {to}"
        elif action.msg_kind is MsgKind.ECHO:
            self.waves[action.wave].finished = True
            description = f"{self.name} sends the echo {wave_str(action.wave)} to {to}"
        else:
            record = action.record
            if record.origin == self.pid and record.wave not in self.registered:
                # step 5: the own registration has just been sent
                description = f"{self.name} sends the registration {record} to {to}"
                self.registered.add(record.wave)
                self.pending.add(record)
                committed = self._commit()
                if self.next_decide in self.deferred:
                    # step 5: the deferred termination of the next own wave
                    self.deferred.remove(self.next_decide)
                    self.actions.append(Action(
                        EventKind.DO, wave=(self.next_decide, self.pid),
                    ))
            else:
                description = f"{self.name} forwards the registration {record} to {to}"
        return Outcome(description, committed)

    # --- step 6: a registration message --------------------------------
    def _on_registration(self, message: Message) -> Outcome:
        record = message.record
        description = (
            f"{self.name} receives the registration {record} from {message.sender}"
        )
        if record.wave in self.registered:
            return Outcome(description + " (repeated)")
        self.registered.add(record.wave)
        self.pending.add(record)
        others = tuple(n for n in self.neighbors if n != message.src)
        if others:
            self.actions.append(Action(
                EventKind.SEND, MsgKind.REGISTER, others,
                wave=record.wave, record=record,
            ))
        return Outcome(description, self._commit())

    # --- step 7: commit -------------------------------------------------
    def can_commit(self) -> bool:
        """The registration of every wave the node took part in is known."""
        return self.participated <= self.registered

    def _commit(self) -> tuple[Record, ...]:
        committed: list[Record] = []
        while self.pending and self.can_commit():
            record = min(self.pending, key=lambda r: r.key)
            self.pending.remove(record)
            self.replica.append(record)
            committed.append(record)
        return tuple(committed)
