#!/usr/bin/env python3

import os
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():

    package_dir = get_package_share_directory('crazyflie_test')
    config_dir = os.path.join(package_dir, 'config', 'crazysim')

    return LaunchDescription([
        DeclareLaunchArgument('rviz',default_value='False'),

        # Gazebo simulation clock
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='gazebo_clock_bridge',
            output='screen',
            arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(package_dir,'launch','launch.py')
            ),

            launch_arguments={
                'backend': 'cflib',
                'crazyflies_yaml_file':
                    os.path.join(config_dir,'crazyflies.yaml'),
                'server_yaml_file':
                    os.path.join(config_dir,'server.yaml'),
                'mocap': 'False',
                'teleop': 'False',
                'rviz': LaunchConfiguration('rviz'),
                'debug': 'False',
                'use_sim_time': 'True',
            }.items(),
        ),
    ])