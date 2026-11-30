"""
Navigate on a saved map: map_server + AMCL localise the robot, Nav2 drives it to goals.

AMCL starts at the spawn pose, which is the origin of the bundled maps. If you start the
robot somewhere else, set its pose with "2D Pose Estimate" in RViz first.

Run:
    ros2 launch demo_nav nav.launch.py                               # tb3, house, maps/house.yaml
    ros2 launch demo_nav nav.launch.py robot:=tb4 world:=warehouse
    ros2 launch demo_nav nav.launch.py map:=$HOME/my_map.yaml        # a map you saved

Send a goal with "Nav2 Goal" in RViz, or from a terminal:
    ros2 run demo_nav send_goal.py --ros-args -p x:=3.0 -p y:=2.5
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
    bringup = get_package_share_directory('nav2_bringup')
    robot = LaunchConfiguration('robot')
    world = LaunchConfiguration('world')
    params = PathJoinSubstitution([nav, 'config', ['nav2_', robot, '.yaml']])
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='tb3', choices=['tb3', 'tb4']),
        DeclareLaunchArgument('world', default_value='house', choices=['house', 'warehouse']),
        DeclareLaunchArgument('map',
                              default_value=PathJoinSubstitution([nav, 'maps', [world, '.yaml']]),
                              description='Map yaml; defaults to the bundled map of the world'),
        DeclareLaunchArgument('headless', default_value='false', description='No Gazebo window'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('demo_nav_gazebo'), 'launch', 'sim.launch.py')),
            launch_arguments={'robot': robot, 'world': world,
                              'headless': LaunchConfiguration('headless')}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(bringup, 'launch', 'localization_launch.py')),
            launch_arguments={'map': LaunchConfiguration('map'), 'params_file': params,
                              'use_sim_time': 'true'}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(bringup, 'launch', 'navigation_launch.py')),
            launch_arguments={'params_file': params, 'use_sim_time': 'true'}.items()),
        Node(package='rviz2', executable='rviz2',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(nav, 'rviz', 'nav.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])
