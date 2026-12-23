# Measured quantities in reliable computation: 25 random connected graphs, 4..12 nodes

Command: `python reliable_metrics.py`

```
Graphs:       25 random connected undirected graphs, one per seed (random.Random(5000 + seed))
              4..12 nodes, node degree 1..10, 4 of them trees; the graph of every seed: results/reliable_series_random.md
Modes:        CHANNEL_FIFO, RANDOM
Request sets: one; two at once; four at once, one node twice; staggered (SCENARIOS of tests/test_ledger.py)
Seeds:        0..24 (25)
Observer:     strict, checks 1-6
Runs N:       200
Events:       39256 (as in results/reliable_series_random.md)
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
| both | one | 50 | 50 | 35 | 12 | 104 | 46 | 17 | 139 | 0 | 0 |
| both | two at once | 50 | 100 | 66 | 20 | 252 | 99.5 | 34 | 330 | 0 | 0 |
| both | four at once, one node twice | 50 | 200 | 141 | 39 | 601 | 207.5 | 61 | 683 | 0 | 0 |
| both | staggered | 50 | 200 | 108.5 | 12 | 551 | 170 | 21 | 702 | 0 | 0 |
| both | all | 200 | 550 | 105 | 12 | 601 | 164.5 | 17 | 702 | 0 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 35 | 12 | 104 | 46 | 17 | 139 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 66 | 20 | 252 | 99 | 34 | 330 | 0 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 140 | 40 | 601 | 209.5 | 61 | 683 | 0 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 109 | 12 | 475 | 169 | 21 | 702 | 0 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 105 | 12 | 601 | 165 | 17 | 702 | 0 | 0 |
| RANDOM | one | 25 | 25 | 35 | 12 | 104 | 46 | 17 | 139 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 67 | 21 | 250 | 101.5 | 34 | 294 | 0 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 143.5 | 39 | 580 | 203 | 61 | 652 | 0 | 0 |
| RANDOM | staggered | 25 | 100 | 106.5 | 12 | 551 | 171 | 25 | 670 | 0 | 0 |
| RANDOM | all | 100 | 275 | 106 | 12 | 580 | 164 | 17 | 670 | 0 | 0 |

## Table 2. Quantities 3–6 and the additional one (per run)

3 — waves not terminated / waves started (waves); 4 — the largest number of registered but uncommitted records in a node over the run (records; min and max over the runs); 5 — positions at which two replicas hold different records at the end of the run, the largest over all pairs (positions within the shorter replica; max over the runs); 6 — records a replica misses compared with the longest one at the end of the run, the largest over the nodes (records; min and max over the runs); additional — nodes that at the end of the run took part in a wave whose registration they have not got (nodes).

| mode | set of requests | runs | requests | 3: waves started | 3: not terminated | 3: share | 4: min | 4: max | 5: max | 6: min | 6: max | add.: runs with such nodes | add.: such nodes / all nodes of all runs | add.: max share in a run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |
| both | two at once | 50 | 100 | 100 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |
| both | four at once, one node twice | 50 | 200 | 200 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |
| both | staggered | 50 | 200 | 200 | 0 | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 0 / 400 | 0 |
| both | all | 200 | 550 | 550 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 1600 | 0 |
| CHANNEL_FIFO | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| CHANNEL_FIFO | staggered | 25 | 100 | 100 | 0 | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| CHANNEL_FIFO | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 800 | 0 |
| RANDOM | one | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| RANDOM | two at once | 25 | 50 | 50 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| RANDOM | four at once, one node twice | 25 | 100 | 100 | 0 | 0 | 3 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| RANDOM | staggered | 25 | 100 | 100 | 0 | 0 | 2 | 3 | 0 | 0 | 0 | 0 | 0 / 200 | 0 |
| RANDOM | all | 100 | 275 | 275 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 / 800 | 0 |

## Table 3. Quantity 7, values of the scale ℕ × P (per pair of adjacent records)

7 — the number of values of the scale ℕ × P between the keys of two adjacent records of a replica: (t2 − t1)·n + (id2 − id1) − 1 for keys (t1, id1) < (t2, id2), n the number of nodes. Every pair of adjacent records of every replica is counted, so a pair present in all n replicas counts n times; "different pairs" counts every pair of keys once per run.

| mode | set of requests | runs | requests | pairs | pairs without a gap (0) | median | min | max | different pairs |
|---|---|---|---|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 | — | — | — | 0 |
| both | two at once | 50 | 100 | 400 | 42 | 58 | 0 | 156 | 50 |
| both | four at once, one node twice | 50 | 200 | 1200 | 44 | 35 | 0 | 228 | 150 |
| both | staggered | 50 | 200 | 1200 | 14 | 76 | 0 | 335 | 150 |
| both | all | 200 | 550 | 2800 | 100 | 56 | 0 | 335 | 350 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 200 | 22 | 40 | 0 | 156 | 25 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 600 | 13 | 36 | 0 | 228 | 75 |
| CHANNEL_FIFO | staggered | 25 | 100 | 600 | 6 | 85 | 0 | 236 | 75 |
| CHANNEL_FIFO | all | 100 | 275 | 1400 | 41 | 55 | 0 | 236 | 175 |
| RANDOM | one | 25 | 25 | 0 | 0 | — | — | — | 0 |
| RANDOM | two at once | 25 | 50 | 200 | 20 | 70 | 0 | 130 | 25 |
| RANDOM | four at once, one node twice | 25 | 100 | 600 | 31 | 30 | 0 | 226 | 75 |
| RANDOM | staggered | 25 | 100 | 600 | 8 | 75 | 0 | 335 | 75 |
| RANDOM | all | 100 | 275 | 1400 | 59 | 58 | 0 | 335 | 175 |

## Table 4. Quantity 8, records with the same final mark t

8 — the position of a record (from 1, in the order of the key (t, id)) among the records of the run with the same final mark t; counted over the records that got a final mark. A mark t "shared" — more than one record of the run has it.

| mode | set of requests | runs | records | shared marks t | records under shared marks |
|---|---|---|---|---|---|
| both | one | 50 | 50 | 0 | 0 |
| both | two at once | 50 | 100 | 6 | 12 |
| both | four at once, one node twice | 50 | 200 | 9 | 18 |
| both | staggered | 50 | 200 | 5 | 10 |
| both | all | 200 | 550 | 20 | 40 |
| CHANNEL_FIFO | one | 25 | 25 | 0 | 0 |
| CHANNEL_FIFO | two at once | 25 | 50 | 3 | 6 |
| CHANNEL_FIFO | four at once, one node twice | 25 | 100 | 5 | 10 |
| CHANNEL_FIFO | staggered | 25 | 100 | 2 | 4 |
| CHANNEL_FIFO | all | 100 | 275 | 10 | 20 |
| RANDOM | one | 25 | 25 | 0 | 0 |
| RANDOM | two at once | 25 | 50 | 3 | 6 |
| RANDOM | four at once, one node twice | 25 | 100 | 4 | 8 |
| RANDOM | staggered | 25 | 100 | 3 | 6 |
| RANDOM | all | 100 | 275 | 10 | 20 |

### Table 5a. Quantity 8 by the registering node, mode: both

Records under shared marks t (all sets of requests, 200 runs, 550 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 13 | 13 | 0 |
| p1 | 16 | 3 | 13 |
| p2 | 2 | 2 | 0 |
| p3 | 1 | 0 | 1 |
| p4 | 3 | 2 | 1 |
| p5 | 2 | 0 | 2 |
| p6 | 1 | 0 | 1 |
| p8 | 1 | 0 | 1 |
| p10 | 1 | 0 | 1 |

### Table 5b. Quantity 8 by the registering node, mode: CHANNEL_FIFO

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 6 | 6 | 0 |
| p1 | 9 | 3 | 6 |
| p2 | 1 | 1 | 0 |
| p3 | 1 | 0 | 1 |
| p4 | 1 | 0 | 1 |
| p5 | 1 | 0 | 1 |
| p8 | 1 | 0 | 1 |

### Table 5c. Quantity 8 by the registering node, mode: RANDOM

Records under shared marks t (all sets of requests, 100 runs, 275 requests): how many of them the registering node (the initiator, id of the key) has at each position.

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 7 | 7 | 0 |
| p1 | 7 | 0 | 7 |
| p2 | 1 | 1 | 0 |
| p4 | 2 | 2 | 0 |
| p5 | 1 | 0 | 1 |
| p6 | 1 | 0 | 1 |
| p10 | 1 | 0 | 1 |
