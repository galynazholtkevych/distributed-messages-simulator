## Variant 2: p2 stops (v), series З1

Graph (5 nodes, 5 edges): p0-p1, p0-p2, p0-p3, p1-p2, p1-p4. Group of graphs: 25 random connected graphs, 4..12 nodes, graph seed 18. Set of requests: one; mode CHANNEL_FIFO; seed 18. i = p0, v = p2. Events: 16 (client events: 1). The node stopped before step 4 and restarted before step 12 (8 steps). Lost messages: wave 1, registration 0, client requests 0. Observer (not strict): 1 violations.

Rows "—" mark the stop and the restart (they are not events). A sending event whose message to the stopped node was lost is marked; client events are shown only when their request was lost.

| Подія | Опис | p0 | p1 | p2 | p3 | p4 | Зафіксовано |
|---|---|---|---|---|---|---|---|
| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 | 1 | 0 | 0 | 0 | 0 | — |
| *e*<sub>1</sub><sup>0</sup> | p0 sends the marker (0, p0) to p1, p2, p3 | 2 | 0 | 0 | 0 | 0 | — |
| *e*<sub>0</sub><sup>2</sup> | p2 receives the marker (0, p0) from p0 | 2 | 0 | 3 | 0 | 0 | — |
| — | **p2 stops** (before step 4); lost from its mailbox: nothing |  |  |  |  |  | — |
| *e*<sub>0</sub><sup>1</sup> | p1 receives the marker (0, p0) from p0 | 2 | 3 | 3 | 0 | 0 | — |
| *e*<sub>0</sub><sup>3</sup> | p3 receives the marker (0, p0) from p0 | 2 | 3 | 3 | 3 | 0 | — |
| *e*<sub>1</sub><sup>3</sup> | p3 sends the echo (0, p0) to p0 | 2 | 3 | 3 | 4 | 0 | — |
| *e*<sub>1</sub><sup>1</sup> | p1 sends the marker (0, p0) to p2, p4 — lost for p2 (stopped) | 2 | 4 | 3 | 4 | 0 | — |
| *e*<sub>0</sub><sup>4</sup> | p4 receives the marker (0, p0) from p1 | 2 | 4 | 3 | 4 | 5 | — |
| *e*<sub>2</sub><sup>0</sup> | p0 receives the echo (0, p0) from p3 | 5 | 4 | 3 | 4 | 5 | — |
| *e*<sub>1</sub><sup>4</sup> | p4 sends the echo (0, p0) to p1 | 5 | 4 | 3 | 4 | 6 | — |
| *e*<sub>2</sub><sup>1</sup> | p1 receives the echo (0, p0) from p4 | 5 | 7 | 3 | 4 | 6 | — |
| — | **p2 restarts** (before step 12) |  |  |  |  |  | — |
| *e*<sub>1</sub><sup>2</sup> | p2 sends the marker (0, p0) to p1 | 5 | 7 | 4 | 4 | 6 | — |
| *e*<sub>3</sub><sup>1</sup> | p1 receives the marker (0, p0) from p2 | 5 | 8 | 4 | 4 | 6 | — |
| *e*<sub>4</sub><sup>1</sup> | p1 sends the echo (0, p0) to p0 | 5 | 9 | 4 | 4 | 6 | — |
| *e*<sub>3</sub><sup>0</sup> | p0 receives the echo (0, p0) from p1 | 10 | 9 | 4 | 4 | 6 | — |

Replicas at the end:

- p0: empty
- p1: empty
- p2: empty
- p3: empty
- p4: empty

Violations recorded by the observer:

- check 5: the replica holds 0 records for 1 requests
