## Сценарій 0: один запит до p0

Граф рис. 3 (ACIT-2025), режим CHANNEL_FIFO, seed = 8. Подій: 31 (з них клієнтських — 1). Перевірки 1–6 пройдено.

| Подія | Опис | p0 | p1 | p2 | p3 | Зафіксовано |
|---|---|---|---|---|---|---|
| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 | 1 | 0 | 0 | 0 | — |
| *e*<sub>1</sub><sup>0</sup> | p0 sends the marker (0, p0) to p1, p2, p3 | 2 | 0 | 0 | 0 | — |
| *e*<sub>0</sub><sup>1</sup> | p1 receives the marker (0, p0) from p0 | 2 | 3 | 0 | 0 | — |
| *e*<sub>0</sub><sup>3</sup> | p3 receives the marker (0, p0) from p0 | 2 | 3 | 0 | 3 | — |
| *e*<sub>1</sub><sup>1</sup> | p1 sends the marker (0, p0) to p3 | 2 | 4 | 0 | 3 | — |
| *e*<sub>0</sub><sup>2</sup> | p2 receives the marker (0, p0) from p0 | 2 | 4 | 3 | 3 | — |
| *e*<sub>1</sub><sup>2</sup> | p2 sends the marker (0, p0) to p3 | 2 | 4 | 4 | 3 | — |
| *e*<sub>1</sub><sup>3</sup> | p3 sends the marker (0, p0) to p1, p2 | 2 | 4 | 4 | 4 | — |
| *e*<sub>2</sub><sup>3</sup> | p3 receives the marker (0, p0) from p1 | 2 | 4 | 4 | 5 | — |
| *e*<sub>2</sub><sup>2</sup> | p2 receives the marker (0, p0) from p3 | 2 | 4 | 5 | 5 | — |
| *e*<sub>3</sub><sup>2</sup> | p2 sends the echo (0, p0) to p0 | 2 | 4 | 6 | 5 | — |
| *e*<sub>2</sub><sup>1</sup> | p1 receives the marker (0, p0) from p3 | 2 | 5 | 6 | 5 | — |
| *e*<sub>3</sub><sup>3</sup> | p3 receives the marker (0, p0) from p2 | 2 | 5 | 6 | 6 | — |
| *e*<sub>3</sub><sup>1</sup> | p1 sends the echo (0, p0) to p0 | 2 | 6 | 6 | 6 | — |
| *e*<sub>2</sub><sup>0</sup> | p0 receives the echo (0, p0) from p1 | 7 | 6 | 6 | 6 | — |
| *e*<sub>3</sub><sup>0</sup> | p0 receives the echo (0, p0) from p2 | 8 | 6 | 6 | 6 | — |
| *e*<sub>4</sub><sup>3</sup> | p3 sends the echo (0, p0) to p0 | 8 | 6 | 6 | 7 | — |
| *e*<sub>4</sub><sup>0</sup> | p0 receives the echo (0, p0) from p3 | 9 | 6 | 6 | 7 | — |
| *e*<sub>5</sub><sup>0</sup> | p0 decides: t = 10 for (0, p0) | 10 | 6 | 6 | 7 | — |
| *e*<sub>6</sub><sup>0</sup> | p0 sends the registration (10, 0, p0, d0) to p1, p2, p3 | 11 | 6 | 6 | 7 | (10, 0, p0, d0) |
| *e*<sub>5</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p0 | 11 | 6 | 6 | 12 | (10, 0, p0, d0) |
| *e*<sub>4</sub><sup>1</sup> | p1 receives the registration (10, 0, p0, d0) from p0 | 11 | 12 | 6 | 12 | (10, 0, p0, d0) |
| *e*<sub>4</sub><sup>2</sup> | p2 receives the registration (10, 0, p0, d0) from p0 | 11 | 12 | 12 | 12 | (10, 0, p0, d0) |
| *e*<sub>5</sub><sup>1</sup> | p1 forwards the registration (10, 0, p0, d0) to p3 | 11 | 13 | 12 | 12 | — |
| *e*<sub>5</sub><sup>2</sup> | p2 forwards the registration (10, 0, p0, d0) to p3 | 11 | 13 | 13 | 12 | — |
| *e*<sub>6</sub><sup>3</sup> | p3 forwards the registration (10, 0, p0, d0) to p1, p2 | 11 | 13 | 13 | 13 | — |
| *e*<sub>6</sub><sup>1</sup> | p1 receives the registration (10, 0, p0, d0) from p3 (repeated) | 11 | 14 | 13 | 13 | — |
| *e*<sub>7</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p1 (repeated) | 11 | 14 | 13 | 14 | — |
| *e*<sub>6</sub><sup>2</sup> | p2 receives the registration (10, 0, p0, d0) from p3 (repeated) | 11 | 14 | 14 | 14 | — |
| *e*<sub>8</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p2 (repeated) | 11 | 14 | 14 | 15 | — |

Репліка кожного вузла наприкінці: (10, 0, p0, d0).

### Метрики

| запит | вузол | запис | повідомлень хвилі | повідомлень реєстрації | кроків до завершення хвилі | кроків до фіксації в усіх вузлах | найбільше незафіксованих у вузлі | найдовше очікування фіксації запису, кроків |
|---|---|---|---|---|---|---|---|---|
| c0 | p0 | (10, 0, p0, d0) | 10 | 7 | 19 | 23 | 0 | 0 |

Найбільша кількість зареєстрованих, але не зафіксованих записів у кожному вузлі за весь прогін:

| p0 | p1 | p2 | p3 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
