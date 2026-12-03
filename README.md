# MIR100 ROS1 Motion Control

Python-based motion control tools for **MiR100 mobile robots** using ROS1.

This repository contains network configuration scripts and two motion control methods:

1. **Velocity-Time Control** – Control the robot using linear velocity, angular velocity, and execution time.
2. **Odom-Based Distance Control** – Control the robot using odometry feedback and accumulated travel distance.

The same Python scripts can be used with different MiR100 robots by switching the ROS network configuration.

---

## 1. Project Structure

```text
MIR100-ROS1-Motion-Control/
│
├── README.md
│
├── network/
│   ├── mir1_net.sh
│   ├── mir2_net.sh
│   └── mir3_net.sh
│
├── scripts/
│   ├── mir_velocity_time.py
│   └── mir_odom_path_distance.py
│
└── LICENSE
```

## 2. Requirements

- MiR100 mobile robot
- Ubuntu Linux
- ROS1
- Python
- ROS packages:
  - `rospy`
  - `geometry_msgs`
  - `nav_msgs`

The robot and the Linux computer must be connected to a network that allows them to communicate.

## 3. ROS Network Configuration

Each MiR100 robot has its own ROS Master.

The ROS Master IP addresses are:

| Robot | ROS Master IP | Port |
|---|---|---|
| MIR1 | 192.168.99.110 | 11311 |
| MIR2 | 192.168.99.120 | 11311 |
| MIR3 | 192.168.99.130 | 11311 |

### 3.1 Configure the Linux Computer IP

First, identify the IP address of your Linux computer:

```bash
hostname -I
```
Or
```bash
ifconfig
```

Example:

```text
192.168.99.115
```

This IP address must be reachable by the MiR100 robots.

### 3.2 Create Network Configuration Files

Three shell scripts are provided in the `network/` directory.

Each script defines two ROS environment variables:

- `ROS_MASTER_URI`: Address of the ROS Master running on the selected MiR100.
- `ROS_IP`: IP address of the Linux computer running the ROS application.

Example for MIR1:

```bash
export ROS_MASTER_URI=http://192.168.99.110:11311
export ROS_IP=192.168.99.115
```

Replace `192.168.99.115` with the actual IP address of your Linux computer.

### 3.3 Connect to a MiR100

Open a terminal from the project directory.

To connect to MIR1:

```bash
source network/mir1_net.sh
```

To connect to MIR2:

```bash
source network/mir2_net.sh
```

To connect to MIR3:

```bash
source network/mir3_net.sh
```

**Important:** Use `source` instead of executing the shell script directly. This ensures that the environment variables remain available in the current terminal.

### 3.4 Verify the ROS Connection

Check the ROS Master:

```bash
echo $ROS_MASTER_URI
```

Check the Linux computer IP:

```bash
echo $ROS_IP
```

List available ROS topics:

```bash
rostopic list
```

Check the velocity command topic:

```bash
rostopic info /cmd_vel
```

Check the odometry topic:

```bash
rostopic info /odom
```

The `/odom` topic is expected to publish `nav_msgs/Odometry`.

## 4. Velocity-Time Control

File: `scripts/mir_velocity_time.py`

This script controls the MiR100 using:

- Linear velocity (`linear.x`) in m/s.
- Angular velocity (`angular.z`) in rad/s.
- Motion duration in seconds.

The theoretical linear travel distance for straight-line motion is:

$$
d = v \times t
$$

### Example parameters

```python
linear_velocity = 0.1
angular_velocity = 0.08
duration = 5.0
```

Run the script:

```bash
python scripts/mir_velocity_time.py
```

The robot will execute the specified velocity command for the configured duration and then publish a zero-velocity command.

## 5. Odom-Based Distance Control

File: `scripts/mir_odom_path_distance.py`

This script uses odometry feedback from `/odom` to calculate the accumulated travel distance.

Instead of calculating the displacement between the starting position and the current position, it accumulates the distance between consecutive odometry measurements.

The distance calculation is:

$$
\Delta d_i =
\sqrt{(x_i-x_{i-1})^2+(y_i-y_{i-1})^2}
$$

The accumulated travel distance is:

$$
D_n = \sum_{i=1}^{n}\Delta d_i
$$

The robot stops when:

$$
D_n \geq D_{\text{target}}
$$

This method supports straight-line and curved translational motion.

### Example parameters

```python
target_distance = 1.0

linear_velocity = 0.1
angular_velocity = 0.08
```

Run the script:

```bash
python scripts/mir_odom_path_distance.py
```

The robot will accumulate the distance travelled and stop when the target distance is reached.

**Note:** Pure rotation does not produce translational odometry distance. Therefore, this script is intended for controlling travel distance, not rotation angle.

## 6. Velocity Command Interface

Both scripts publish velocity commands to:

```text
/cmd_vel
```

Message type:

```text
geometry_msgs/TwistStamped
```

This interface follows the command format validated on the MiR100 robot.

The original validation method uses:

```text
/cmd_vel_2
```

with `geometry_msgs/Twist`, and converts it into `TwistStamped` before publishing to `/cmd_vel`.

The two Python scripts publish directly to `/cmd_vel` using the same message type.

## 7. Safety

- Test the robot at low speed first.
- Make sure the robot has enough free space to move.
- Do not run both motion control scripts simultaneously.
- Press `Ctrl+C` to interrupt the running Python node.
- The scripts attempt to publish zero velocity when motion ends or is interrupted.
- Always keep access to the robot's physical emergency stop.
- Verify that the robot controller has an appropriate command timeout.

For the Odom-based controller, a maximum execution time and an odometry communication timeout are also implemented to prevent indefinite motion.

## 8. Switching Between Robots

The same Python scripts can control different MiR100 robots.

For example:

```bash
# Connect to MIR1
source network/mir1_net.sh

# Run velocity-time control
python scripts/mir_velocity_time.py
```

For another robot, open a new terminal and select its network configuration:

```bash
source network/mir2_net.sh

python scripts/mir_odom_path_distance.py
```

Only the ROS network configuration needs to change. The Python motion control code remains the same.

---

## 9. Future Improvements

Possible extensions:

- Distance and rotation angle control.
- Closed-loop velocity control.
- Pose-based navigation.
- Integration with multiple MiR100 robots.
- Configurable parameters through ROS parameters or command-line arguments.

---

**Project:** MIR100 ROS1 Motion Control  
**Platform:** MiR100  
**Middleware:** ROS1  
**Language:** Python
