"""A simulator of distributed computations.

The package provides three core classes (:class:`Network`, :class:`Process`,
:class:`Scheduler`) and demonstration algorithms in the
``simulator.algorithms`` subpackage.
"""
from simulator.network import Message, Network, ReceiveMode
from simulator.process import Process, ProcessStep
from simulator.scheduler import Scheduler

__all__ = [
    "Message",
    "Network",
    "ReceiveMode",
    "Process",
    "ProcessStep",
    "Scheduler",
]
