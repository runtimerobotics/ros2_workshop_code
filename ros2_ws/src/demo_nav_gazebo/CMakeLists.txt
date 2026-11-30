cmake_minimum_required(VERSION 3.10)
project(demo_nav_gazebo)

find_package(ament_cmake REQUIRED)

install(DIRECTORY worlds config launch rviz DESTINATION share/${PROJECT_NAME})

ament_package()
