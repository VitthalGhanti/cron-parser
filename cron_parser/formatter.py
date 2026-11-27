"""Rendering of a CronSchedule as a text table."""

from .fields import TIME_FIELDS
from .parser import CronSchedule

NAME_COLUMN_WIDTH = 14


def _row(name: str, value: str) -> str:
    return f"{name:<{NAME_COLUMN_WIDTH}}{value}"


def format_table(schedule: CronSchedule) -> str:
    rows = [
        _row(spec.name, " ".join(str(v) for v in getattr(schedule, spec.attr)))
        for spec in TIME_FIELDS
    ]
    rows.append(_row("command", schedule.command))
    return "\n".join(rows)
