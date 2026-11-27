# Cron Expression Parser

A command-line tool that parses a standard five-field cron string and expands each
field into the concrete values it matches.

```
$ python3 -m cron_parser "*/15 0 1,15 * 1-5 /usr/bin/find"
minute        0 15 30 45
hour          0
day of month  1 15
month         1 2 3 4 5 6 7 8 9 10 11 12
day of week   1 2 3 4 5
command       /usr/bin/find
```

The field name is left-aligned in a 14-character column, followed by the
space-separated values.

## Requirements

- Python 3.8 or newer (check with `python3 --version`)
- No third-party packages. Works on a clean macOS or Linux machine.

## Run

From the project root:

```bash
git clone <repo-url> cron-parser
cd cron-parser
python3 -m cron_parser "*/15 0 1,15 * 1-5 /usr/bin/find"
```

Quote the whole cron string so the shell passes it as a single argument.

Exit codes: `0` success, `1` invalid cron string (message on stderr),
`2` wrong number of arguments (usage on stderr).

## Test

```bash
python3 -m unittest -v
```

## Supported syntax

Each time field is a comma-separated list of parts. A part is one of:

| Form     | Meaning                          | Example (minute) | Result            |
|----------|----------------------------------|------------------|-------------------|
| `*`      | every value in the field's range | `*`              | 0..59             |
| `N`      | a single value                   | `5`              | 5                 |
| `A-B`    | inclusive range                  | `10-13`          | 10 11 12 13       |
| `*/S`    | every S-th value of the range    | `*/15`           | 0 15 30 45        |
| `A-B/S`  | every S-th value within A-B      | `10-30/5`        | 10 15 20 25 30    |

Parts can be combined (`1,5-7,*/20`). The result is sorted with duplicates removed.

| Field        | Allowed values       |
|--------------|----------------------|
| minute       | 0-59                 |
| hour         | 0-23                 |
| day of month | 1-31                 |
| month        | 1-12                 |
| day of week  | 0-6 (0 = Sunday)     |

## Design

```
cron_parser/
  fields.py     FieldSpec (name, min, max) for each field; field list is plain data
  parser.py     expand_field() expands one field; parse_cron() splits a full line
  formatter.py  format_table() renders the 14-column table
  errors.py     CronParseError
  __main__.py   thin CLI: read argv, call parser + formatter, handle errors
tests/          unit tests (parser, formatter) and end-to-end CLI tests
```

- **Separation of concerns.** Parsing returns a `CronSchedule` dataclass; formatting
  and the CLI never parse. New output formats or features only touch one module.
- **Fields are data.** Limits live in `FieldSpec` objects, not in `if` chains. Adding
  a field property (for example name aliases) means extending `FieldSpec`.
- **Fail loudly.** Anything not understood raises `CronParseError`; the program never
  prints a guessed result.
- **Standard library only.** No cron library is used; expansion is implemented here.

## Assumptions

- The input is one line passed as a single argument: five time fields, then the command.
- The command is everything after the fifth field, preserved as written (including
  internal spaces and arguments). Leading/trailing whitespace is trimmed.
- Fields are separated by one or more spaces or tabs.
- Day of week is 0-6 with 0 = Sunday (value `7` is rejected).
- `*/S` steps start at the field's minimum, so `*/10` for day of month gives
  `1 11 21 31`.
- Day-of-month and day-of-week are expanded independently. The special cron rule that
  combines them (run when *either* matches) is not applied, since only expansion is required.

## Limitations

- Not supported (rejected with an error): `@yearly`-style strings, month/day names
  (`JAN`, `MON`), `?`, `L`, `W`, `#`, and `7` for Sunday.
- A step applied to a single value (`5/15`) is rejected because implementations
  disagree on its meaning.
- It does not calculate real run times or check that a date exists (for example
  `31` in February); it only expands the fields.

## Ideas for extension

- Name aliases: add an optional `names` mapping to `FieldSpec` and translate in `_parse_number`.
- Special strings: translate `@yearly` etc. into five fields before `parse_cron`.
- Next-run times: add a module that consumes `CronSchedule`.
- Other output formats (JSON): add another function beside `format_table`.
