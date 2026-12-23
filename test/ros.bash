#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

set -eo pipefail

export ROS_DOMAIN_ID=73
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

pkg=internet_speed_display

tmp=$(mktemp -d)

pid=""

cleanup() {
    if [[ -n "$pid" ]]; then
        kill "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    fi

    rm -rf "$tmp"
}

trap cleanup EXIT

exe="$(ros2 pkg prefix "$pkg")/lib/$pkg/internet_speed_node"

ros2 pkg executables "$pkg" |
    grep -Fx "$pkg internet_speed_node"

ros2 pkg executables "$pkg" |
    grep -Fx "$pkg speed_mbps"

"$exe" --ros-args \
    -p interval_sec:=0.2 \
    -p 'sample_json:=json:{"download":10710000,"upload":10380000}' &

pid=$!

timeout 35 ros2 topic echo \
    --once \
    /internet_speed \
    std_msgs/msg/String > "$tmp/text"

grep -F \
    'Download Speed: 10.71 Mbps, Upload Speed: 10.38 Mbps' \
    "$tmp/text"

timeout 35 ros2 topic echo \
    --once \
    /internet_speed_mbps \
    std_msgs/msg/Float64MultiArray > "$tmp/data"

grep -F -- '- 10.71' "$tmp/data"
grep -F -- '- 10.38' "$tmp/data"

kill -TERM "$pid"

wait "$pid" || test "$?" = 143

pid=""

status=0

timeout 15 "$exe" --ros-args \
    -p interval_sec:=-1.0 \
    > "$tmp/out" 2> "$tmp/err" || status=$?

test "$status" = 1

grep -F 'interval_sec must be' "$tmp/err"

printf '%s\n' \
    '{"download":1000000,"upload":0}' \
    '{"download":0,"upload":2500000}' |
    ros2 run "$pkg" speed_mbps > "$tmp/result"

printf '1.00 0.00\n0.00 2.50\n' |
    diff -u - "$tmp/result"

echo OK
