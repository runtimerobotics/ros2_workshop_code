# Lab 14: map a world and navigate it with Nav2

**Goal:** a TurtleBot maps a world with SLAM, then drives itself to goals on the saved map.
Do it with `tb3` in the house first, then with `tb4` in the warehouse.

![TB4 driving to the warehouse office: Gazebo (left), RViz with the map, costmaps, AMCL particles and plan (right)](../docs/images/demo_nav.png)

**1. Drive and read the sensors.**

```bash
ros2 launch demo_nav_gazebo sim.launch.py rviz:=true                               # T1
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true   # T2
ros2 topic hz /scan                                   # T3: 5 Hz on tb3, 10 Hz on tb4
ros2 topic echo --once /odom --field pose.pose
ros2 run tf2_tools view_frames                        # odom > base_footprint > base_link > base_scan
```

**2. Map by hand.** Stop T1, then:

```bash
ros2 launch demo_nav slam.launch.py                                                # T1
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true   # T2
```

Drive through all four rooms, and come back along the hallway so slam_toolbox can close the
loop. Save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/house_map     # T3: house_map.pgm + house_map.yaml
```

**3. Navigate on your map.** Stop T1 and T2, then:

```bash
ros2 launch demo_nav nav.launch.py map:=$HOME/house_map.yaml
```

The green particles in RViz are AMCL's guesses of where the robot is. Click **Nav2 Goal**
and click into the bedroom. Watch the global plan (blue), the local costmap, and the
particle cloud shrink as the robot moves. Then send a goal from code:

```bash
ros2 run demo_nav send_goal.py --ros-args -p x:=-3.5 -p y:=-1.6     # kitchen
```

**4. Kidnap the robot.** Use **2D Pose Estimate** to put AMCL's pose in the wrong room. Send a
goal and watch what happens. Then set the pose correctly and send it again.

**5. Map while navigating.**

```bash
ros2 launch demo_nav slam_nav.launch.py robot:=tb4 world:=warehouse
```

Send goals near the edge of the grey (known) area, one aisle at a time, and watch the map grow.

**Done when** your own map of the house is saved, and the robot reaches a goal in another
room with AMCL on it. You should be able to say which node publishes `map → odom` in step 2
and which one publishes it in step 3.

**Challenge:** in `demo_nav/config/nav2_tb3.yaml`, set `robot_radius` to 0.45 in both
costmaps and run step 3 again with a goal in another room. Why can no path be found
now? Find the largest radius that still gets through the 0.85 m doorways, and explain what
`inflation_radius` changes compared with `robot_radius`.
