#!/usr/bin/env python3
"""
Send one NavigateToPose goal in the map frame and wait for the result.

Run (with nav.launch.py or slam_nav.launch.py running):
    ros2 run demo_nav send_goal.py --ros-args -p x:=3.0 -p y:=2.5 -p yaw:=1.57
    ros2 run demo_nav send_goal.py --ros-args -p x:=1.0 -p localizer:=slam_toolbox   # with SLAM
"""
import math

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy


def main():
    rclpy.init()
    nav = BasicNavigator()
    x = nav.declare_parameter('x', 1.0).value
    y = nav.declare_parameter('y', 0.0).value
    yaw = nav.declare_parameter('yaw', 0.0).value
    localizer = nav.declare_parameter('localizer', 'amcl').value
    nav.waitUntilNav2Active(localizer=localizer)

    goal = PoseStamped()
    goal.header.frame_id = 'map'
    goal.header.stamp = nav.get_clock().now().to_msg()
    goal.pose.position.x, goal.pose.position.y = float(x), float(y)
    goal.pose.orientation.z, goal.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
    nav.get_logger().info(f'goal ({x:.2f}, {y:.2f}, yaw {yaw:.2f})')
    nav.goToPose(goal)
    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        if feedback:
            nav.get_logger().info(f'{feedback.distance_remaining:.2f} m to go',
                                  throttle_duration_sec=5.0)
    result = nav.getResult()
    if result == TaskResult.SUCCEEDED:
        nav.get_logger().info('goal succeeded')
    else:
        nav.get_logger().error(f'goal failed: {result}')
    nav.destroy_node()
    rclpy.shutdown()
    return 0 if result == TaskResult.SUCCEEDED else 1


if __name__ == '__main__':
    raise SystemExit(main())
