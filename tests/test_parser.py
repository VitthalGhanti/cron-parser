import unittest

from cron_parser import CronParseError, expand_field, parse_cron
from cron_parser.fields import DAY_OF_MONTH, DAY_OF_WEEK, HOUR, MINUTE, MONTH


class ExpandFieldTests(unittest.TestCase):
    def test_star(self):
        self.assertEqual(expand_field("*", MINUTE), list(range(60)))
        self.assertEqual(expand_field("*", HOUR), list(range(24)))
        self.assertEqual(expand_field("*", DAY_OF_MONTH), list(range(1, 32)))
        self.assertEqual(expand_field("*", MONTH), list(range(1, 13)))
        self.assertEqual(expand_field("*", DAY_OF_WEEK), list(range(7)))

    def test_single_value(self):
        self.assertEqual(expand_field("5", MINUTE), [5])

    def test_list(self):
        self.assertEqual(expand_field("1,15", DAY_OF_MONTH), [1, 15])

    def test_range(self):
        self.assertEqual(expand_field("1-5", DAY_OF_WEEK), [1, 2, 3, 4, 5])

    def test_star_step(self):
        self.assertEqual(expand_field("*/15", MINUTE), [0, 15, 30, 45])

    def test_star_step_starts_at_field_minimum(self):
        self.assertEqual(expand_field("*/10", DAY_OF_MONTH), [1, 11, 21, 31])

    def test_range_step(self):
        self.assertEqual(expand_field("10-30/5", MINUTE), [10, 15, 20, 25, 30])

    def test_range_step_not_landing_on_end(self):
        self.assertEqual(expand_field("0-10/4", MINUTE), [0, 4, 8])

    def test_step_larger_than_range(self):
        self.assertEqual(expand_field("*/100", MINUTE), [0])

    def test_mixed(self):
        self.assertEqual(expand_field("1,5-7,*/20", MINUTE), [0, 1, 5, 6, 7, 20, 40])

    def test_duplicates_and_overlap_removed_and_sorted(self):
        self.assertEqual(expand_field("3,1,1-3", MINUTE), [1, 2, 3])

    def test_boundaries(self):
        self.assertEqual(expand_field("0", MINUTE), [0])
        self.assertEqual(expand_field("59", MINUTE), [59])
        self.assertEqual(expand_field("0-59/59", MINUTE), [0, 59])

    def test_single_value_range(self):
        self.assertEqual(expand_field("4-4", HOUR), [4])

    def test_invalid_fields(self):
        bad = [
            (MINUTE, "60"), (MINUTE, "-1"), (HOUR, "24"), (DAY_OF_MONTH, "0"),
            (DAY_OF_MONTH, "32"), (MONTH, "0"), (MONTH, "13"), (DAY_OF_WEEK, "7"),
            (MINUTE, "5-1"), (MINUTE, "*/0"), (MINUTE, "1-5/0"), (MINUTE, "abc"),
            (MINUTE, ""), (MINUTE, "1,,2"), (MINUTE, "1,"), (MINUTE, ",1"),
            (MINUTE, "*/"), (MINUTE, "*/x"), (MINUTE, "*/-5"), (MINUTE, "1-"),
            (MINUTE, "-5"), (MINUTE, "1-2-3"), (MINUTE, "5/15"), (MINUTE, "**"),
            (MINUTE, "1.5"), (MINUTE, "+5"), (MINUTE, "*/5/2"), (MINUTE, "1-60"),
            (MINUTE, "\u0665"),  # non-ASCII digit
            (MONTH, "JAN"),
        ]
        for spec, expr in bad:
            with self.subTest(field=spec.name, expr=expr):
                with self.assertRaises(CronParseError):
                    expand_field(expr, spec)


class ParseCronTests(unittest.TestCase):
    def test_sample_from_task(self):
        s = parse_cron("*/15 0 1,15 * 1-5 /usr/bin/find")
        self.assertEqual(s.minute, [0, 15, 30, 45])
        self.assertEqual(s.hour, [0])
        self.assertEqual(s.day_of_month, [1, 15])
        self.assertEqual(s.month, list(range(1, 13)))
        self.assertEqual(s.day_of_week, [1, 2, 3, 4, 5])
        self.assertEqual(s.command, "/usr/bin/find")

    def test_command_keeps_internal_spaces_and_arguments(self):
        s = parse_cron('0 0 * * * /usr/bin/find -name "a  b" -print')
        self.assertEqual(s.command, '/usr/bin/find -name "a  b" -print')

    def test_extra_whitespace_between_fields_and_around_line(self):
        s = parse_cron("  0   12 *  * *   echo hi  ")
        self.assertEqual(s.minute, [0])
        self.assertEqual(s.hour, [12])
        self.assertEqual(s.command, "echo hi")

    def test_command_may_look_like_a_field(self):
        s = parse_cron("0 0 * * * * */5")
        self.assertEqual(s.command, "* */5")

    def test_too_few_fields(self):
        for line in ["", "   ", "* * * *", "* * * * *", "* * * * *  "]:
            with self.subTest(line=line):
                with self.assertRaises(CronParseError):
                    parse_cron(line)

    def test_invalid_field_inside_line(self):
        with self.assertRaises(CronParseError):
            parse_cron("60 * * * * cmd")


if __name__ == "__main__":
    unittest.main()
