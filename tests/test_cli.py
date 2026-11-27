import subprocess
import sys
import unittest
from pathlib import Path

from tests.test_formatter import SAMPLE_EXPECTED

ROOT = Path(__file__).resolve().parent.parent


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "cron_parser", *args],
        cwd=ROOT, capture_output=True, text=True,
    )


class CliTests(unittest.TestCase):
    def test_sample(self):
        result = run_cli("*/15 0 1,15 * 1-5 /usr/bin/find")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, SAMPLE_EXPECTED + "\n")
        self.assertEqual(result.stderr, "")

    def test_no_arguments(self):
        result = run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_multiple_arguments(self):
        result = run_cli("*/15", "0")
        self.assertEqual(result.returncode, 2)

    def test_invalid_expression(self):
        result = run_cli("60 * * * * cmd")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_command(self):
        result = run_cli("* * * * *")
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
