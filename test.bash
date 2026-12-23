#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

set -euo pipefail

cd "$(dirname "$0")"

python3 -m unittest discover \
    -s test \
    -p 'test_*.py'
