#!/usr/bin/env python3

from main_pkg.args import mode_argument
mode_argument()

import rclpy
import math

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import LaserScan

from main_pkg.marker_node import MarkerTracker
from main_pkg.fuzzy_avoidance import FLC
from main_pkg.fuzzy_right_edge import FLC_right_edge
from main_pkg.fuzzy_goal_seeking import FLC_goal_seeking
from main_pkg.fuzzy_blender import FLC_blender

mynode_ = None
pub_ = None
regions_ = {
    'left': 0,
    'right': 0,
    'fLeft': 0,
    'fRight': 0,
    'front1': 0,
    'front2': 0,
}
twstmsg_ = None
count = 0
tracker_ = None  # Global tracker reference


def timer_callback():
    global pub_, twstmsg_
    if twstmsg_ is not None:
        pub_.publish(twstmsg_)

def clbk_laser(msg):
    global regions_, twstmsg_, count

    regions_ = {
        # LIDAR readings are anti-clockwise, starting at 0 on the right-most edge of the LiDAR FOV.
        'front': find_nearest(msg.ranges[75:155]),
        'right': find_nearest(msg.ranges[10:75]),
        'left':  find_nearest(msg.ranges[155:225]),
    }

    twstmsg_ = movement()

def find_nearest(list):
    f_list = filter(lambda item: item > 0.0, list)  # exclude zeros
    return min(min(f_list, default=10), 10)


def movement():
    global regions_, tracker_
    regions = regions_

    print(tracker_.visionDebug())

    print(f"[LiDAR]  Left: {regions['left']:.2f} | Front: {regions['front']:.2f} | Right: {regions['right']:.2f}")

    if tracker_.marker_found:
        target_d = tracker_.distance
        target_a = tracker_.angle
    else:
        target_d = None
        target_a = None
    v_oa, w_oa = FLC(regions["left"], regions["front"], regions["right"])
    v_ref, w_ref = FLC_right_edge(regions["right"], regions["front"])
    v_gs, w_gs = FLC_goal_seeking(target_d, target_a)
    W_OA, W_REF, W_GS = FLC_blender(regions["front"], target_d)
    denominator = W_OA + W_REF + W_GS
    if denominator > 0:
        linear_velocity = (v_oa * W_OA + v_ref * W_REF + v_gs * W_GS) / denominator
        angular_velocity = (w_oa * W_OA + w_ref * W_REF + w_gs * W_GS) / denominator
    else:
        linear_velocity = 0.0
        angular_velocity = 0.0

    msg = Twist()
    msg.linear.x = float(linear_velocity)
    msg.angular.z = float(angular_velocity)
    print(
        f"[WEIGHTS] OA: {W_OA:.2f} | REF: {W_REF:.2f} | GS: {W_GS:.2f}\n"
        f"[FINAL]   Linear: {linear_velocity:.3f} | Angular: {angular_velocity:.3f}\n"
    )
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
        mynode_.destroy_timer(timer)
        mynode_.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()


## running 
## colcon build
##source install/local_setup.bash
##export ROS_DOMAIN_ID=# 
##ros2 run main_pkg main_node -mode physical


## for camera 
##ssh limo@cseeagilexXX
##cseelimo
##ros2 launch orbbec_camera dabai.launch.py
##ros2 run rqt_image_view rqt_image_view --ros-args -r image:=/camera/color/image_raw/compressed