"""
Show tb3 or tb4 in RViz, wheels driven by joint_state_publisher.

Run:
    ros2 launch demo_nav_description display.launch.py              # robot:=tb3
    ros2 launch demo_nav_description display.launch.py robot:=tb4
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('demo_nav_description')
    model = PathJoinSubstitution([share, 'urdf', [LaunchConfiguration('robot'), '.urdf.xacro']])
    robot_description = ParameterValue(Command(['xacro ', model]), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='tb3', choices=['tb3', 'tb4']),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description}]),
        Node(package='joint_state_publisher', executable='joint_state_publisher'),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', os.path.join(share, 'rviz', 'display.rviz')]),
    ])
