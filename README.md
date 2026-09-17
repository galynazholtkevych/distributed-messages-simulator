# Distributed computation simulator

A simple educational simulator of distributed algorithms in Python (standard
library only). It consists of three core classes — `Scheduler`, `Network`,
`Process` — and is demonstrated on two classic algorithms:
**Flooding** (broadcast) and **Echo** (a wave algorithm).

## Structure

```
simulator/
├── network.py            # Network, Message, ReceiveMode
├── process.py            # the base Process class, ProcessStep
├── scheduler.py          # Scheduler (linear simulation + event log)
└── algorithms/
    ├── flooding.py       # FloodingProcess
    └── echo.py           # EchoProcess
main.py                   # example runs of both algorithms
tests/test_simulator.py   # pytest tests
```

## Running the demo

```bash
python main.py
```

For each algorithm the simulation is run in `FIFO` and `RANDOM` modes; the
event log and a termination summary are printed.

## Tests

```bash
pytest
```

## Key ideas

- **Network** stores the graph and the mailboxes in the format
  `{pid: {"neighbors": [...], "mailbox": [...]}}` and is responsible for
  filling them (`send`) and reading from them (`receive`, FIFO or RANDOM).
- **Process** has a `ready`/`unready` status; the status is recomputed based
  on the kind of the next step and on whether there is mail
  (`refresh_status`).
- **Scheduler** repeatedly picks a random `ready` process, performs its step
  and registers the event; it stops once all processes are `unready`.
- A single random number generator with a given `seed` makes runs
  reproducible.
