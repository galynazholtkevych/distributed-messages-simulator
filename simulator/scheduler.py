"""Scheduler — a linear simulation of a distributed algorithm's execution."""
from __future__ import annotations

import random
from typing import Iterable, Optional

from simulator.network import Network
from simulator.process import Process


class Scheduler:
    """Drives the simulation and works cyclically (section *Scheduler* in ``Task.MD``).

    Every cycle:

    1. refresh the processes' statuses (``unready -> ready`` if mail arrived);
    2. collect the processes with the ``ready`` status;
    3. if there are none — stop the simulation (all processes are unready);
    4. pick one ready process at random;
    5. perform its step and append the event to the event log;
    6. go back to the start of the cycle.

    The :attr:`max_steps` field is a safeguard against an infinite loop.
    """

    def __init__(
        self,
        processes: Iterable[Process],
        network: Network,
        rng: Optional[random.Random] = None,
        max_steps: int = 10_000,
        verbose: bool = False,
    ) -> None:
        self.processes = list(processes)
        self.network = network
        self.rng = rng if rng is not None else random.Random()
        self.max_steps = max_steps
        self.verbose = verbose
        self.event_log: list[dict] = []
        self.finished_reason: Optional[str] = None

    def run(self) -> list[dict]:
        """The main simulation loop; returns the event log."""
        self.finished_reason = "max_steps"
        while len(self.event_log) < self.max_steps:
            # 1. refresh statuses (unready -> ready if there is mail)
            for process in self.processes:
                process.refresh_status()
            # 2-3. collect the ready processes; if there are none — stop
            ready = [p for p in self.processes if p.ready]
            if not ready:
                self.finished_reason = "all_unready"
                break
            # 4. random choice of a ready process
            chosen = self.rng.choice(ready)
            # 5. perform the step and register the event
            event = chosen.step()
            event["step"] = len(self.event_log) + 1
            self.event_log.append(event)
            if self.verbose:
                print(self.format_event(event))
        return self.event_log

    # --- printing the results ------------------------------------------
    @staticmethod
    def format_event(event: dict) -> str:
        """Formats a single log event as a printable line."""
        return (
            f"step {event['step']:>3} | {event['pid']:<3} "
            f"| {event['action']:<8} | {event['details']}"
        )

    def summary(self) -> str:
        """A summary line stating why the simulation stopped."""
        if self.finished_reason == "all_unready":
            return (
                "Simulation finished: all processes are unready. "
                f"Steps: {len(self.event_log)}"
            )
        return (
            f"Simulation stopped by the max_steps={self.max_steps} safeguard. "
            f"Steps: {len(self.event_log)}"
        )

    def print_log(self) -> None:
        """Prints the whole event log and the summary."""
        for event in self.event_log:
            print(self.format_event(event))
        print(self.summary())
