import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


PACKAGE_NAME = 'crazyflie_test'

def generate_launch_description():

    package_dir = get_package_share_directory(PACKAGE_NAME)
    config_dir = os.path.join(package_dir, 'config', 'experiment')

    return LaunchDescription([
        
        DeclareLaunchArgument('rviz', default_value='False', description='Enable RViz visualization'),

        IncludeLaunchDescription(

            PythonLaunchDescriptionSource(
                os.path.join(package_dir, 'launch', 'launch.py')
            ),
            
            launch_arguments={
                'backend': 'cpp',
                'crazyflies_yaml_file':
                    os.path.join(config_dir, 'crazyflies.yaml'),
                'server_yaml_file':
                    os.path.join(config_dir, 'server.yaml'),
                'motion_capture_yaml_file':
                    os.path.join(config_dir, 'motion_capture.yaml'),
                'mocap': 'True',
                'teleop': 'False',
                'rviz': LaunchConfiguration('rviz'),
                'debug': 'False',
            }.items(),
        ),
    ])