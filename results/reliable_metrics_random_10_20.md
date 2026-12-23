# Measured quantities in reliable computation: 25 random connected graphs, 10..20 nodes

Command: `python reliable_metrics.py`

```
Graphs:       25 random connected undirected graphs, one per seed (random.Random(5000 + seed))
              10..20 nodes, node degree 1..15, 2 of them trees; the graph of every seed: results/reliable_series_random_10_20.md
Modes:        CHANNEL_FIFO, RANDOM
Request sets: one; two at once; four at once, one node twice; staggered (SCENARIOS of tests/test_ledger.py)
Seeds:        0..24 (25)
Observer:     strict, checks 1-6
Runs N:       200
Events:       114466 (as in results/reliable_series_random_10_20.md)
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
| both | one | 50 | 50 | 106 | 41 | 274 | 147 | 57 | 381 | 0 | 0 |
| both | two at once | 50 | 100 | 228 | 72 | 722 | 320.5 | 114 | 870 | 0 | 0 |
| both | four at once, one node twice | 50 | 200 | 460.5 | 103 | 1659 | 660.5 | 146 | 1855 | 0 | 0 |
| both | staggered | 50 | 200 | 420.5 | 97 | 1616 | 638.5 | 191 | 1835 | 0 | 0 |
| both | all | 200 | 550 | 364.5 | 41 | 1659 | 527.5 | 57 | 1855 | 0 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 106 | 41 | 274 | 147 | 57 | 381 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 228 | 72 | 722 | 316.5 | 114 | 870 | 0 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 474 | 106 | 1659 | 688.5 | 156 | 1855 | 0 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 431.5 | 128 | 1440 | 632.5 | 191 | 1729 | 0 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 373 | 41 | 1659 | 534 | 57 | 1855 | 0 | 0 |
| RANDOM | one | 25 | 25 | 106 | 41 | 274 | 147 | 57 | 381 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 224.5 | 79 | 713 | 326 | 114 | 840 | 0 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 449 | 103 | 1372 | 655.5 | 146 | 1666 | 0 | 0 |
| RANDOM | staggered | 25 | 100 | 408.5 | 97 | 1616 | 641.5 | 191 | 1835 | 0 | 0 |
| RANDOM | all | 100 | 275 | 354 | 41 | 1616 | 514 | 57 | 1835 | 0 | 0 |

## Table 2. Quantities 3–6 and the additional one (per run)

3 — waves not terminated / waves started (waves); 4 — the largest number of registered but uncommitted records in a node over the run (records; min and max over the runs); 5 — positions at which two replicas hold different records at the end of the run, the largest over all pairs (positions within the shorter replica; max over the runs); 6 — records a replica misses compared with the longest one at the end of the run, the largest over the nodes (records; min and max over the runs); additional — nodes that at the end of the run took part in a wave whose registration they have not got (nodes).

| mode | set of requests | runs | requests | 3: waves started | 3: not terminated | 3: share | 4: min | 4: max | 5: max | 6: min | 6: max | add.: runs with such nodes | add.: such nodes / all nodes of all runs | add.: max share in a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 762 | 0 |
| both | two at once | 50 | 100 | 100 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 762 | 0 |
| both | four at once, one node twice | 50 | 200 | 200 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 762 | 0 |
| both | staggered | 50 | 200 | 200 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 762 | 0 |
| both | all | 200 | 550 | 550 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 3048 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 1524 | 0 |
| RANDOM | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| RANDOM | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| RANDOM | staggered | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 381 | 0 |
| RANDOM | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 1524 | 0 |

## Table 3. Quantity 7, values of the scale ℕ × P (per pair of adjacent records)

7 — the number of values of the scale ℕ × P between the keys of two adjacent records of a replica: (t2 − t1)·n + (id2 − id1) − 1 for keys (t1, id1) < (t2, id2), n the number of nodes. Every pair of adjacent records of every replica is counted, so a pair present in all n replicas counts n times; "different pairs" counts every pair of keys once per run.

| mode | set of requests | runs | requests | pairs | pairs without a gap (0) | median | min | max | different pairs |
|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 | — | — | — | 0 |
| both | two at once | 50 | 100 | 762 | 44 | 104 | 0 | 378 | 50 |
| both | four at once, one node twice | 50 | 200 | 2286 | 40 | 96 | 0 | 702 | 150 |
| both | staggered | 50 | 200 | 2286 | 12 | 103 | 0 | 790 | 150 |
| both | all | 200 | 550 | 5334 | 96 | 102 | 0 | 790 | 350 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 381 | 14 | 130 | 0 | 360 | 25 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 1143 | 20 | 109 | 0 | 702 | 75 |
| CHANNEL_FIFO | staggered | 25 | 100 | 1143 | 0 | 98 | 1 | 669 | 75 |
| CHANNEL_FIFO | all | 100 | 275 | 2667 | 34 | 112 | 0 | 702 | 175 |
| RANDOM | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| RANDOM | two at once | 25 | 50 | 381 | 30 | 102 | 0 | 378 | 25 |
| RANDOM | four at once, one node twice | 25 | 100 | 1143 | 20 | 71 | 0 | 693 | 75 |
| RANDOM | staggered | 25 | 100 | 1143 | 12 | 106 | 0 | 790 | 75 |
| RANDOM | all | 100 | 275 | 2667 | 62 | 99 | 0 | 790 | 175 |

## Table 4. Quantity 8, records with the same final mark t

8 — the position of a record (from 1, in the order of the key (t, id)) among the records of the run with the same final mark t; counted over the records that got a final mark. A mark t "shared" — more than one record of the run has it.

| mode | set of requests | runs | records | shared marks t | records under shared marks |
|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 |
| both | two at once | 50 | 100 | 3 | 6 |
| both | four at once, one node twice | 50 | 200 | 4 | 8 |
| both | staggered | 50 | 200 | 5 | 10 |
| both | all | 200 | 550 | 12 | 24 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 1 | 2 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 1 | 2 |
| CHANNEL_FIFO | staggered | 25 | 100 | 4 | 8 |
| CHANNEL_FIFO | all | 100 | 275 | 6 | 12 |
| RANDOM | one | 25 | 25 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 2 | 4 |
| RANDOM | four at once, one node twice | 25 | 100 | 3 | 6 |
| RANDOM | staggered | 25 | 100 | 1 | 2 |
| RANDOM | all | 100 | 275 | 6 | 12 |

### Table 5a. Quantity 8 by the registering node, mode: both

Records under shared marks t (all sets of requests, 200 runs, 550 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 6 | 6 | 0 |
| p1 | 7 | 2 | 5 |
| p3 | 1 | 1 | 0 |
| p4 | 1 | 1 | 0 |
| p5 | 1 | 0 | 1 |
| p6 | 1 | 0 | 1 |
| p7 | 2 | 1 | 1 |
| p8 | 1 | 0 | 1 |
| p9 | 2 | 0 | 2 |
| p11 | 1 | 1 | 0 |
| p14 | 1 | 0 | 1 |

### Table 5b. Quantity 8 by the registering node, mode: CHANNEL_FIFO

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 2 | 2 | 0 |
| p1 | 3 | 1 | 2 |
| p3 | 1 | 1 | 0 |
| p4 | 1 | 1 | 0 |
| p5 | 1 | 0 | 1 |
| p7 | 1 | 0 | 1 |
| p9 | 1 | 0 | 1 |
| p11 | 1 | 1 | 0 |
| p14 | 1 | 0 | 1 |

### Table 5c. Quantity 8 by the registering node, mode: RANDOM

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 4 | 4 | 0 |
| p1 | 4 | 1 | 3 |
| p6 | 1 | 0 | 1 |
| p7 | 1 | 1 | 0 |
| p8 | 1 | 0 | 1 |
| p9 | 1 | 0 | 1 |
