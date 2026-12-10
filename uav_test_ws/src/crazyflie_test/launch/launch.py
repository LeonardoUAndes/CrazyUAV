#!/usr/bin/env python3

import os
import yaml

from ament_index_python.packages import (
    get_package_share_directory
)

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.conditions import IfCondition
from launch.conditions import LaunchConfigurationEquals
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node

# CONFIGURATION LOADING
def parse_yaml(context):
    # Launch configurations
    backend = LaunchConfiguration('backend').perform(context)

    crazyflies_yaml = LaunchConfiguration(
        'crazyflies_yaml_file'
    ).perform(context)

    server_yaml = LaunchConfiguration(
        'server_yaml_file'
    ).perform(context)

    motion_capture_yaml = LaunchConfiguration(
        'motion_capture_yaml_file'
    ).perform(context)

    urdf_file = LaunchConfiguration(
        'urdf_file'
    ).perform(context)

    # Crazyflies configuration
    with open(crazyflies_yaml, 'r') as file:
        crazyflies = yaml.safe_load(file)
    fileversion = crazyflies.get('fileversion', 1)

    # Server configuration
    with open(server_yaml, 'r') as file:
        server_content = yaml.safe_load(file)

    server_params = [
        crazyflies,
        server_content['/crazyflie_server']['ros__parameters']
    ]

    # Robot description
    with open(urdf_file, 'r') as file:
        robot_description = file.read()
    server_params[1]['robot_description'] = robot_description
    
    # Motion capture configuration
    with open(motion_capture_yaml, 'r') as file:
        motion_capture_content = yaml.safe_load(file)
    
    motion_capture_params = motion_capture_content[
        '/motion_capture_tracking'
    ]['ros__parameters']

    motion_capture_params['rigid_bodies'] = {}

    # Configure rigid bodies
    for name, robot in crazyflies['robots'].items():

        if not robot['enabled']:
            continue

        robot_type = crazyflies['robot_types'][robot['type']]
        mocap_config = robot_type['motion_capture']
        if fileversion == 1:
            tracking_enabled = mocap_config['enabled']

        else:
            tracking_enabled = (
                mocap_config['tracking'] == 'librigidbodytracker'
            )

        if tracking_enabled:
            motion_capture_params['rigid_bodies'][name] = {
                'initial_position': robot['initial_position'],
                'marker': mocap_config['marker'],
                'dynamics': mocap_config['dynamics'],
            }

    # Motion capture QoS
    server_params[1]['poses_qos_deadline'] = (
        motion_capture_params['topics']['poses']['qos']['deadline']
    )

    # Clock configuration
    use_sim_time = (
        LaunchConfiguration('use_sim_time')
        .perform(context)
        .lower() == 'true'
    )
    # Native simulation generates its own clock.
    # CrazySim consumes an external clock.
    server_params[1]['use_sim_time'] = (
        False if backend == 'sim' else use_sim_time
    )

    # Nodes
    return [
        # Motion capture
        Node(
            package='motion_capture_tracking',
            executable='motion_capture_tracking_node',
            name='motion_capture_tracking',
            output='screen',

            condition=IfCondition(
                PythonExpression([
                    "'", LaunchConfiguration('backend'),
                    "' != 'sim' and '",
                    LaunchConfiguration('mocap'),
                    "' == 'True'"
                ])
            ),
            parameters=[motion_capture_params],
        ),

        # Python communication backend
        Node(
            package='crazyflie',
            executable='crazyflie_server.py',
            name='crazyflie_server',
            output='screen',
            condition=LaunchConfigurationEquals(
                'backend', 'cflib'
            ),
            parameters=server_params,
        ),

        # C++ communication backend
        Node(
            package='crazyflie',
            executable='crazyflie_server',
            name='crazyflie_server',
            output='screen',
            condition=LaunchConfigurationEquals(
                'backend', 'cpp'
            ),
            parameters=server_params,
            prefix=PythonExpression([
                '"xterm -e gdb -ex run --args" if ',
                LaunchConfiguration('debug'),
                ' else ""'
            ]),
        ),

        # Native Crazyswarm2 simulation backend
        Node(
            package='crazyflie_sim',
            executable='crazyflie_server',
            name='crazyflie_server',
            output='screen',
            emulate_tty=True,
            condition=LaunchConfigurationEquals(
                'backend', 'sim'
            ),

            parameters=server_params,
        ),
    ]


# LAUNCH DESCRIPTION
def generate_launch_description():
    # Default Crazyswarm2 directories
    crazyflie_dir = get_package_share_directory('crazyflie')
    config_dir = os.path.join(crazyflie_dir, 'config')

    # Default configuration files
    default_crazyflies_yaml = os.path.join(config_dir, 'crazyflies.yaml')
    default_server_yaml = os.path.join(config_dir, 'server.yaml')
    default_motion_capture_yaml = os.path.join(config_dir, 'motion_capture.yaml')

    default_rviz_config = os.path.join(config_dir, 'config.rviz')
    default_teleop_yaml = os.path.join(config_dir, 'teleop.yaml')
    default_urdf = os.path.join(crazyflie_dir,'urdf','crazyflie_description.urdf')

    # Launch description
    return LaunchDescription([
        
        # CONFIGURATION FILE ARGUMENTS
        DeclareLaunchArgument(
            'crazyflies_yaml_file',
            default_value=default_crazyflies_yaml,
            description='Crazyflies configuration file'
        ),

        DeclareLaunchArgument(
            'server_yaml_file',
            default_value=default_server_yaml,
            description='Crazyflie server configuration file'
        ),

        DeclareLaunchArgument(
            'motion_capture_yaml_file',
            default_value=default_motion_capture_yaml,
            description='Motion capture configuration file'
        ),

        DeclareLaunchArgument(
            'rviz_config_file',
            default_value=default_rviz_config,
            description='RViz configuration file'
        ),

        DeclareLaunchArgument(
            'teleop_yaml_file',
            default_value=default_teleop_yaml,
            description='Teleoperation configuration file'
        ),

        DeclareLaunchArgument(
            'urdf_file',
            default_value=default_urdf,
            description='Crazyflie robot description'
        ),

        # EXECUTION ARGUMENTS
        DeclareLaunchArgument(
            'backend',
            choices=['cpp', 'cflib', 'sim'],
            description='Crazyflie server backend'
        ),

        DeclareLaunchArgument(
            'mocap',
            default_value='False',
            choices=['True', 'False'],
            description='Enable motion capture'
        ),

        DeclareLaunchArgument(
            'rviz',
            default_value='False',
            choices=['True', 'False'],
            description='Enable RViz visualization'
        ),

        DeclareLaunchArgument(
            'teleop',
            default_value='False',
            choices=['True', 'False'],
            description='Enable teleoperation'
        ),

        DeclareLaunchArgument(
            'debug',
            default_value='False',
            choices=['True', 'False'],
            description='Enable C++ server debugging'
        ),

        DeclareLaunchArgument(
            'use_sim_time',
            default_value=PythonExpression([
                "'", LaunchConfiguration('backend'), "' == 'sim'"
            ]),
            description='Use simulated time for auxiliary nodes'
        ),

        # INITIALIZE CRAZYSWARM2
        OpaqueFunction(
            function=parse_yaml
        ),

        # TELEOPERATION
        Node(
            package='crazyflie',
            executable='teleop',
            name='teleop',
            output='screen',

            condition=LaunchConfigurationEquals(
                'teleop', 'True'
            ),

            remappings=[
                ('emergency', 'all/emergency'),
                ('arm', 'all/arm'),
                ('takeoff', 'all/takeoff'),
                ('land', 'all/land'),
            ],

            parameters=[
                LaunchConfiguration('teleop_yaml_file'),
                {
                    'use_sim_time':
                        LaunchConfiguration('use_sim_time')
                },
            ],
        ),

        # JOYSTICK
        Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            output='screen',

            condition=LaunchConfigurationEquals(
                'teleop', 'True'
            ),
        ),

        # RVIZ
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',

            condition=LaunchConfigurationEquals(
                'rviz', 'True'
            ),

            arguments=[
                '-d',
                LaunchConfiguration('rviz_config_file')
            ],

            parameters=[{
                'use_sim_time':
                    LaunchConfiguration('use_sim_time')
            }],
        ),

    ])