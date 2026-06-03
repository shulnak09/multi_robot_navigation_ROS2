import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import ReplaceString


def generate_launch_description():
    pkg_dir = get_package_share_directory('ros_multi_robot_navigation')

    namespace = LaunchConfiguration('namespace')
    params_file = LaunchConfiguration('params_file')
    use_sim_time = LaunchConfiguration('use_sim_time')

    configured_params = ParameterFile(
        ReplaceString(
            source_file=params_file,
            replacements={
                '<robot_namespace>': ('/', namespace),
                '<robot_frame_prefix>': (namespace, '/'),
            },
        ),
        allow_substs=True,
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'namespace',
            default_value='tb3_1',
            description='Namespaced robot to use for making the shared map.',
        ),
        DeclareLaunchArgument(
            'params_file',
            default_value=os.path.join(pkg_dir, 'config', 'slam_toolbox_mapping.yaml'),
            description='SLAM Toolbox parameter file.',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time. Keep false on real robots.',
        ),
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            namespace=namespace,
            name='slam_toolbox',
            output='screen',
            parameters=[configured_params, {'use_sim_time': use_sim_time}],
            remappings=[
                ('/tf', 'tf'),
                ('/tf_static', 'tf_static'),
            ],
        ),
        Node(
            package='ros_multi_robot_navigation',
            executable='fleet_rviz_bridge',
            name='slam_rviz_bridge',
            output='screen',
            parameters=[{'robot_names': [namespace]}],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='slam_rviz',
            output='screen',
        ),
    ])
