# Maps

Put your lab map here, for example:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/Anshul/ROS_multi_robot_navigation/maps/lab_map
```

Then launch navigation with:

```bash
ros2 launch ros_multi_robot_navigation lab_three_robot_nav.launch.py \
  map:=$HOME/Anshul/ROS_multi_robot_navigation/maps/lab_map.yaml
```

The launch file defaults to Nav2's TurtleBot3 demo map only so that the package can be
syntax-checked before the real lab map exists.
