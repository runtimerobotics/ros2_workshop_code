"""
Map a world with slam_toolbox while you drive the robot by keyboard.

Run:
    ros2 launch demo_nav slam.launch.py                              # tb3 in the house
    ros2 launch demo_nav slam.launch.py robot:=tb4 world:=warehouse

Drive, in another terminal (i/j/k/l, and , to back up; k stops):
    ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true

Save the map when it covers every room (writes my_map.pgm and my_map.yaml):
    ros2 run nav2_map_server map_saver_cli -f my_map
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    nav = get_package_share_directory('demo_nav')
    robot = LaunchConfiguration('robot')
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='tb3', choices=['tb3', 'tb4']),
        DeclareLaunchArgument('world', default_value='house', choices=['house', 'warehouse']),
        DeclareLaunchArgument('headless', default_value='false', description='No Gazebo window'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('demo_nav_gazebo'), 'launch', 'sim.launch.py')),
            launch_arguments={'robot': robot, 'world': LaunchConfiguration('world'),
                              'headless': LaunchConfiguration('headless')}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('slam_toolbox'), 'launch', 'online_async_launch.py')),
            launch_arguments={
                'slam_params_file':
                    PathJoinSubstitution([nav, 'config', ['slam_', robot, '.yaml']]),
                'use_sim_time': 'true'}.items()),
        Node(package='rviz2', executable='rviz2',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(nav, 'rviz', 'nav.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])
