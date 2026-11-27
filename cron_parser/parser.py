"""Parsing and expansion of cron expressions."""

import re
from dataclasses import dataclass
from typing import List

from .errors import CronParseError
from .fields import FieldSpec, TIME_FIELDS

# ASCII digits only (str.isdigit() would accept other Unicode digits).
_NUMBER = r"[0-9]+"
_RANGE_RE = re.compile(rf"^({_NUMBER})-({_NUMBER})$")
_NUMBER_RE = re.compile(rf"^{_NUMBER}$")


@dataclass(frozen=True)
class CronSchedule:
    minute: List[int]
    hour: List[int]
    day_of_month: List[int]
    month: List[int]
    day_of_week: List[int]
    command: str


def _parse_number(text: str, spec: FieldSpec, expr: str) -> int:
    if not _NUMBER_RE.match(text):
        raise CronParseError(f"Invalid value {text!r} in {spec.name} field {expr!r}")
    value = int(text)
    if not spec.minimum <= value <= spec.maximum:
        raise CronParseError(
            f"Value {value} out of range {spec.minimum}-{spec.maximum} "
            f"in {spec.name} field {expr!r}"
        )
    return value


def _expand_part(part: str, spec: FieldSpec, expr: str) -> List[int]:
    """Expand one comma-separated part: N, A-B, *, */S or A-B/S."""
    if part == "":
        raise CronParseError(f"Empty list item in {spec.name} field {expr!r}")

    base, slash, step_text = part.partition("/")
    step = 1
    if slash:
        if not _NUMBER_RE.match(step_text):
            raise CronParseError(f"Invalid step {step_text!r} in {spec.name} field {expr!r}")
        step = int(step_text)
        if step == 0:
            raise CronParseError(f"Step must be greater than 0 in {spec.name} field {expr!r}")

    if base == "*":
        start, end = spec.minimum, spec.maximum
    elif (match := _RANGE_RE.match(base)):
        start = _parse_number(match.group(1), spec, expr)
        end = _parse_number(match.group(2), spec, expr)
        if start > end:
            raise CronParseError(f"Reversed range {base!r} in {spec.name} field {expr!r}")
    else:
        if slash:
            # "5/15" is ambiguous between cron implementations, so reject it.
            raise CronParseError(
                f"Step needs '*' or a range as base, got {base!r} in {spec.name} field {expr!r}"
            )
        value = _parse_number(base, spec, expr)
        return [value]

    return list(range(start, end + 1, step))


def expand_field(expr: str, spec: FieldSpec) -> List[int]:
    """Expand one cron field into a sorted list of unique integers."""
    values = set()
    for part in expr.split(","):
        values.update(_expand_part(part, spec, expr))
    return sorted(values)


def parse_cron(line: str) -> CronSchedule:
    """Parse '<min> <hour> <dom> <month> <dow> <command>' into a CronSchedule.

    The command is everything after the fifth field, kept as written
    (including any internal spaces).
    """
    tokens = line.split(None, len(TIME_FIELDS))
    if len(tokens) < len(TIME_FIELDS) + 1:
        raise CronParseError(
            f"Expected 5 time fields followed by a command, got {len(tokens)} item(s)"
        )

    *field_exprs, command = tokens
    expanded = {
        spec.attr: expand_field(expr, spec)
        for spec, expr in zip(TIME_FIELDS, field_exprs)
    }
    return CronSchedule(command=command.strip(), **expanded)
