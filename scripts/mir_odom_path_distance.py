#!/usr/bin/env python
# -*- coding: utf-8 -*-

import rospy
import math
import time
import threading

from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry


class MIROdomPathDistance:

    def __init__(self):

        rospy.init_node(
            'mir_odom_path_distance',
            anonymous=True
        )

        # Velocity publisher
        self.cmd_pub = rospy.Publisher(
            '/cmd_vel',
            TwistStamped,
            queue_size=10
        )

        # Odom variables
        self.x = None
        self.y = None

        self.last_x = None
        self.last_y = None

        # Accumulated travel distance
        self.total_distance = 0.0

        # Last Odom reception time
        self.last_odom_wall_time = None

        # Thread lock
        self.lock = threading.Lock()

        # Odom subscriber
        self.odom_sub = rospy.Subscriber(
            '/odom',
            Odometry,
            self.odom_callback,
            queue_size=10
        )

        rospy.loginfo(
            "MIR Odom Path Distance Controller Started"
        )

    # ----------------------------------
    # Odom callback
    # ----------------------------------

    def odom_callback(self, msg):

        current_x = msg.pose.pose.position.x
        current_y = msg.pose.pose.position.y

        with self.lock:

            self.x = current_x
            self.y = current_y

            if self.last_x is not None:

                dx = current_x - self.last_x
                dy = current_y - self.last_y

                delta_distance = math.sqrt(
                    dx * dx + dy * dy
                )

                self.total_distance += delta_distance

            self.last_x = current_x
            self.last_y = current_y

            self.last_odom_wall_time = time.time()

    # ----------------------------------
    # Publish velocity
    # ----------------------------------

    def publish_velocity(self, linear, angular):

        msg = TwistStamped()

        msg.header.stamp = rospy.Time.now()

        msg.twist.linear.x = linear
        msg.twist.angular.z = angular

        self.cmd_pub.publish(msg)

    # ----------------------------------
    # Stop robot
    # ----------------------------------

    def stop_robot(self):

        rospy.logwarn("Stopping MIR robot...")

        for i in range(10):

            self.publish_velocity(0.0, 0.0)

            time.sleep(0.05)

        rospy.loginfo("Stop command published")

    # ----------------------------------
    # Distance control
    # ----------------------------------

    def move_distance(
        self,
        target_distance,
        linear_velocity=0.1,
        angular_velocity=0.0,
        max_duration=60.0,
        odom_timeout=1.0
    ):

        if target_distance <= 0:
            raise ValueError(
                "Target distance must be positive"
            )

        if max_duration <= 0 or odom_timeout <= 0:
            raise ValueError(
                "Timeout values must be positive"
            )

        # Wait for first Odom message
        rospy.loginfo("Waiting for Odom data...")

        wait_start = time.time()

        while not rospy.is_shutdown():

            with self.lock:
                ready = self.x is not None

            if ready:
                break

            if time.time() - wait_start > 10.0:
                raise RuntimeError(
                    "Timeout waiting for Odom data"
                )

            rospy.sleep(0.05)

        if rospy.is_shutdown():
            return

        # Reset distance counter
        with self.lock:

            self.total_distance = 0.0

            self.last_x = self.x
            self.last_y = self.y

        rospy.loginfo(
            "Starting position: x=%.3f, y=%.3f",
            self.x,
            self.y
        )

        rospy.loginfo(
            "Target distance: %.3f m",
            target_distance
        )

        rospy.loginfo(
            "Linear velocity: %.3f m/s",
            linear_velocity
        )

        rospy.loginfo(
            "Angular velocity: %.3f rad/s",
            angular_velocity
        )

        rate = rospy.Rate(10)

        start_time = time.time()

        distance = 0.0

        try:

            while not rospy.is_shutdown():

                with self.lock:

                    distance = self.total_distance

                    last_odom_time = (
                        self.last_odom_wall_time
                    )

                # Check Odom timeout
                if (
                    last_odom_time is None or
                    time.time() - last_odom_time > odom_timeout
                ):

                    rospy.logerr(
                        "Odom timeout! Stopping robot."
                    )

                    break

                # Check maximum execution time
                elapsed = time.time() - start_time

                if elapsed >= max_duration:

                    rospy.logwarn(
                        "Maximum motion time reached!"
                    )

                    break

                # Display current distance
                rospy.loginfo_throttle(
                    1.0,
                    "Travelled: %.3f / %.3f m",
                    distance,
                    target_distance
                )

                # Check target distance
                if distance >= target_distance:

                    rospy.loginfo(
                        "Target distance reached!"
                    )

                    break

                # Publish velocity
                self.publish_velocity(
                    linear_velocity,
                    angular_velocity
                )

                rate.sleep()

        finally:

            self.stop_robot()

        rospy.loginfo(
            "Final travelled distance: %.3f m",
            distance
        )


# --------------------------------------
# Main
# --------------------------------------

if __name__ == '__main__':

    controller = None

    try:

        controller = MIROdomPathDistance()

        rospy.sleep(1.0)

        # Motion parameters
        target_distance = 1.0

        linear_velocity = 0.1
        angular_velocity = 0.2

        # Safety parameters
        max_duration = 60.0
        odom_timeout = 1.0

        controller.move_distance(
            target_distance,
            linear_velocity,
            angular_velocity,
            max_duration,
            odom_timeout
        )

    except rospy.ROSInterruptException:

        pass

    except KeyboardInterrupt:

        pass

    except RuntimeError as error:

        rospy.logerr(str(error))

    finally:

        if controller is not None:
            controller.stop_robot()
