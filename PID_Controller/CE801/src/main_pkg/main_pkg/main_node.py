#!/usr/bin/env python3

from main_pkg.args import mode_argument
mode_argument()

import rclpy
import math

from geometry_msgs.msg import Twist
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan

from main_pkg.marker_node import MarkerTracker
from main_pkg.PID import PIDController

mynode_ = None
pub_ = None
regions_ = {
    'left': 10.0,
    'right': 10.0,
    'front': 10.0,
}
twstmsg_ = None
tracker_ = None  # Global tracker reference
pid = PIDController(kp=0.5, ki=0.0, kd=0.15)
desired_distance = 0.35
last_time_ = None

WALL_DETECT_MAX = 1.5   # m, beyond this the right wall counts as "lost"


def timer_callback():
    global pub_, twstmsg_
    if twstmsg_ is not None:
        pub_.publish(twstmsg_)


def clbk_laser(msg):
    global regions_, twstmsg_

    regions_ = {
        'front': find_nearest(msg.ranges[118:125]),
        'right': find_nearest(msg.ranges[19:26]),
        'left':  find_nearest(msg.ranges[217:224]),
    }

    twstmsg_ = movement()


def find_nearest(values):
    # Filters NaN, inf and zero/near-zero readings
    valid = [v for v in values if math.isfinite(v) and v > 0.05]
    return min(min(valid, default=10.0), 10.0)


# Basic movement method
def movement():
    global last_time_
    msg = Twist()
    front = regions_['front']
    right = regions_['right']
    left = regions_['left']
    current_distance = right

    # Log once per second instead of every scan
    mynode_.get_logger().info(
        f"[LiDAR] Left: {left:.2f} | Front: {front:.2f} | Right: {right:.2f}",
        throttle_duration_sec=1.0)

    now = mynode_.get_clock().now()
    dt = 0.2 if last_time_ is None else (now - last_time_).nanoseconds * 1e-9
    last_time_ = now
    if dt <= 0.0:
        dt = 0.2

    if front < 0.6 or right < 0.15:
        # Obstacle ahead or too close to the wall: slow down, turn left
        pid.reset()
        msg.linear.x = 0.1
        msg.angular.z = 0.4

    elif current_distance < WALL_DETECT_MAX:
        # Wall in range: hold desired_distance with the PID
        msg.linear.x = 0.3
        msg.angular.z = pid.compute(desired_distance, current_distance, dt)

    else:
        # No wall found: drive straight and look for one
        pid.reset()
        msg.linear.x = 0.2
        msg.angular.z = -0.3

    return msg


def stop():
    global mynode_
    msg = Twist()
    msg.angular.z = 0.0
    msg.linear.x = 0.0
    return msg


def main():
    global pub_, mynode_, tracker_

    rclpy.init()
    mynode_ = rclpy.create_node('reading_laser')

    # Initialise the vision tracker on the existing node
    tracker_ = MarkerTracker(mynode_)

    qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)

    # publisher for twist velocity messages
    pub_ = mynode_.create_publisher(Twist, '/cmd_vel', 10)

    # subscribe to laser topic
    sub = mynode_.create_subscription(LaserScan, '/scan', clbk_laser, qos)

    timer_period = 0.2  # seconds
    timer = mynode_.create_timer(timer_period, timer_callback)

    # Run and handle interrupts
    try:
        rclpy.spin(mynode_)
    except KeyboardInterrupt:
        pass
    finally:
        pub_.publish(stop())
        mynode_.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()



## For Running
## colcon build
## source install/local_setup.bash
##export ROS_DOMAIN_ID=# 
##ros2 run main_pkg main_node -mode physical