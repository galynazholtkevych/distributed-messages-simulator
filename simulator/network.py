"""Network: the graph structure and the processes' mailboxes.

The module contains:

- :class:`Message` — a simple message exchanged between processes;
- :class:`ReceiveMode` — the message retrieval mode (FIFO / RANDOM);
- :class:`Network` — the graph of processes together with their mailboxes.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Optional


@dataclass
class Message:
    """A message exchanged between processes.

    Attributes:
        sender: identifier of the sending process;
        receiver: identifier of the receiving process;
        kind: message type, e.g. ``"FLOOD"``, ``"WAVE"``, ``"ECHO"``;
        payload: arbitrary additional message data.
    """

    sender: str
    receiver: str
    kind: str
    payload: Any = None


class ReceiveMode(Enum):
    """Mode of taking a message out of a mailbox."""

    FIFO = auto()    # the message is taken from the head of the list
    RANDOM = auto()  # the message index is chosen at random


class Network:
    """The graph of processes together with their mailboxes.

    The internal structure matches the description in ``Task.MD`` exactly::

        {
            processId: {
                "neighbors": [processId, ...],
                "mailbox":   [Message, ...],
            },
            ...
        }

    Network itself is responsible for filling the mailboxes (the :meth:`send`
    method), while the owning process takes messages out via :meth:`receive`.
    """

    def __init__(
        self,
        topology: dict[str, list[str]],
        rng: Optional[random.Random] = None,
    ) -> None:
        """Builds the network from an adjacency description ``{pid: [neighbors]}``.

        Args:
            topology: adjacency dictionary; the key is a process identifier,
                the value is the list of its neighbors' identifiers.
            rng: random number generator shared by the whole simulation
                (used in ``RANDOM`` mode). If not given, a private one is
                created.
        """
        self.rng = rng if rng is not None else random.Random()
        self._nodes: dict[str, dict[str, Any]] = {
            pid: {"neighbors": list(neighbors), "mailbox": []}
            for pid, neighbors in topology.items()
        }

    def pids(self) -> list[str]:
        """The identifiers of all processes in the network."""
        return list(self._nodes.keys())

    def neighbors(self, pid: str) -> list[str]:
        """The list of neighbors of process ``pid``."""
        return list(self._nodes[pid]["neighbors"])

    def send(self, message: Message) -> None:
        """Appends the message to the **tail** of the receiver's mailbox."""
        self._nodes[message.receiver]["mailbox"].append(message)

    def receive(self, pid: str, mode: ReceiveMode = ReceiveMode.FIFO) -> Message:
        """Removes and returns one message from the mailbox of process ``pid``.

        ``FIFO`` — from the head of the list; ``RANDOM`` — at a random index.
        May only be called when the mailbox is non-empty (cf.
        :meth:`are_messages_for_me`).
        """
        mailbox: list[Message] = self._nodes[pid]["mailbox"]
        if not mailbox:
            raise IndexError(f"Mailbox of process {pid!r} is empty")
        if mode is ReceiveMode.FIFO:
            return mailbox.pop(0)
        index = self.rng.randrange(len(mailbox))
        return mailbox.pop(index)

    def are_messages_for_me(self, pid: str) -> bool:
        """Whether there is at least one message in process ``pid``'s mailbox."""
        return len(self._nodes[pid]["mailbox"]) > 0

    def mailbox_size(self, pid: str) -> int:
        """The number of messages in a process's mailbox (handy for tests)."""
        return len(self._nodes[pid]["mailbox"])
