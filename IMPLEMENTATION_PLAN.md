# Implementation plan: distributed computation simulator

## 1. Goal

Build in Python a simple and readable simulator of distributed algorithms
according to the requirements in `Task.MD`. The simulator consists of three
core classes (`Scheduler`, `Network`, `Process`) and is demonstrated on two
classic algorithms:

- **Flooding (broadcast)** — the initiator sends a message to its neighbors,
  which forward it further on, until the message reaches every process;
- **Echo (a wave algorithm)** — the initiator starts a wave of messages that
  comes back to it, which makes it possible to detect termination.

The project is academic, so the priorities are readable code, minimal
dependencies (the Python standard library only) and a detailed event log for
analysing the execution.

## 2. Project structure

```
simulator/
├── Task.MD                  # the original requirements
├── IMPLEMENTATION_PLAN.md   # this plan
├── simulator/
│   ├── __init__.py
│   ├── network.py           # the Network class
│   ├── process.py           # the base Process class
│   ├── scheduler.py         # the Scheduler class
│   └── algorithms/
│       ├── __init__.py
│       ├── flooding.py      # FloodingProcess
│       └── echo.py          # EchoProcess
├── main.py                  # example runs of both algorithms
└── tests/
    └── test_simulator.py    # simple pytest tests
```

## 3. Basic notions and conventions

### 3.1. Message

A simple `dataclass`:

```python
@dataclass
class Message:
    sender: str      # id of the sending process
    receiver: str    # id of the receiving process
    kind: str        # message type, e.g. "FLOOD", "WAVE", "ECHO"
    payload: Any = None
```

### 3.2. Process status

The status is stored as a boolean field `ready: bool`
(`True` = ready, `False` = unready).

The rule (as per the *Process* section of Task.MD):

- a process is **ready** if its next step is an internal action, a send, or a
  receive **provided the mailbox is non-empty**;
- a process is **unready** if the next step is a receive and the mailbox is
  empty;
- on initialization **only the initiator processes** are ready.

Status transitions:

- `ready -> unready`: direct assignment `self.ready = False`;
- `unready -> ready`: `self.ready = network.are_messages_for_me(self.pid)` —
  the status becomes ready only when there is a message in the mailbox.

> **A clarification to Task.MD.** In the document the formula is written as
> `self.status = not network.areMessageForMe(self)`. The `not` is correct
> only if `status` is read as an "unready flag". We use the direct semantics
> (`ready == True` means readiness), so `not` is unnecessary — this is kept
> as a deliberate interpretation.
>
> Also, line 41 of Task.MD repeats line 40 verbatim (the send step); by
> context it should describe the **receive** step. We implement exactly the
> receive: after a message is read, the status is recomputed based on the
> kind of the next step and the state of the mailbox.

### 3.3. Event

Every performed step returns an event description to the scheduler — a
dictionary:

```python
{
    "step": 17,                # sequence number of the simulation step
    "pid": "p2",               # the process that performed the step
    "action": "send",          # "internal" | "send" | "receive"
    "details": "p2 -> p3: FLOOD"  # human-readable description
}
```

The Scheduler accumulates the events in the `event_log` list (the event log)
and prints it once the simulation has finished.

## 4. Description of the classes

### 4.1. `Network` (network.py)

Stores the structure of the network and owns the mailboxes — in exactly the
format from Task.MD:

```python
{
    processId: {
        "neighbors": [processId, ...],
        "mailbox":   [Message, ...],
    },
    ...
}
```

Methods:

| Method | Purpose |
|---|---|
| `__init__(topology: dict[str, list[str]])` | builds the internal dictionary with mailboxes from a `{pid: [neighbors]}` description |
| `neighbors(pid) -> list[str]` | the neighbors of a process |
| `send(message: Message)` | appends the message to the **end** of the receiver's mailbox (filling mailboxes is Network's responsibility) |
| `receive(pid, mode) -> Message` | takes a message out of the owner's mailbox: `mode == FIFO` — from the head of the list; `mode == RANDOM` — at a random index (`random.randrange(len(mailbox))`) |
| `are_messages_for_me(pid) -> bool` | whether the process's mailbox is non-empty |

The retrieval mode is a module-level constant/`Enum`:

```python
class ReceiveMode(Enum):
    FIFO = auto()
    RANDOM = auto()
```

The mode is set once for the whole simulation (a parameter in `main.py`).

### 4.2. `Process` (process.py)

The base (abstract) class of a local process. Concrete algorithms inherit
from it.

Fields:

- `pid: str` — the identifier;
- `network: Network` — a reference to the network;
- `is_initiator: bool`;
- `ready: bool` — the status (on initialization `True` for initiators only);
- `receive_mode: ReceiveMode`.

The key method is `step() -> dict`: it performs **one** step of the process
and returns the event description. The skeleton of a step:

1. determine the kind of the current step (internal action / send / receive)
   — this is the logic of the concrete algorithm (a template method,
   overridden in subclasses);
2. perform the action:
   - *internal action* — change the local state;
   - *send* — `network.send(...)`;
   - *receive* — `network.receive(self.pid, mode)` and handling the message;
3. at the end of the step recompute the status:
   - if the next step is a receive, then
     `self.ready = self.network.are_messages_for_me(self.pid)`;
   - if the process has finished — `self.ready = False` for good;
   - otherwise `self.ready = True`;
4. return the event.

The helper method `refresh_status()` is called by the Scheduler before every
cycle for the unready processes that are waiting for a message (the
`unready -> ready` transition once mail arrives).

### 4.3. `Scheduler` (scheduler.py)

Drives the simulation, works cyclically:

```
cycle:
    1. refresh the status of every process (unready -> ready if there is mail)
    2. ready_list = the processes with the ready status
    3. if ready_list is empty -> stop the simulation
    4. p = random.choice(ready_list)
    5. event = p.step()
    6. event_log.append(event)
    7. go back to the start of the cycle
```

Fields: `processes: list[Process]`, `network: Network`,
`event_log: list[dict]`, `max_steps: int` (a safeguard against an infinite
loop, 10,000 by default).

Methods:

- `run() -> list[dict]` — the main loop, returns the event log;
- `print_log()` — prints the log in a convenient form.

For reproducibility of the experiments there is a `seed` parameter for
`random.seed()`.

## 5. Demonstration algorithms

### 5.1. Flooding (`algorithms/flooding.py`)

`FloodingProcess(Process)`. Local state: `informed: bool`.

- **Initiator**: the first step is to send `FLOOD` to all neighbors (one
  message per step, the send queue `to_send: list[pid]`), after which it
  switches to receiving (for simplicity — it finishes).
- **Non-initiator**: waits for a message (unready while the mailbox is
  empty). Upon receiving `FLOOD` for the first time: marks itself
  `informed`, queues all neighbors except the sender for sending. Repeated
  `FLOOD` messages are simply read and ignored (a "receive" step, the event
  is still registered).

Termination: all processes are informed and all mailboxes are empty → all are
unready → the Scheduler stops. This naturally demonstrates the stopping
condition from Task.MD.

### 5.2. Echo (`algorithms/echo.py`)

`EchoProcess(Process)`. Local state: `parent: pid | None`,
`received_count: int`, the send queue.

- **Initiator**: sends `WAVE` to all neighbors; then receives messages,
  counting the replies; once it has received one message from **each**
  neighbor it performs the internal action `decide` (recording the
  termination of the algorithm) and becomes unready for good.
- **Non-initiator**: the first `WAVE` message received determines its
  `parent`; then it sends `WAVE` to all neighbors except the parent; once it
  has received a message from every neighbor it sends `ECHO`/`WAVE` to the
  parent and finishes.

The initiator's `decide` event is a good marker in the event log that the
algorithm ran correctly.

## 6. `main.py` — an example run

1. Describe a test topology, for example:

   ```python
   topology = {
       "p1": ["p2", "p3"],
       "p2": ["p1", "p3", "p4"],
       "p3": ["p1", "p2"],
       "p4": ["p2"],
   }
   ```

2. Create a `Network`, a list of processes (the initiator is `p1`), a
   `Scheduler`.
3. Run the simulation twice: for Flooding and for Echo; each of them in
   `FIFO` and `RANDOM` modes.
4. Print the event log:

   ```
   step  1 | p1 | send     | p1 -> p2: FLOOD
   step  2 | p1 | send     | p1 -> p3: FLOOD
   step  3 | p3 | receive  | p3 <- p1: FLOOD (first, informed)
   ...
   Simulation finished: all processes are unready. Steps: 14
   ```

## 7. Testing (`tests/test_simulator.py`)

A minimal set of `pytest` tests (or plain `assert`s in a script):

1. **Network**: `send` appends to the end of the mailbox; `receive(FIFO)`
   takes from the head; `receive(RANDOM)` returns one of the present
   messages and shrinks the mailbox by 1; `are_messages_for_me` answers
   correctly.
2. **Statuses**: a non-initiator with an empty mailbox is unready; once a
   message arrives it becomes ready.
3. **Scheduler**: the simulation stops once all processes are unready;
   `max_steps` works as a safeguard.
4. **Flooding**: after the simulation finishes, all processes have
   `informed == True` for a connected graph.
5. **Echo**: the initiator performed `decide`; every non-initiator has a
   `parent` assigned; the parent tree contains no cycles.
6. **Reproducibility**: two runs with the same `seed` produce identical event
   logs.

## 8. Order of work

| Step | What we do | Result |
|---|---|---|
| 1 | `Message`, `ReceiveMode`, the `Network` class | network.py + mailbox tests |
| 2 | The base `Process` class with statuses | process.py |
| 3 | The `Scheduler` class with the event log | scheduler.py |
| 4 | The Flooding algorithm | algorithms/flooding.py |
| 5 | A Flooding run in `main.py`, checking the event log | a working end-to-end example |
| 6 | The Echo algorithm | algorithms/echo.py |
| 7 | Tests (pytest) | tests/test_simulator.py |
| 8 | Final clean-up, docstrings, a README run example | a finished project |

## 9. Decisions and assumptions made

1. **Interpretation of line 41 of Task.MD**: the duplicated "send" step is
   read as the "receive" step.
2. **The status change formula**: we use the direct semantics
   `ready = are_messages_for_me(...)` without `not` (see the explanation in
   section 3.2).
3. **One step — one action**: sending to several neighbors is split into
   separate steps (one message per step) — this matches the "the Scheduler
   obtains one event per step" model and makes the event log more detailed.
4. **No external dependencies**: the standard library only (`random`,
   `dataclasses`, `enum`); `pytest` is optional, for the tests only.
5. **Reproducibility**: all random choices (the process in the Scheduler, the
   index in RANDOM mode) go through a single generator with a given `seed`.
