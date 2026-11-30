# demo_nav_gazebo

Gazebo Harmonic worlds for the mobile robots, the ROS bridge, and the simulation launch file.

```bash
ros2 launch demo_nav_gazebo sim.launch.py                               # tb3 in the house
ros2 launch demo_nav_gazebo sim.launch.py robot:=tb4 world:=warehouse
ros2 launch demo_nav_gazebo sim.launch.py headless:=true rviz:=true     # no Gazebo window, RViz only
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true   # drive
```

| Argument | Values | Default |
|---|---|---|
| `robot` | `tb3`, `tb4` | `tb3` |
| `world` | `house`, `warehouse` | `house` |
| `headless` | `true`: Gazebo server only, the lidar still renders | `false` |
| `rviz` | `true`: RViz with robot, scan and odometry (`rviz/sim.rviz`) | `false` |

## Worlds

| World | Size | Layout | Robot starts at |
|---|---|---|---|
| `house` | 10 × 8 m | hallway along y = 0; living room and bedroom to the north, kitchen and office to the south; 1 m doorways; furniture | (0, 0) |
| `warehouse` | 16 × 12 m | four shelf rows with 2 m aisles, a south shelf row, pillars, pallets, barrels, an office in the north-east corner | (-6.5, 0) |

`worlds/make_worlds.py` writes both `.sdf` files from short layout lists. Edit a layout there,
run `python3 make_worlds.py` in `worlds/`, rebuild, and map the world again
(see `demo_nav/README.md`): the saved map no longer matches.

## Topics

`config/bridge.yaml` connects Gazebo and ROS. Both robots use the same names:

| ROS topic | Type | Direction |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/TwistStamped` | ROS → Gazebo |
| `/odom` | `nav_msgs/msg/Odometry` | Gazebo → ROS |
| `/tf` | odom → base_footprint (from Gazebo `/odom/tf`) | Gazebo → ROS |
| `/joint_states` | `sensor_msgs/msg/JointState` | Gazebo → ROS |
| `/scan` | `sensor_msgs/msg/LaserScan` | Gazebo → ROS |
| `/imu` | `sensor_msgs/msg/Imu` | Gazebo → ROS |
| `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo → ROS |

`cmd_vel` is stamped, as Nav2 sends it on Jazzy. An unstamped `Twist` on `/cmd_vel` is ignored.
That is why teleop needs `stamped:=true`. The robot keeps its last command until it gets a
new one, so stop it with `k` in teleop.
