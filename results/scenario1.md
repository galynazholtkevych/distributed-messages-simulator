## Сценарій 1: запит до p0; після фіксації в p0 — запит до p3

Граф рис. 3 (ACIT-2025), режим CHANNEL_FIFO, seed = 113. Подій: 62 (з них клієнтських — 2). Перевірки 1–6 пройдено.

| Подія | Опис | p0 | p1 | p2 | p3 | Зафіксовано |
|---|---|---|---|---|---|---|
| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 | 1 | 0 | 0 | 0 | — |
| *e*<sub>1</sub><sup>0</sup> | p0 sends the marker (0, p0) to p1, p2, p3 | 2 | 0 | 0 | 0 | — |
| *e*<sub>0</sub><sup>2</sup> | p2 receives the marker (0, p0) from p0 | 2 | 0 | 3 | 0 | — |
| *e*<sub>0</sub><sup>1</sup> | p1 receives the marker (0, p0) from p0 | 2 | 3 | 3 | 0 | — |
| *e*<sub>1</sub><sup>1</sup> | p1 sends the marker (0, p0) to p3 | 2 | 4 | 3 | 0 | — |
| *e*<sub>1</sub><sup>2</sup> | p2 sends the marker (0, p0) to p3 | 2 | 4 | 4 | 0 | — |
| *e*<sub>0</sub><sup>3</sup> | p3 receives the marker (0, p0) from p0 | 2 | 4 | 4 | 3 | — |
| *e*<sub>1</sub><sup>3</sup> | p3 sends the marker (0, p0) to p1, p2 | 2 | 4 | 4 | 4 | — |
| *e*<sub>2</sub><sup>2</sup> | p2 receives the marker (0, p0) from p3 | 2 | 4 | 5 | 4 | — |
| *e*<sub>3</sub><sup>2</sup> | p2 sends the echo (0, p0) to p0 | 2 | 4 | 6 | 4 | — |
| *e*<sub>2</sub><sup>1</sup> | p1 receives the marker (0, p0) from p3 | 2 | 5 | 6 | 4 | — |
| *e*<sub>3</sub><sup>1</sup> | p1 sends the echo (0, p0) to p0 | 2 | 6 | 6 | 4 | — |
| *e*<sub>2</sub><sup>0</sup> | p0 receives the echo (0, p0) from p1 | 7 | 6 | 6 | 4 | — |
| *e*<sub>2</sub><sup>3</sup> | p3 receives the marker (0, p0) from p2 | 7 | 6 | 6 | 5 | — |
| *e*<sub>3</sub><sup>0</sup> | p0 receives the echo (0, p0) from p2 | 8 | 6 | 6 | 5 | — |
| *e*<sub>3</sub><sup>3</sup> | p3 receives the marker (0, p0) from p1 | 8 | 6 | 6 | 6 | — |
| *e*<sub>4</sub><sup>3</sup> | p3 sends the echo (0, p0) to p0 | 8 | 6 | 6 | 7 | — |
| *e*<sub>4</sub><sup>0</sup> | p0 receives the echo (0, p0) from p3 | 9 | 6 | 6 | 7 | — |
| *e*<sub>5</sub><sup>0</sup> | p0 decides: t = 10 for (0, p0) | 10 | 6 | 6 | 7 | — |
| *e*<sub>6</sub><sup>0</sup> | p0 sends the registration (10, 0, p0, d0) to p1, p2, p3 | 11 | 6 | 6 | 7 | (10, 0, p0, d0) |
| *e*<sub>4</sub><sup>2</sup> | p2 receives the registration (10, 0, p0, d0) from p0 | 11 | 6 | 12 | 7 | (10, 0, p0, d0) |
| *e*<sub>5</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p0 | 11 | 6 | 12 | 12 | (10, 0, p0, d0) |
| *e*<sub>4</sub><sup>1</sup> | p1 receives the registration (10, 0, p0, d0) from p0 | 11 | 12 | 12 | 12 | (10, 0, p0, d0) |
| *e*<sub>5</sub><sup>1</sup> | p1 forwards the registration (10, 0, p0, d0) to p3 | 11 | 13 | 12 | 12 | — |
| *e*<sub>6</sub><sup>3</sup> | p3 forwards the registration (10, 0, p0, d0) to p1, p2 | 11 | 13 | 12 | 13 | — |
| *e*<sub>6</sub><sup>1</sup> | p1 receives the registration (10, 0, p0, d0) from p3 (repeated) | 11 | 14 | 12 | 13 | — |
| *e*<sub>7</sub><sup>3</sup> | p3 receives a request to write d1 | 11 | 14 | 12 | 14 | — |
| *e*<sub>5</sub><sup>2</sup> | p2 forwards the registration (10, 0, p0, d0) to p3 | 11 | 14 | 13 | 14 | — |
| *e*<sub>6</sub><sup>2</sup> | p2 receives the registration (10, 0, p0, d0) from p3 (repeated) | 11 | 14 | 14 | 14 | — |
| *e*<sub>8</sub><sup>3</sup> | p3 sends the marker (0, p3) to p0, p1, p2 | 11 | 14 | 14 | 15 | — |
| *e*<sub>7</sub><sup>0</sup> | p0 receives the marker (0, p3) from p3 | 16 | 14 | 14 | 15 | — |
| *e*<sub>8</sub><sup>0</sup> | p0 sends the marker (0, p3) to p1, p2 | 17 | 14 | 14 | 15 | — |
| *e*<sub>7</sub><sup>1</sup> | p1 receives the marker (0, p3) from p0 | 17 | 18 | 14 | 15 | — |
| *e*<sub>9</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p2 (repeated) | 17 | 18 | 14 | 16 | — |
| *e*<sub>8</sub><sup>1</sup> | p1 sends the marker (0, p3) to p3 | 17 | 19 | 14 | 16 | — |
| *e*<sub>9</sub><sup>1</sup> | p1 receives the marker (0, p3) from p3 | 17 | 20 | 14 | 16 | — |
| *e*<sub>10</sub><sup>1</sup> | p1 sends the echo (0, p3) to p0 | 17 | 21 | 14 | 16 | — |
| *e*<sub>10</sub><sup>3</sup> | p3 receives the registration (10, 0, p0, d0) from p1 (repeated) | 17 | 21 | 14 | 17 | — |
| *e*<sub>11</sub><sup>3</sup> | p3 receives the marker (0, p3) from p1 | 17 | 21 | 14 | 20 | — |
| *e*<sub>7</sub><sup>2</sup> | p2 receives the marker (0, p3) from p3 | 17 | 21 | 16 | 20 | — |
| *e*<sub>9</sub><sup>0</sup> | p0 receives the echo (0, p3) from p1 | 22 | 21 | 16 | 20 | — |
| *e*<sub>8</sub><sup>2</sup> | p2 sends the marker (0, p3) to p0 | 22 | 21 | 17 | 20 | — |
| *e*<sub>9</sub><sup>2</sup> | p2 receives the marker (0, p3) from p0 | 22 | 21 | 18 | 20 | — |
| *e*<sub>10</sub><sup>0</sup> | p0 receives the marker (0, p3) from p2 | 23 | 21 | 18 | 20 | — |
| *e*<sub>11</sub><sup>0</sup> | p0 sends the echo (0, p3) to p3 | 24 | 21 | 18 | 20 | — |
| *e*<sub>10</sub><sup>2</sup> | p2 sends the echo (0, p3) to p3 | 24 | 21 | 19 | 20 | — |
| *e*<sub>12</sub><sup>3</sup> | p3 receives the echo (0, p3) from p2 | 24 | 21 | 19 | 21 | — |
| *e*<sub>13</sub><sup>3</sup> | p3 receives the echo (0, p3) from p0 | 24 | 21 | 19 | 25 | — |
| *e*<sub>14</sub><sup>3</sup> | p3 decides: t = 26 for (0, p3) | 24 | 21 | 19 | 26 | — |
| *e*<sub>15</sub><sup>3</sup> | p3 sends the registration (26, 0, p3, d1) to p0, p1, p2 | 24 | 21 | 19 | 27 | (26, 0, p3, d1) |
| *e*<sub>11</sub><sup>1</sup> | p1 receives the registration (26, 0, p3, d1) from p3 | 24 | 28 | 19 | 27 | (26, 0, p3, d1) |
| *e*<sub>11</sub><sup>2</sup> | p2 receives the registration (26, 0, p3, d1) from p3 | 24 | 28 | 28 | 27 | (26, 0, p3, d1) |
| *e*<sub>12</sub><sup>0</sup> | p0 receives the registration (26, 0, p3, d1) from p3 | 28 | 28 | 28 | 27 | (26, 0, p3, d1) |
| *e*<sub>13</sub><sup>0</sup> | p0 forwards the registration (26, 0, p3, d1) to p1, p2 | 29 | 28 | 28 | 27 | — |
| *e*<sub>12</sub><sup>2</sup> | p2 forwards the registration (26, 0, p3, d1) to p0 | 29 | 28 | 29 | 27 | — |
| *e*<sub>12</sub><sup>1</sup> | p1 forwards the registration (26, 0, p3, d1) to p0 | 29 | 29 | 29 | 27 | — |
| *e*<sub>13</sub><sup>2</sup> | p2 receives the registration (26, 0, p3, d1) from p0 (repeated) | 29 | 29 | 30 | 27 | — |
| *e*<sub>13</sub><sup>1</sup> | p1 receives the registration (26, 0, p3, d1) from p0 (repeated) | 29 | 30 | 30 | 27 | — |
| *e*<sub>14</sub><sup>0</sup> | p0 receives the registration (26, 0, p3, d1) from p2 (repeated) | 30 | 30 | 30 | 27 | — |
| *e*<sub>15</sub><sup>0</sup> | p0 receives the registration (26, 0, p3, d1) from p1 (repeated) | 31 | 30 | 30 | 27 | — |

Репліка кожного вузла наприкінці: (10, 0, p0, d0), (26, 0, p3, d1).

### Метрики

| запит | вузол | запис | повідомлень хвилі | повідомлень реєстрації | кроків до завершення хвилі | кроків до фіксації в усіх вузлах | найбільше незафіксованих у вузлі | найдовше очікування фіксації запису, кроків |
|---|---|---|---|---|---|---|---|---|
| c0 | p0 | (10, 0, p0, d0) | 10 | 7 | 19 | 24 | 0 | 0 |
| c1 | p3 | (26, 0, p3, d1) | 10 | 7 | 29 | 33 | 0 | 0 |

Найбільша кількість зареєстрованих, але не зафіксованих записів у кожному вузлі за весь прогін:

| p0 | p1 | p2 | p3 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
