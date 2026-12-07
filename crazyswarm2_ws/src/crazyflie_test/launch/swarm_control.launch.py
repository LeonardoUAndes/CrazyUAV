import os
import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

package_name = 'crazyflie_test'

def generate_launch_description():

    package_dir = get_package_share_directory(package_name)

    config_file = os.path.join(
        package_dir,
        'config',
        'crazyflies.yaml')

    with open(config_file, 'r') as file:
        config = yaml.safe_load(file)

    robots = config.get('robots', {})

    enabled_robots = [
        name
        for name, robot in robots.items()
        if robot.get('enabled', False)
    ]

    battery_node = Node(
        package=package_name,
        executable='battery_monitor',
        name='battery_monitor',
        output='screen',
        parameters=[
            {'robots': enabled_robots}
        ]
    )

    return LaunchDescription([
        battery_node,
    ])