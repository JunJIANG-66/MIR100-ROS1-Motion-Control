#!/usr/bin/env python
# -*- coding: utf-8 -*-

import rospy
import time

from geometry_msgs.msg import TwistStamped


class MIRVelocityTime:

    def __init__(self):

        rospy.init_node(
            'mir_velocity_time',
            anonymous=True
        )

        self.cmd_pub = rospy.Publisher(
            '/cmd_vel',
            TwistStamped,
            queue_size=10
        )

        rospy.sleep(1.0)

        rospy.loginfo(
            "MIR Velocity-Time Controller Started"
        )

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

            msg = TwistStamped()

            msg.header.stamp = rospy.Time.now()

            msg.twist.linear.x = 0.0
            msg.twist.angular.z = 0.0

            self.cmd_pub.publish(msg)

            time.sleep(0.05)

        rospy.loginfo("Stop command published")

    # ----------------------------------
    # Motion control
    # ----------------------------------

    def move(self, linear, angular, duration):

        if duration <= 0:
            raise ValueError("Duration must be positive")

        rospy.loginfo(
            "Linear velocity: %.3f m/s",
            linear
        )

        rospy.loginfo(
            "Angular velocity: %.3f rad/s",
            angular
        )

        rospy.loginfo(
            "Duration: %.2f seconds",
            duration
        )

        rate = rospy.Rate(10)

        start_time = time.time()

        try:

            while not rospy.is_shutdown():

                elapsed = time.time() - start_time

                if elapsed >= duration:
                    break

                self.publish_velocity(
                    linear,
                    angular
                )

                rate.sleep()

        finally:

            self.stop_robot()


# --------------------------------------
# Main
# --------------------------------------

if __name__ == '__main__':

    controller = None

    try:

        controller = MIRVelocityTime()

        # Motion parameters
        linear_velocity = 0.1
        angular_velocity = 0.08
        duration = 5.0

        controller.move(
            linear_velocity,
            angular_velocity,
            duration
        )

    except rospy.ROSInterruptException:

        pass

    except KeyboardInterrupt:

        pass

    finally:

        if controller is not None:
            controller.stop_robot()
