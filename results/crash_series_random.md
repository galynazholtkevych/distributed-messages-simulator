# Runs with a stopped node: 25 random connected graphs, 4..12 nodes

Command: `python crash_series.py`

```
Graphs:       25 random connected undirected graphs, one per seed (random.Random(5000 + seed)),
              4..12 nodes, as in results/reliable_series_random.md
Modes:        CHANNEL_FIFO, RANDOM
Scenarios:    one; two at once; four at once, one node twice; staggered (SCENARIOS of tests/test_ledger.py)
Seeds:        0..24 (25)
Node v:       random.Random(9000 + seed), among the nodes other than i with at least two neighbors
Observer:     not strict (violations are recorded), checks 1-6
З1:           runs 1200, stop happened in 1200, events 152912
              lost messages: wave 5043, registration 1732, client requests 80
              runs with a violation of check 1..6: 0, 0, 0, 0, 1043, 0
З2:           runs 300, stop happened in 300, events 44229
              lost messages: wave 2372, registration 442, client requests 96
              runs with a violation of check 1..6: 0, 0, 0, 0, 300, 0
З3:           runs 1200, stop happened in 1200, events 202764
              lost messages: wave 1027, registration 374, client requests 50
              runs with a violation of check 1..6: 0, 0, 0, 0, 650, 0
Commit:       1f7a054
Python:       3.14.4
```

One node stops once in every run (simulator/faults.py). i — the node that is the first to receive a client request (the initiator of the wave (0, i)); v — another node. Variants: 1 — v stops right after i sent the marker; 2 — v stops right after its first receipt of a message of the wave, when not every neighbor's message has come; 3 — v stops right after it got a message of the wave from every neighbor, before replying to its parent; 4 — i stops right after sending the marker; 5 — v stops right after i sent its registration; 6 — i stops right after sending its registration. While stopped, a node performs no events; the unread messages of its mailbox are lost at the stop, and so is every message sent to it; its state is kept. "Reliable computation" rows: the same graphs, sets of requests, modes and seeds without a stop (results/reliable_metrics_*.md, results/reliable_series_*.md). Time is counted in scheduler steps.

## Series З1: requests after the restart

Restart: when the other nodes have no ready event; order A (the node restarts before the next request is sent). Sets of requests: one, two at once, four at once, one node twice, staggered.

### Table 1 (З1, both modes). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| one | variant 1 (v) | 50 / 50 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 320 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 50 / 50 | 50 | 42 / 50 | 42 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 352 / 400 | 0 / 0 | 0 / 0 | 0 | 8 |
| one | variant 3 (v) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | 0 / 0 | 0 / 0 | 0 | 50 |
| one | variant 4 (i) | 50 / 50 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 400 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 50 / 50 | 50 | 0 / 50 | 50 / 50 | 0–0 | 0 | 0 | 1–1 | 50 | 80 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | 0 / 0 | 0 / 0 | 0 | 34 |
| two at once | reliable computation | 50 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| two at once | variant 1 (v) | 50 / 50 | 100 | 96 / 100 | 100 / 100 | 0–1 | 4 | 0 | 0–1 | 4 | 334 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 50 / 50 | 100 | 92 / 100 | 100 / 100 | 0–1 | 8 | 0 | 0–1 | 6 | 382 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 50 / 50 | 100 | 38 / 100 | 96 / 100 | 0–1 | 48 | 0 | 0–2 | 14 | 296 / 400 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 4 (i) | 50 / 50 | 100 | 100 / 100 | 100 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 400 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 50 / 50 | 100 | 12 / 100 | 100 / 100 | 0–1 | 26 | 0 | 0–2 | 40 | 137 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 50 / 50 | 100 | 17 / 100 | 82 / 100 | 0–1 | 41 | 0 | 0–2 | 27 | 152 / 400 | 0 / 0 | 0 / 0 | 0 | 2 |
| four at once, one node twice | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 200 | 188 / 194 | 194 / 200 | 0–1 | 6 | 0 | 0–1 | 6 | 340 / 400 | 0 / 0 | 0 / 0 | 6 | 0 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 200 | 177 / 196 | 192 / 200 | 0–2 | 12 | 0 | 0–0 | 0 | 396 / 400 | 0 / 0 | 0 / 0 | 4 | 1 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 200 | 99 / 200 | 196 / 200 | 0–3 | 49 | 0 | 0–4 | 7 | 360 / 400 | 0 / 0 | 0 / 0 | 0 | 1 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 200 | 174 / 174 | 174 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 400 / 400 | 0 / 0 | 0 / 0 | 26 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 200 | 34 / 200 | 200 / 200 | 0–3 | 41 | 0 | 0–4 | 32 | 169 / 400 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 200 | 45 / 200 | 168 / 200 | 0–3 | 42 | 0 | 0–4 | 15 | 228 / 400 | 0 / 0 | 0 / 0 | 0 | 7 |
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 110 / 196 | 196 / 200 | 0–3 | 36 | 0 | 0–3 | 26 | 352 / 400 | 50 / 0 | 100 / 0 | 4 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 108 / 198 | 166 / 200 | 0–3 | 26 | 0 | 0–0 | 0 | 352 / 400 | 44 / 0 | 102 / 24 | 2 | 8 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 77 / 192 | 114 / 200 | 0–3 | 30 | 0 | 0–3 | 13 | 263 / 400 | 20 / 0 | 62 / 58 | 8 | 18 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 134 / 184 | 184 / 200 | 0–3 | 22 | 0 | 0–0 | 0 | 400 / 400 | 90 / 0 | 60 / 0 | 16 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 98 / 193 | 193 / 200 | 0–3 | 39 | 0 | 0–4 | 26 | 326 / 400 | 36 / 0 | 14 / 0 | 7 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 96 / 193 | 171 / 200 | 0–3 | 38 | 0 | 0–4 | 15 | 310 / 400 | 40 / 0 | 10 / 10 | 7 | 2 |
| all | reliable computation | 200 | 550 | 0 / 550 | 0 / 550 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1600 | — | — | 0 | — |
| all | variant 1 (v) | 200 / 200 | 550 | 444 / 540 | 540 / 550 | 0–3 | 46 | 0 | 0–3 | 36 | 1346 / 1600 | 50 / 0 | 100 / 0 | 10 | 0 |
| all | variant 2 (v) | 200 / 200 | 550 | 419 / 544 | 500 / 550 | 0–3 | 46 | 0 | 0–1 | 6 | 1482 / 1600 | 44 / 0 | 102 / 24 | 6 | 17 |
| all | variant 3 (v) | 200 / 200 | 550 | 214 / 542 | 406 / 550 | 0–3 | 127 | 0 | 0–4 | 34 | 919 / 1600 | 20 / 0 | 62 / 58 | 8 | 70 |
| all | variant 4 (i) | 200 / 200 | 550 | 458 / 508 | 508 / 550 | 0–3 | 22 | 0 | 0–0 | 0 | 1600 / 1600 | 90 / 0 | 60 / 0 | 42 | 0 |
| all | variant 5 (v) | 200 / 200 | 550 | 144 / 543 | 543 / 550 | 0–3 | 106 | 0 | 0–4 | 148 | 712 / 1600 | 36 / 0 | 14 / 0 | 7 | 0 |
| all | variant 6 (i) | 200 / 200 | 550 | 158 / 543 | 421 / 550 | 0–3 | 121 | 0 | 0–4 | 57 | 690 / 1600 | 40 / 0 | 10 / 10 | 7 | 45 |

### Table 2 (З1, both modes). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| one | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 42 | 0 |
| one | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| one | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| one | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| two at once | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| two at once | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 48 | 0 |
| two at once | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| two at once | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| two at once | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 41 | 0 |
| four at once, one node twice | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 49 | 0 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 49 | 0 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 42 | 0 |
| staggered | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 42 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 32 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 48 | 0 |
| all | reliable computation | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 2 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 183 | 0 |
| all | variant 3 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 129 | 0 |
| all | variant 4 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 5 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 6 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 131 | 0 |

### Table 1 (З1, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 160 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 25 / 25 | 25 | 21 / 25 | 21 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 176 / 200 | 0 / 0 | 0 / 0 | 0 | 4 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 25 / 25 | 0–0 | 0 | 0 | 1–1 | 25 | 40 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 17 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 48 / 50 | 50 / 50 | 0–1 | 2 | 0 | 0–1 | 2 | 167 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 46 / 50 | 50 / 50 | 0–1 | 4 | 0 | 0–1 | 3 | 191 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 19 / 50 | 48 / 50 | 0–1 | 24 | 0 | 0–2 | 7 | 150 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 5 / 50 | 50 / 50 | 0–1 | 13 | 0 | 0–2 | 21 | 64 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 9 / 50 | 42 / 50 | 0–1 | 21 | 0 | 0–2 | 13 | 83 / 200 | 0 / 0 | 0 / 0 | 0 | 2 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 94 / 97 | 97 / 100 | 0–1 | 3 | 0 | 0–1 | 3 | 170 / 200 | 0 / 0 | 0 / 0 | 3 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 89 / 98 | 98 / 100 | 0–2 | 7 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 2 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 51 / 100 | 100 / 100 | 1–3 | 25 | 0 | 0–4 | 4 | 180 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 87 / 87 | 87 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 13 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 20 / 100 | 100 / 100 | 0–3 | 21 | 0 | 0–4 | 14 | 98 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 26 / 100 | 92 / 100 | 0–3 | 23 | 0 | 0–4 | 6 | 133 / 200 | 0 / 0 | 0 / 0 | 0 | 2 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 55 / 98 | 98 / 100 | 0–3 | 18 | 0 | 0–3 | 13 | 176 / 200 | 25 / 0 | 50 / 0 | 2 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 54 / 99 | 83 / 100 | 0–3 | 13 | 0 | 0–0 | 0 | 176 / 200 | 22 / 0 | 51 / 12 | 1 | 4 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 40 / 96 | 57 / 100 | 0–3 | 15 | 0 | 0–3 | 7 | 131 / 200 | 10 / 0 | 31 / 29 | 4 | 9 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 67 / 92 | 92 / 100 | 0–3 | 11 | 0 | 0–0 | 0 | 200 / 200 | 45 / 0 | 30 / 0 | 8 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 48 / 96 | 96 / 100 | 0–3 | 18 | 0 | 0–4 | 14 | 158 / 200 | 18 / 0 | 7 / 0 | 4 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 48 / 97 | 86 / 100 | 0–3 | 19 | 0 | 0–4 | 7 | 160 / 200 | 20 / 0 | 5 / 5 | 3 | 1 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 800 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 222 / 270 | 270 / 275 | 0–3 | 23 | 0 | 0–3 | 18 | 673 / 800 | 25 / 0 | 50 / 0 | 5 | 0 |
| all | variant 2 (v) | 100 / 100 | 275 | 210 / 272 | 252 / 275 | 0–3 | 24 | 0 | 0–1 | 3 | 743 / 800 | 22 / 0 | 51 / 12 | 3 | 8 |
| all | variant 3 (v) | 100 / 100 | 275 | 110 / 271 | 205 / 275 | 0–3 | 64 | 0 | 0–4 | 18 | 461 / 800 | 10 / 0 | 31 / 29 | 4 | 35 |
| all | variant 4 (i) | 100 / 100 | 275 | 229 / 254 | 254 / 275 | 0–3 | 11 | 0 | 0–0 | 0 | 800 / 800 | 45 / 0 | 30 / 0 | 21 | 0 |
| all | variant 5 (v) | 100 / 100 | 275 | 73 / 271 | 271 / 275 | 0–3 | 52 | 0 | 0–4 | 74 | 360 / 800 | 18 / 0 | 7 / 0 | 4 | 0 |
| all | variant 6 (i) | 100 / 100 | 275 | 83 / 272 | 220 / 275 | 0–3 | 63 | 0 | 0–4 | 26 | 376 / 800 | 20 / 0 | 5 / 5 | 3 | 22 |

### Table 2 (З1, CHANNEL_FIFO). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 23 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 92 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 65 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 68 | 0 |

### Table 1 (З1, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 160 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 25 / 25 | 25 | 21 / 25 | 21 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 176 / 200 | 0 / 0 | 0 / 0 | 0 | 4 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 25 / 25 | 0–0 | 0 | 0 | 1–1 | 25 | 40 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 17 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 48 / 50 | 50 / 50 | 0–1 | 2 | 0 | 0–1 | 2 | 167 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 46 / 50 | 50 / 50 | 0–1 | 4 | 0 | 0–1 | 3 | 191 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 19 / 50 | 48 / 50 | 0–1 | 24 | 0 | 0–2 | 7 | 146 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 7 / 50 | 50 / 50 | 0–1 | 13 | 0 | 0–2 | 19 | 73 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 8 / 50 | 40 / 50 | 0–1 | 20 | 0 | 0–2 | 14 | 69 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 94 / 97 | 97 / 100 | 0–1 | 3 | 0 | 0–1 | 3 | 170 / 200 | 0 / 0 | 0 / 0 | 3 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 88 / 98 | 94 / 100 | 0–2 | 5 | 0 | 0–0 | 0 | 196 / 200 | 0 / 0 | 0 / 0 | 2 | 1 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 48 / 100 | 96 / 100 | 0–3 | 24 | 0 | 0–4 | 3 | 180 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 87 / 87 | 87 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 0 / 0 | 0 / 0 | 13 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 14 / 100 | 100 / 100 | 0–3 | 20 | 0 | 0–4 | 18 | 71 / 200 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 19 / 100 | 76 / 100 | 0–3 | 19 | 0 | 0–4 | 9 | 95 / 200 | 0 / 0 | 0 / 0 | 0 | 5 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 55 / 98 | 98 / 100 | 0–3 | 18 | 0 | 0–3 | 13 | 176 / 200 | 25 / 0 | 50 / 0 | 2 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 54 / 99 | 83 / 100 | 0–3 | 13 | 0 | 0–0 | 0 | 176 / 200 | 22 / 0 | 51 / 12 | 1 | 4 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 37 / 96 | 57 / 100 | 0–3 | 15 | 0 | 0–3 | 6 | 132 / 200 | 10 / 0 | 31 / 29 | 4 | 9 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 67 / 92 | 92 / 100 | 0–3 | 11 | 0 | 0–0 | 0 | 200 / 200 | 45 / 0 | 30 / 0 | 8 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 50 / 97 | 97 / 100 | 0–3 | 21 | 0 | 0–4 | 12 | 168 / 200 | 18 / 0 | 7 / 0 | 3 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 48 / 96 | 85 / 100 | 0–3 | 19 | 0 | 0–4 | 8 | 150 / 200 | 20 / 0 | 5 / 5 | 4 | 1 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 800 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 222 / 270 | 270 / 275 | 0–3 | 23 | 0 | 0–3 | 18 | 673 / 800 | 25 / 0 | 50 / 0 | 5 | 0 |
| all | variant 2 (v) | 100 / 100 | 275 | 209 / 272 | 248 / 275 | 0–3 | 22 | 0 | 0–1 | 3 | 739 / 800 | 22 / 0 | 51 / 12 | 3 | 9 |
| all | variant 3 (v) | 100 / 100 | 275 | 104 / 271 | 201 / 275 | 0–3 | 63 | 0 | 0–4 | 16 | 458 / 800 | 10 / 0 | 31 / 29 | 4 | 35 |
| all | variant 4 (i) | 100 / 100 | 275 | 229 / 254 | 254 / 275 | 0–3 | 11 | 0 | 0–0 | 0 | 800 / 800 | 45 / 0 | 30 / 0 | 21 | 0 |
| all | variant 5 (v) | 100 / 100 | 275 | 71 / 272 | 272 / 275 | 0–3 | 54 | 0 | 0–4 | 74 | 352 / 800 | 18 / 0 | 7 / 0 | 3 | 0 |
| all | variant 6 (i) | 100 / 100 | 275 | 75 / 271 | 201 / 275 | 0–3 | 58 | 0 | 0–4 | 31 | 314 / 800 | 20 / 0 | 5 / 5 | 4 | 23 |

### Table 2 (З1, RANDOM). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 91 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 64 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 63 | 0 |

## Series З2: requests while the node is stopped

Restart: when the other nodes have no ready event; order B (the waiting requests are sent first, the node restarts once none is left). Sets of requests: staggered.

### Table 1 (З2, both modes). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 186 / 186 | 186 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 342 / 400 | 150 / 0 | 0 / 0 | 14 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 174 / 182 | 182 / 200 | 0–1 | 8 | 0 | 0–1 | 8 | 386 / 400 | 146 / 0 | 0 / 0 | 18 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 127 / 180 | 180 / 200 | 1–2 | 50 | 0 | 0–1 | 33 | 357 / 400 | 82 / 0 | 0 / 0 | 20 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 176 / 176 | 176 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 400 / 400 | 150 / 0 | 0 / 0 | 24 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 106 / 189 | 189 / 200 | 0–3 | 33 | 0 | 0–4 | 26 | 344 / 400 | 50 / 0 | 0 / 0 | 11 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 104 / 191 | 179 / 200 | 0–3 | 38 | 0 | 0–4 | 15 | 322 / 400 | 50 / 0 | 0 / 0 | 9 | 0 |

### Table 2 (З2, both modes). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |

### Table 1 (З2, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 93 / 93 | 93 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 171 / 200 | 75 / 0 | 0 / 0 | 7 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 87 / 91 | 91 / 100 | 0–1 | 4 | 0 | 0–1 | 4 | 193 / 200 | 73 / 0 | 0 / 0 | 9 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 65 / 90 | 90 / 100 | 1–1 | 25 | 0 | 0–1 | 17 | 178 / 200 | 41 / 0 | 0 / 0 | 10 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 88 / 88 | 88 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 75 / 0 | 0 / 0 | 12 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 52 / 94 | 94 / 100 | 0–3 | 15 | 0 | 0–4 | 14 | 167 / 200 | 25 / 0 | 0 / 0 | 6 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 52 / 96 | 90 / 100 | 0–3 | 19 | 0 | 0–4 | 7 | 166 / 200 | 25 / 0 | 0 / 0 | 4 | 0 |

### Table 2 (З2, CHANNEL_FIFO). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |

### Table 1 (З2, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 93 / 93 | 93 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 171 / 200 | 75 / 0 | 0 / 0 | 7 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 87 / 91 | 91 / 100 | 0–1 | 4 | 0 | 0–1 | 4 | 193 / 200 | 73 / 0 | 0 / 0 | 9 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 62 / 90 | 90 / 100 | 1–2 | 25 | 0 | 0–1 | 16 | 179 / 200 | 41 / 0 | 0 / 0 | 10 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 88 / 88 | 88 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 200 / 200 | 75 / 0 | 0 / 0 | 12 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 54 / 95 | 95 / 100 | 0–3 | 18 | 0 | 0–4 | 12 | 177 / 200 | 25 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 52 / 95 | 89 / 100 | 0–3 | 19 | 0 | 0–4 | 8 | 156 / 200 | 25 / 0 | 0 / 0 | 5 | 0 |

### Table 2 (З2, RANDOM). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |

## Series З3: a short stop (5 steps)

Restart: after 5 scheduler steps or earlier, when the other nodes have no ready event; order A (the node restarts before the next request is sent). Sets of requests: one, two at once, four at once, one node twice, staggered.

### Table 1 (З3, both modes). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| one | variant 1 (v) | 50 / 50 | 50 | 48 / 50 | 48 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 358 / 400 | 0 / 0 | 0 / 0 | 0 | 2 |
| one | variant 2 (v) | 50 / 50 | 50 | 38 / 50 | 38 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 312 / 400 | 0 / 0 | 0 / 0 | 0 | 12 |
| one | variant 3 (v) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | 0 / 0 | 0 / 0 | 0 | 50 |
| one | variant 4 (i) | 50 / 50 | 50 | 6 / 50 | 6 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 38 / 400 | 0 / 0 | 0 / 0 | 0 | 44 |
| one | variant 5 (v) | 50 / 50 | 50 | 0 / 50 | 14 / 50 | 0–0 | 0 | 0 | 0–1 | 14 | 28 / 400 | 0 / 0 | 0 / 0 | 0 | 2 |
| one | variant 6 (i) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | 0 / 0 | 0 / 0 | 0 | 50 |
| two at once | reliable computation | 50 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| two at once | variant 1 (v) | 50 / 50 | 100 | 60 / 100 | 96 / 100 | 0–1 | 36 | 0 | 0–1 | 6 | 362 / 400 | 0 / 0 | 0 / 0 | 0 | 2 |
| two at once | variant 2 (v) | 50 / 50 | 100 | 53 / 100 | 74 / 100 | 0–1 | 21 | 0 | 0–1 | 5 | 282 / 400 | 0 / 0 | 0 / 0 | 0 | 13 |
| two at once | variant 3 (v) | 50 / 50 | 100 | 31 / 100 | 62 / 100 | 0–1 | 31 | 0 | 0–1 | 3 | 230 / 400 | 0 / 0 | 0 / 0 | 0 | 18 |
| two at once | variant 4 (i) | 50 / 50 | 100 | 32 / 100 | 60 / 100 | 0–1 | 28 | 0 | 0–1 | 6 | 202 / 400 | 0 / 0 | 0 / 0 | 0 | 20 |
| two at once | variant 5 (v) | 50 / 50 | 100 | 7 / 100 | 28 / 100 | 0–1 | 14 | 0 | 0–2 | 9 | 60 / 400 | 0 / 0 | 0 / 0 | 0 | 4 |
| two at once | variant 6 (i) | 50 / 50 | 100 | 13 / 100 | 28 / 100 | 0–1 | 14 | 0 | 0–2 | 4 | 94 / 400 | 0 / 0 | 0 / 0 | 0 | 15 |
| four at once, one node twice | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 200 | 100 / 194 | 170 / 200 | 0–3 | 36 | 0 | 0–3 | 6 | 320 / 400 | 0 / 0 | 0 / 0 | 6 | 6 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 200 | 87 / 196 | 164 / 200 | 0–3 | 40 | 0 | 0–2 | 3 | 331 / 400 | 0 / 0 | 0 / 0 | 4 | 8 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 200 | 66 / 200 | 148 / 200 | 0–3 | 37 | 0 | 0–4 | 2 | 279 / 400 | 0 / 0 | 0 / 0 | 0 | 10 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 200 | 68 / 174 | 128 / 200 | 0–3 | 34 | 0 | 0–2 | 2 | 274 / 400 | 0 / 0 | 0 / 0 | 26 | 4 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 200 | 28 / 200 | 72 / 200 | 0–3 | 18 | 0 | 0–4 | 3 | 116 / 400 | 0 / 0 | 0 / 0 | 0 | 6 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 200 | 27 / 200 | 88 / 200 | 0–3 | 22 | 0 | 0–4 | 5 | 136 / 400 | 0 / 0 | 0 / 0 | 0 | 21 |
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 400 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 58 / 200 | 152 / 200 | 0–3 | 36 | 0 | 0–3 | 6 | 274 / 400 | 2 / 2 | 148 / 34 | 0 | 12 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 47 / 200 | 128 / 200 | 0–3 | 32 | 0 | 0–0 | 0 | 254 / 400 | 2 / 2 | 144 / 52 | 0 | 18 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 41 / 194 | 90 / 200 | 0–3 | 23 | 0 | 0–1 | 2 | 224 / 400 | 10 / 6 | 72 / 64 | 6 | 23 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 10 / 198 | 32 / 200 | 0–3 | 8 | 0 | 0–0 | 0 | 60 / 400 | 2 / 0 | 148 / 124 | 2 | 40 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 38 / 196 | 92 / 200 | 0–3 | 23 | 0 | 0–4 | 7 | 164 / 400 | 10 / 6 | 40 / 26 | 4 | 6 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 37 / 198 | 100 / 200 | 0–3 | 25 | 0 | 0–4 | 9 | 192 / 400 | 10 / 6 | 40 / 36 | 2 | 22 |
| all | reliable computation | 200 | 550 | 0 / 550 | 0 / 550 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1600 | — | — | 0 | — |
| all | variant 1 (v) | 200 / 200 | 550 | 266 / 544 | 466 / 550 | 0–3 | 108 | 0 | 0–3 | 18 | 1314 / 1600 | 2 / 2 | 148 / 34 | 6 | 22 |
| all | variant 2 (v) | 200 / 200 | 550 | 225 / 546 | 404 / 550 | 0–3 | 93 | 0 | 0–2 | 8 | 1179 / 1600 | 2 / 2 | 144 / 52 | 4 | 51 |
| all | variant 3 (v) | 200 / 200 | 550 | 138 / 544 | 300 / 550 | 0–3 | 91 | 0 | 0–4 | 7 | 733 / 1600 | 10 / 6 | 72 / 64 | 6 | 101 |
| all | variant 4 (i) | 200 / 200 | 550 | 116 / 522 | 226 / 550 | 0–3 | 70 | 0 | 0–2 | 8 | 574 / 1600 | 2 / 0 | 148 / 124 | 28 | 108 |
| all | variant 5 (v) | 200 / 200 | 550 | 73 / 546 | 206 / 550 | 0–3 | 55 | 0 | 0–4 | 33 | 368 / 1600 | 10 / 6 | 40 / 26 | 4 | 18 |
| all | variant 6 (i) | 200 / 200 | 550 | 77 / 548 | 216 / 550 | 0–3 | 61 | 0 | 0–4 | 18 | 422 / 1600 | 10 / 6 | 40 / 36 | 2 | 108 |

### Table 2 (З3, both modes). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 48 | 0 |
| one | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 38 | 0 |
| one | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 6 | 0 |
| one | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 14 | 0 |
| one | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 48 | 0 |
| two at once | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 37 | 0 |
| two at once | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 31 | 0 |
| two at once | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 30 | 0 |
| two at once | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 14 | 0 |
| two at once | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 14 | 0 |
| four at once, one node twice | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 44 | 0 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 42 | 0 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 37 | 0 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 46 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 18 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 22 | 0 |
| staggered | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 38 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 32 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 27 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 10 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 27 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 27 | 0 |
| all | reliable computation | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 178 | 0 |
| all | variant 2 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 149 | 0 |
| all | variant 3 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 95 | 0 |
| all | variant 4 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 92 | 0 |
| all | variant 5 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 73 | 0 |
| all | variant 6 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 63 | 0 |

### Table 1 (З3, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 24 / 25 | 24 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 179 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| one | variant 2 (v) | 25 / 25 | 25 | 19 / 25 | 19 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 156 / 200 | 0 / 0 | 0 / 0 | 0 | 6 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 3 / 25 | 3 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 19 / 200 | 0 / 0 | 0 / 0 | 0 | 22 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 7 / 25 | 0–0 | 0 | 0 | 0–1 | 7 | 14 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 30 / 50 | 48 / 50 | 0–1 | 18 | 0 | 0–1 | 3 | 181 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 28 / 50 | 38 / 50 | 0–1 | 10 | 0 | 0–1 | 2 | 144 / 200 | 0 / 0 | 0 / 0 | 0 | 6 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 15 / 50 | 30 / 50 | 0–1 | 15 | 0 | 0–1 | 1 | 111 / 200 | 0 / 0 | 0 / 0 | 0 | 10 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 16 / 50 | 30 / 50 | 0–1 | 14 | 0 | 0–1 | 3 | 101 / 200 | 0 / 0 | 0 / 0 | 0 | 10 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 3 / 50 | 14 / 50 | 0–1 | 7 | 0 | 0–2 | 5 | 29 / 200 | 0 / 0 | 0 / 0 | 0 | 2 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 7 / 50 | 16 / 50 | 0–1 | 8 | 0 | 0–2 | 2 | 54 / 200 | 0 / 0 | 0 / 0 | 0 | 6 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 50 / 97 | 85 / 100 | 0–3 | 18 | 0 | 0–3 | 3 | 160 / 200 | 0 / 0 | 0 / 0 | 3 | 3 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 45 / 98 | 86 / 100 | 0–3 | 21 | 0 | 0–2 | 2 | 170 / 200 | 0 / 0 | 0 / 0 | 2 | 3 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 39 / 100 | 84 / 100 | 0–3 | 21 | 0 | 0–4 | 1 | 159 / 200 | 0 / 0 | 0 / 0 | 0 | 3 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 34 / 87 | 64 / 100 | 0–3 | 17 | 0 | 0–2 | 1 | 137 / 200 | 0 / 0 | 0 / 0 | 13 | 2 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 18 / 100 | 40 / 100 | 0–3 | 10 | 0 | 0–4 | 1 | 68 / 200 | 0 / 0 | 0 / 0 | 0 | 3 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 15 / 100 | 48 / 100 | 0–3 | 12 | 0 | 0–4 | 2 | 71 / 200 | 0 / 0 | 0 / 0 | 0 | 9 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 29 / 100 | 76 / 100 | 0–3 | 18 | 0 | 0–3 | 3 | 137 / 200 | 1 / 1 | 74 / 17 | 0 | 6 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 24 / 100 | 64 / 100 | 0–3 | 16 | 0 | 0–0 | 0 | 127 / 200 | 1 / 1 | 72 / 26 | 0 | 9 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 21 / 97 | 47 / 100 | 0–3 | 12 | 0 | 0–1 | 1 | 118 / 200 | 5 / 3 | 36 / 32 | 3 | 11 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 5 / 99 | 16 / 100 | 0–3 | 4 | 0 | 0–0 | 0 | 30 / 200 | 1 / 0 | 74 / 62 | 1 | 20 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 16 / 98 | 40 / 100 | 0–3 | 10 | 0 | 0–4 | 4 | 67 / 200 | 5 / 3 | 20 / 13 | 2 | 3 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 20 / 99 | 52 / 100 | 0–3 | 13 | 0 | 0–3 | 4 | 106 / 200 | 5 / 3 | 20 / 17 | 1 | 11 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 800 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 133 / 272 | 233 / 275 | 0–3 | 54 | 0 | 0–3 | 9 | 657 / 800 | 1 / 1 | 74 / 17 | 3 | 11 |
| all | variant 2 (v) | 100 / 100 | 275 | 116 / 273 | 207 / 275 | 0–3 | 47 | 0 | 0–2 | 4 | 597 / 800 | 1 / 1 | 72 / 26 | 2 | 24 |
| all | variant 3 (v) | 100 / 100 | 275 | 75 / 272 | 161 / 275 | 0–3 | 48 | 0 | 0–4 | 3 | 388 / 800 | 5 / 3 | 36 / 32 | 3 | 49 |
| all | variant 4 (i) | 100 / 100 | 275 | 58 / 261 | 113 / 275 | 0–3 | 35 | 0 | 0–2 | 4 | 287 / 800 | 1 / 0 | 74 / 62 | 14 | 54 |
| all | variant 5 (v) | 100 / 100 | 275 | 37 / 273 | 101 / 275 | 0–3 | 27 | 0 | 0–4 | 17 | 178 / 800 | 5 / 3 | 20 / 13 | 2 | 9 |
| all | variant 6 (i) | 100 / 100 | 275 | 42 / 274 | 116 / 275 | 0–3 | 33 | 0 | 0–4 | 8 | 231 / 800 | 5 / 3 | 20 / 17 | 1 | 51 |

### Table 2 (З3, CHANNEL_FIFO). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 7 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 7 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 8 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 23 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 10 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 12 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 14 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 12 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 14 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 89 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 76 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 50 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 46 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 36 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 34 | 0 |

### Table 1 (З3, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 24 / 25 | 24 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 179 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| one | variant 2 (v) | 25 / 25 | 25 | 19 / 25 | 19 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 156 / 200 | 0 / 0 | 0 / 0 | 0 | 6 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 3 / 25 | 3 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 19 / 200 | 0 / 0 | 0 / 0 | 0 | 22 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 7 / 25 | 0–0 | 0 | 0 | 0–1 | 7 | 14 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | 0 / 0 | 0 / 0 | 0 | 25 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 30 / 50 | 48 / 50 | 0–1 | 18 | 0 | 0–1 | 3 | 181 / 200 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 25 / 50 | 36 / 50 | 0–1 | 11 | 0 | 0–1 | 3 | 138 / 200 | 0 / 0 | 0 / 0 | 0 | 7 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 16 / 50 | 32 / 50 | 0–1 | 16 | 0 | 0–1 | 2 | 119 / 200 | 0 / 0 | 0 / 0 | 0 | 8 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 16 / 50 | 30 / 50 | 0–1 | 14 | 0 | 0–1 | 3 | 101 / 200 | 0 / 0 | 0 / 0 | 0 | 10 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 4 / 50 | 14 / 50 | 0–1 | 7 | 0 | 0–2 | 4 | 31 / 200 | 0 / 0 | 0 / 0 | 0 | 2 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 6 / 50 | 12 / 50 | 0–1 | 6 | 0 | 0–1 | 2 | 40 / 200 | 0 / 0 | 0 / 0 | 0 | 9 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 50 / 97 | 85 / 100 | 0–3 | 18 | 0 | 0–3 | 3 | 160 / 200 | 0 / 0 | 0 / 0 | 3 | 3 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 42 / 98 | 78 / 100 | 0–3 | 19 | 0 | 0–2 | 1 | 161 / 200 | 0 / 0 | 0 / 0 | 2 | 5 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 27 / 100 | 64 / 100 | 0–3 | 16 | 0 | 0–3 | 1 | 120 / 200 | 0 / 0 | 0 / 0 | 0 | 7 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 34 / 87 | 64 / 100 | 0–3 | 17 | 0 | 0–2 | 1 | 137 / 200 | 0 / 0 | 0 / 0 | 13 | 2 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 10 / 100 | 32 / 100 | 0–3 | 8 | 0 | 0–4 | 2 | 48 / 200 | 0 / 0 | 0 / 0 | 0 | 3 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 12 / 100 | 40 / 100 | 0–3 | 10 | 0 | 0–4 | 3 | 65 / 200 | 0 / 0 | 0 / 0 | 0 | 12 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 200 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 29 / 100 | 76 / 100 | 0–3 | 18 | 0 | 0–3 | 3 | 137 / 200 | 1 / 1 | 74 / 17 | 0 | 6 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 23 / 100 | 64 / 100 | 0–3 | 16 | 0 | 0–0 | 0 | 127 / 200 | 1 / 1 | 72 / 26 | 0 | 9 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 20 / 97 | 43 / 100 | 0–3 | 11 | 0 | 0–1 | 1 | 106 / 200 | 5 / 3 | 36 / 32 | 3 | 12 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 5 / 99 | 16 / 100 | 0–3 | 4 | 0 | 0–0 | 0 | 30 / 200 | 1 / 0 | 74 / 62 | 1 | 20 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 22 / 98 | 52 / 100 | 0–3 | 13 | 0 | 0–4 | 3 | 97 / 200 | 5 / 3 | 20 / 13 | 2 | 3 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 17 / 99 | 48 / 100 | 0–3 | 12 | 0 | 0–4 | 5 | 86 / 200 | 5 / 3 | 20 / 19 | 1 | 11 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 800 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 133 / 272 | 233 / 275 | 0–3 | 54 | 0 | 0–3 | 9 | 657 / 800 | 1 / 1 | 74 / 17 | 3 | 11 |
| all | variant 2 (v) | 100 / 100 | 275 | 109 / 273 | 197 / 275 | 0–3 | 46 | 0 | 0–2 | 4 | 582 / 800 | 1 / 1 | 72 / 26 | 2 | 27 |
| all | variant 3 (v) | 100 / 100 | 275 | 63 / 272 | 139 / 275 | 0–3 | 43 | 0 | 0–3 | 4 | 345 / 800 | 5 / 3 | 36 / 32 | 3 | 52 |
| all | variant 4 (i) | 100 / 100 | 275 | 58 / 261 | 113 / 275 | 0–3 | 35 | 0 | 0–2 | 4 | 287 / 800 | 1 / 0 | 74 / 62 | 14 | 54 |
| all | variant 5 (v) | 100 / 100 | 275 | 36 / 273 | 105 / 275 | 0–3 | 28 | 0 | 0–4 | 16 | 190 / 800 | 5 / 3 | 20 / 13 | 2 | 9 |
| all | variant 6 (i) | 100 / 100 | 275 | 35 / 274 | 100 / 275 | 0–3 | 28 | 0 | 0–4 | 10 | 191 / 800 | 5 / 3 | 20 / 19 | 1 | 57 |

### Table 2 (З3, RANDOM). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 7 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 18 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 7 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 6 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 23 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 8 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 10 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 13 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 13 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 89 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 73 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 45 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 46 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 37 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 29 | 0 |

## Technical metrics (group B)

### Table 3 (З1, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | variant 1 | 50 | 50 | 0 | — | — | — | 0 | — | — | — | 0–0 | 17 | 3 | 82 | 156 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 2 | 50 | 50 | 8 | 19 | 12 | 26 | 8 | 27 | 17 | 37 | 0–0 | 14 | 0 | 81 | 106 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 3 | 50 | 50 | 50 | 35 | 12 | 104 | 50 | 46 | 17 | 139 | 0–0 | 2 | 0 | 31 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 4 | 50 | 50 | 0 | — | — | — | 0 | — | — | — | 0–0 | 27 | 8 | 97 | 182 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 5 | 50 | 50 | 50 | 35 | 12 | 104 | 0 | — | — | — | 0–0 | 13 | 1 | 70 | 0 | 156 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 6 | 50 | 50 | 50 | 35 | 12 | 104 | 50 | 46 | 17 | 138 | 0–0 | 19 | 4 | 79 | 0 | 18 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 1 | 50 | 100 | 4 | 28.5 | 16 | 41 | 0 | — | — | — | 0–1 | 33 | 3 | 158 | 298 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 2 | 50 | 100 | 8 | 28 | 22 | 37 | 0 | — | — | — | 0–1 | 31 | 10 | 152 | 246 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 3 | 50 | 100 | 62 | 73 | 20 | 280 | 4 | 90.5 | 34 | 147 | 1–1 | 16.5 | 1 | 172 | 71 | 41 | 0 | 98 | 0 | 106 | 18 | 154 | 0 | 0 |
| two at once | variant 4 | 50 | 100 | 0 | — | — | — | 0 | — | — | — | 0–0 | 45 | 12 | 173 | 336 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 5 | 50 | 100 | 88 | 66.5 | 20 | 252 | 0 | — | — | — | 1–1 | 28.5 | 1 | 122 | 16 | 242 | 0 | 263 | 44 | 40 | 0 | 180 | 7 | 14 |
| two at once | variant 6 | 50 | 100 | 83 | 67 | 20 | 252 | 18 | 157.5 | 34 | 335 | 1–1 | 32.5 | 4 | 121 | 36 | 112 | 0 | 244 | 34 | 53 | 0 | 132 | 6 | 12 |
| four at once, one node twice | variant 1 | 50 | 200 | 6 | 53 | 29 | 351 | 0 | — | — | — | 0–1 | 74 | 2 | 261 | 554 | 0 | 6 | 0 | 0 | — | — | — | 0 | 0 |
| four at once, one node twice | variant 2 | 50 | 200 | 19 | 54 | 33 | 225 | 4 | 68.5 | 61 | 71 | 0–3 | 66 | 2 | 314 | 491 | 19 | 4 | 12 | 0 | 7 | 7 | 36 | 0 | 0 |
| four at once, one node twice | variant 3 | 50 | 200 | 101 | 131 | 37 | 466 | 4 | 68.5 | 61 | 71 | 1–3 | 41.5 | 0 | 275 | 173 | 120 | 0 | 114 | 0 | 44.5 | 7 | 260 | 0 | 0 |
| four at once, one node twice | variant 4 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 74.5 | 11 | 251 | 570 | 0 | 26 | 0 | 0 | — | — | — | 0 | 0 |
| four at once, one node twice | variant 5 | 50 | 200 | 166 | 150.5 | 39 | 580 | 0 | — | — | — | 1–3 | 33.5 | 4 | 241 | 45 | 372 | 0 | 693 | 20 | 34 | 0 | 226 | 5 | 10 |
| four at once, one node twice | variant 6 | 50 | 200 | 155 | 141 | 39 | 650 | 32 | 189 | 61 | 713 | 1–3 | 44 | 4 | 167 | 63 | 210 | 0 | 516 | 13 | 34 | 0 | 226 | 5 | 11 |
| staggered | variant 1 | 50 | 200 | 86 | 69 | 17 | 205 | 0 | — | — | — | 0–3 | 25 | 0 | 267 | 362 | 0 | 4 | 58 | 3 | 62 | 0 | 187 | 6 | 12 |
| staggered | variant 2 | 50 | 200 | 90 | 74 | 12 | 202 | 32 | 77 | 21 | 156 | 0–3 | 18 | 0 | 259 | 326 | 0 | 2 | 144 | 0 | 53 | 7 | 153 | 3 | 6 |
| staggered | variant 3 | 50 | 200 | 115 | 73 | 12 | 471 | 78 | 103.5 | 21 | 177 | 1–3 | 20.5 | 0 | 186 | 231 | 19 | 8 | 366 | 6 | 57 | 0 | 282 | 3 | 6 |
| staggered | variant 4 | 50 | 200 | 50 | 63.5 | 16 | 115 | 0 | — | — | — | 0–3 | 45 | 8 | 279 | 364 | 0 | 16 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 5 | 50 | 200 | 95 | 114 | 12 | 420 | 0 | — | — | — | 0–3 | 60 | 4 | 191 | 225 | 287 | 7 | 194 | 0 | 68 | 3 | 332 | 1 | 2 |
| staggered | variant 6 | 50 | 200 | 97 | 130 | 12 | 411 | 22 | 43 | 18 | 77 | 0–3 | 66 | 4 | 231 | 192 | 136 | 7 | 189 | 0 | 57 | 5 | 328 | 1 | 2 |
| all | variant 1 | 200 | 550 | 96 | 65 | 16 | 351 | 0 | — | — | — | 0–3 | 32 | 0 | 267 | 1370 | 0 | 10 | 58 | 3 | 62 | 0 | 187 | 6 | 12 |
| all | variant 2 | 200 | 550 | 125 | 65 | 12 | 225 | 44 | 70.5 | 17 | 156 | 0–3 | 30 | 0 | 314 | 1169 | 19 | 6 | 156 | 0 | 50 | 7 | 153 | 3 | 6 |
| all | variant 3 | 200 | 550 | 328 | 90 | 12 | 471 | 136 | 71 | 17 | 177 | 0–3 | 15 | 0 | 275 | 475 | 180 | 8 | 578 | 6 | 63 | 0 | 282 | 3 | 6 |
| all | variant 4 | 200 | 550 | 50 | 63.5 | 16 | 115 | 0 | — | — | — | 0–3 | 45.5 | 8 | 279 | 1452 | 0 | 42 | 0 | 0 | — | — | — | 0 | 0 |
| all | variant 5 | 200 | 550 | 399 | 104 | 12 | 580 | 0 | — | — | — | 0–3 | 29 | 1 | 241 | 286 | 1057 | 7 | 1150 | 64 | 40 | 0 | 332 | 13 | 26 |
| all | variant 6 | 200 | 550 | 385 | 104 | 12 | 650 | 122 | 71 | 17 | 713 | 0–3 | 34.5 | 4 | 231 | 291 | 476 | 7 | 949 | 47 | 40 | 0 | 328 | 12 | 25 |

### Table 4 (З1, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 | position 3 |
|---|---|---|---|---|
| p0 | 24 | 24 | 0 | 0 |
| p1 | 25 | 4 | 21 | 0 |
| p2 | 7 | 4 | 3 | 0 |
| p3 | 5 | 3 | 2 | 0 |
| p4 | 5 | 2 | 2 | 1 |
| p5 | 4 | 0 | 4 | 0 |
| p6 | 1 | 0 | 1 | 0 |
| p8 | 2 | 0 | 2 | 0 |
| p10 | 2 | 0 | 2 | 0 |

The largest number of records under one mark t: 3.

### Table 3 (З2, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | variant 1 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 65 | 13 | 267 | 586 | 0 | 14 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 2 | 50 | 200 | 8 | 33 | 19 | 47 | 0 | — | — | — | 0–1 | 63 | 10 | 259 | 552 | 0 | 18 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 3 | 50 | 200 | 53 | 93 | 22 | 471 | 0 | — | — | — | 1–2 | 51 | 5 | 186 | 335 | 19 | 20 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 4 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 77 | 22 | 279 | 460 | 0 | 24 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 5 | 50 | 200 | 83 | 140 | 12 | 420 | 0 | — | — | — | 0–3 | 60 | 8 | 191 | 239 | 287 | 11 | 152 | 0 | 71 | 3 | 332 | 1 | 2 |
| staggered | variant 6 | 50 | 200 | 87 | 145 | 12 | 411 | 12 | 41.5 | 18 | 55 | 0–3 | 66 | 11 | 231 | 200 | 136 | 9 | 143 | 0 | 62 | 5 | 328 | 1 | 2 |

### Table 4 (З2, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p4 | 2 | 2 | 0 |
| p10 | 2 | 0 | 2 |

The largest number of records under one mark t: 2.

### Table 3 (З3, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | variant 1 | 50 | 50 | 2 | 48 | 48 | 48 | 2 | 64 | 64 | 64 | 0–0 | 5 | 3 | 5 | 68 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 2 | 50 | 50 | 12 | 24 | 12 | 78 | 12 | 34 | 17 | 97 | 0–0 | 5 | 0 | 5 | 54 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 3 | 50 | 50 | 50 | 35 | 12 | 104 | 50 | 46 | 17 | 139 | 0–0 | 2 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 4 | 50 | 50 | 44 | 35 | 12 | 104 | 44 | 48 | 17 | 139 | 0–0 | 5 | 5 | 5 | 6 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 5 | 50 | 50 | 50 | 35 | 12 | 104 | 36 | 57.5 | 37 | 141 | 0–0 | 5 | 1 | 5 | 0 | 74 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 6 | 50 | 50 | 50 | 35 | 12 | 104 | 50 | 46 | 17 | 139 | 0–0 | 5 | 4 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 1 | 50 | 100 | 40 | 68 | 16 | 149 | 4 | 134.5 | 133 | 136 | 0–1 | 5 | 3 | 5 | 72 | 0 | 0 | 16 | 0 | 42 | 6 | 78 | 0 | 0 |
| two at once | variant 2 | 50 | 100 | 47 | 87 | 23 | 175 | 26 | 103.5 | 76 | 151 | 0–1 | 5 | 5 | 5 | 65 | 0 | 0 | 108 | 35 | 38 | 0 | 141 | 4 | 8 |
| two at once | variant 3 | 50 | 100 | 69 | 67 | 20 | 261 | 38 | 148.5 | 34 | 343 | 1–1 | 5 | 1 | 5 | 47 | 4 | 0 | 166 | 62 | 28 | 0 | 168 | 7 | 14 |
| two at once | variant 4 | 50 | 100 | 68 | 66 | 17 | 250 | 40 | 101.5 | 37 | 303 | 0–1 | 5 | 5 | 5 | 34 | 0 | 0 | 168 | 11 | 81 | 0 | 156 | 1 | 2 |
| two at once | variant 5 | 50 | 100 | 93 | 67 | 20 | 252 | 72 | 133.5 | 68 | 316 | 1–1 | 5 | 1 | 5 | 7 | 71 | 0 | 340 | 51 | 53 | 0 | 144 | 7 | 14 |
| two at once | variant 6 | 50 | 100 | 87 | 67 | 20 | 252 | 72 | 119.5 | 34 | 335 | 1–1 | 5 | 4 | 5 | 25 | 36 | 0 | 306 | 42 | 53 | 0 | 156 | 6 | 12 |
| four at once, one node twice | variant 1 | 50 | 200 | 94 | 144.5 | 29 | 490 | 24 | 266 | 165 | 295 | 0–3 | 5 | 2 | 5 | 84 | 0 | 6 | 178 | 8 | 35 | 0 | 108 | 4 | 8 |
| four at once, one node twice | variant 2 | 50 | 200 | 109 | 131 | 32 | 398 | 32 | 270 | 61 | 298 | 0–3 | 5 | 2 | 5 | 89 | 0 | 4 | 193 | 22 | 24 | 0 | 99 | 4 | 8 |
| four at once, one node twice | variant 3 | 50 | 200 | 134 | 144 | 37 | 479 | 52 | 296.5 | 61 | 680 | 1–3 | 5 | 0 | 5 | 80 | 12 | 0 | 361 | 17 | 41 | 0 | 238 | 7 | 14 |
| four at once, one node twice | variant 4 | 50 | 200 | 106 | 126 | 41 | 481 | 46 | 210.5 | 78 | 599 | 0–3 | 5 | 5 | 5 | 56 | 0 | 26 | 290 | 9 | 54 | 0 | 240 | 3 | 6 |
| four at once, one node twice | variant 5 | 50 | 200 | 172 | 143.5 | 39 | 646 | 128 | 271 | 91 | 722 | 1–3 | 5 | 4 | 5 | 31 | 75 | 0 | 852 | 40 | 30 | 0 | 250 | 8 | 16 |
| four at once, one node twice | variant 6 | 50 | 200 | 173 | 140 | 39 | 591 | 112 | 210.5 | 61 | 708 | 1–3 | 5 | 4 | 5 | 31 | 44 | 0 | 792 | 23 | 35 | 0 | 226 | 7 | 15 |
| staggered | variant 1 | 50 | 200 | 142 | 103 | 17 | 346 | 48 | 253 | 80 | 441 | 0–3 | 5 | 0 | 5 | 60 | 0 | 0 | 366 | 8 | 103 | 0 | 283 | 5 | 10 |
| staggered | variant 2 | 50 | 200 | 153 | 100 | 12 | 519 | 72 | 161.5 | 21 | 614 | 1–3 | 5 | 0 | 5 | 50 | 0 | 0 | 438 | 6 | 71 | 0 | 256 | 5 | 10 |
| staggered | variant 3 | 50 | 200 | 153 | 89 | 12 | 407 | 104 | 123.5 | 21 | 631 | 1–3 | 5 | 0 | 5 | 65 | 0 | 6 | 506 | 6 | 67 | 0 | 282 | 4 | 8 |
| staggered | variant 4 | 50 | 200 | 188 | 105.5 | 16 | 551 | 166 | 173.5 | 25 | 702 | 1–3 | 5 | 5 | 5 | 8 | 0 | 2 | 1004 | 14 | 87 | 0 | 335 | 8 | 16 |
| staggered | variant 5 | 50 | 200 | 158 | 108 | 12 | 471 | 104 | 182.5 | 40 | 675 | 1–3 | 5 | 4 | 5 | 51 | 55 | 4 | 674 | 0 | 76 | 1 | 356 | 4 | 8 |
| staggered | variant 6 | 50 | 200 | 161 | 104 | 12 | 551 | 98 | 154 | 18 | 670 | 1–3 | 5 | 4 | 5 | 44 | 3 | 2 | 613 | 8 | 75 | 0 | 335 | 6 | 12 |
| all | variant 1 | 200 | 550 | 278 | 109 | 16 | 490 | 78 | 253 | 64 | 441 | 0–3 | 5 | 0 | 5 | 284 | 0 | 6 | 560 | 16 | 74 | 0 | 283 | 9 | 18 |
| all | variant 2 | 200 | 550 | 321 | 102 | 12 | 519 | 142 | 134 | 17 | 614 | 0–3 | 5 | 0 | 5 | 258 | 0 | 4 | 739 | 63 | 53 | 0 | 256 | 13 | 26 |
| all | variant 3 | 200 | 550 | 406 | 96.5 | 12 | 479 | 244 | 126 | 17 | 680 | 0–3 | 5 | 0 | 5 | 192 | 16 | 6 | 1033 | 85 | 47 | 0 | 282 | 18 | 36 |
| all | variant 4 | 200 | 550 | 406 | 97 | 12 | 551 | 296 | 142 | 17 | 702 | 0–3 | 5 | 5 | 5 | 104 | 0 | 28 | 1462 | 34 | 75 | 0 | 335 | 12 | 24 |
| all | variant 5 | 200 | 550 | 473 | 104 | 12 | 646 | 340 | 175 | 37 | 722 | 0–3 | 5 | 1 | 5 | 89 | 275 | 4 | 1866 | 91 | 53 | 0 | 356 | 19 | 38 |
| all | variant 6 | 200 | 550 | 471 | 104 | 12 | 591 | 332 | 153 | 17 | 708 | 0–3 | 5 | 4 | 5 | 100 | 83 | 2 | 1711 | 73 | 50 | 0 | 335 | 19 | 39 |

### Table 4 (З3, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 | position 3 |
|---|---|---|---|---|
| p0 | 50 | 50 | 0 | 0 |
| p1 | 61 | 18 | 43 | 0 |
| p2 | 13 | 10 | 3 | 0 |
| p3 | 10 | 3 | 7 | 0 |
| p4 | 21 | 9 | 11 | 1 |
| p5 | 10 | 0 | 10 | 0 |
| p6 | 6 | 0 | 6 | 0 |
| p7 | 4 | 0 | 4 | 0 |
| p8 | 2 | 0 | 2 | 0 |
| p10 | 4 | 0 | 4 | 0 |

The largest number of records under one mark t: 3.
