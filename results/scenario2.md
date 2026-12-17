## Сценарій 2: два одночасні запити — до p0 і до p2

Граф рис. 3 (ACIT-2025), режим CHANNEL_FIFO, seed = 205. Подій: 62 (з них клієнтських — 2). Перевірки 1–5 пройдено.

| Подія | Опис | p0 | p1 | p2 | p3 | Зафіксовано |
|---|---|---|---|---|---|---|
| *e*<sub>0</sub><sup>2</sup> | p2 receives a request to write d1 | 0 | 0 | 1 | 0 | — |
| *e*<sub>0</sub><sup>0</sup> | p0 receives a request to write d0 | 1 | 0 | 1 | 0 | — |
| *e*<sub>1</sub><sup>2</sup> | p2 sends the marker (0, p2) to p0, p3 | 1 | 0 | 2 | 0 | — |
| *e*<sub>1</sub><sup>0</sup> | p0 sends the marker (0, p0) to p1, p2, p3 | 2 | 0 | 2 | 0 | — |
| *e*<sub>0</sub><sup>1</sup> | p1 receives the marker (0, p0) from p0 | 2 | 3 | 2 | 0 | — |
| *e*<sub>1</sub><sup>1</sup> | p1 sends the marker (0, p0) to p3 | 2 | 4 | 2 | 0 | — |
| *e*<sub>0</sub><sup>3</sup> | p3 receives the marker (0, p2) from p2 | 2 | 4 | 2 | 3 | — |
| *e*<sub>2</sub><sup>0</sup> | p0 receives the marker (0, p2) from p2 | 3 | 4 | 2 | 3 | — |
| *e*<sub>1</sub><sup>3</sup> | p3 sends the marker (0, p2) to p0, p1 | 3 | 4 | 2 | 4 | — |
| *e*<sub>2</sub><sup>2</sup> | p2 receives the marker (0, p0) from p0 | 3 | 4 | 3 | 4 | — |
| *e*<sub>3</sub><sup>2</sup> | p2 sends the marker (0, p0) to p3 | 3 | 4 | 4 | 4 | — |
| *e*<sub>2</sub><sup>1</sup> | p1 receives the marker (0, p2) from p3 | 3 | 5 | 4 | 4 | — |
| *e*<sub>3</sub><sup>1</sup> | p1 sends the marker (0, p2) to p0 | 3 | 6 | 4 | 4 | — |
| *e*<sub>3</sub><sup>0</sup> | p0 sends the marker (0, p2) to p1, p3 | 4 | 6 | 4 | 4 | — |
| *e*<sub>4</sub><sup>0</sup> | p0 receives the marker (0, p2) from p3 | 5 | 6 | 4 | 4 | — |
| *e*<sub>2</sub><sup>3</sup> | p3 receives the marker (0, p0) from p1 | 5 | 6 | 4 | 5 | — |
| *e*<sub>5</sub><sup>0</sup> | p0 receives the marker (0, p2) from p1 | 7 | 6 | 4 | 5 | — |
| *e*<sub>6</sub><sup>0</sup> | p0 sends the echo (0, p2) to p2 | 8 | 6 | 4 | 5 | — |
| *e*<sub>3</sub><sup>3</sup> | p3 sends the marker (0, p0) to p0, p2 | 8 | 6 | 4 | 6 | — |
| *e*<sub>4</sub><sup>1</sup> | p1 receives the marker (0, p2) from p0 | 8 | 7 | 4 | 6 | — |
| *e*<sub>4</sub><sup>2</sup> | p2 receives the echo (0, p2) from p0 | 8 | 7 | 9 | 6 | — |
| *e*<sub>4</sub><sup>3</sup> | p3 receives the marker (0, p0) from p2 | 8 | 7 | 9 | 7 | — |
| *e*<sub>5</sub><sup>2</sup> | p2 receives the marker (0, p0) from p3 | 8 | 7 | 10 | 7 | — |
| *e*<sub>7</sub><sup>0</sup> | p0 receives the marker (0, p0) from p3 | 9 | 7 | 10 | 7 | — |
| *e*<sub>5</sub><sup>1</sup> | p1 sends the echo (0, p2) to p3 | 9 | 8 | 10 | 7 | — |
| *e*<sub>6</sub><sup>2</sup> | p2 sends the echo (0, p0) to p0 | 9 | 8 | 11 | 7 | — |
| *e*<sub>5</sub><sup>3</sup> | p3 receives the echo (0, p2) from p1 | 9 | 8 | 11 | 9 | — |
| *e*<sub>6</sub><sup>3</sup> | p3 receives the marker (0, p0) from p0 | 9 | 8 | 11 | 10 | — |
| *e*<sub>8</sub><sup>0</sup> | p0 receives the echo (0, p0) from p2 | 12 | 8 | 11 | 10 | — |
| *e*<sub>7</sub><sup>3</sup> | p3 sends the echo (0, p0) to p1 | 12 | 8 | 11 | 11 | — |
| *e*<sub>6</sub><sup>1</sup> | p1 receives the echo (0, p0) from p3 | 12 | 12 | 11 | 11 | — |
| *e*<sub>7</sub><sup>1</sup> | p1 sends the echo (0, p0) to p0 | 12 | 13 | 11 | 11 | — |
| *e*<sub>9</sub><sup>0</sup> | p0 receives the echo (0, p0) from p1 | 14 | 13 | 11 | 11 | — |
| *e*<sub>8</sub><sup>3</sup> | p3 receives the marker (0, p2) from p0 | 14 | 13 | 11 | 12 | — |
| *e*<sub>9</sub><sup>3</sup> | p3 sends the echo (0, p2) to p2 | 14 | 13 | 11 | 13 | — |
| *e*<sub>7</sub><sup>2</sup> | p2 receives the echo (0, p2) from p3 | 14 | 13 | 14 | 13 | — |
| *e*<sub>8</sub><sup>2</sup> | p2 decides: t = 15 for (0, p2) | 14 | 13 | 15 | 13 | — |
| *e*<sub>10</sub><sup>0</sup> | p0 decides: t = 15 for (0, p0) | 15 | 13 | 15 | 13 | — |
| *e*<sub>9</sub><sup>2</sup> | p2 sends the registration (15, 0, p2, d1) to p0, p3 | 15 | 13 | 16 | 13 | — |
| *e*<sub>10</sub><sup>3</sup> | p3 receives the registration (15, 0, p2, d1) from p2 | 15 | 13 | 16 | 17 | — |
| *e*<sub>11</sub><sup>3</sup> | p3 forwards the registration (15, 0, p2, d1) to p0, p1 | 15 | 13 | 16 | 18 | — |
| *e*<sub>8</sub><sup>1</sup> | p1 receives the registration (15, 0, p2, d1) from p3 | 15 | 19 | 16 | 18 | — |
| *e*<sub>9</sub><sup>1</sup> | p1 forwards the registration (15, 0, p2, d1) to p0 | 15 | 20 | 16 | 18 | — |
| *e*<sub>11</sub><sup>0</sup> | p0 sends the registration (15, 0, p0, d0) to p1, p2, p3 | 16 | 20 | 16 | 18 | — |
| *e*<sub>12</sub><sup>3</sup> | p3 receives the registration (15, 0, p0, d0) from p0 | 16 | 20 | 16 | 19 | (15, 0, p0, d0); (15, 0, p2, d1) |
| *e*<sub>10</sub><sup>1</sup> | p1 receives the registration (15, 0, p0, d0) from p0 | 16 | 21 | 16 | 19 | (15, 0, p0, d0); (15, 0, p2, d1) |
| *e*<sub>10</sub><sup>2</sup> | p2 receives the registration (15, 0, p0, d0) from p0 | 16 | 21 | 17 | 19 | (15, 0, p0, d0); (15, 0, p2, d1) |
| *e*<sub>12</sub><sup>0</sup> | p0 receives the registration (15, 0, p2, d1) from p2 | 17 | 21 | 17 | 19 | (15, 0, p0, d0); (15, 0, p2, d1) |
| *e*<sub>13</sub><sup>0</sup> | p0 forwards the registration (15, 0, p2, d1) to p1, p3 | 18 | 21 | 17 | 19 | — |
| *e*<sub>11</sub><sup>1</sup> | p1 forwards the registration (15, 0, p0, d0) to p3 | 18 | 22 | 17 | 19 | — |
| *e*<sub>14</sub><sup>0</sup> | p0 receives the registration (15, 0, p2, d1) from p1 (repeated) | 21 | 22 | 17 | 19 | — |
| *e*<sub>12</sub><sup>1</sup> | p1 receives the registration (15, 0, p2, d1) from p0 (repeated) | 21 | 23 | 17 | 19 | — |
| *e*<sub>11</sub><sup>2</sup> | p2 forwards the registration (15, 0, p0, d0) to p3 | 21 | 23 | 18 | 19 | — |
| *e*<sub>13</sub><sup>3</sup> | p3 forwards the registration (15, 0, p0, d0) to p1, p2 | 21 | 23 | 18 | 20 | — |
| *e*<sub>12</sub><sup>2</sup> | p2 receives the registration (15, 0, p0, d0) from p3 (repeated) | 21 | 23 | 21 | 20 | — |
| *e*<sub>15</sub><sup>0</sup> | p0 receives the registration (15, 0, p2, d1) from p3 (repeated) | 22 | 23 | 21 | 20 | — |
| *e*<sub>14</sub><sup>3</sup> | p3 receives the registration (15, 0, p0, d0) from p2 (repeated) | 22 | 23 | 21 | 21 | — |
| *e*<sub>13</sub><sup>1</sup> | p1 receives the registration (15, 0, p0, d0) from p3 (repeated) | 22 | 24 | 21 | 21 | — |
| *e*<sub>15</sub><sup>3</sup> | p3 receives the registration (15, 0, p2, d1) from p0 (repeated) | 22 | 24 | 21 | 22 | — |
| *e*<sub>16</sub><sup>3</sup> | p3 receives the registration (15, 0, p0, d0) from p1 (repeated) | 22 | 24 | 21 | 23 | — |

Репліка кожного вузла наприкінці: (15, 0, p0, d0), (15, 0, p2, d1).

### Метрики

| запит | вузол | запис | повідомлень хвилі | повідомлень реєстрації | кроків до завершення хвилі | кроків до фіксації в усіх вузлах | найбільше незафіксованих у вузлі | найдовше очікування фіксації запису, кроків |
|---|---|---|---|---|---|---|---|---|
| c0 | p0 | (15, 0, p0, d0) | 10 | 7 | 39 | 49 | 1 | 4 |
| c1 | p2 | (15, 0, p2, d1) | 10 | 7 | 37 | 48 | 1 | 8 |

Найбільша кількість зареєстрованих, але не зафіксованих записів у кожному вузлі за весь прогін:

| p0 | p1 | p2 | p3 |
|---|---|---|---|
| 1 | 1 | 1 | 1 |
