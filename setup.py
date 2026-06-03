from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'ros_multi_robot_navigation'
source_dir = os.path.dirname(os.path.realpath(__file__))


def relative_to_cwd(path):
    return os.path.relpath(path, os.getcwd())


def package_files(directory):
    return [
        relative_to_cwd(path)
        for path in glob(os.path.join(source_dir, directory, '*'))
        if os.path.isfile(path)
    ]


def package_file(path):
    return relative_to_cwd(os.path.join(source_dir, path))


setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         [package_file('resource/' + package_name)]),
        ('share/' + package_name, [package_file('package.xml'), package_file('README.md')]),
        ('share/' + package_name + '/launch', package_files('launch')),
        ('share/' + package_name + '/config', package_files('config')),
        ('share/' + package_name + '/maps', package_files('maps')),
        ('share/' + package_name + '/rviz', package_files('rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anshul',
    maintainer_email='anshuln@clemson.edu',
    description='TurtleBot3 Burger multi-robot Navigation for three lab robots.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bringup_lab_robots = ros_multi_robot_navigation.bringup_lab_robots:main',
            'fleet_rviz_bridge = ros_multi_robot_navigation.fleet_rviz_bridge:main',
            'fleet_status = ros_multi_robot_navigation.fleet_status:main',
            'robot_diagnostics = ros_multi_robot_navigation.robot_diagnostics:main',
            'send_fleet_goals = ros_multi_robot_navigation.send_fleet_goals:main',
            'send_nav_goal = ros_multi_robot_navigation.send_nav_goal:main',
            'set_initial_pose = ros_multi_robot_navigation.set_initial_pose:main',
        ],
    },
)
