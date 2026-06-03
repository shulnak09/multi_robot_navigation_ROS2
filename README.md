# ROS Multi Robot Navigation

This package turns the two-robot Nav2 simulation workflow from `Turtlebot_simulation.pdf`
into a real three-robot TurtleBot3 Burger workflow for the lab robots listed in
`Mulrti_robot_Turtle_Aditya.pdf`.

## Architecture

Use one ROS 2 graph for the whole fleet:

- `ROS_DOMAIN_ID=10` on the master PC and all three robots.
- Robot namespaces: `tb3_1`, `tb3_2`, `tb3_3`.
- Each robot runs only hardware bringup: lidar, odometry, robot state publisher, motor node.
- The master PC runs three independent Nav2 stacks, one per namespace.
- AMCL gives each robot its own `map -> tb3_X/odom` transform in the shared `map` frame.

The old individual domain IDs from the PDF are still recorded in `config/robots.yaml`:
robot 1 uses `01`, robot 2 uses `02`, robot 3 uses `03` for one-at-a-time teleop/debug.
For simultaneous Nav2, do not keep them on separate domain IDs unless you add a DDS/domain
bridge. This package uses the simpler lab approach from the PDF: shared domain `10` plus
namespaces.

## Build

From `/home/i2r/Anshul`:

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
colcon build --packages-select ros_multi_robot_navigation
source install/setup.bash
```

## Lab Robot Inventory

Current SSH targets discovered on `NETGEAR11-5G`:

| Robot namespace | SSH login | Robot hostname | Original one-robot domain |
| --- | --- | --- | --- |
| `tb3_1` | `ubuntu@192.168.1.15` | `ubuntu` | `1` |
| `tb3_2` | `ubuntu@192.168.1.16` | `ubuntu` | `2` |
| `tb3_3` | `turtlebot@192.168.1.20` | `ubuntu` | `3` |

For multi-robot Nav2, all three robots and the master PC use `ROS_DOMAIN_ID=10`.

Manual SSH checks:

```bash
ssh ubuntu@192.168.1.15 hostname
ssh ubuntu@192.168.1.16 hostname
ssh turtlebot@192.168.1.20 hostname
```

## Full Lab Workflow

### 1. Connect And Build

Connect the PC and all robots to `NETGEAR11-5G`.

From `/home/i2r/Anshul/ROS_multi_robot_navigation`:

```bash
source /opt/ros/humble/setup.bash
source ~/turtlebot3_ws/install/setup.bash
colcon build --symlink-install
source install/setup.bash
```

### 2. Set Up Passwordless SSH

This is required for automated three-robot bringup. Password prompts collide when three SSH
sessions start at the same time.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/turtlebot_lab_ed25519 -C turtlebot-lab
ssh-copy-id -i ~/.ssh/turtlebot_lab_ed25519.pub ubuntu@192.168.1.15
ssh-copy-id -i ~/.ssh/turtlebot_lab_ed25519.pub ubuntu@192.168.1.16
ssh-copy-id -i ~/.ssh/turtlebot_lab_ed25519.pub turtlebot@192.168.1.20
```

Test that no password is requested:

```bash
ssh -i ~/.ssh/turtlebot_lab_ed25519 ubuntu@192.168.1.15 hostname
ssh -i ~/.ssh/turtlebot_lab_ed25519 ubuntu@192.168.1.16 hostname
ssh -i ~/.ssh/turtlebot_lab_ed25519 turtlebot@192.168.1.20 hostname
```

### 3. Make One Shared Map

Use one robot, usually `tb3_1`, to drive around the lab and save a map. Later all three
robots will localize against this same map.

Terminal A, start only `tb3_1` hardware bringup:

```bash
export ROS_DOMAIN_ID=10
source install/setup.bash
ros2 run ros_multi_robot_navigation bringup_lab_robots \
  --robot tb3_1 \
  --identity-file ~/.ssh/turtlebot_lab_ed25519
```

Terminal B, start SLAM Toolbox for `tb3_1`:

```bash
export ROS_DOMAIN_ID=10
source install/setup.bash
ros2 launch ros_multi_robot_navigation single_robot_slam.launch.py namespace:=tb3_1
```

Terminal C, teleoperate `tb3_1` around the lab:

```bash
export ROS_DOMAIN_ID=10
ros2 run turtlebot3_teleop teleop_keyboard --ros-args -r __ns:=/tb3_1
```

Drive slowly around the workspace, loop back through already-seen areas, and watch RViz until
the map is clean enough for navigation.

Terminal D, save the map:

```bash
export ROS_DOMAIN_ID=10
ros2 run nav2_map_server map_saver_cli \
  -f $HOME/Anshul/ROS_multi_robot_navigation/maps/lab_map \
  --ros-args -r map:=/tb3_1/map
```

This creates:

```text
maps/lab_map.yaml
maps/lab_map.pgm
```

Stop the SLAM and one-robot bringup terminals when the map is saved.

### 4. Start All Three Robots

Terminal A:

```bash
export ROS_DOMAIN_ID=10
source install/setup.bash
ros2 run ros_multi_robot_navigation bringup_lab_robots \
  --identity-file ~/.ssh/turtlebot_lab_ed25519
```

This SSHes into the three robots, exports `ROS_DOMAIN_ID=10`, sets
`TURTLEBOT3_MODEL=burger`, and launches:

```bash
ros2 launch turtlebot3_bringup robot.launch.py namespace:=tb3_X usb_port:=/dev/ttyACM0 use_sim_time:=false
```

### 5. Start Three Nav2 Stacks

Terminal B:

```bash
export ROS_DOMAIN_ID=10
source install/setup.bash
ros2 launch ros_multi_robot_navigation lab_three_robot_nav.launch.py \
  map:=$HOME/Anshul/ROS_multi_robot_navigation/maps/map.yaml
```

This starts AMCL, map server, planner, controller, BT navigator, behavior server, waypoint
follower, and velocity smoother for `tb3_1`, `tb3_2`, and `tb3_3`.

If you want to use the installed map path instead of the source-tree path, rebuild after
placing `map.yaml` and `map.pgm` in `maps/`, then launch with:

```bash
colcon build --symlink-install
source install/setup.bash
ros2 launch ros_multi_robot_navigation lab_three_robot_nav.launch.py \
  map:=$HOME/Anshul/ROS_multi_robot_navigation/install/ros_multi_robot_navigation/share/ros_multi_robot_navigation/maps/map.yaml
```

Make sure the `image:` line inside the YAML points to the PGM beside it. For your current
map this is already correct:

```yaml
image: map.pgm
```

### 6. Set Initial Poses

Place each robot physically in the lab and set its starting pose in the saved map. You can
use RViz "2D Pose Estimate", or run:

```bash
ros2 run ros_multi_robot_navigation set_initial_pose tb3_1 0.0 0.0 0.0
ros2 run ros_multi_robot_navigation set_initial_pose tb3_2 0.0 1.0 0.0
ros2 run ros_multi_robot_navigation set_initial_pose tb3_3 0.0 -1.0 0.0
```

Replace the example `x y yaw` values with the robots' real map positions.

Check basic connectivity:

```bash
ros2 run ros_multi_robot_navigation fleet_status
```

If `scan` or `odom` is `no`, check robot-side bringup directly:

```bash
ros2 run ros_multi_robot_navigation robot_diagnostics \
  --robot tb3_1 \
  --identity-file ~/.ssh/turtlebot_lab_ed25519
```

Look for:

- `/dev/ttyACM0`: OpenCR connection for odometry and motor control.
- `/dev/ttyUSB0`: LDS lidar connection.
- `ROS_DOMAIN_ID=10`: must match the master PC.
- `ROS_LOCALHOST_ONLY=unset` or `0`: if it is `1`, remote DDS discovery is blocked.
- `/tb3_1/scan` and `/tb3_1/odom`: both must exist before AMCL/Nav2 will work.

### 7. Send Three Different Navigation Goals

Option A, send goals one robot at a time:

```bash
ros2 run ros_multi_robot_navigation send_nav_goal tb3_1 2.0 0.5 0.0
ros2 run ros_multi_robot_navigation send_nav_goal tb3_2 2.0 1.5 0.0
ros2 run ros_multi_robot_navigation send_nav_goal tb3_3 2.0 -1.5 0.0
```

Option B, send all three goals from one Python command:

```bash
ros2 run ros_multi_robot_navigation send_fleet_goals \
  --goal tb3_1 2.0 0.5 0.0 \
  --goal tb3_2 2.0 1.5 0.0 \
  --goal tb3_3 2.0 -1.5 0.0
```

The values are `robot x y yaw`, where `x` and `y` are meters in the `map` frame and `yaw`
is radians.

### Troubleshooting

If you see `No route to host` or SSH timeouts:

```bash
nmcli -t -f ACTIVE,SSID dev wifi | grep '^yes'
ip -4 addr
ping -c 3 192.168.1.15
ping -c 3 192.168.1.16
ping -c 3 192.168.1.20
ssh ubuntu@192.168.1.15 hostname
ssh ubuntu@192.168.1.16 hostname
ssh turtlebot@192.168.1.20 hostname
```

## File Explanations

### `launch/lab_three_robot_nav.launch.py`

Starts one complete Nav2 stack per robot namespace on the master PC. It launches AMCL,
map server, controller, planner, behavior server, BT navigator, waypoint follower,
velocity smoother, and both lifecycle managers for `tb3_1`, `tb3_2`, and `tb3_3`.

It uses `config/nav2_real_turtlebot3_burger.yaml` as a template. At launch time it replaces:

- `<robot_namespace>` with `/tb3_X` for topics.
- `<robot_frame_prefix>` with `tb3_X/` for TF frame IDs.

That frame prefix matters because real `turtlebot3_bringup robot.launch.py namespace:=tb3_1`
publishes frames such as `tb3_1/base_link`, `tb3_1/base_footprint`, and `tb3_1/odom`.

### `launch/robot_side_bringup.launch.py`

Small wrapper for running hardware bringup directly on a robot if you install this package
on the robot. It sets `TURTLEBOT3_MODEL=burger`, passes the robot namespace, and includes
the standard `turtlebot3_bringup/launch/robot.launch.py`.

Equivalent manual command on robot 1:

```bash
export ROS_DOMAIN_ID=10
export TURTLEBOT3_MODEL=burger
ros2 launch ros_multi_robot_navigation robot_side_bringup.launch.py namespace:=tb3_1
```

If you launch the standard TurtleBot3 bringup file directly, export the model first and use
the real namespace, not the placeholder `tb3_X`:

```bash
export ROS_DOMAIN_ID=10
export TURTLEBOT3_MODEL=burger
export LDS_MODEL=LDS-01
ros2 launch turtlebot3_bringup robot.launch.py namespace:=tb3_1 usb_port:=/dev/ttyACM0 use_sim_time:=false
```

Repeat with `namespace:=tb3_2` or `namespace:=tb3_3` on the matching robot. The
`bringup_lab_robots` helper exports these variables for you over SSH.

### `launch/single_robot_slam.launch.py`

Starts SLAM Toolbox for one namespaced robot, normally `tb3_1`, so you can create the
shared lab map before running AMCL/Nav2 on the whole fleet. It uses
`config/slam_toolbox_mapping.yaml`, subscribes to the selected robot's scan and TF topics,
and starts RViz for monitoring the map.

### `ros_multi_robot_navigation/bringup_lab_robots.py`

Master-PC helper that reads `config/robots.yaml`, SSHes into each robot, exports the shared
domain ID, and starts namespaced TurtleBot3 hardware bringup. Use `--dry-run` to print the
SSH commands without executing them. Use `--identity-file ~/.ssh/turtlebot_lab_ed25519`
for unattended three-robot bringup.

### `ros_multi_robot_navigation/set_initial_pose.py`

Publishes a `PoseWithCovarianceStamped` to `/<robot>/initialpose`, which is the same action
as clicking "2D Pose Estimate" in RViz. Run it once for each robot after AMCL is active.

### `ros_multi_robot_navigation/send_nav_goal.py`

Sends a `nav2_msgs/action/NavigateToPose` goal to `/<robot>/navigate_to_pose`. This is the
script equivalent of the `ros2 action send_goal /robot1/navigate_to_pose ...` command from
your simulation notes, but parameterized for `tb3_1`, `tb3_2`, and `tb3_3`.

### `ros_multi_robot_navigation/send_fleet_goals.py`

Sends several `NavigateToPose` goals from one command. This is the easiest way to command
`tb3_1`, `tb3_2`, and `tb3_3` to three different map-frame poses at the same time.

### `ros_multi_robot_navigation/fleet_status.py`

Quick diagnostic command. It checks whether each robot has `scan`, `odom`, `map`, and
`navigate_to_pose` visible from the master PC.

### `ros_multi_robot_navigation/robot_diagnostics.py`

SSH diagnostic helper. It checks each robot's ROS environment, OpenCR/lidar device files,
TurtleBot packages, bringup processes, and whether the robot can see its own namespaced
`scan` and `odom` topics.

### `ros_multi_robot_navigation/fleet_rviz_bridge.py`

RViz helper started by `lab_three_robot_nav.launch.py`. Nav2 and the robots use namespaced
TF topics like `/tb3_1/tf`; standard RViz listens on `/tf`. This node republishes the
namespaced TF streams to `/tf` and republishes the first robot map to `/map` so a single RViz
window can visualize the fleet.

### `config/nav2_real_turtlebot3_burger.yaml`

Real-robot Nav2 parameter template. It keeps speeds conservative for lab Burgers, sets
`use_sim_time: false`, uses AMCL with a static map, and configures all costmaps to use each
robot's namespaced laser scan.

### `config/slam_toolbox_mapping.yaml`

SLAM Toolbox parameters for making the shared map with one namespaced TurtleBot. The
mapping launch replaces placeholders so the same file works for `tb3_1`, `tb3_2`, or
`tb3_3`.

### `config/robots.yaml`

Lab robot inventory: SSH user, IP address, original one-robot domain ID, namespace, and the
shared multi-robot domain ID.
