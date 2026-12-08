import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import SetParameter

package_name = 'crazyflie_test'

def generate_launch_description():
    """
    Generator Launch for Experimental Integration
    """
    package_dir = get_package_share_directory(package_name)
    config_dir = os.path.join(package_dir, 'config', 'experiment')
    crazyflie_launch = os.path.join(package_dir, 'launch', 'launch.py')

    return LaunchDescription([

        DeclareLaunchArgument(
            'backend',
            default_value='cpp', # 'cflib'
            description='Crazyflie communication backend'
        ),
        SetParameter(
            name='use_sim_time',
            value=False
        ),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(crazyflie_launch),
            launch_arguments={
                'backend': LaunchConfiguration('backend'),
                'crazyflies_yaml_file': os.path.join(config_dir,
                                                     'crazyflies.yaml'),
                'server_yaml_file': os.path.join(config_dir,
                                                 'server.yaml'),
                'motion_capture_yaml_file': os.path.join(config_dir, 
                                                         'motion_capture.yaml'),
                'mocap': 'True',
                'teleop': 'False',
                'rviz': 'False',
            }.items(),
        ),
    ])