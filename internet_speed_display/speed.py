#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

import json
import math
import subprocess
import sys


def parse(line):
    """測定結果をbpsからMbpsに変換する。"""

    values = json.loads(line)

    if not isinstance(values, dict):
        raise ValueError("JSON形式の測定結果を入力してください")

    rates = []

    for key in ("download", "upload"):
        value = values.get(key)

        if type(value) not in (int, float):
            raise ValueError(f"{key}に数値を指定してください")

        if not math.isfinite(value):
            raise ValueError(f"{key}に有限値を指定してください")

        if value < 0:
            raise ValueError(f"{key}に0以上の値を指定してください")

        rates.append(value / 1_000_000)

    return tuple(rates)


def measure():
    """インターネット回線速度を測定する。"""

    result = subprocess.run(
        [
            "speedtest-cli",
            "--secure",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )

    return parse(result.stdout)


def main():
    """標準入力から複数行の測定結果を読み取る。"""

    line_number = 0

    for line_number, line in enumerate(sys.stdin, 1):

        try:
            download, upload = parse(line)

        except (
            ValueError,
            OverflowError,
            RecursionError,
        ) as error:

            print(
                f"speed_mbps: {line_number}行目: {error}",
                file=sys.stderr,
            )

            return 1

        print(
            f"{download:.2f} {upload:.2f}",
            flush=True,
        )

    if line_number == 0:

        print(
            "speed_mbps: 入力がありません",
            file=sys.stderr,
        )

        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
