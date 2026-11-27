"""Command line entry point: python3 -m cron_parser "<cron string>"."""

import sys

from .errors import CronParseError
from .formatter import format_table
from .parser import parse_cron

USAGE = 'Usage: python3 -m cron_parser "<minute> <hour> <day of month> <month> <day of week> <command>"'


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        schedule = parse_cron(args[0])
    except CronParseError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    try:
        print(format_table(schedule))
        sys.stdout.flush()
    except BrokenPipeError:
        # Reader closed early (e.g. `| head`); exit quietly instead of a traceback.
        sys.stderr.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
