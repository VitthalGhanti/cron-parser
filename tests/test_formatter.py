import unittest

from cron_parser import format_table, parse_cron

SAMPLE_EXPECTED = (
    "minute        0 15 30 45\n"
    "hour          0\n"
    "day of month  1 15\n"
    "month         1 2 3 4 5 6 7 8 9 10 11 12\n"
    "day of week   1 2 3 4 5\n"
    "command       /usr/bin/find"
)


class FormatTableTests(unittest.TestCase):
    def test_sample_output_exact(self):
        out = format_table(parse_cron("*/15 0 1,15 * 1-5 /usr/bin/find"))
        self.assertEqual(out, SAMPLE_EXPECTED)

    def test_values_start_at_column_15_on_every_line(self):
        out = format_table(parse_cron("*/15 0 1,15 * 1-5 /usr/bin/find"))
        for line in out.splitlines():
            self.assertEqual(line[13], " ", line)
            self.assertNotEqual(line[14], " ", line)

    def test_no_trailing_whitespace(self):
        out = format_table(parse_cron("5 4 3 2 1 run"))
        for line in out.splitlines():
            self.assertEqual(line, line.rstrip())

    def test_row_order(self):
        out = format_table(parse_cron("* * * * * x"))
        names = [line[:14].strip() for line in out.splitlines()]
        self.assertEqual(
            names, ["minute", "hour", "day of month", "month", "day of week", "command"]
        )


if __name__ == "__main__":
    unittest.main()
