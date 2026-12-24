# Runs with a stopped node: 25 random connected graphs, 10..20 nodes

Command: `python crash_series.py`

```
Graphs:       25 random connected undirected graphs, one per seed (random.Random(5000 + seed)),
              10..20 nodes, as in results/reliable_series_random_10_20.md
Modes:        CHANNEL_FIFO, RANDOM
Scenarios:    one; two at once; four at once, one node twice; staggered (SCENARIOS of tests/test_ledger.py)
Seeds:        0..24 (25)
Node v:       random.Random(9000 + seed), among the nodes other than i with at least two neighbors
Observer:     not strict (violations are recorded), checks 1-6
З1:           runs 1200, stop happened in 1200, events 450872
              lost messages: wave 9776, registration 4374, client requests 60
              runs with a violation of check 1..6: 0, 0, 0, 0, 1073, 0
З2:           runs 300, stop happened in 300, events 156693
              lost messages: wave 3629, registration 1536, client requests 34
              runs with a violation of check 1..6: 0, 0, 0, 0, 299, 0
З3:           runs 1200, stop happened in 1200, events 605058
              lost messages: wave 1253, registration 425, client requests 34
              runs with a violation of check 1..6: 0, 0, 0, 0, 538, 0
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
| one | reliable computation | 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| one | variant 1 (v) | 50 / 50 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 690 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 50 / 50 | 50 | 44 / 50 | 44 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 686 / 762 | 0 / 0 | 0 / 0 | 0 | 6 |
| one | variant 3 (v) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | 0 / 0 | 0 / 0 | 0 | 50 |
| one | variant 4 (i) | 50 / 50 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 762 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 50 / 50 | 50 | 0 / 50 | 50 / 50 | 0–0 | 0 | 0 | 1–1 | 50 | 72 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | 0 / 0 | 0 / 0 | 0 | 18 |
| two at once | reliable computation | 50 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| two at once | variant 1 (v) | 50 / 50 | 100 | 100 / 100 | 100 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 700 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 50 / 50 | 100 | 94 / 100 | 100 / 100 | 0–1 | 6 | 0 | 0–1 | 6 | 736 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 50 / 50 | 100 | 32 / 100 | 96 / 100 | 0–1 | 48 | 0 | 0–2 | 23 | 510 / 762 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 4 (i) | 50 / 50 | 100 | 100 / 100 | 100 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 762 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 50 / 50 | 100 | 2 / 100 | 100 / 100 | 0–1 | 13 | 0 | 0–2 | 48 | 96 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 50 / 50 | 100 | 13 / 100 | 82 / 100 | 0–1 | 41 | 0 | 0–2 | 28 | 221 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 200 | 196 / 196 | 196 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 698 / 762 | 0 / 0 | 0 / 0 | 4 | 0 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 200 | 188 / 196 | 196 / 200 | 0–1 | 8 | 0 | 0–1 | 6 | 736 / 762 | 0 / 0 | 0 / 0 | 4 | 0 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 200 | 120 / 200 | 200 / 200 | 1–3 | 50 | 0 | 0–4 | 9 | 702 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 200 | 180 / 180 | 180 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 762 / 762 | 0 / 0 | 0 / 0 | 20 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 200 | 21 / 200 | 200 / 200 | 0–3 | 37 | 0 | 0–4 | 35 | 264 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 200 | 55 / 200 | 180 / 200 | 0–3 | 45 | 0 | 0–4 | 17 | 443 / 762 | 0 / 0 | 0 / 0 | 0 | 1 |
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 174 / 192 | 192 / 200 | 0–3 | 6 | 0 | 0–3 | 6 | 674 / 762 | 132 / 0 | 18 / 0 | 8 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 170 / 192 | 176 / 200 | 0–3 | 2 | 0 | 0–0 | 0 | 708 / 762 | 120 / 0 | 18 / 12 | 8 | 4 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 126 / 194 | 194 / 200 | 1–3 | 50 | 0 | 0–4 | 16 | 729 / 762 | 8 / 0 | 0 / 0 | 6 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 190 / 190 | 190 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 762 / 762 | 150 / 0 | 0 / 0 | 10 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 32 / 200 | 200 / 200 | 0–3 | 30 | 0 | 0–4 | 29 | 329 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 45 / 200 | 196 / 200 | 0–3 | 49 | 0 | 0–4 | 22 | 412 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | reliable computation | 200 | 550 | 0 / 550 | 0 / 550 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 3048 | — | — | 0 | — |
| all | variant 1 (v) | 200 / 200 | 550 | 520 / 538 | 538 / 550 | 0–3 | 6 | 0 | 0–3 | 6 | 2762 / 3048 | 132 / 0 | 18 / 0 | 12 | 0 |
| all | variant 2 (v) | 200 / 200 | 550 | 496 / 538 | 516 / 550 | 0–3 | 16 | 0 | 0–1 | 12 | 2866 / 3048 | 120 / 0 | 18 / 12 | 12 | 10 |
| all | variant 3 (v) | 200 / 200 | 550 | 278 / 544 | 490 / 550 | 0–3 | 148 | 0 | 0–4 | 48 | 1941 / 3048 | 8 / 0 | 0 / 0 | 6 | 51 |
| all | variant 4 (i) | 200 / 200 | 550 | 520 / 520 | 520 / 550 | 0–0 | 0 | 0 | 0–0 | 0 | 3048 / 3048 | 150 / 0 | 0 / 0 | 30 | 0 |
| all | variant 5 (v) | 200 / 200 | 550 | 55 / 550 | 550 / 550 | 0–3 | 80 | 0 | 0–4 | 162 | 761 / 3048 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | variant 6 (i) | 200 / 200 | 550 | 113 / 550 | 458 / 550 | 0–3 | 135 | 0 | 0–4 | 67 | 1076 / 3048 | 0 / 0 | 0 / 0 | 0 | 19 |

### Table 2 (З1, both modes). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| one | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 44 | 0 |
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
| four at once, one node twice | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 45 | 0 |
| staggered | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 46 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 50 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 49 | 0 |
| all | reliable computation | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 2 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 190 | 0 |
| all | variant 3 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 148 | 0 |
| all | variant 4 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 5 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 200 | 0 |
| all | variant 6 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 135 | 0 |

### Table 1 (З1, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 345 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 25 / 25 | 25 | 22 / 25 | 22 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 343 / 381 | 0 / 0 | 0 / 0 | 0 | 3 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 25 / 25 | 0–0 | 0 | 0 | 1–1 | 25 | 36 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 9 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 350 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 47 / 50 | 50 / 50 | 0–1 | 3 | 0 | 0–1 | 3 | 368 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 18 / 50 | 48 / 50 | 0–1 | 24 | 0 | 0–2 | 10 | 280 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 2 / 50 | 50 / 50 | 0–1 | 8 | 0 | 0–2 | 23 | 61 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 6 / 50 | 42 / 50 | 0–1 | 21 | 0 | 0–2 | 15 | 105 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 98 / 98 | 98 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 349 / 381 | 0 / 0 | 0 / 0 | 2 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 95 / 98 | 98 / 100 | 0–1 | 3 | 0 | 0–1 | 3 | 368 / 381 | 0 / 0 | 0 / 0 | 2 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 59 / 100 | 100 / 100 | 1–3 | 25 | 0 | 0–4 | 5 | 340 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 90 / 90 | 90 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 10 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 11 / 100 | 100 / 100 | 0–3 | 19 | 0 | 0–4 | 16 | 152 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 31 / 100 | 92 / 100 | 0–3 | 23 | 0 | 0–4 | 7 | 241 / 381 | 0 / 0 | 0 / 0 | 0 | 1 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 87 / 96 | 96 / 100 | 0–3 | 3 | 0 | 0–3 | 3 | 337 / 381 | 66 / 0 | 9 / 0 | 4 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 85 / 96 | 88 / 100 | 0–3 | 1 | 0 | 0–0 | 0 | 354 / 381 | 60 / 0 | 9 / 6 | 4 | 2 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 67 / 97 | 97 / 100 | 1–3 | 25 | 0 | 0–1 | 9 | 372 / 381 | 4 / 0 | 0 / 0 | 3 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 15 / 100 | 100 / 100 | 0–3 | 12 | 0 | 0–4 | 15 | 163 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 23 / 100 | 96 / 100 | 0–3 | 24 | 0 | 0–4 | 10 | 212 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1524 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 260 / 269 | 269 / 275 | 0–3 | 3 | 0 | 0–3 | 3 | 1381 / 1524 | 66 / 0 | 9 / 0 | 6 | 0 |
| all | variant 2 (v) | 100 / 100 | 275 | 249 / 269 | 258 / 275 | 0–3 | 7 | 0 | 0–1 | 6 | 1433 / 1524 | 60 / 0 | 9 / 6 | 6 | 5 |
| all | variant 3 (v) | 100 / 100 | 275 | 144 / 272 | 245 / 275 | 0–3 | 74 | 0 | 0–4 | 24 | 992 / 1524 | 4 / 0 | 0 / 0 | 3 | 25 |
| all | variant 4 (i) | 100 / 100 | 275 | 260 / 260 | 260 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 1524 / 1524 | 75 / 0 | 0 / 0 | 15 | 0 |
| all | variant 5 (v) | 100 / 100 | 275 | 28 / 275 | 275 / 275 | 0–3 | 39 | 0 | 0–4 | 79 | 412 / 1524 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | variant 6 (i) | 100 / 100 | 275 | 60 / 275 | 230 / 275 | 0–3 | 68 | 0 | 0–4 | 32 | 558 / 1524 | 0 / 0 | 0 / 0 | 0 | 10 |

### Table 2 (З1, CHANNEL_FIFO). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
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
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 23 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 95 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 74 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 68 | 0 |

### Table 1 (З1, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 345 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 2 (v) | 25 / 25 | 25 | 22 / 25 | 22 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 343 / 381 | 0 / 0 | 0 / 0 | 0 | 3 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 25 / 25 | 25 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 25 / 25 | 0–0 | 0 | 0 | 1–1 | 25 | 36 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 9 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 350 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 47 / 50 | 50 / 50 | 0–1 | 3 | 0 | 0–1 | 3 | 368 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 14 / 50 | 48 / 50 | 0–1 | 24 | 0 | 0–2 | 13 | 230 / 381 | 0 / 0 | 0 / 0 | 0 | 1 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 50 / 50 | 50 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 0 / 50 | 50 / 50 | 0–1 | 5 | 0 | 2–2 | 25 | 35 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 7 / 50 | 40 / 50 | 0–1 | 20 | 0 | 0–2 | 13 | 116 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 98 / 98 | 98 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 349 / 381 | 0 / 0 | 0 / 0 | 2 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 93 / 98 | 98 / 100 | 0–1 | 5 | 0 | 0–1 | 3 | 368 / 381 | 0 / 0 | 0 / 0 | 2 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 61 / 100 | 100 / 100 | 1–3 | 25 | 0 | 0–4 | 4 | 362 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 90 / 90 | 90 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 0 / 0 | 0 / 0 | 10 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 10 / 100 | 100 / 100 | 0–3 | 18 | 0 | 0–4 | 19 | 112 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 24 / 100 | 88 / 100 | 0–3 | 22 | 0 | 0–4 | 10 | 202 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 87 / 96 | 96 / 100 | 0–3 | 3 | 0 | 0–3 | 3 | 337 / 381 | 66 / 0 | 9 / 0 | 4 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 85 / 96 | 88 / 100 | 0–3 | 1 | 0 | 0–0 | 0 | 354 / 381 | 60 / 0 | 9 / 6 | 4 | 2 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 59 / 97 | 97 / 100 | 1–3 | 25 | 0 | 0–4 | 7 | 357 / 381 | 4 / 0 | 0 / 0 | 3 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 17 / 100 | 100 / 100 | 0–3 | 18 | 0 | 0–4 | 14 | 166 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 22 / 100 | 100 / 100 | 1–3 | 25 | 0 | 0–4 | 12 | 200 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1524 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 260 / 269 | 269 / 275 | 0–3 | 3 | 0 | 0–3 | 3 | 1381 / 1524 | 66 / 0 | 9 / 0 | 6 | 0 |
| all | variant 2 (v) | 100 / 100 | 275 | 247 / 269 | 258 / 275 | 0–3 | 9 | 0 | 0–1 | 6 | 1433 / 1524 | 60 / 0 | 9 / 6 | 6 | 5 |
| all | variant 3 (v) | 100 / 100 | 275 | 134 / 272 | 245 / 275 | 0–3 | 74 | 0 | 0–4 | 24 | 949 / 1524 | 4 / 0 | 0 / 0 | 3 | 26 |
| all | variant 4 (i) | 100 / 100 | 275 | 260 / 260 | 260 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 1524 / 1524 | 75 / 0 | 0 / 0 | 15 | 0 |
| all | variant 5 (v) | 100 / 100 | 275 | 27 / 275 | 275 / 275 | 0–3 | 41 | 0 | 0–4 | 83 | 349 / 1524 | 0 / 0 | 0 / 0 | 0 | 0 |
| all | variant 6 (i) | 100 / 100 | 275 | 53 / 275 | 228 / 275 | 0–3 | 67 | 0 | 0–4 | 35 | 518 / 1524 | 0 / 0 | 0 / 0 | 0 | 9 |

### Table 2 (З1, RANDOM). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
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
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 22 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 23 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 25 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 95 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 74 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 100 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 67 | 0 |

## Series З2: requests while the node is stopped

Restart: when the other nodes have no ready event; order B (the waiting requests are sent first, the node restarts once none is left). Sets of requests: staggered.

### Table 1 (З2, both modes). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 190 / 190 | 190 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 686 / 762 | 150 / 0 | 0 / 0 | 10 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 188 / 192 | 192 / 200 | 0–1 | 4 | 0 | 0–1 | 4 | 730 / 762 | 138 / 0 | 0 / 0 | 8 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 126 / 194 | 194 / 200 | 1–3 | 50 | 0 | 0–4 | 16 | 729 / 762 | 8 / 0 | 0 / 0 | 6 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 190 / 190 | 190 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 762 / 762 | 150 / 0 | 0 / 0 | 10 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 32 / 200 | 200 / 200 | 0–3 | 30 | 0 | 0–4 | 29 | 329 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 45 / 200 | 196 / 200 | 0–3 | 49 | 0 | 0–4 | 22 | 412 / 762 | 0 / 0 | 0 / 0 | 0 | 0 |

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
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 49 | 0 |

### Table 1 (З2, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 343 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 94 / 96 | 96 / 100 | 0–1 | 2 | 0 | 0–1 | 2 | 365 / 381 | 69 / 0 | 0 / 0 | 4 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 67 / 97 | 97 / 100 | 1–3 | 25 | 0 | 0–1 | 9 | 372 / 381 | 4 / 0 | 0 / 0 | 3 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 15 / 100 | 100 / 100 | 0–3 | 12 | 0 | 0–4 | 15 | 163 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 23 / 100 | 96 / 100 | 0–3 | 24 | 0 | 0–4 | 10 | 212 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |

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
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 24 | 0 |

### Table 1 (З2, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 343 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 94 / 96 | 96 / 100 | 0–1 | 2 | 0 | 0–1 | 2 | 365 / 381 | 69 / 0 | 0 / 0 | 4 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 59 / 97 | 97 / 100 | 1–3 | 25 | 0 | 0–4 | 7 | 357 / 381 | 4 / 0 | 0 / 0 | 3 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 95 / 95 | 95 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 381 / 381 | 75 / 0 | 0 / 0 | 5 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 17 / 100 | 100 / 100 | 0–3 | 18 | 0 | 0–4 | 14 | 166 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 22 / 100 | 100 / 100 | 1–3 | 25 | 0 | 0–4 | 12 | 200 / 381 | 0 / 0 | 0 / 0 | 0 | 0 |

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
| one | reliable computation | 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| one | variant 1 (v) | 50 / 50 | 50 | 36 / 50 | 36 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 524 / 762 | 0 / 0 | 0 / 0 | 0 | 14 |
| one | variant 2 (v) | 50 / 50 | 50 | 32 / 50 | 32 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 482 / 762 | 0 / 0 | 0 / 0 | 0 | 18 |
| one | variant 3 (v) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | 0 / 0 | 0 / 0 | 0 | 50 |
| one | variant 4 (i) | 50 / 50 | 50 | 2 / 50 | 2 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 24 / 762 | 0 / 0 | 0 / 0 | 0 | 48 |
| one | variant 5 (v) | 50 / 50 | 50 | 0 / 50 | 6 / 50 | 0–0 | 0 | 0 | 0–1 | 6 | 24 / 762 | 0 / 0 | 0 / 0 | 0 | 10 |
| one | variant 6 (i) | 50 / 50 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | 0 / 0 | 0 / 0 | 0 | 50 |
| two at once | reliable computation | 50 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| two at once | variant 1 (v) | 50 / 50 | 100 | 46 / 100 | 76 / 100 | 0–1 | 30 | 0 | 0–1 | 4 | 538 / 762 | 0 / 0 | 0 / 0 | 0 | 12 |
| two at once | variant 2 (v) | 50 / 50 | 100 | 48 / 100 | 68 / 100 | 0–1 | 20 | 0 | 0–0 | 0 | 510 / 762 | 0 / 0 | 0 / 0 | 0 | 16 |
| two at once | variant 3 (v) | 50 / 50 | 100 | 21 / 100 | 42 / 100 | 0–1 | 21 | 0 | 0–1 | 3 | 312 / 762 | 0 / 0 | 0 / 0 | 0 | 28 |
| two at once | variant 4 (i) | 50 / 50 | 100 | 24 / 100 | 48 / 100 | 0–1 | 24 | 0 | 0–1 | 6 | 314 / 762 | 0 / 0 | 0 / 0 | 0 | 26 |
| two at once | variant 5 (v) | 50 / 50 | 100 | 2 / 100 | 10 / 100 | 0–1 | 5 | 0 | 0–2 | 3 | 49 / 762 | 0 / 0 | 0 / 0 | 0 | 11 |
| two at once | variant 6 (i) | 50 / 50 | 100 | 10 / 100 | 20 / 100 | 0–1 | 10 | 0 | 0–0 | 0 | 153 / 762 | 0 / 0 | 0 / 0 | 0 | 28 |
| four at once, one node twice | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 200 | 74 / 196 | 156 / 200 | 0–3 | 34 | 0 | 0–3 | 4 | 576 / 762 | 0 / 0 | 0 / 0 | 4 | 10 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 200 | 96 / 196 | 156 / 200 | 0–3 | 30 | 0 | 0–3 | 4 | 592 / 762 | 0 / 0 | 0 / 0 | 4 | 10 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 200 | 71 / 200 | 144 / 200 | 0–3 | 36 | 0 | 0–3 | 1 | 548 / 762 | 0 / 0 | 0 / 0 | 0 | 13 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 200 | 52 / 180 | 112 / 200 | 0–3 | 30 | 0 | 0–2 | 2 | 436 / 762 | 0 / 0 | 0 / 0 | 20 | 8 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 200 | 9 / 200 | 32 / 200 | 0–3 | 8 | 0 | 0–4 | 1 | 102 / 762 | 0 / 0 | 0 / 0 | 0 | 12 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 200 | 31 / 200 | 92 / 200 | 0–3 | 23 | 0 | 0–4 | 3 | 304 / 762 | 0 / 0 | 0 / 0 | 0 | 13 |
| staggered | reliable computation | 50 | 200 | 0 / 200 | 0 / 200 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 762 | — | — | 0 | — |
| staggered | variant 1 (v) | 50 / 50 | 200 | 32 / 200 | 120 / 200 | 0–3 | 30 | 0 | 0–3 | 4 | 428 / 762 | 2 / 0 | 148 / 60 | 0 | 20 |
| staggered | variant 2 (v) | 50 / 50 | 200 | 40 / 200 | 136 / 200 | 0–3 | 34 | 0 | 0–0 | 0 | 516 / 762 | 12 / 0 | 126 / 44 | 0 | 16 |
| staggered | variant 3 (v) | 50 / 50 | 200 | 68 / 194 | 144 / 200 | 0–3 | 37 | 0 | 0–0 | 0 | 568 / 762 | 6 / 4 | 2 / 2 | 6 | 11 |
| staggered | variant 4 (i) | 50 / 50 | 200 | 4 / 200 | 16 / 200 | 0–3 | 4 | 0 | 0–0 | 0 | 50 / 762 | 2 / 2 | 148 / 136 | 0 | 46 |
| staggered | variant 5 (v) | 50 / 50 | 200 | 17 / 200 | 44 / 200 | 0–3 | 11 | 0 | 0–0 | 0 | 165 / 762 | 0 / 0 | 0 / 0 | 0 | 14 |
| staggered | variant 6 (i) | 50 / 50 | 200 | 34 / 200 | 92 / 200 | 0–3 | 23 | 0 | 0–0 | 0 | 331 / 762 | 0 / 0 | 0 / 0 | 0 | 19 |
| all | reliable computation | 200 | 550 | 0 / 550 | 0 / 550 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 3048 | — | — | 0 | — |
| all | variant 1 (v) | 200 / 200 | 550 | 188 / 546 | 388 / 550 | 0–3 | 94 | 0 | 0–3 | 12 | 2066 / 3048 | 2 / 0 | 148 / 60 | 4 | 56 |
| all | variant 2 (v) | 200 / 200 | 550 | 216 / 546 | 392 / 550 | 0–3 | 84 | 0 | 0–3 | 4 | 2100 / 3048 | 12 / 0 | 126 / 44 | 4 | 60 |
| all | variant 3 (v) | 200 / 200 | 550 | 160 / 544 | 330 / 550 | 0–3 | 94 | 0 | 0–3 | 4 | 1428 / 3048 | 6 / 4 | 2 / 2 | 6 | 102 |
| all | variant 4 (i) | 200 / 200 | 550 | 82 / 530 | 178 / 550 | 0–3 | 58 | 0 | 0–2 | 8 | 824 / 3048 | 2 / 2 | 148 / 136 | 20 | 128 |
| all | variant 5 (v) | 200 / 200 | 550 | 28 / 550 | 92 / 550 | 0–3 | 24 | 0 | 0–4 | 10 | 340 / 3048 | 0 / 0 | 0 / 0 | 0 | 47 |
| all | variant 6 (i) | 200 / 200 | 550 | 75 / 550 | 204 / 550 | 0–3 | 56 | 0 | 0–4 | 3 | 788 / 3048 | 0 / 0 | 0 / 0 | 0 | 110 |

### Table 2 (З3, both modes). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 36 | 0 |
| one | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 32 | 0 |
| one | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 2 | 0 |
| one | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 6 | 0 |
| one | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 38 | 0 |
| two at once | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 34 | 0 |
| two at once | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 21 | 0 |
| two at once | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 24 | 0 |
| two at once | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 5 | 0 |
| two at once | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 10 | 0 |
| four at once, one node twice | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 40 | 0 |
| four at once, one node twice | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 40 | 0 |
| four at once, one node twice | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 36 | 0 |
| four at once, one node twice | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 42 | 0 |
| four at once, one node twice | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 8 | 0 |
| four at once, one node twice | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 23 | 0 |
| staggered | reliable computation | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 30 | 0 |
| staggered | variant 2 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 34 | 0 |
| staggered | variant 3 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 39 | 0 |
| staggered | variant 4 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 4 | 0 |
| staggered | variant 5 (v) | 50 / 50 | 0 | 0 | 0 | 0 | 11 | 0 |
| staggered | variant 6 (i) | 50 / 50 | 0 | 0 | 0 | 0 | 23 | 0 |
| all | reliable computation | 200 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 144 | 0 |
| all | variant 2 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 140 | 0 |
| all | variant 3 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 96 | 0 |
| all | variant 4 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 72 | 0 |
| all | variant 5 (v) | 200 / 200 | 0 | 0 | 0 | 0 | 30 | 0 |
| all | variant 6 (i) | 200 / 200 | 0 | 0 | 0 | 0 | 56 | 0 |

### Table 1 (З3, CHANNEL_FIFO). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 18 / 25 | 18 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 262 / 381 | 0 / 0 | 0 / 0 | 0 | 7 |
| one | variant 2 (v) | 25 / 25 | 25 | 16 / 25 | 16 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 241 / 381 | 0 / 0 | 0 / 0 | 0 | 9 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 1 / 25 | 1 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 12 / 381 | 0 / 0 | 0 / 0 | 0 | 24 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 3 / 25 | 0–0 | 0 | 0 | 0–1 | 3 | 12 / 381 | 0 / 0 | 0 / 0 | 0 | 5 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 23 / 50 | 38 / 50 | 0–1 | 15 | 0 | 0–1 | 2 | 269 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 25 / 50 | 34 / 50 | 0–1 | 9 | 0 | 0–0 | 0 | 255 / 381 | 0 / 0 | 0 / 0 | 0 | 8 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 13 / 50 | 26 / 50 | 0–1 | 13 | 0 | 0–1 | 2 | 190 / 381 | 0 / 0 | 0 / 0 | 0 | 11 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 12 / 50 | 24 / 50 | 0–1 | 12 | 0 | 0–1 | 3 | 157 / 381 | 0 / 0 | 0 / 0 | 0 | 13 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 2 / 50 | 6 / 50 | 0–1 | 3 | 0 | 0–2 | 1 | 38 / 381 | 0 / 0 | 0 / 0 | 0 | 7 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 4 / 50 | 8 / 50 | 0–1 | 4 | 0 | 0–0 | 0 | 61 / 381 | 0 / 0 | 0 / 0 | 0 | 16 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 37 / 98 | 78 / 100 | 0–3 | 17 | 0 | 0–3 | 2 | 288 / 381 | 0 / 0 | 0 / 0 | 2 | 5 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 48 / 98 | 78 / 100 | 0–3 | 15 | 0 | 0–3 | 2 | 296 / 381 | 0 / 0 | 0 / 0 | 2 | 5 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 34 / 100 | 72 / 100 | 0–3 | 18 | 0 | 0–0 | 0 | 263 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 26 / 90 | 56 / 100 | 0–3 | 15 | 0 | 0–2 | 1 | 218 / 381 | 0 / 0 | 0 / 0 | 10 | 4 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 6 / 100 | 20 / 100 | 0–3 | 5 | 0 | 0–0 | 0 | 68 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 22 / 100 | 56 / 100 | 0–3 | 14 | 0 | 0–4 | 1 | 186 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 16 / 100 | 60 / 100 | 0–3 | 15 | 0 | 0–3 | 2 | 214 / 381 | 1 / 0 | 74 / 30 | 0 | 10 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 20 / 100 | 68 / 100 | 0–3 | 17 | 0 | 0–0 | 0 | 258 / 381 | 6 / 0 | 63 / 22 | 0 | 8 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 39 / 97 | 74 / 100 | 0–3 | 19 | 0 | 0–0 | 0 | 296 / 381 | 3 / 2 | 1 / 1 | 3 | 5 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 2 / 100 | 8 / 100 | 0–3 | 2 | 0 | 0–0 | 0 | 25 / 381 | 1 / 1 | 74 / 68 | 0 | 23 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 8 / 100 | 24 / 100 | 0–3 | 6 | 0 | 0–0 | 0 | 94 / 381 | 0 / 0 | 0 / 0 | 0 | 9 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 20 / 100 | 52 / 100 | 0–3 | 13 | 0 | 0–0 | 0 | 180 / 381 | 0 / 0 | 0 / 0 | 0 | 11 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1524 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 94 / 273 | 194 / 275 | 0–3 | 47 | 0 | 0–3 | 6 | 1033 / 1524 | 1 / 0 | 74 / 30 | 2 | 28 |
| all | variant 2 (v) | 100 / 100 | 275 | 109 / 273 | 196 / 275 | 0–3 | 41 | 0 | 0–3 | 2 | 1050 / 1524 | 6 / 0 | 63 / 22 | 2 | 30 |
| all | variant 3 (v) | 100 / 100 | 275 | 86 / 272 | 172 / 275 | 0–3 | 50 | 0 | 0–1 | 2 | 749 / 1524 | 3 / 2 | 1 / 1 | 3 | 47 |
| all | variant 4 (i) | 100 / 100 | 275 | 41 / 265 | 89 / 275 | 0–3 | 29 | 0 | 0–2 | 4 | 412 / 1524 | 1 / 1 | 74 / 68 | 10 | 64 |
| all | variant 5 (v) | 100 / 100 | 275 | 16 / 275 | 53 / 275 | 0–3 | 14 | 0 | 0–2 | 4 | 212 / 1524 | 0 / 0 | 0 / 0 | 0 | 27 |
| all | variant 6 (i) | 100 / 100 | 275 | 46 / 275 | 116 / 275 | 0–3 | 31 | 0 | 0–4 | 1 | 427 / 1524 | 0 / 0 | 0 / 0 | 0 | 58 |

### Table 2 (З3, CHANNEL_FIFO). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 18 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 1 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 17 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 13 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 12 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 4 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 18 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 5 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 14 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 17 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 2 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 6 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 13 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 72 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 70 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 51 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 36 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 17 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 31 | 0 |

### Table 1 (З3, RANDOM). The state of the ledger (group A)

Per run at its end, over the runs where the stop happened. Units: runs, requests, waves, records, positions, nodes. 5 — positions at which two replicas differ (within the shorter one); 6 — records a replica misses compared with the longest one. A request is "sent while stopped" or "after the restart" by the step of the client's SEND; "lost" — no node received it (its addressee was stopped), so no wave started; requests not committed everywhere are counted among the received ones. "Runs in which nothing was lost": no message and no request was lost, so the stop only delayed the run. In reliable computation (the existing reports) every value of this table except the counts is 0.

| set of requests | row | runs (stop happened / all) | requests | waves not terminated / all waves | requests not committed everywhere / all requests | uncommitted records at the end (min–max) | runs with uncommitted records at the end | 5 (max) | 6 (min–max) | runs with 6 ≠ 0 | nodes with a wave without registration / all nodes | requests sent while stopped / committed everywhere | requests sent after the restart / committed everywhere | lost requests | runs in which nothing was lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| one | variant 1 (v) | 25 / 25 | 25 | 18 / 25 | 18 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 262 / 381 | 0 / 0 | 0 / 0 | 0 | 7 |
| one | variant 2 (v) | 25 / 25 | 25 | 16 / 25 | 16 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 241 / 381 | 0 / 0 | 0 / 0 | 0 | 9 |
| one | variant 3 (v) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| one | variant 4 (i) | 25 / 25 | 25 | 1 / 25 | 1 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 12 / 381 | 0 / 0 | 0 / 0 | 0 | 24 |
| one | variant 5 (v) | 25 / 25 | 25 | 0 / 25 | 3 / 25 | 0–0 | 0 | 0 | 0–1 | 3 | 12 / 381 | 0 / 0 | 0 / 0 | 0 | 5 |
| one | variant 6 (i) | 25 / 25 | 25 | 0 / 25 | 0 / 25 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | 0 / 0 | 0 / 0 | 0 | 25 |
| two at once | reliable computation | 25 | 50 | 0 / 50 | 0 / 50 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| two at once | variant 1 (v) | 25 / 25 | 50 | 23 / 50 | 38 / 50 | 0–1 | 15 | 0 | 0–1 | 2 | 269 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| two at once | variant 2 (v) | 25 / 25 | 50 | 23 / 50 | 34 / 50 | 0–1 | 11 | 0 | 0–0 | 0 | 255 / 381 | 0 / 0 | 0 / 0 | 0 | 8 |
| two at once | variant 3 (v) | 25 / 25 | 50 | 8 / 50 | 16 / 50 | 0–1 | 8 | 0 | 0–1 | 1 | 122 / 381 | 0 / 0 | 0 / 0 | 0 | 17 |
| two at once | variant 4 (i) | 25 / 25 | 50 | 12 / 50 | 24 / 50 | 0–1 | 12 | 0 | 0–1 | 3 | 157 / 381 | 0 / 0 | 0 / 0 | 0 | 13 |
| two at once | variant 5 (v) | 25 / 25 | 50 | 0 / 50 | 4 / 50 | 0–1 | 2 | 0 | 0–2 | 2 | 11 / 381 | 0 / 0 | 0 / 0 | 0 | 4 |
| two at once | variant 6 (i) | 25 / 25 | 50 | 6 / 50 | 12 / 50 | 0–1 | 6 | 0 | 0–0 | 0 | 92 / 381 | 0 / 0 | 0 / 0 | 0 | 12 |
| four at once, one node twice | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 100 | 37 / 98 | 78 / 100 | 0–3 | 17 | 0 | 0–3 | 2 | 288 / 381 | 0 / 0 | 0 / 0 | 2 | 5 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 100 | 48 / 98 | 78 / 100 | 0–3 | 15 | 0 | 0–3 | 2 | 296 / 381 | 0 / 0 | 0 / 0 | 2 | 5 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 100 | 37 / 100 | 72 / 100 | 0–3 | 18 | 0 | 0–3 | 1 | 285 / 381 | 0 / 0 | 0 / 0 | 0 | 7 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 100 | 26 / 90 | 56 / 100 | 0–3 | 15 | 0 | 0–2 | 1 | 218 / 381 | 0 / 0 | 0 / 0 | 10 | 4 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 100 | 3 / 100 | 12 / 100 | 0–3 | 3 | 0 | 0–4 | 1 | 34 / 381 | 0 / 0 | 0 / 0 | 0 | 6 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 100 | 9 / 100 | 36 / 100 | 0–3 | 9 | 0 | 0–4 | 2 | 118 / 381 | 0 / 0 | 0 / 0 | 0 | 7 |
| staggered | reliable computation | 25 | 100 | 0 / 100 | 0 / 100 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 381 | — | — | 0 | — |
| staggered | variant 1 (v) | 25 / 25 | 100 | 16 / 100 | 60 / 100 | 0–3 | 15 | 0 | 0–3 | 2 | 214 / 381 | 1 / 0 | 74 / 30 | 0 | 10 |
| staggered | variant 2 (v) | 25 / 25 | 100 | 20 / 100 | 68 / 100 | 0–3 | 17 | 0 | 0–0 | 0 | 258 / 381 | 6 / 0 | 63 / 22 | 0 | 8 |
| staggered | variant 3 (v) | 25 / 25 | 100 | 29 / 97 | 70 / 100 | 0–3 | 18 | 0 | 0–0 | 0 | 272 / 381 | 3 / 2 | 1 / 1 | 3 | 6 |
| staggered | variant 4 (i) | 25 / 25 | 100 | 2 / 100 | 8 / 100 | 0–3 | 2 | 0 | 0–0 | 0 | 25 / 381 | 1 / 1 | 74 / 68 | 0 | 23 |
| staggered | variant 5 (v) | 25 / 25 | 100 | 9 / 100 | 20 / 100 | 0–3 | 5 | 0 | 0–0 | 0 | 71 / 381 | 0 / 0 | 0 / 0 | 0 | 5 |
| staggered | variant 6 (i) | 25 / 25 | 100 | 14 / 100 | 40 / 100 | 0–3 | 10 | 0 | 0–0 | 0 | 151 / 381 | 0 / 0 | 0 / 0 | 0 | 8 |
| all | reliable computation | 100 | 275 | 0 / 275 | 0 / 275 | 0–0 | 0 | 0 | 0–0 | 0 | 0 / 1524 | — | — | 0 | — |
| all | variant 1 (v) | 100 / 100 | 275 | 94 / 273 | 194 / 275 | 0–3 | 47 | 0 | 0–3 | 6 | 1033 / 1524 | 1 / 0 | 74 / 30 | 2 | 28 |
| all | variant 2 (v) | 100 / 100 | 275 | 107 / 273 | 196 / 275 | 0–3 | 43 | 0 | 0–3 | 2 | 1050 / 1524 | 6 / 0 | 63 / 22 | 2 | 30 |
| all | variant 3 (v) | 100 / 100 | 275 | 74 / 272 | 158 / 275 | 0–3 | 44 | 0 | 0–3 | 2 | 679 / 1524 | 3 / 2 | 1 / 1 | 3 | 55 |
| all | variant 4 (i) | 100 / 100 | 275 | 41 / 265 | 89 / 275 | 0–3 | 29 | 0 | 0–2 | 4 | 412 / 1524 | 1 / 1 | 74 / 68 | 10 | 64 |
| all | variant 5 (v) | 100 / 100 | 275 | 12 / 275 | 39 / 275 | 0–3 | 10 | 0 | 0–4 | 6 | 128 / 1524 | 0 / 0 | 0 / 0 | 0 | 20 |
| all | variant 6 (i) | 100 / 100 | 275 | 29 / 275 | 88 / 275 | 0–3 | 25 | 0 | 0–4 | 2 | 361 / 1524 | 0 / 0 | 0 / 0 | 0 | 52 |

### Table 2 (З3, RANDOM). Runs with a violation of each check of the observer

Runs (where the stop happened) in which the check failed at least once. 1 — keys of records distinct; 2 — Lamport clock grows along the edges; 3 — every node got the marker before the termination; 4 — the shorter replica is a prefix of the longer; 5 — at the end replicas equal and hold all records; 6 — records of one node in the order of requests.

| set of requests | row | runs | check 1 | check 2 | check 3 | check 4 | check 5 | check 6 |
|---|---|---|---|---|---|---|---|---|
| one | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 18 | 0 |
| one | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 16 | 0 |
| one | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| one | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 1 | 0 |
| one | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| one | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| two at once | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| two at once | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 17 | 0 |
| two at once | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 8 | 0 |
| two at once | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 12 | 0 |
| two at once | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 2 | 0 |
| two at once | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 6 | 0 |
| four at once, one node twice | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| four at once, one node twice | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 20 | 0 |
| four at once, one node twice | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 18 | 0 |
| four at once, one node twice | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 21 | 0 |
| four at once, one node twice | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 3 | 0 |
| four at once, one node twice | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 9 | 0 |
| staggered | reliable computation | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| staggered | variant 1 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 15 | 0 |
| staggered | variant 2 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 17 | 0 |
| staggered | variant 3 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 19 | 0 |
| staggered | variant 4 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 2 | 0 |
| staggered | variant 5 (v) | 25 / 25 | 0 | 0 | 0 | 0 | 5 | 0 |
| staggered | variant 6 (i) | 25 / 25 | 0 | 0 | 0 | 0 | 10 | 0 |
| all | reliable computation | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| all | variant 1 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 72 | 0 |
| all | variant 2 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 70 | 0 |
| all | variant 3 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 45 | 0 |
| all | variant 4 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 36 | 0 |
| all | variant 5 (v) | 100 / 100 | 0 | 0 | 0 | 0 | 13 | 0 |
| all | variant 6 (i) | 100 / 100 | 0 | 0 | 0 | 0 | 25 | 0 |

## Technical metrics (group B)

### Table 3 (З1, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | variant 1 | 50 | 50 | 0 | — | — | — | 0 | — | — | — | 0–0 | 82 | 21 | 218 | 266 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 2 | 50 | 50 | 6 | 47 | 41 | 48 | 6 | 69 | 57 | 72 | 0–0 | 64 | 9 | 214 | 216 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 3 | 50 | 50 | 50 | 106 | 41 | 274 | 50 | 137 | 57 | 381 | 0–0 | 11 | 0 | 41 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 4 | 50 | 50 | 0 | — | — | — | 0 | — | — | — | 0–0 | 98 | 37 | 260 | 322 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 5 | 50 | 50 | 50 | 106 | 41 | 274 | 0 | — | — | — | 0–0 | 68 | 9 | 210 | 0 | 266 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 6 | 50 | 50 | 50 | 106 | 41 | 274 | 50 | 143 | 57 | 332 | 0–0 | 76 | 15 | 227 | 0 | 98 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 1 | 50 | 100 | 0 | — | — | — | 0 | — | — | — | 0–0 | 166 | 44 | 440 | 518 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 2 | 50 | 100 | 6 | 74 | 64 | 85 | 0 | — | — | — | 0–1 | 150 | 44 | 440 | 458 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 3 | 50 | 100 | 68 | 219 | 74 | 760 | 4 | 256.5 | 243 | 270 | 1–1 | 67.5 | 2 | 241 | 89 | 71 | 0 | 234 | 0 | 178 | 65 | 338 | 0 | 0 |
| two at once | variant 4 | 50 | 100 | 0 | — | — | — | 0 | — | — | — | 0–0 | 174 | 36 | 484 | 704 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 5 | 50 | 100 | 98 | 228 | 72 | 663 | 0 | — | — | — | 1–1 | 123 | 23 | 425 | 3 | 478 | 0 | 666 | 41 | 98 | 0 | 306 | 3 | 6 |
| two at once | variant 6 | 50 | 100 | 87 | 229 | 72 | 545 | 18 | 279.5 | 240 | 472 | 1–1 | 114.5 | 15 | 311 | 17 | 360 | 0 | 541 | 41 | 104 | 0 | 378 | 3 | 6 |
| four at once, one node twice | variant 1 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 328 | 93 | 874 | 1024 | 0 | 4 | 0 | 0 | — | — | — | 0 | 0 |
| four at once, one node twice | variant 2 | 50 | 200 | 8 | 140 | 112 | 536 | 0 | — | — | — | 0–1 | 295.5 | 78 | 843 | 910 | 10 | 4 | 0 | 0 | — | — | — | 0 | 0 |
| four at once, one node twice | variant 3 | 50 | 200 | 80 | 495 | 122 | 1753 | 0 | — | — | — | 1–3 | 211 | 9 | 488 | 345 | 188 | 0 | 162 | 19 | 219 | 0 | 592 | 1 | 2 |
| four at once, one node twice | variant 4 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 265 | 42 | 912 | 1218 | 0 | 20 | 0 | 0 | — | — | — | 0 | 0 |
| four at once, one node twice | variant 5 | 50 | 200 | 179 | 460 | 103 | 1628 | 0 | — | — | — | 1–3 | 207.5 | 19 | 641 | 27 | 753 | 0 | 1494 | 28 | 102 | 0 | 693 | 3 | 6 |
| four at once, one node twice | variant 6 | 50 | 200 | 145 | 491 | 116 | 1698 | 20 | 788.5 | 376 | 1270 | 1–3 | 165.5 | 15 | 659 | 88 | 614 | 0 | 957 | 19 | 102 | 0 | 693 | 2 | 4 |
| staggered | variant 1 | 50 | 200 | 18 | 122 | 51 | 170 | 0 | — | — | — | 0–3 | 312 | 3 | 883 | 1022 | 0 | 8 | 88 | 11 | 122 | 0 | 364 | 1 | 2 |
| staggered | variant 2 | 50 | 200 | 22 | 148 | 48 | 201 | 16 | 242 | 180 | 284 | 0–3 | 301 | 2 | 885 | 964 | 0 | 8 | 162 | 0 | 48 | 2 | 319 | 2 | 4 |
| staggered | variant 3 | 50 | 200 | 68 | 431.5 | 144 | 1301 | 0 | — | — | — | 1–3 | 206.5 | 3 | 396 | 446 | 119 | 6 | 54 | 0 | 194 | 37 | 288 | 1 | 2 |
| staggered | variant 4 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 306 | 119 | 886 | 1028 | 0 | 10 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 5 | 50 | 200 | 168 | 432 | 97 | 1568 | 0 | — | — | — | 1–3 | 240.5 | 1 | 884 | 43 | 867 | 0 | 1299 | 0 | 108 | 1 | 574 | 3 | 6 |
| staggered | variant 6 | 50 | 200 | 155 | 440 | 97 | 1247 | 4 | 1158.5 | 980 | 1208 | 1–3 | 224 | 50 | 537 | 68 | 550 | 0 | 1050 | 0 | 83 | 7 | 718 | 3 | 6 |
| all | variant 1 | 200 | 550 | 18 | 122 | 51 | 170 | 0 | — | — | — | 0–3 | 206 | 3 | 883 | 2830 | 0 | 12 | 88 | 11 | 122 | 0 | 364 | 1 | 2 |
| all | variant 2 | 200 | 550 | 42 | 137.5 | 41 | 536 | 22 | 213 | 57 | 284 | 0–3 | 199 | 2 | 885 | 2548 | 10 | 12 | 162 | 0 | 48 | 2 | 319 | 2 | 4 |
| all | variant 3 | 200 | 550 | 266 | 290.5 | 41 | 1753 | 54 | 159 | 57 | 381 | 0–3 | 103 | 0 | 488 | 880 | 378 | 6 | 450 | 19 | 182 | 0 | 592 | 2 | 4 |
| all | variant 4 | 200 | 550 | 0 | — | — | — | 0 | — | — | — | 0–0 | 194 | 36 | 912 | 3272 | 0 | 30 | 0 | 0 | — | — | — | 0 | 0 |
| all | variant 5 | 200 | 550 | 495 | 358 | 41 | 1628 | 0 | — | — | — | 0–3 | 147 | 1 | 884 | 73 | 2364 | 0 | 3459 | 69 | 103 | 0 | 693 | 9 | 18 |
| all | variant 6 | 200 | 550 | 437 | 358 | 41 | 1698 | 92 | 241 | 57 | 1270 | 0–3 | 117 | 15 | 659 | 173 | 1622 | 0 | 2548 | 60 | 102 | 0 | 718 | 8 | 16 |

### Table 4 (З1, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 11 | 11 | 0 |
| p1 | 16 | 6 | 10 |
| p3 | 3 | 3 | 0 |
| p5 | 3 | 0 | 3 |
| p6 | 1 | 1 | 0 |
| p7 | 3 | 1 | 2 |
| p9 | 6 | 0 | 6 |
| p10 | 1 | 0 | 1 |

The largest number of records under one mark t: 2.

### Table 3 (З2, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| staggered | variant 1 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 312 | 37 | 883 | 1050 | 0 | 10 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 2 | 50 | 200 | 4 | 79.5 | 56 | 103 | 0 | — | — | — | 0–1 | 301 | 17 | 885 | 994 | 0 | 8 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 3 | 50 | 200 | 68 | 431.5 | 144 | 1301 | 0 | — | — | — | 1–3 | 206.5 | 3 | 396 | 446 | 119 | 6 | 54 | 0 | 194 | 37 | 288 | 1 | 2 |
| staggered | variant 4 | 50 | 200 | 0 | — | — | — | 0 | — | — | — | 0–0 | 306 | 119 | 886 | 1028 | 0 | 10 | 0 | 0 | — | — | — | 0 | 0 |
| staggered | variant 5 | 50 | 200 | 168 | 432 | 97 | 1568 | 0 | — | — | — | 1–3 | 240.5 | 1 | 884 | 43 | 867 | 0 | 1299 | 0 | 108 | 1 | 574 | 3 | 6 |
| staggered | variant 6 | 50 | 200 | 155 | 440 | 97 | 1247 | 4 | 1158.5 | 980 | 1208 | 1–3 | 224 | 50 | 537 | 68 | 550 | 0 | 1050 | 0 | 83 | 7 | 718 | 3 | 6 |

### Table 4 (З2, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 |
|---|---|---|---|
| p0 | 1 | 1 | 0 |
| p1 | 3 | 3 | 0 |
| p3 | 3 | 3 | 0 |
| p5 | 3 | 0 | 3 |
| p7 | 1 | 0 | 1 |
| p9 | 3 | 0 | 3 |

The largest number of records under one mark t: 2.

### Table 3 (З3, both modes). Technical metrics (group B)

Over the runs where the stop happened. 1 — steps from the receipt of a request to the termination of its wave; 2 — steps from the receipt of a request to the commit of its record in every replica (both over the requests for which they exist; "requests for 1/2" gives their number); max_pending — the largest number of registered but uncommitted records in a node over the run (records); stopped — scheduler steps that passed while the node was stopped; lost — messages lost because their addressee was stopped (wave: WAVE and ECHO; registration; client requests); 7 — values of the scale ℕ × P between the keys of adjacent records of every replica; 8 — marks t shared by more than one record, and the records under them. Per mode: results/crash_series_runs.csv.

| set of requests | row | runs | requests | requests for 1 | 1: median | 1: min | 1: max | requests for 2 | 2: median | 2: min | 2: max | max_pending (min–max) | stopped: median | stopped: min | stopped: max | lost wave | lost registration | lost requests | 7: pairs | 7: pairs without a gap (0) | 7: median | 7: min | 7: max | 8: shared marks t | 8: records under them |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one | variant 1 | 50 | 50 | 14 | 150 | 47 | 182 | 14 | 186 | 72 | 268 | 0–0 | 5 | 5 | 5 | 44 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 2 | 50 | 50 | 18 | 89 | 41 | 152 | 18 | 127 | 57 | 199 | 0–0 | 5 | 5 | 5 | 84 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 3 | 50 | 50 | 50 | 106 | 41 | 274 | 50 | 153 | 57 | 338 | 0–0 | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 4 | 50 | 50 | 48 | 111 | 41 | 274 | 48 | 150 | 57 | 381 | 0–0 | 5 | 5 | 5 | 2 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 5 | 50 | 50 | 50 | 106 | 41 | 274 | 44 | 149.5 | 72 | 333 | 0–0 | 5 | 5 | 5 | 0 | 50 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| one | variant 6 | 50 | 50 | 50 | 106 | 41 | 274 | 50 | 147 | 57 | 381 | 0–0 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | — | — | — | 0 | 0 |
| two at once | variant 1 | 50 | 100 | 54 | 208.5 | 65 | 472 | 24 | 405 | 129 | 588 | 0–1 | 5 | 5 | 5 | 58 | 0 | 0 | 202 | 0 | 130 | 13 | 245 | 0 | 0 |
| two at once | variant 2 | 50 | 100 | 52 | 177.5 | 78 | 480 | 32 | 246 | 114 | 541 | 0–1 | 5 | 5 | 5 | 131 | 0 | 0 | 252 | 22 | 84 | 0 | 391 | 2 | 4 |
| two at once | variant 3 | 50 | 100 | 79 | 218 | 71 | 701 | 58 | 305.5 | 114 | 859 | 1–1 | 5 | 2 | 5 | 40 | 2 | 0 | 436 | 92 | 141 | 0 | 359 | 6 | 12 |
| two at once | variant 4 | 50 | 100 | 76 | 231 | 46 | 722 | 52 | 356 | 129 | 870 | 1–1 | 5 | 5 | 5 | 44 | 0 | 0 | 420 | 18 | 104 | 0 | 378 | 1 | 2 |
| two at once | variant 5 | 50 | 100 | 98 | 228 | 72 | 724 | 90 | 324 | 126 | 857 | 1–1 | 5 | 5 | 5 | 2 | 62 | 0 | 713 | 44 | 104 | 0 | 500 | 3 | 6 |
| two at once | variant 6 | 50 | 100 | 90 | 229 | 72 | 545 | 80 | 338.5 | 140 | 632 | 1–1 | 5 | 5 | 5 | 11 | 32 | 0 | 609 | 44 | 104 | 0 | 378 | 3 | 6 |
| four at once, one node twice | variant 1 | 50 | 200 | 122 | 391.5 | 116 | 1137 | 40 | 668.5 | 279 | 1086 | 0–3 | 5 | 5 | 5 | 68 | 0 | 4 | 526 | 0 | 71 | 7 | 374 | 1 | 2 |
| four at once, one node twice | variant 2 | 50 | 200 | 100 | 355.5 | 56 | 1154 | 40 | 446.5 | 243 | 1207 | 0–3 | 5 | 5 | 5 | 175 | 0 | 4 | 496 | 0 | 74 | 5 | 459 | 3 | 6 |
| four at once, one node twice | variant 3 | 50 | 200 | 129 | 421 | 56 | 1732 | 56 | 653 | 263 | 1877 | 1–3 | 5 | 5 | 5 | 133 | 3 | 0 | 640 | 0 | 160 | 7 | 478 | 3 | 6 |
| four at once, one node twice | variant 4 | 50 | 200 | 128 | 374.5 | 79 | 1081 | 68 | 536.5 | 261 | 905 | 1–3 | 5 | 5 | 5 | 50 | 0 | 20 | 730 | 0 | 102 | 5 | 340 | 2 | 4 |
| four at once, one node twice | variant 5 | 50 | 200 | 191 | 461 | 103 | 1713 | 168 | 733 | 257 | 1876 | 2–3 | 5 | 5 | 5 | 9 | 73 | 0 | 1980 | 40 | 107 | 0 | 693 | 4 | 8 |
| four at once, one node twice | variant 6 | 50 | 200 | 169 | 488 | 107 | 1659 | 108 | 799.5 | 283 | 1855 | 1–3 | 5 | 5 | 5 | 43 | 97 | 0 | 1374 | 40 | 103 | 0 | 693 | 3 | 6 |
| staggered | variant 1 | 50 | 200 | 168 | 405 | 51 | 1318 | 80 | 564.5 | 308 | 1382 | 2–3 | 5 | 3 | 5 | 46 | 0 | 0 | 964 | 11 | 139 | 0 | 790 | 9 | 19 |
| staggered | variant 2 | 50 | 200 | 160 | 385 | 48 | 1156 | 64 | 530.5 | 180 | 1038 | 2–3 | 5 | 2 | 5 | 70 | 0 | 0 | 738 | 0 | 104 | 1 | 348 | 8 | 16 |
| staggered | variant 3 | 50 | 200 | 126 | 348 | 123 | 1429 | 50 | 459 | 239 | 1157 | 1–3 | 5 | 3 | 5 | 175 | 2 | 6 | 558 | 0 | 188 | 5 | 554 | 1 | 2 |
| staggered | variant 4 | 50 | 200 | 196 | 426.5 | 97 | 1616 | 184 | 675.5 | 191 | 1835 | 3–3 | 5 | 5 | 5 | 4 | 0 | 0 | 2136 | 12 | 104 | 0 | 790 | 5 | 10 |
| staggered | variant 5 | 50 | 200 | 183 | 439 | 97 | 1584 | 156 | 686.5 | 218 | 1829 | 1–3 | 5 | 1 | 5 | 19 | 60 | 0 | 1791 | 0 | 119 | 1 | 628 | 4 | 8 |
| staggered | variant 6 | 50 | 200 | 166 | 432 | 97 | 1197 | 108 | 731.5 | 191 | 1577 | 1–3 | 5 | 5 | 5 | 45 | 44 | 0 | 1293 | 12 | 92 | 0 | 497 | 5 | 10 |
| all | variant 1 | 200 | 550 | 358 | 363 | 47 | 1318 | 158 | 526.5 | 72 | 1382 | 0–3 | 5 | 3 | 5 | 216 | 0 | 4 | 1692 | 11 | 122 | 0 | 790 | 10 | 21 |
| all | variant 2 | 200 | 550 | 330 | 314 | 41 | 1156 | 154 | 398 | 57 | 1207 | 0–3 | 5 | 2 | 5 | 460 | 0 | 4 | 1486 | 22 | 91 | 0 | 459 | 13 | 26 |
| all | variant 3 | 200 | 550 | 384 | 305 | 41 | 1732 | 214 | 339.5 | 57 | 1877 | 0–3 | 5 | 0 | 5 | 348 | 7 | 6 | 1634 | 92 | 160 | 0 | 554 | 10 | 20 |
| all | variant 4 | 200 | 550 | 448 | 338.5 | 41 | 1616 | 352 | 516 | 57 | 1835 | 0–3 | 5 | 5 | 5 | 100 | 0 | 20 | 3286 | 30 | 104 | 0 | 790 | 8 | 16 |
| all | variant 5 | 200 | 550 | 522 | 367.5 | 41 | 1713 | 458 | 538.5 | 72 | 1876 | 0–3 | 5 | 1 | 5 | 30 | 245 | 0 | 4484 | 84 | 108 | 0 | 693 | 11 | 22 |
| all | variant 6 | 200 | 550 | 475 | 361 | 41 | 1659 | 346 | 517.5 | 57 | 1855 | 0–3 | 5 | 5 | 5 | 99 | 173 | 0 | 3276 | 96 | 102 | 0 | 693 | 11 | 22 |

### Table 4 (З3, both modes). Quantity 8 by the registering node

Records under shared marks t (all variants and sets of requests): how many of them the registering node (the initiator, id of the key) has at each position (from 1, in the order of the key).

| registering node | records | position 1 | position 2 | position 3 |
|---|---|---|---|---|
| p0 | 24 | 24 | 0 | 0 |
| p1 | 36 | 15 | 21 | 0 |
| p2 | 4 | 2 | 2 | 0 |
| p3 | 6 | 5 | 1 | 0 |
| p4 | 7 | 6 | 1 | 0 |
| p5 | 8 | 1 | 7 | 0 |
| p6 | 4 | 2 | 2 | 0 |
| p7 | 9 | 3 | 6 | 0 |
| p8 | 6 | 0 | 5 | 1 |
| p9 | 12 | 2 | 10 | 0 |
| p10 | 1 | 1 | 0 | 0 |
| p11 | 4 | 2 | 2 | 0 |
| p12 | 2 | 0 | 2 | 0 |
| p14 | 3 | 0 | 3 | 0 |
| p15 | 1 | 0 | 1 | 0 |

The largest number of records under one mark t: 3.
