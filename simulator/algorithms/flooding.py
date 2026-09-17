"""The Flooding algorithm (broadcast).

The initiator sends a ``FLOOD`` message to all its neighbors, which forward it
further on, until the message reaches every process of a connected graph.
"""
from __future__ import annotations

from simulator.network import Message, ReceiveMode
from simulator.process import Process, ProcessStep

FLOOD = "FLOOD"


class FloodingProcess(Process):
    """A local process of the flooding algorithm.

    - The **initiator** sends ``FLOOD`` to all its neighbors (one message per
      step) and finishes afterwards.
    - A **non-initiator** waits for the first ``FLOOD``: it marks itself
      ``informed`` and forwards the message to all neighbors except the
      sender. Repeated ``FLOOD`` messages are simply read and ignored (the
      ``receive`` step is still registered).

    Termination: all processes are ``informed`` and all mailboxes are empty →
    all processes are unready → the scheduler stops.
    """

    def __init__(
        self,
        pid: str,
        network,
        is_initiator: bool = False,
        receive_mode: ReceiveMode = ReceiveMode.FIFO,
    ) -> None:
        super().__init__(pid, network, is_initiator, receive_mode)
        self.informed = is_initiator
        # the initiator immediately has something to send — to all neighbors
        self.to_send: list[str] = list(self.neighbors) if is_initiator else []

    def next_step_kind(self) -> ProcessStep:
        if self.done:
            return ProcessStep.DONE
        if self.to_send:
            return ProcessStep.SEND
        return ProcessStep.RECEIVE

    def _run_step(self) -> dict:
        if self.to_send:
            return self._send_next()
        return self._receive_one()

    def _send_next(self) -> dict:
        target = self.to_send.pop(0)
        self.network.send(Message(self.pid, target, FLOOD))
        details = f"{self.pid} -> {target}: {FLOOD}"
        if self.is_initiator and not self.to_send:
            # the initiator has sent everything — it finishes
            self.done = True
            details += " (initiator finished the broadcast)"
        return self._event(ProcessStep.SEND, details)

    def _receive_one(self) -> dict:
        message = self.network.receive(self.pid, self.receive_mode)
        if not self.informed:
            self.informed = True
            # forward to all neighbors except the one we first heard it from
            self.to_send = [n for n in self.neighbors if n != message.sender]
            details = f"{self.pid} <- {message.sender}: {FLOOD} (first, informed)"
        else:
            details = f"{self.pid} <- {message.sender}: {FLOOD} (duplicate, ignored)"
        return self._event(ProcessStep.RECEIVE, details)
