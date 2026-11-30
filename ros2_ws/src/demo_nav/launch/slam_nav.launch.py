"""
Map while navigating: slam_toolbox builds the map and Nav2 plans on it as it grows.

Send goals with "Nav2 Goal" in RViz, into unknown space too; the map fills in as the robot goes.

Run:
    ros2 launch demo_nav slam_nav.launch.py                              # tb3 in the house
    ros2 launch demo_nav slam_nav.launch.py robot:=tb4 world:=warehouse

Save the map as in slam.launch.py:
    ros2 run nav2_map_server map_saver_cli -f my_map
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution


def generate_launch_description():
    nav = get_package_share_directory('demo_nav')
    robot = LaunchConfiguration('robot')
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='tb3', choices=['tb3', 'tb4']),
        DeclareLaunchArgument('world', default_value='house', choices=['house', 'warehouse']),
        DeclareLaunchArgument('headless', default_value='false', description='No Gazebo window'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(nav, 'launch', 'slam.launch.py')),
            launch_arguments={'robot': robot, 'world': LaunchConfiguration('world'),
                              'headless': LaunchConfiguration('headless'),
                              'rviz': LaunchConfiguration('rviz')}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('nav2_bringup'), 'launch', 'navigation_launch.py')),
            launch_arguments={
                'params_file': PathJoinSubstitution([nav, 'config', ['nav2_', robot, '.yaml']]),
                'use_sim_time': 'true'}.items()),
    ])
