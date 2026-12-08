import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node

package_name = 'crazyflie_test'

def generate_launch_description():
    # Package configuration
    package_dir = get_package_share_directory(package_name)
    config_dir = os.path.join(package_dir, 'config', 'experiment')

    # YAML files
    crazyflies_yaml = os.path.join(config_dir, 'crazyflies.yaml'
    )

    motion_capture_yaml = os.path.join(
        config_dir, 'motion_capture.yaml'
    )

    server_yaml = os.path.join(
        config_dir, 'server.yaml'
    )

    # Central Crazyswarm2 launch implementation
    crazyflie_launch = os.path.join(
        package_dir, 'launch', 'launch.py'
    )

    # Communication monitor
    communication_monitor = Node(
        package='crazyflie_test',
        executable='communication_monitor',
        name='communication_monitor',
        output='screen',
        parameters=[
            {
                'timeout': 3.0,
                'refresh_rate': 1.0,
            }
        ],
        condition=IfCondition(
            LaunchConfiguration('communication_monitor')
        )
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'backend',
            default_value='cflib',
            description='Crazyflie communication backend'
        ),
        DeclareLaunchArgument(
            'communication_monitor',
            default_value='False',
            description='Enable communication monitoring'
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(crazyflie_launch),
            launch_arguments={
                'backend': LaunchConfiguration('backend'),
                'crazyflies_yaml_file': crazyflies_yaml,
                'server_yaml_file': server_yaml,
                'motion_capture_yaml_file': motion_capture_yaml,
                'mocap': 'True',
                'teleop': 'False',
                'rviz': 'False',
            }.items()
        ),

        communication_monitor,
    ])