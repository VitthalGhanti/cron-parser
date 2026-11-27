"""Definitions of the five standard cron time fields.

Fields are described as data so that new behaviour (e.g. month names) can be
added by extending a spec rather than rewriting parser logic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    name: str       # label shown in the output table
    attr: str       # attribute name on CronSchedule
    minimum: int    # smallest allowed value (inclusive)
    maximum: int    # largest allowed value (inclusive)


MINUTE = FieldSpec("minute", "minute", 0, 59)
HOUR = FieldSpec("hour", "hour", 0, 23)
DAY_OF_MONTH = FieldSpec("day of month", "day_of_month", 1, 31)
MONTH = FieldSpec("month", "month", 1, 12)
DAY_OF_WEEK = FieldSpec("day of week", "day_of_week", 0, 6)  # 0 = Sunday

# Order matters: it is the order of fields in a cron line and in the output.
TIME_FIELDS = (MINUTE, HOUR, DAY_OF_MONTH, MONTH, DAY_OF_WEEK)
