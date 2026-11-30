cmake_minimum_required(VERSION 3.10)
project(demo_nav)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch maps rviz DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/send_goal.py DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  # launch files of all three nav packages, parameters, maps
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_launch test/test_launch.py)
endif()

ament_package()
