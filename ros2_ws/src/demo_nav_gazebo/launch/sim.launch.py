"""
Gazebo with TurtleBot 3 or TurtleBot 4 in the house or the warehouse, plus the ROS bridge.

Run:
    ros2 launch demo_nav_gazebo sim.launch.py                            # tb3 in the house
    ros2 launch demo_nav_gazebo sim.launch.py robot:=tb4 world:=warehouse
    ros2 launch demo_nav_gazebo sim.launch.py headless:=true             # no Gazebo window
    ros2 launch demo_nav_gazebo sim.launch.py rviz:=true                 # RViz with scan and odom

Then drive it, in another terminal:
    ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import xacro

ROBOTS = ['tb3', 'tb4']
# Where each robot starts. The saved maps have their origin here, so AMCL starts at (0, 0, 0).
SPAWN = {'house': (0.0, 0.0, 0.0), 'warehouse': (-6.5, 0.0, 0.0)}


def launch_setup(context):
    robot = LaunchConfiguration('robot').perform(context)
    world = LaunchConfiguration('world').perform(context)
    headless = LaunchConfiguration('headless').perform(context) == 'true'
    gazebo = get_package_share_directory('demo_nav_gazebo')
    description = get_package_share_directory('demo_nav_description')
    urdf = xacro.process_file(os.path.join(description, 'urdf', f'{robot}.urdf.xacro')).toxml()
    x, y, yaw = SPAWN[world]

    # -r: start running; -s --headless-rendering: server only, the lidar still renders
    gz_args = '-r -v 2 ' + ('-s --headless-rendering ' if headless else '') + \
        os.path.join(gazebo, 'worlds', f'{world}.sdf')
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': gz_args, 'on_exit_shutdown': 'true'}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': ParameterValue(urdf, value_type=str),
                          'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-topic', 'robot_description', '-name', robot,
                        '-x', str(x), '-y', str(y), '-z', '0.01', '-Y', str(yaw)]),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge',
             parameters=[{'config_file': os.path.join(gazebo, 'config', 'bridge.yaml'),
                          'use_sim_time': True}]),
    ]


def generate_launch_description():
    gazebo = get_package_share_directory('demo_nav_gazebo')
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='tb3', choices=ROBOTS),
        DeclareLaunchArgument('world', default_value='house', choices=list(SPAWN)),
        DeclareLaunchArgument('headless', default_value='false',
                              description='Run Gazebo without a window'),
        DeclareLaunchArgument('rviz', default_value='false',
                              description='Start RViz with the robot, scan and odometry'),
        OpaqueFunction(function=launch_setup),
        Node(package='rviz2', executable='rviz2',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(gazebo, 'rviz', 'sim.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])
