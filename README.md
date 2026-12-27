# XIAO Robot Kit description

`xiaobot_description` models the assembled Seeed XIAO Robot Kit for ROS 2 Jazzy
and Gazebo Harmonic. The visual meshes come from the SolidCraft assembly of
[Seeed's 0924 CAD export](https://wiki.seeedstudio.com/xiao_robot_kit_getting_started/#resources).
They use metres and the same link frames as the URDF. One left claw that failed
tessellation was recovered from the identical right-hand component using the
assembly's left placement.

The base frame is centered on the drive axle, with X forward, Y left and Z up.
The CAD gives a 92.72 mm wheel track and a 17.05 mm tread radius. The arm axes
pass through the two FT1190M servo horns. `imu_link` is at the LSM6DS3TR-C
package on the tilted PCB, oriented using the CAD pin-one mark and the
[ST sensing-axis diagram](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf#page=18).

The simulation uses simplified collision shapes and estimated masses and
inertias. It treats each arm and claw assembly as a single moving link and
models the rear balls as low-friction contacts. The simulated IMU publishes
ideal acceleration and angular velocity plus Gazebo's orientation estimate.
The N20 encoders are represented by simulated wheel position and velocity
feedback. Joint feedback is continuous in simulation.

## ROS 2

From the workspace root on a machine with ROS 2 Jazzy and Gazebo Harmonic:

```bash
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src/xiaobot_description --ignore-src -r -y
colcon build --packages-select xiaobot_description
source install/setup.bash
ros2 launch xiaobot_description sim.launch.py
```

Set `gui:=false` for a headless simulation. To inspect the description separately,
run `ros2 launch xiaobot_description display.launch.py`.

For live visualization of the physical robot, start the SolarOS bridge and run:

```bash
ros2 launch xiaobot_description visualization.launch.py
```

This launches `robot_state_publisher` and RViz. Joint positions come from the
bridge's `/joint_states` topic. RViz uses `odom` as its fixed frame, so the
model moves on the grid according to the bridge's `odom` → `base_footprint`
transform. The Move Camera tool supports orbiting, panning and zooming.
Enable `publish_tf: true` in the bridge's odometry mapping (already enabled
in its Xiao example).

| ROS topic | Use |
| --- | --- |
| `/cmd_vel` | `geometry_msgs/msg/Twist` body velocity in m/s and rad/s |
| `/diff_drive/odom` | Odometry from the simulated wheel encoders |
| `/arm_servos/commands` | `std_msgs/msg/Float64MultiArray` with left and right targets in radians |
| `/joint_states` | Position and velocity of all four actuated joints |
| `/imu/data` | 100 Hz `sensor_msgs/msg/Imu` in `imu_link` |

With the simulation running, drive forward for two seconds and move the arms
independently:

```bash
ros2 topic pub -r 20 -t 40 /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.06}}'
ros2 topic pub --once /arm_servos/commands std_msgs/msg/Float64MultiArray \
  '{data: [0.35, 0.10]}'
ros2 topic echo --once /joint_states
ros2 topic echo --once /imu/data
```

## SolarOS

`urdf/xiaorobot.solaros.urdf` is the flat URDF for the `seeed_xiao_robot`
target with the robot library installed. The Gazebo launch uses the same
link and joint description. Copy the file to the device and load it with
`robot model load <path>/xiaorobot.solaros.urdf`. Mesh paths are only used by
desktop tools.

| Model joint or frame | Board device |
| --- | --- |
| `left_wheel_joint` | `m2`, `m2-enc` |
| `right_wheel_joint` | `m1`, `m1-enc` |
| `left_servo_link` | `servo2` |
| `right_servo_link` | `servo1` |
| `imu_link` | `imu0` |

`robot model devices` lists the sensor and servo frames. Use
`robot model frame imu0` and `imu sample imu0` to check the onboard IMU.
Each encoder uses 12 A-channel periods per motor turn, a 101:1 gearbox and the
board's ×4 decoder for 4848 counts per wheel turn.

The motor polarities and gains are initial settings. Check the installed
motor and encoder signs with the wheels unloaded before starting the closed
loop. `robot start` starts the encoded wheel controllers and differential
drive, which takes commands on `diff_drive.base.cmd_linear` and
`diff_drive.base.cmd_angular`. Use `robot stop` before unloading the model.

SolarOS version 1 URDF bindings support velocity controllers. The servo tags
associate the devices with their mount frames. Drive the two servos via the
board's `servo set` or `servo pulse` commands after calibrating the pulse
endpoints on the assembly. Simulated arm travel is −0.20 to 0.80 rad relative
to the CAD pose. On the device, `robot model set` can record an externally
known arm angle for transform queries.
