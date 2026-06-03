import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    turtlebot3_bringup_dir = get_package_share_directory('turtlebot3_bringup')
    robot_launch = os.path.join(turtlebot3_bringup_dir, 'launch', 'robot.launch.py')

    namespace = LaunchConfiguration('namespace')
    usb_port = LaunchConfiguration('usb_port')
    lds_model = LaunchConfiguration('lds_model')

    return LaunchDescription([
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        SetEnvironmentVariable('LDS_MODEL', lds_model),
        DeclareLaunchArgument(
            'namespace',
            default_value='tb3_1',
            description='Robot namespace. Use tb3_1, tb3_2, or tb3_3.',
        ),
        DeclareLaunchArgument(
            'usb_port',
            default_value='/dev/ttyACM0',
            description='OpenCR USB device on the TurtleBot.',
        ),
        DeclareLaunchArgument(
            'lds_model',
            default_value='LDS-01',
            description='LDS-01, LDS-02, or LDS-03.',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(robot_launch),
            launch_arguments={
                'namespace': namespace,
                'usb_port': usb_port,
                'use_sim_time': 'false',
            }.items(),
        ),
    ])
