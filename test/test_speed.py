# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

import subprocess
import sys
import unittest

from unittest.mock import patch

from internet_speed_display.speed import measure
from internet_speed_display.speed import parse


class SpeedTest(unittest.TestCase):

    def test_normal(self):

        result = parse(
            '{"download":100000000,"upload":50000000}'
        )

        self.assertEqual(result, (100.0, 50.0))

    def test_zero(self):

        result = parse(
            '{"download":0,"upload":0}'
        )

        self.assertEqual(result, (0.0, 0.0))

    def test_decimal(self):

        result = parse(
            '{"download":10710000,"upload":10380000}'
        )

        self.assertAlmostEqual(result[0], 10.71)
        self.assertAlmostEqual(result[1], 10.38)

    def test_invalid_input(self):

        invalid_data = [
            "",
            "abc",
            "null",
            "[]",
            "{}",
            '{"download":100}',
            '{"upload":100}',
            '{"download":-1,"upload":100}',
            '{"download":100,"upload":-1}',
            '{"download":"abc","upload":100}',
            '{"download":100,"upload":"abc"}',
            '{"download":NaN,"upload":100}',
            '{"download":Infinity,"upload":100}',
            '{"download":true,"upload":100}',
        ]

        for data in invalid_data:

            with self.subTest(data=data):

                with self.assertRaises(ValueError):
                    parse(data)

    @patch("internet_speed_display.speed.subprocess.run")
    def test_measure(self, mock_run):

        mock_run.return_value.stdout = (
            '{"download":100000000,"upload":50000000}'
        )

        result = measure()

        self.assertEqual(result, (100.0, 50.0))

        mock_run.assert_called_once_with(
            ["speedtest-cli", "--secure", "--json"],
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        )

    @patch("internet_speed_display.speed.subprocess.run")
    def test_measure_failure(self, mock_run):

        errors = [
            FileNotFoundError(),
            subprocess.TimeoutExpired("speedtest-cli", 120),
            subprocess.CalledProcessError(1, "speedtest-cli"),
        ]

        for error in errors:

            with self.subTest(error=error):

                mock_run.side_effect = error

                with self.assertRaises(type(error)):
                    measure()

    def test_multiple_lines(self):

        data = (
            '{"download":100000000,"upload":50000000}\n'
            '{"download":200000000,"upload":80000000}\n'
        )

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "internet_speed_display.speed",
            ],
            input=data,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0)

        self.assertEqual(
            result.stdout,
            "100.00 50.00\n200.00 80.00\n",
        )

        self.assertEqual(result.stderr, "")

    def test_error_status(self):

        for data in ["", "abc", "\n"]:

            with self.subTest(data=data):

                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "internet_speed_display.speed",
                    ],
                    input=data,
                    capture_output=True,
                    text=True,
                )

                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertNotEqual(result.stderr, "")

    def test_second_line_error(self):

        data = (
            '{"download":100000000,"upload":50000000}\n'
            'abc\n'
        )

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "internet_speed_display.speed",
            ],
            input=data,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "100.00 50.00\n")
        self.assertIn("2行目", result.stderr)


if __name__ == "__main__":
    unittest.main()
