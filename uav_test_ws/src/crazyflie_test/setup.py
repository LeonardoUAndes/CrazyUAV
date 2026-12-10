import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'crazyflie_test'

setup(
    name=package_name,
    version='0.0.3',
    packages=find_packages(exclude=['test']),
    # packages=[
    #     package_name,
    #     package_name + '.monitoring',
    #     package_name + '.estimation',
    #     package_name + '.control',
    #     package_name + '.utils',
    #     package_name + '.simulation',
    #     package_name + '.visualizing',
    # ],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),glob('launch/*.launch.py') + glob('launch/launch.py')),
        (os.path.join('share', package_name, 'config', 'experiment'),glob('config/experiment/*.yaml')),
        (os.path.join("share", package_name, 'config', 'native'),glob('config/native/*.yaml')),
        (os.path.join("share", package_name, 'config', 'crazysim'),glob('config/crazysim/*.yaml')),
    ],
    install_requires=['setuptools', 'PyYAML'],
    zip_safe=True,
    maintainer='leonardo',
    maintainer_email='l.sawamoto@uniandes.edu.co',
    description='Custom Crazyflie swarm control and monitoring package',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            # TESTING
            'hello_world = crazyflie_test.hello_world:main',
            'command_test = crazyflie_test.command_test:main',
            'path_square = crazyflie_test.control.square:main',
            # MONITORING
            'imu_monitor = crazyflie_test.monitoring.imu_monitor:main',
            'state_monitor = crazyflie_test.monitoring.state_monitor:main',
            'communication_monitor = crazyflie_test.monitoring.communication_monitor:main',
            'controller_monitor = crazyflie_test.monitoring.controller_monitor:main',
            # PLOTTING
            'plotting_trajectories = crazyflie_test.visualizing.plot_tracking:main'
        ],
    },
)
