## Variant 4: p0 stops (i), series З1

Graph (4 nodes, 3 edges): p0-p1, p0-p3, p1-p2. Group of graphs: 25 random connected graphs, 4..12 nodes, graph seed 8. Set of requests: one; mode CHANNEL_FIFO; seed 8. i = p0, v = p1. Events: 11 (client events: 1). The node stopped before step 3 and restarted before step 11 (8 steps). Lost messages: wave 2, registration 0, client requests 0. Observer (not strict): 1 violations.

Rows "—" mark the stop and the restart (they are not events). A sending event whose message to the stopped node was lost is marked; client events are shown only when their request was lost.

| Подія | Опис | p0 | p1 | p2 | p3 | Зафіксовано |
|---|---|---|---|---|---|---|
| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 | 1 | 0 | 0 | 0 | — |
| *e*<sub>1</sub><sup>0</sup> | p0 sends the marker (0, p0) to p1, p3 | 2 | 0 | 0 | 0 | — |
| — | **p0 stops** (before step 3); lost from its mailbox: nothing |  |  |  |  | — |
| *e*<sub>0</sub><sup>1</sup> | p1 receives the marker (0, p0) from p0 | 2 | 3 | 0 | 0 | — |
| *e*<sub>1</sub><sup>1</sup> | p1 sends the marker (0, p0) to p2 | 2 | 4 | 0 | 0 | — |
| *e*<sub>0</sub><sup>2</sup> | p2 receives the marker (0, p0) from p1 | 2 | 4 | 5 | 0 | — |
| *e*<sub>1</sub><sup>2</sup> | p2 sends the echo (0, p0) to p1 | 2 | 4 | 6 | 0 | — |
| *e*<sub>2</sub><sup>1</sup> | p1 receives the echo (0, p0) from p2 | 2 | 7 | 6 | 0 | — |
| *e*<sub>3</sub><sup>1</sup> | p1 sends the echo (0, p0) to p0 — lost for p0 (stopped) | 2 | 8 | 6 | 0 | — |
| *e*<sub>0</sub><sup>3</sup> | p3 receives the marker (0, p0) from p0 | 2 | 8 | 6 | 3 | — |
| *e*<sub>1</sub><sup>3</sup> | p3 sends the echo (0, p0) to p0 — lost for p0 (stopped) | 2 | 8 | 6 | 4 | — |
| — | **p0 restarts** (before step 11) |  |  |  |  | — |

Replicas at the end:

- p0: empty
- p1: empty
- p2: empty
- p3: empty

Violations recorded by the observer:

- check 5: the replica holds 0 records for 1 requests
