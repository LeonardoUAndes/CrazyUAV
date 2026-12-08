import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import SetParameter


package_name = 'crazyflie_test'


def generate_launch_description():
    package_dir = get_package_share_directory(package_name)
    config_dir = os.path.join(package_dir, 'config', 'simulation')
    crazyflie_launch = os.path.join(package_dir, 'launch', 'launch.py')
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(crazyflie_launch),
            launch_arguments={
                'backend': 'sim',
                'crazyflies_yaml_file': os.path.join(
                    config_dir, 'crazyflies.yaml'),
                'server_yaml_file': os.path.join(
                    config_dir, 'server.yaml'),
                'mocap': 'False',
                'teleop': 'False',
                'rviz': 'True',
            }.items(),
        ),
    ])