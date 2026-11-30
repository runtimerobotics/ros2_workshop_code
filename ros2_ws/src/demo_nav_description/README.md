# demo_nav_description

Our own URDF models of two differential-drive robots, written from their published specs.
No upstream TurtleBot packages are used.

| | `tb3`: TurtleBot 3 Burger | `tb4`: TurtleBot 4 Standard |
|---|---|---|
| Size | 138 × 178 × 192 mm, 1 kg | Ø 342 mm, 351 mm tall, 3.3 kg |
| Wheels | Ø 66 mm, 160 mm apart, rear ball caster | Ø 71.5 mm, 233 mm apart, front ball caster |
| Top speed | 0.22 m/s, 2.84 rad/s | 0.31 m/s, 1.9 rad/s |
| Lidar | LDS-01: 360 samples, 5 Hz, 0.12–3.5 m, frame `base_scan` | RPLIDAR A1: 720 samples, 10 Hz, 0.164–12 m, frame `rplidar_link` |
| IMU | 100 Hz, `imu_link` | 100 Hz, `imu_link` |

Both have the same frames, `base_footprint` (on the floor between the wheels) > `base_link` >
wheels, caster, lidar, `imu_link`, and the same joints, `wheel_left_joint` and `wheel_right_joint`.

| File | What it holds |
|---|---|
| `urdf/tb3.urdf.xacro`, `urdf/tb4.urdf.xacro` | the robots: body, wheels, sensor frames, plugin values |
| `urdf/common.xacro` | materials, inertia macros, `wheel`, `caster`, `sensor_link` |
| `urdf/gazebo.xacro` | Gazebo Harmonic: `DiffDrive`, `JointStatePublisher`, `gpu_lidar`, `imu` |

The Gazebo plugins publish on Gazebo topics: `/cmd_vel` in, `/odom`, `/odom/tf` (odom →
`base_footprint`), `/joint_states`, `/scan`, `/imu` out. `demo_nav_gazebo/config/bridge.yaml`
bridges them to ROS under the same names (`/odom/tf` becomes `/tf`).

```bash
ros2 launch demo_nav_description display.launch.py              # tb3 in RViz
ros2 launch demo_nav_description display.launch.py robot:=tb4
xacro src/demo_nav_description/urdf/tb4.urdf.xacro > /tmp/tb4.urdf && check_urdf /tmp/tb4.urdf
```

Tests: `test/test_urdf.py` expands both models and checks the frames, the plugins, and that
each wheel touches the floor.
