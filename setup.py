# SPDX-FileCopyrightText: 2026 Teruma Yamamoto
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import setup

package_name = 'internet_speed_display'

setup(
    name=package_name,
    version='1.0.0',

    packages=[package_name],

    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml', 'LICENSE']
        ),
    ],

    install_requires=['setuptools'],

    zip_safe=True,

    maintainer='Teruma Yamamoto',

    maintainer_email='TRyamamototeruma@gmail.com',

    description=(
        'Measure internet download and upload speeds '
        'and publish the results using ROS 2.'
    ),

    license='BSD-3-Clause',

    entry_points={
        'console_scripts': [
            'internet_speed_node = internet_speed_display.node:main',
            'speed_mbps = internet_speed_display.speed:main',
        ],
    },
)
