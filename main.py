"""An example run of the simulator on the Flooding and Echo algorithms.

Run with::

    python main.py

For each algorithm the simulation is run in both message retrieval modes —
``FIFO`` and ``RANDOM`` — after which the event log is printed.
"""
from __future__ import annotations

import random

from simulator.algorithms.echo import EchoProcess
from simulator.algorithms.flooding import FloodingProcess
from simulator.network import Network, ReceiveMode
from simulator.process import Process
from simulator.scheduler import Scheduler

# Test topology (a connected undirected graph of 4 processes).
TOPOLOGY: dict[str, list[str]] = {
    "p1": ["p2", "p3"],
    "p2": ["p1", "p3", "p4"],
    "p3": ["p1", "p2"],
    "p4": ["p2"],
}
INITIATOR = "p1"


def run_demo(
    title: str,
    process_cls: type[Process],
    topology: dict[str, list[str]],
    initiator: str,
    receive_mode: ReceiveMode,
    seed: int = 42,
) -> Scheduler:
    """Creates the network and the processes, runs the simulation, prints the log."""
    # A single random number generator for the whole simulation — for reproducibility.
    rng = random.Random(seed)
    network = Network(topology, rng=rng)
    processes = [
        process_cls(
            pid,
            network,
            is_initiator=(pid == initiator),
            receive_mode=receive_mode,
        )
        for pid in network.pids()
    ]
    scheduler = Scheduler(processes, network, rng=rng)
    scheduler.run()

    print("=" * 72)
    print(f"{title}  (initiator: {initiator}, mode: {receive_mode.name}, seed={seed})")
    print("=" * 72)
    scheduler.print_log()
    print()
    return scheduler


def main() -> None:
    for mode in (ReceiveMode.FIFO, ReceiveMode.RANDOM):
        run_demo("FLOODING", FloodingProcess, TOPOLOGY, INITIATOR, mode)
    for mode in (ReceiveMode.FIFO, ReceiveMode.RANDOM):
        run_demo("ECHO", EchoProcess, TOPOLOGY, INITIATOR, mode)


if __name__ == "__main__":
    main()
