"""The example run for the dissertation (subsection 2.7).

Topology of fig. 3 of the ACIT-2025 paper: p0–p1, p0–p2, p0–p3, p1–p3, p2–p3.
Mode CHANNEL_FIFO, fixed seeds.

- Scenario 0: one request to p0.
- Scenario 1: a request to p0; after p0 has committed the record — a request
  to p3 (as in table I of the paper).
- Scenario 2: two simultaneous requests — to p0 and to p2.

Usage::

    python run_example.py                 # writes results/ and prints the tables
    python run_example.py --find-seeds    # shows how the seeds were chosen

On this graph every run of a scenario has the same number of events whatever
the seed (an echo wave sends one message along each edge in each direction,
the flooding of a registration sends 2|E| - (n - 1) messages), so the seed is
chosen for what the run shows:

- scenarios 0 and 1 — every node commits a record in the very event in which
  it registers it (a clean run, as in table I), and the records are committed
  in all nodes as early as possible;
- scenario 2 — some node registers a record but has to wait before
  committing it (step 7 at work), the two final marks are equal so that the
  order is decided by the identifier, and the records are committed in all
  nodes as early as possible.

Ties are broken by the smaller seed.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from simulator import (
    ClientRequest,
    ReceiveMode,
    Run,
    after_commit_by,
    simulate,
    simultaneous,
)
from simulator.report import (
    event_table_csv,
    event_table_markdown,
    journal_csv,
    metrics_csv,
    metrics_markdown,
    pending_by_node_csv,
    pending_by_node_markdown,
)
from simulator.topologies import acit_fig3

MODE = ReceiveMode.CHANNEL_FIFO
RESULTS = Path(__file__).parent / "results"


def delayed_commits(run: Run) -> int:
    """How many times a node registered a record but could not commit it in
    the same event (step 7 made it wait): nodes whose commit step of a
    record is later than its registration step."""
    return sum(
        m.committed_steps[name] > m.registered_steps[name]
        for m in run.observer.metrics.values()
        for name in m.committed_steps
    )


def commit_steps(run: Run) -> int:
    steps = [m.steps_to_commit_all for m in run.observer.metrics.values()]
    if None in steps:
        raise RuntimeError("a record was not committed in every node")
    return sum(steps)


def equal_marks(run: Run) -> bool:
    marks = [r.t for r in run.nodes[0].replica]
    return len(set(marks)) < len(marks)


@dataclass
class Scenario:
    name: str
    title: str
    requests: Callable[[], list[ClientRequest]]
    seed: int
    #: smaller is better; ``None`` — the seed does not qualify
    score: Callable[[Run], tuple | None]


def clean_and_fast(run: Run) -> tuple | None:
    """The criterion of scenarios 0 and 1: no node waits before committing;
    then the fewer steps to commit everywhere, the better."""
    return (commit_steps(run),) if delayed_commits(run) == 0 else None


SCENARIOS = [
    Scenario(
        name="scenario0",
        title="Сценарій 0: один запит до p0",
        requests=lambda: [ClientRequest(node=0, at_step=0)],
        seed=8,
        score=clean_and_fast,
    ),
    Scenario(
        name="scenario1",
        title="Сценарій 1: запит до p0; після фіксації в p0 — запит до p3",
        requests=lambda: [
            ClientRequest(node=0, at_step=0),
            ClientRequest(node=3, at_step=None, after=after_commit_by(0)),
        ],
        seed=113,
        score=clean_and_fast,
    ),
    Scenario(
        name="scenario2",
        title="Сценарій 2: два одночасні запити — до p0 і до p2",
        requests=lambda: simultaneous(0, 2),
        seed=205,
        score=lambda run: (
            (not equal_marks(run), commit_steps(run)) if delayed_commits(run) else None
        ),
    ),
]


def run_scenario(scenario: Scenario, seed: int | None = None) -> Run:
    return simulate(
        acit_fig3(), scenario.requests(), mode=MODE,
        seed=scenario.seed if seed is None else seed,
    )


def find_seeds(limit: int) -> None:
    for scenario in SCENARIOS:
        candidates = []
        for seed in range(limit):
            run = run_scenario(scenario, seed)
            score = scenario.score(run)
            if score is not None:
                candidates.append((score, seed, len(run.journal), delayed_commits(run),
                                   [str(r) for r in run.nodes[0].replica]))
        candidates.sort()
        print(f"{scenario.title} (seeds 0..{limit - 1}, "
              f"{len(candidates)} qualify; the chosen one is {scenario.seed})")
        for score, seed, length, delayed, replica in candidates[:5]:
            print(f"  seed {seed:>4}: score {score}, events {length}, "
                  f"delayed commits {delayed}, replica {replica}")


def report(scenario: Scenario, run: Run) -> str:
    replica = ", ".join(str(r) for r in run.nodes[0].replica)
    return (
        f"## {scenario.title}\n\n"
        f"Граф рис. 3 (ACIT-2025), режим {MODE.name}, seed = {scenario.seed}. "
        f"Подій: {len(run.journal)} (з них клієнтських — "
        f"{sum(e.is_client for e in run.journal)}). "
        f"Перевірки 1–6 пройдено.\n\n"
        f"{event_table_markdown(run)}\n"
        f"Репліка кожного вузла наприкінці: {replica}.\n\n"
        f"### Метрики\n\n{metrics_markdown(run)}\n"
        f"Найбільша кількість зареєстрованих, але не зафіксованих записів "
        f"у кожному вузлі за весь прогін:\n\n{pending_by_node_markdown(run)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--find-seeds", type=int, nargs="?", const=1000, metavar="N",
                        help="rank seeds 0..N-1 by the criteria (default N = 1000)")
    args = parser.parse_args()
    if args.find_seeds:
        find_seeds(args.find_seeds)
        return

    RESULTS.mkdir(exist_ok=True)
    for scenario in SCENARIOS:
        run = run_scenario(scenario)
        text = report(scenario, run)
        (RESULTS / f"{scenario.name}.md").write_text(text, encoding="utf-8")
        (RESULTS / f"{scenario.name}_events.csv").write_text(event_table_csv(run), encoding="utf-8")
        (RESULTS / f"{scenario.name}_journal.csv").write_text(journal_csv(run.journal), encoding="utf-8")
        (RESULTS / f"{scenario.name}_metrics.csv").write_text(metrics_csv(run), encoding="utf-8")
        (RESULTS / f"{scenario.name}_pending_by_node.csv").write_text(
            pending_by_node_csv(run), encoding="utf-8")
        print(text)
    print(f"Written to {RESULTS}/")


if __name__ == "__main__":
    main()
