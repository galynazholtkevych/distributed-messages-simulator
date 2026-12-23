# Series of checks in reliable computation

Command: `python reliable_series.py --random-graphs --report results/reliable_series_random.md`

```
Graphs:       25 random connected undirected graphs, one per seed (random.Random(5000 + seed))
              4..12 nodes, node degree 1..10, 4 of them trees
Modes:        CHANNEL_FIFO, RANDOM
Scenarios:    one; two at once; four at once, one node twice; staggered
Seeds:        0..24 (25)
Observer:     strict, checks 1-6
Runs N:       200
Events:       39256 (completed runs, client events included)
Violations:   0
Commit:       94d5973
Python:       3.14.4
```

| seed | nodes | edges | extra-edge prob. | runs | events | violations | edge list |
|---|---|---|---|---|---|---|---|
| 0 | 7 | 10 | 0.27 | 8 | 1218 | 0 | p0-p1, p0-p2, p0-p3, p0-p4, p1-p2, p2-p3, p2-p4, p3-p5, p4-p5, p4-p6 |
| 1 | 8 | 17 | 0.46 | 8 | 1914 | 0 | p0-p1, p0-p2, p0-p3, p0-p6, p1-p2, p1-p4, p1-p7, p2-p4, p2-p5, p2-p6, p2-p7, p3-p4, p3-p5, p3-p6, p3-p7, p4-p5, p4-p7 |
| 2 | 8 | 10 | 0.07 | 8 | 1254 | 0 | p0-p1, p0-p4, p1-p2, p1-p3, p1-p6, p2-p6, p2-p7, p3-p5, p3-p6, p4-p5 |
| 3 | 6 | 8 | 0.27 | 8 | 1034 | 0 | p0-p1, p0-p3, p1-p2, p1-p5, p2-p3, p2-p5, p3-p4, p4-p5 |
| 4 | 9 | 18 | 0.23 | 8 | 2046 | 0 | p0-p1, p0-p2, p0-p4, p0-p5, p0-p7, p0-p8, p1-p2, p1-p3, p1-p5, p1-p8, p2-p3, p2-p5, p2-p7, p2-p8, p3-p6, p4-p7, p5-p6, p6-p7 |
| 5 | 7 | 6 | 0.0 | 8 | 708 | 0 | p0-p1, p1-p2, p1-p3, p1-p6, p2-p4, p2-p5 |
| 6 | 6 | 9 | 0.43 | 8 | 1122 | 0 | p0-p1, p0-p2, p1-p3, p1-p4, p1-p5, p2-p3, p2-p4, p3-p5, p4-p5 |
| 7 | 6 | 9 | 0.59 | 8 | 1122 | 0 | p0-p1, p0-p3, p0-p5, p1-p2, p1-p4, p2-p3, p2-p4, p2-p5, p3-p5 |
| 8 | 4 | 3 | 0.45 | 8 | 418 | 0 | p0-p1, p0-p3, p1-p2 |
| 9 | 12 | 20 | 0.18 | 8 | 2354 | 0 | p0-p1, p0-p2, p0-p7, p0-p9, p1-p5, p1-p8, p1-p9, p2-p3, p2-p4, p2-p5, p2-p10, p2-p11, p3-p7, p4-p6, p4-p10, p5-p6, p5-p9, p5-p11, p8-p11, p10-p11 |
| 10 | 8 | 7 | 0.0 | 8 | 874 | 0 | p0-p1, p0-p2, p0-p6, p2-p3, p2-p4, p3-p5, p6-p7 |
| 11 | 7 | 8 | 0.14 | 8 | 1002 | 0 | p0-p1, p0-p2, p0-p4, p0-p5, p1-p3, p1-p4, p2-p6, p4-p6 |
| 12 | 5 | 4 | 0.1 | 8 | 566 | 0 | p0-p1, p0-p2, p1-p4, p2-p3 |
| 13 | 8 | 13 | 0.29 | 8 | 1562 | 0 | p0-p1, p0-p3, p1-p2, p1-p3, p1-p5, p2-p3, p2-p4, p2-p6, p3-p5, p3-p7, p4-p6, p5-p6, p5-p7 |
| 14 | 6 | 10 | 0.44 | 8 | 1210 | 0 | p0-p1, p0-p2, p0-p3, p0-p5, p1-p2, p1-p3, p1-p4, p2-p3, p2-p4, p2-p5 |
| 15 | 9 | 10 | 0.05 | 8 | 1230 | 0 | p0-p1, p0-p2, p0-p4, p0-p5, p0-p8, p2-p3, p2-p6, p2-p7, p3-p5, p4-p7 |
| 16 | 6 | 8 | 0.23 | 8 | 990 | 0 | p0-p1, p0-p2, p0-p3, p0-p4, p1-p4, p2-p4, p3-p4, p4-p5 |
| 17 | 9 | 15 | 0.28 | 8 | 1782 | 0 | p0-p1, p0-p2, p0-p3, p0-p5, p0-p6, p1-p4, p1-p5, p2-p3, p2-p4, p2-p8, p3-p4, p3-p6, p3-p8, p5-p7, p7-p8 |
| 18 | 5 | 5 | 0.21 | 8 | 642 | 0 | p0-p1, p0-p2, p0-p3, p1-p2, p1-p4 |
| 19 | 7 | 11 | 0.57 | 8 | 1306 | 0 | p0-p1, p0-p2, p0-p3, p0-p4, p0-p5, p0-p6, p1-p4, p2-p5, p2-p6, p4-p6, p5-p6 |
| 20 | 11 | 23 | 0.36 | 8 | 2494 | 0 | p0-p1, p0-p2, p0-p3, p0-p4, p0-p6, p1-p4, p1-p5, p1-p7, p1-p9, p2-p4, p2-p5, p2-p7, p2-p9, p3-p4, p3-p5, p3-p10, p4-p6, p4-p9, p5-p7, p6-p7, p6-p8, p6-p9, p7-p9 |
| 21 | 12 | 40 | 0.5 | 8 | 4114 | 0 | p0-p1, p0-p2, p0-p6, p0-p8, p0-p11, p1-p2, p1-p3, p1-p4, p1-p5, p1-p7, p1-p8, p1-p9, p1-p10, p1-p11, p2-p5, p2-p8, p2-p11, p3-p4, p3-p5, p3-p6, p3-p7, p3-p8, p3-p10, p3-p11, p4-p5, p4-p6, p4-p8, p4-p10, p4-p11, p5-p7, p6-p8, p6-p10, p6-p11, p7-p8, p7-p9, p7-p10, p8-p9, p8-p10, p8-p11, p9-p10 |
| 22 | 12 | 34 | 0.46 | 8 | 3586 | 0 | p0-p1, p0-p3, p0-p4, p0-p6, p0-p8, p0-p9, p0-p10, p0-p11, p1-p2, p1-p5, p1-p7, p1-p8, p1-p9, p1-p11, p2-p3, p2-p4, p2-p7, p2-p9, p2-p11, p3-p4, p3-p5, p3-p9, p3-p11, p4-p7, p5-p6, p5-p7, p5-p8, p5-p9, p5-p10, p6-p7, p6-p8, p7-p9, p7-p10, p8-p11 |
| 23 | 11 | 28 | 0.33 | 8 | 3014 | 0 | p0-p1, p0-p8, p0-p9, p1-p2, p1-p3, p2-p3, p2-p7, p2-p10, p3-p4, p3-p6, p3-p8, p3-p10, p4-p5, p4-p6, p4-p8, p4-p9, p4-p10, p5-p6, p5-p7, p5-p10, p6-p7, p6-p8, p6-p9, p6-p10, p7-p8, p7-p9, p8-p10, p9-p10 |
| 24 | 11 | 14 | 0.08 | 8 | 1694 | 0 | p0-p1, p0-p2, p1-p3, p1-p4, p1-p7, p1-p8, p2-p5, p2-p7, p3-p4, p3-p6, p4-p10, p5-p8, p6-p9, p7-p8 |
