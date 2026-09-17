"""The Echo algorithm (a wave algorithm).

The initiator starts a ``WAVE`` that spreads through the graph and comes back
to it as an ``ECHO``, which makes it possible to detect termination of the
algorithm. Every process sends exactly one message to each neighbor, so the
initiator receives one message from each of its neighbors and performs
``decide``.
"""
from __future__ import annotations

from simulator.network import Message, ReceiveMode
from simulator.process import Process, ProcessStep

WAVE = "WAVE"
ECHO = "ECHO"


class EchoProcess(Process):
    """A local process of the Echo wave algorithm.

    - The **initiator** sends ``WAVE`` to all its neighbors; then it receives
      messages, counting the replies; once it has received one from **each**
      neighbor it performs the internal action ``decide`` and becomes unready
      for good.
    - A **non-initiator**: the first message received determines its
      ``parent``; then it sends ``WAVE`` to all neighbors except the parent;
      once it has received a message from every neighbor it sends ``ECHO`` to
      the parent and finishes.
    """

    def __init__(
        self,
        pid: str,
        network,
        is_initiator: bool = False,
        receive_mode: ReceiveMode = ReceiveMode.FIFO,
    ) -> None:
        super().__init__(pid, network, is_initiator, receive_mode)
        self.received_count = 0
        # the initiator is the root of the tree (its own "parent"); a
        # non-initiator does not know its parent yet
        self.parent = self.pid if is_initiator else None
        # the initiator immediately sends the wave to all neighbors
        self.to_send: list[str] = list(self.neighbors) if is_initiator else []

    def next_step_kind(self) -> ProcessStep:
        if self.done:
            return ProcessStep.DONE
        if self.to_send:
            return ProcessStep.SEND
        if self.received_count == self.degree:
            # the wave has been fully gathered — the final step
            return ProcessStep.INTERNAL if self.is_initiator else ProcessStep.SEND
        return ProcessStep.RECEIVE

    def _run_step(self) -> dict:
        if self.to_send:
            return self._send_wave()
        if self.received_count == self.degree:
            return self._complete()
        return self._receive_one()

    def _send_wave(self) -> dict:
        target = self.to_send.pop(0)
        self.network.send(Message(self.pid, target, WAVE))
        return self._event(ProcessStep.SEND, f"{self.pid} -> {target}: {WAVE}")

    def _receive_one(self) -> dict:
        message = self.network.receive(self.pid, self.receive_mode)
        self.received_count += 1
        if self.parent is None:
            # the first message determines the parent
            self.parent = message.sender
            self.to_send = [n for n in self.neighbors if n != self.parent]
            details = (
                f"{self.pid} <- {message.sender}: {message.kind} "
                f"(first, parent={self.parent})"
            )
        else:
            details = (
                f"{self.pid} <- {message.sender}: {message.kind} "
                f"({self.received_count}/{self.degree})"
            )
        return self._event(ProcessStep.RECEIVE, details)

    def _complete(self) -> dict:
        self.done = True
        if self.is_initiator:
            # the wave has come back to the initiator — record the termination
            return self._event(
                ProcessStep.INTERNAL,
                f"{self.pid}: decide (the wave has returned, algorithm finished)",
            )
        # a non-initiator sends the reply to its parent and finishes
        self.network.send(Message(self.pid, self.parent, ECHO))
        return self._event(
            ProcessStep.SEND, f"{self.pid} -> {self.parent}: {ECHO} (to the parent)"
        )
