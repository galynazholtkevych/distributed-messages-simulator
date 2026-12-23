"""One call that builds the network, the nodes, the scheduler and the
observer, runs the simulation and returns everything for inspection."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable, Optional

from simulator.faults import CrashPlan
from simulator.ledger_node import LedgerNode
from simulator.network import Network, ReceiveMode
from simulator.observer import Observer
from simulator.scenario import ClientRequest
from simulator.scheduler import Scheduler


@dataclass
class Run:
    network: Network
    nodes: list[LedgerNode]
    scheduler: Scheduler
    observer: Observer

    @property
    def journal(self):
        return self.scheduler.journal


def simulate(
    topology: dict[int, list[int]],
    requests: Iterable[ClientRequest],
    mode: ReceiveMode = ReceiveMode.CHANNEL_FIFO,
    seed: int = 0,
    strict: bool = True,
    max_steps: int = 1_000_000,
    node_cls: type[LedgerNode] = LedgerNode,
    crash: Optional[CrashPlan] = None,
) -> Run:
    """Runs one simulation; all random choices use one generator seeded by ``seed``.

    ``node_cls`` lets tests substitute a deliberately broken node to make
    sure that the observer's checks catch it. ``crash`` stops one node of
    the run and restarts it (simulator/faults.py); None — reliable
    computation.
    """
    rng = random.Random(seed)
    network = Network(topology, mode=mode, rng=rng)
    nodes = [node_cls(pid, network) for pid in network.pids()]
    observer = Observer(strict=strict)
    scheduler = Scheduler(
        network, nodes, requests, rng=rng, observer=observer, max_steps=max_steps,
        crash_plan=crash,
    )
    scheduler.run()
    observer.finish(scheduler)
    return Run(network, nodes, scheduler, observer)
