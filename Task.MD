DISTRIBUTED COMPUTATION SIMULATOR
Structure
The simulator consists of three core classes:
Scheduler, which provides a linear simulation of the execution of a distributed algorithm;
Network, which models a graph whose vertices are the processes of the algorithm and whose edges are directed from a process to its neighbors — the processes to which it can send a message directly;
Process, which models a local process of the algorithm.
Scheduler
This class drives the simulator and works cyclically.
Every cycle begins by checking the statuses of the processes in order to determine the processes that have the ready status. How the ready / unready status is determined is described in the Process section.
If all processes are unready, then the execution of the simulation stops.
The process whose step is to be performed is chosen at random among all processes with the ready status. As a result of performing the process's step, the Scheduler obtains an event, which it writes into the event log.
Then control returns to the start of the cycle.
Network
This class stores the structure of the network and owns the mailboxes of the local processes.
The structure of the network is defined by a dictionary:
{processId  /* the process identifier for each of the local processes of the algorithm */: {
        'neighbors': [the identifier of a neighbor of processId, …],
        'mailbox': [message, …]
    }, …
}

A mailbox may be filled by appending a new message to the end of the list. Network is responsible for filling the mailbox.
A message may be retrieved from the mailbox by the owning process through Network. There are two ways to retrieve a message:
FIFO — the message is taken from the head of the list;
RANDOM — the index of the message to be returned is determined by a random choice.
Process
Every process has a ready / unready status.
The ready status is held by the processes whose next execution step is either performing an internal action, or sending a message, or receiving a message provided that the process's mailbox is not empty.
The unready status is held by the processes whose next execution step is receiving a message provided that the process's mailbox is empty.
On initialization the ready status is set for the algorithm's initiator processes only.
The status changes as follows:
if a change has to be made
ready -> unready, then the following has to be executed
self.status = unready;
unready -> ready, then the following has to be executed
self.status = not network.areMessageForMe(self),
which ensures that ready is set only when there is a message for the process in its mailbox.
The process that has been chosen by the scheduler (Scheduler) to perform the current step does the following.
If the step is a step of performing an internal action, this step is performed, if necessary the ready status is reset to unready at the end of the step, and a description of the event is returned to the scheduler for registration.
If the step is a step of sending a message, the message is sent, if necessary the ready status is reset to unready at the end of the step, and a description of the event is returned to the scheduler for registration.
If the step is a step of sending a message, the message is sent, the ready status is reset to unready at the end of the step, and a description of the event is returned to the scheduler for registration.
