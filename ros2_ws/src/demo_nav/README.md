# demo_nav

SLAM and Nav2 for the simulated TurtleBot 3 (`tb3`) and TurtleBot 4 (`tb4`). It uses stock
Jazzy `nav2_bringup`, `slam_toolbox` and `nav2_map_server`, with our own parameters and maps.
The robots and worlds come from `demo_nav_description` and `demo_nav_gazebo`.

Every launch file takes `robot:=tb3|tb4`, `world:=house|warehouse`, `headless:=true|false`
and `rviz:=true|false` (default `tb3`, `house`, `false`, `true`).

| Launch file | Starts | Use it to |
|---|---|---|
| `demo_nav_gazebo sim.launch.py` | Gazebo, robot, bridge | drive by hand, read the sensors |
| `slam.launch.py` | sim + slam_toolbox + RViz | map a world while you drive with the keyboard |
| `slam_nav.launch.py` | sim + slam_toolbox + Nav2 + RViz | map while navigating to goals |
| `nav.launch.py` | sim + map_server + AMCL + Nav2 + RViz | navigate on a saved map |

## Map a world by hand

```bash
ros2 launch demo_nav slam.launch.py robot:=tb4 world:=warehouse                   # T1
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true  # T2: i j l , k
```

Drive slowly through every room, and come back past places you have seen so slam_toolbox
can close loops. Then save the map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/warehouse_map     # T3: writes .pgm and .yaml
```

## Map while navigating

```bash
ros2 launch demo_nav slam_nav.launch.py
```

Click **Nav2 Goal** in RViz and click a point near the edge of the map; the map grows as the
robot moves. Goals far outside the known map fail ("worldToMap failed"), because the global
costmap only covers what has been mapped, so go a room at a time. Save the map as above.

## Navigate on a saved map (AMCL)

```bash
ros2 launch demo_nav nav.launch.py                                  # bundled maps/house.yaml
ros2 launch demo_nav nav.launch.py robot:=tb4 world:=warehouse
ros2 launch demo_nav nav.launch.py map:=$HOME/warehouse_map.yaml world:=warehouse
```

AMCL starts at the spawn pose, which is the origin of the bundled maps, so you can send a
goal right away: **Nav2 Goal** in RViz, or

```bash
ros2 run demo_nav send_goal.py --ros-args -p x:=1.5 -p y:=2.5            # house: bedroom
ros2 run demo_nav send_goal.py --ros-args -p x:=12.5 -p y:=4.0           # warehouse: office
```

Map coordinates are world coordinates minus the spawn point: (0, 0) in the house and
(-6.5, 0) in the warehouse. For a map whose origin is somewhere else, set the pose with
**2D Pose Estimate** first.

## Files

| File | What it holds |
|---|---|
| `config/nav2_tb3.yaml`, `config/nav2_tb4.yaml` | Nav2 (AMCL, MPPI controller, costmaps, smoother, collision monitor), based on the Jazzy defaults. The lines tuned per robot are marked `tb3:` / `tb4:`: radius, speed and acceleration limits, lidar range, inflation |
| `config/slam_tb3.yaml`, `config/slam_tb4.yaml` | slam_toolbox online async mapping, with the lidar range per robot |
| `maps/house.*`, `maps/warehouse.*` | maps made by driving the robot with `slam_nav.launch.py` |
| `rviz/nav.rviz` | map, costmaps, plans, footprint, particles, scan; Nav2 panel and goal tools |
| `scripts/send_goal.py` | one NavigateToPose goal with `nav2_simple_commander`; `localizer:=slam_toolbox` with SLAM |

Every Nav2 node that sends or reads `cmd_vel` has `enable_stamped_cmd_vel: true`, because the
bridge carries `TwistStamped`. Without it, Nav2 publishes `Twist` and the robot does not move.

Tests: `test/test_launch.py` loads every launch file of the three packages, checks the
parameter files, and checks that each world has a map.
