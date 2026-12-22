"""Spawn the XIAO Robot Kit and activate its ROS 2 controllers."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import IfElseSubstitution, LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    share = Path(get_package_share_directory('xiaobot_description'))
    gz_share = Path(get_package_share_directory('ros_gz_sim'))
    description = xacro.process_file(str(share / 'urdf' / 'xiaobot.sim.urdf.xacro')).toxml()
    server_only = IfElseSubstitution(LaunchConfiguration('gui'), '', ' -s')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Show the Gazebo GUI.'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gz_share / 'launch' / 'gz_sim.launch.py')),
            launch_arguments={
                'gz_args': ['-r -v 3', server_only, ' "', str(share / 'worlds' / 'xiaobot.sdf'), '"'],
                'on_exit_shutdown': 'true',
            }.items(),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': description, 'use_sim_time': True}],
            output='screen',
        ),
        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=['-world', 'xiaobot', '-name', 'xiaobot', '-topic', '/robot_description',
                       '-z', '0.002'],
            output='screen',
        ),
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            parameters=[{'config_file': str(share / 'config' / 'bridge.yaml')}],
            output='screen',
        ),
        Node(
            package='xiaobot_description',
            executable='cmd_vel_relay',
            parameters=[{'use_sim_time': True}],
            output='screen',
        ),
        Node(
            package='controller_manager',
            executable='spawner',
            arguments=['joint_state_broadcaster', 'diff_drive', 'arm_servos',
                       '--controller-manager-timeout', '45', '--activate-as-group'],
            output='screen',
        ),
    ])
