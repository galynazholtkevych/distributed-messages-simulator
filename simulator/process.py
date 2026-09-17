"""Base (abstract) class of a local process of a distributed algorithm."""
from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum, auto

from simulator.network import Network, ReceiveMode


class ProcessStep(Enum):
    """The kind of the process's next step."""

    INTERNAL = auto()  # internal action
    SEND = auto()      # sending a message
    RECEIVE = auto()   # receiving a message
    DONE = auto()      # the process has finished for good


class Process(ABC):
    """An abstract local process of an algorithm.

    Every process has a ``ready`` / ``unready`` status (the :attr:`ready`
    field). The rule (section *Process* in ``Task.MD``):

    - **ready** — if the next step is an internal action, a send, or a
      receive provided the mailbox is non-empty;
    - **unready** — if the next step is a receive and the mailbox is empty.

    On initialization ``ready`` is set for the initiator processes only.

    Subclasses (concrete algorithms) implement two template methods:
    :meth:`next_step_kind` (which step comes next) and :meth:`_run_step`
    (performing the current step).
    """

    def __init__(
        self,
        pid: str,
        network: Network,
        is_initiator: bool = False,
        receive_mode: ReceiveMode = ReceiveMode.FIFO,
    ) -> None:
        self.pid = pid
        self.network = network
        self.is_initiator = is_initiator
        self.receive_mode = receive_mode
        self.neighbors = network.neighbors(pid)
        self.degree = len(self.neighbors)
        self.done = False
        # on initialization the ready status is given to initiators only
        self.ready = is_initiator

    # --- status management --------------------------------------------
    def refresh_status(self) -> None:
        """Recomputes :attr:`ready` from the kind of the next step.

        Implements both status transitions from ``Task.MD``:

        - ``ready -> unready`` — when the next step is a receive and the
          mailbox is empty (or the process has already finished);
        - ``unready -> ready`` — ``self.ready = are_messages_for_me(pid)``
          for a receive step (becomes ready only if there is mail).

        The method is called by the scheduler at the start of every cycle
        and by the process itself at the end of every step.
        """
        kind = self.next_step_kind()
        if kind is ProcessStep.DONE:
            self.ready = False
        elif kind is ProcessStep.RECEIVE:
            self.ready = self.network.are_messages_for_me(self.pid)
        else:  # INTERNAL or SEND — such a step can always be performed
            self.ready = True

    # --- performing a step ---------------------------------------------
    def step(self) -> dict:
        """Performs one step of the process and returns the event description.

        At the end of the step the status is recomputed (``ready -> unready``
        if needed), after which the event is returned to the scheduler for
        registration.
        """
        event = self._run_step()
        self.refresh_status()
        return event

    def _event(self, kind: ProcessStep, details: str) -> dict:
        """Builds the event dictionary (the step number is added by Scheduler)."""
        return {"pid": self.pid, "action": kind.name.lower(), "details": details}

    # --- template methods (implemented by subclasses) ------------------
    @abstractmethod
    def next_step_kind(self) -> ProcessStep:
        """The kind of the process's next step (depends on the algorithm state)."""

    @abstractmethod
    def _run_step(self) -> dict:
        """Performs the current step of the algorithm and returns the event."""
