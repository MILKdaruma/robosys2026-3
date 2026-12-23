#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

import math
import subprocess
import sys

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException

from std_msgs.msg import String
from std_msgs.msg import Float64MultiArray

from .speed import measure
from .speed import parse


class InternetSpeedNode(Node):

    def __init__(self):

        super().__init__("internet_speed_node")

        self.interval = self.declare_parameter(
            "interval_sec",
            0.1,
        ).value

        if (
            not math.isfinite(self.interval)
            or self.interval < 0.001
            or self.interval > 86400
        ):
            raise ValueError(
                "interval_sec must be between 0.001 and 86400"
            )

        sample = self.declare_parameter(
            "sample_json",
            "",
        ).value

        sample = sample.removeprefix("json:")

        self.sample = parse(sample) if sample else None

        self.text_publisher = self.create_publisher(
            String,
            "internet_speed",
            10,
        )

        self.data_publisher = self.create_publisher(
            Float64MultiArray,
            "internet_speed_mbps",
            10,
        )

        self.timer = self.create_timer(
            self.interval,
            self.publish_speed,
        )

    def publish_speed(self):

        self.timer.cancel()

        if self.sample is None:
            download, upload = measure()

        else:
            download, upload = self.sample

        if not rclpy.ok():
            return

        data_msg = Float64MultiArray()

        data_msg.data = [
            download,
            upload,
        ]

        self.data_publisher.publish(data_msg)

        text_msg = String()

        text_msg.data = (
            f"Download Speed: {download:.2f} Mbps, "
            f"Upload Speed: {upload:.2f} Mbps"
        )

        self.text_publisher.publish(text_msg)

        self.timer.reset()


def main(args=None):

    node = None

    try:

        rclpy.init(args=args)

        node = InternetSpeedNode()

        rclpy.spin(node)

    except (
        KeyboardInterrupt,
        ExternalShutdownException,
    ):
        pass

    except (
        OSError,
        ValueError,
        OverflowError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:

        detail = getattr(error, "stderr", None) or str(error)

        print(
            f"internet_speed_node: {detail.strip()}",
            file=sys.stderr,
        )

        return 1

    finally:

        if node is not None:
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()

    return 0


if __name__ == "__main__":
    sys.exit(main())
