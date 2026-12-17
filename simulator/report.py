"""Tables of a run: the event table (format of table I of the ACIT-2025 paper),
the full journal and the metrics, as Markdown and CSV.

The event table contains node events only (client events are in the journal):
the event, its description, the Lamport clock of every node *after* the
event (0 for a node that has had no events yet) and the records the node
committed in that event.
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass

from simulator.events import Event, Journal
from simulator.observer import RequestMetrics
from simulator.simulation import Run


@dataclass
class Row:
    process: str
    pid: int
    k: int
    description: str
    clocks: list[int]
    committed: list[str]


def event_rows(run: Run) -> list[Row]:
    names = [n.name for n in run.nodes]
    clocks = {name: 0 for name in names}
    rows = []
    for event in run.journal:
        if event.is_client:
            continue
        clocks[event.process] = event.clock
        rows.append(Row(
            process=event.process,
            pid=int(event.process[1:]),
            k=event.k,
            description=event.description,
            clocks=[clocks[name] for name in names],
            committed=[str(r) for r in event.committed],
        ))
    return rows


def _md_escape(text: str) -> str:
    return text.replace("|", "\\|")


def event_table_markdown(run: Run) -> str:
    names = [n.name for n in run.nodes]
    lines = [
        "| Подія | Опис | " + " | ".join(names) + " | Зафіксовано |",
        "|---|---|" + "---|" * len(names) + "---|",
    ]
    for row in event_rows(run):
        event = f"*e*<sub>{row.k}</sub><sup>{row.pid}</sup>"
        committed = "; ".join(row.committed) if row.committed else "—"
        cells = [event, _md_escape(row.description), *map(str, row.clocks), committed]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def _csv(header: list[str], rows: list[list]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue()


def event_table_csv(run: Run) -> str:
    names = [n.name for n in run.nodes]
    return _csv(
        ["process", "k", "description", *names, "committed"],
        [[r.process, r.k, r.description, *r.clocks, "; ".join(r.committed)]
         for r in event_rows(run)],
    )


def _trigger(event: Event) -> str:
    return f"{event.trigger.process}:{event.trigger.k}" if event.trigger else ""


def journal_csv(journal: Journal) -> str:
    """The whole journal (client events included): the Lamport diagram."""
    return _csv(
        ["step", "process", "k", "kind", "trigger", "clock", "receivers",
         "description", "committed"],
        [[e.step, e.process, e.k, e.kind.value, _trigger(e), e.clock,
          " ".join(e.receivers), e.description,
          "; ".join(str(r) for r in e.committed)]
         for e in journal],
    )


METRIC_COLUMNS = [
    ("request", "запит"),
    ("node", "вузол"),
    ("record", "запис"),
    ("wave_messages", "повідомлень хвилі"),
    ("registration_messages", "повідомлень реєстрації"),
    ("steps_to_decide", "кроків до завершення хвилі"),
    ("steps_to_commit_all", "кроків до фіксації в усіх вузлах"),
    ("max_pending", "найбільше незафіксованих у вузлі"),
    ("max_wait", "найдовше очікування фіксації запису, кроків"),
]


def _metric_values(m: RequestMetrics) -> list:
    return [
        f"c{m.request}",
        f"p{m.node}" if m.node is not None else "",
        str(m.record) if m.record else "",
        m.wave_messages,
        m.registration_messages,
        m.steps_to_decide,
        m.steps_to_commit_all,
        m.max_pending,
        m.max_wait,
    ]


def metrics_markdown(run: Run) -> str:
    lines = [
        "| " + " | ".join(title for _, title in METRIC_COLUMNS) + " |",
        "|" + "---|" * len(METRIC_COLUMNS),
    ]
    for m in sorted(run.observer.metrics.values(), key=lambda m: m.request):
        lines.append("| " + " | ".join(_cell(v) for v in _metric_values(m)) + " |")
    return "\n".join(lines) + "\n"


def _cell(value) -> str:
    return "—" if value is None else str(value)


def pending_by_node_markdown(run: Run) -> str:
    """The largest number of registered but uncommitted records per node
    over the whole run."""
    names = [n.name for n in run.nodes]
    by_node = run.observer.max_pending_by_node
    return (
        "| " + " | ".join(names) + " |\n"
        + "|" + "---|" * len(names) + "\n"
        + "| " + " | ".join(str(by_node[name]) for name in names) + " |\n"
    )


def pending_by_node_csv(run: Run) -> str:
    names = [n.name for n in run.nodes]
    return _csv(["node", "max_pending"],
                [[name, run.observer.max_pending_by_node[name]] for name in names])


def metrics_csv(run: Run) -> str:
    return _csv(
        [name for name, _ in METRIC_COLUMNS],
        [_metric_values(m) for m in sorted(run.observer.metrics.values(),
                                           key=lambda m: m.request)],
    )
