# Measured quantities in reliable computation: the graph of table 2.2 (acit_fig3)

Command: `python reliable_metrics.py`

```
Graph:        acit_fig3 (graph of table 2.2, fig. 3 of ACIT-2025)
              4 nodes, 5 edges: p0-p1, p0-p2, p0-p3, p1-p3, p2-p3
Modes:        CHANNEL_FIFO, RANDOM
Request sets: one; two at once; four at once, one node twice; staggered (SCENARIOS of tests/test_ledger.py)
Seeds:        0..24 (25)
Observer:     strict, checks 1-6
Runs N:       200
Events:       17050 (as in results/reliable_series_fig3.md)
Requests:     550
Violations:   0
Commit:       d6b2a46 (with uncommitted changes)
Python:       3.14.4
```

Time is counted in scheduler steps: one event is one step, client events included. A request is received at the RECEIVE event of the request in its node; a wave terminates at the DO event of its initiator. "both" — the two mailbox modes together; "all" — all four sets of requests together. Definitions: `simulator/metrics.py`.

## Table 1. Quantities 1 and 2, steps (per request)

1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (the step of the last of those commits).

| mode | set of requests | runs | requests | 1: median | 1: min | 1: max | 2: median | 2: min | 2: max | requests without 1 | requests without 2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 18 | 18 | 18 | 23 | 22 | 26 | 0 | 0 |
| both | two at once | 50 | 100 | 36 | 26 | 48 | 52 | 43 | 56 | 0 | 0 |
| both | four at once, one node twice | 50 | 200 | 70 | 29 | 107 | 108.5 | 50 | 116 | 0 | 0 |
| both | staggered | 50 | 200 | 40 | 18 | 80 | 71 | 23 | 118 | 0 | 0 |
| both | all | 200 | 550 | 46 | 18 | 107 | 76 | 22 | 118 | 0 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 18 | 18 | 18 | 23 | 22 | 26 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 36 | 27 | 47 | 52 | 44 | 55 | 0 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 69 | 29 | 102 | 108 | 64 | 116 | 0 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 40 | 18 | 80 | 71.5 | 23 | 118 | 0 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 46 | 18 | 102 | 77 | 22 | 118 | 0 | 0 |
| RANDOM | one | 25 | 25 | 18 | 18 | 18 | 23 | 22 | 26 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 36 | 26 | 48 | 52 | 43 | 56 | 0 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 71 | 29 | 107 | 109 | 50 | 116 | 0 | 0 |
| RANDOM | staggered | 25 | 100 | 39.5 | 18 | 78 | 69.5 | 23 | 117 | 0 | 0 |
| RANDOM | all | 100 | 275 | 45 | 18 | 107 | 73 | 22 | 117 | 0 | 0 |

## Table 2. Quantities 3–6 and the additional one (per run)

3 — waves not terminated / waves started (waves); 4 — the largest number of registered but uncommitted records in a node over the run (records; min and max over the runs); 5 — positions at which two replicas hold different records at the end of the run, the largest over all pairs (positions within the shorter replica; max over the runs); 6 — records a replica misses compared with the longest one at the end of the run, the largest over the nodes (records; min and max over the runs); additional — nodes that at the end of the run took part in a wave whose registration they have not got (nodes).

| mode | set of requests | runs | requests | 3: waves started | 3: not terminated | 3: share | 4: min | 4: max | 5: max | 6: min | 6: max | add.: runs with such nodes | add.: such nodes / all nodes of all runs | add.: max share in a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| both | two at once | 50 | 100 | 100 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| both | four at once, one node twice | 50 | 200 | 200 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| both | staggered | 50 | 200 | 200 | 0 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| both | all | 200 | 550 | 550 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 800 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 100 | 0 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |
| RANDOM | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| RANDOM | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| RANDOM | staggered | 25 | 100 | 100 | 0 | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 / 100 | 0 |
| RANDOM | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |

## Table 3. Quantity 7, values of the scale ℕ × P (per pair of adjacent records)

7 — the number of values of the scale ℕ × P between the keys of two adjacent records of a replica: (t2 − t1)·n + (id2 − id1) − 1 for keys (t1, id1) < (t2, id2), n the number of nodes. Every pair of adjacent records of every replica is counted, so a pair present in all n replicas counts n times; "different pairs" counts every pair of keys once per run.

| mode | set of requests | runs | requests | pairs | pairs without a gap (0) | median | min | max | different pairs |
|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 | — | — | — | 0 |
| both | two at once | 50 | 100 | 200 | 40 | 18 | 0 | 48 | 50 |
| both | four at once, one node twice | 50 | 200 | 600 | 28 | 19 | 0 | 86 | 150 |
| both | staggered | 50 | 200 | 600 | 12 | 42 | 0 | 122 | 150 |
| both | all | 200 | 550 | 1400 | 80 | 24 | 0 | 122 | 350 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 100 | 24 | 12 | 0 | 44 | 25 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 300 | 16 | 19 | 0 | 59 | 75 |
| CHANNEL_FIFO | staggered | 25 | 100 | 300 | 8 | 40 | 0 | 114 | 75 |
| CHANNEL_FIFO | all | 100 | 275 | 700 | 48 | 21 | 0 | 114 | 175 |
| RANDOM | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| RANDOM | two at once | 25 | 50 | 100 | 16 | 18 | 0 | 48 | 25 |
| RANDOM | four at once, one node twice | 25 | 100 | 300 | 12 | 19 | 0 | 86 | 75 |
| RANDOM | staggered | 25 | 100 | 300 | 4 | 43 | 0 | 122 | 75 |
| RANDOM | all | 100 | 275 | 700 | 32 | 25 | 0 | 122 | 175 |

## Table 4. Quantity 8, records with the same final mark t

8 — the position of a record (from 1, in the order of the key (t, id)) among the records of the run with the same final mark t; counted over the records that got a final mark. A mark t "shared" — more than one record of the run has it.

| mode | set of requests | runs | records | shared marks t | records under shared marks |
|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 |
| both | two at once | 50 | 100 | 10 | 20 |
| both | four at once, one node twice | 50 | 200 | 9 | 18 |
| both | staggered | 50 | 200 | 4 | 8 |
| both | all | 200 | 550 | 23 | 46 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 6 | 12 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 4 | 8 |
| CHANNEL_FIFO | staggered | 25 | 100 | 2 | 4 |
| CHANNEL_FIFO | all | 100 | 275 | 12 | 24 |
| RANDOM | one | 25 | 25 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 4 | 8 |
| RANDOM | four at once, one node twice | 25 | 100 | 5 | 10 |
| RANDOM | staggered | 25 | 100 | 2 | 4 |
| RANDOM | all | 100 | 275 | 11 | 22 |

### Table 5a. Quantity 8 by the registering node, mode: both

Records under shared marks t (all sets of requests, 200 runs, 550 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 18 | 18 | 0 |
| p1 | 22 | 5 | 17 |
| p2 | 2 | 0 | 2 |
| p3 | 4 | 0 | 4 |

### Table 5b. Quantity 8 by the registering node, mode: CHANNEL_FIFO

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 10 | 10 | 0 |
| p1 | 11 | 2 | 9 |
| p2 | 2 | 0 | 2 |
| p3 | 1 | 0 | 1 |

### Table 5c. Quantity 8 by the registering node, mode: RANDOM

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 8 | 8 | 0 |
| p1 | 11 | 3 | 8 |
| p3 | 3 | 0 | 3 |
