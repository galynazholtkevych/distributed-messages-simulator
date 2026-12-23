# Series of checks in reliable computation

Command: `python reliable_series.py --report results/reliable_series_fig3.md`

```
Graph:        acit_fig3 (graph of table 2.2, fig. 3 of ACIT-2025)
              4 nodes, 5 edges: p0-p1, p0-p2, p0-p3, p1-p3, p2-p3
Modes:        CHANNEL_FIFO, RANDOM
Scenarios:    one; two at once; four at once, one node twice; staggered
Seeds:        0..24 (25)
Observer:     strict, checks 1-6
Runs N:       200
Events:       17050 (completed runs, client events included)
Violations:   0
Commit:       94d5973
Python:       3.14.4
```
